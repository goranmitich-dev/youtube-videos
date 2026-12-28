import { Line as Line3 } from "@react-three/drei";
import { geoAzimuthalEquidistant, geoCircle, geoGraticule, geoInterpolate, geoPath } from "d3-geo";
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { feature } from "topojson-client";
import land110 from "world-atlas/land-110m.json";
import { toScreen } from "../../gimli/three/World";
import { shotByNumber } from "../data";
import { COMMENT_MID_FROM, REMIND_FROM, remindClicks } from "../remind";
import { colors } from "../theme";
import { Cloud, CoronagraphSat, Earth, ll, MonitorSat, norm, R, SpaceCanvas, spinFor, Stars, Station, STATION_SHELTER, Sun } from "../three/Space";
import type { V3 } from "../three/Space";
import { at, beatAt, ramp, shotLen } from "./common";
import {
  AC,
  Binder,
  C,
  CheckBox,
  CommentCard,
  Compass,
  Console,
  GeoMap,
  GIC,
  GOLD,
  GridLine,
  HelmetIcon,
  INK,
  LikeSubscribe,
  llPath,
  mono,
  Navy,
  OK,
  OUT,
  Pane,
  PCard,
  PlaneIcon,
  proj,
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
  ShieldIcon,
  Stamp,
  Sticker,
  Svg,
  T,
  TagAt,
  Track,
  trackX,
  TRACK,
  WarnBar,
} from "./kit";
import type { MapView } from "./kit";

/*
 * Part B: shots 24–50 ("Hour zero: the flare", "The longest afternoon", the mid-video reminder,
 * "Fifteen minutes of warning"). Scenario shots carry the clock (top left), so this part's caption tags
 * sit top right. No people: the station's crew is a highlighted module, the operators are an empty chair.
 */

const MONO = "IBM Plex Mono";

/** The shot's on-screen line, top right (the scenario clock or the REAL tag owns the top left). */
const CapR: React.FC<{ a: number; text: React.ReactNode; size?: number; out?: number; y?: number; color?: string }> = ({ a, text, size = 36, out, y = 62, color }) => <TagAt a={a} out={out} text={text} x={1850} y={y} anchor="right" size={size} color={color} />;

/** The clock with an optional fade-out (for shots that turn REAL part-way). */
const Clock: React.FC<{ time: string; tplus?: string; note?: string; a?: number; out?: number }> = ({ out, ...r }) => {
  const f = useCurrentFrame();
  const o = out === undefined ? 1 : 1 - ramp(f, out, out + 8);
  if (o < 0.002) return null;
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <ScenarioClock {...r} />
    </AbsoluteFill>
  );
};
const pulse = (f: number, period = 30) => 0.5 + 0.5 * Math.sin((f / period) * Math.PI * 2);

// =====================================================================
// Hour zero: the flare
// =====================================================================

const SUN_AM: V3 = [1, 0.15, 0.55];
const camAm = (k: number) => ({ position: [1.5 - k * 0.004, 5, 38 - k * 0.008] as V3, target: [-1, -1.9, 0] as V3, fov: 40 });

const washMaterial = () =>
  new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    uniforms: { sun: { value: new THREE.Vector3(1, 0, 0) }, o: { value: 0 }, sweep: { value: 0 } },
    vertexShader: `varying vec3 vW; void main(){ vW = normalize((modelMatrix*vec4(position,0.0)).xyz); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform vec3 sun; uniform float o; uniform float sweep; varying vec3 vW;
      void main(){ float d = dot(vW, sun); float day = smoothstep(-0.02, 0.3, d); float edge = 1.0 - 2.2*sweep;
        float front = smoothstep(edge - 0.12, edge + 0.12, d); float rim = smoothstep(0.2, 0.0, abs(d - edge))*(1.0 - smoothstep(0.85, 1.0, sweep));
        gl_FragColor = vec4(1.0, 0.98, 0.9, o*day*(front*0.42 + rim*0.35)); }`,
  });

/** A shortwave path: hops between the ground and the upper atmosphere from a to b (lon, lat). */
const hopPoint = (a: [number, number], b: [number, number], hops: number, u: number): V3 => {
  const A = new THREE.Vector3(...ll(a[0], a[1], 1));
  const B = new THREE.Vector3(...ll(b[0], b[1], 1));
  const v = A.lerp(B, u).normalize();
  const r = R * (1.012 + 0.085 * Math.abs(Math.sin(Math.PI * hops * u)));
  return [v.x * r, v.y * r, v.z * r];
};
const HOPS: { a: [number, number]; b: [number, number]; n: number }[] = [
  { a: [-74, 41], b: [-9, 46], n: 3 },
  { a: [-81, 27], b: [-44, -14], n: 3 },
  { a: [-104, 39], b: [-72, -22], n: 4 },
  { a: [-58, 48], b: [-20, 16], n: 2 },
];

/** Earth with the US east coast in morning light; `wash`/`sweep`: the flare's white wash on the day side; `radio` 0..1: the shortwave paths alive. */
const MorningEarth: React.FC<{ k: number; wash?: number; sweep?: number; radio?: number; radioP?: number }> = ({ k, wash = 0, sweep = 0, radio = 1, radioP = 0 }) => {
  const mat = useMemo(washMaterial, []);
  mat.uniforms.sun.value.set(...norm(SUN_AM));
  mat.uniforms.o.value = wash;
  mat.uniforms.sweep.value = sweep;
  const paths = useMemo(() => HOPS.map((h) => Array.from({ length: 73 }, (_, i) => hopPoint(h.a, h.b, h.n, i / 72))), []);
  const spin = spinFor(-80) + k * 0.00035;
  return (
    <SpaceCanvas camera={camAm(k)} sun={SUN_AM} bg="#05070f">
      <Stars />
      <Earth spin={spin} sun={SUN_AM} lights={0.6}>
        {radioP > 0.01
          ? HOPS.map((h, i) => {
              const live = radio;
              const u = (k / 46 + i * 0.37) % 1;
              return (
                <group key={i}>
                  <Line3 points={paths[i]} color={live > 0.5 ? "#7fd3ff" : "#c9674a"} lineWidth={4} transparent opacity={radioP * (0.3 + 0.65 * live)} depthWrite={false} />
                  {live > 0.02
                    ? [0, 0.5].map((d) => (
                        <mesh key={d} position={hopPoint(h.a, h.b, h.n, (u + d) % 1)}>
                          <sphereGeometry args={[0.2, 10, 10]} />
                          <meshBasicMaterial color="#ffffff" transparent opacity={radioP * live} />
                        </mesh>
                      ))
                    : null}
                  {[h.a, h.b].map((p, j) => (
                    <mesh key={j} position={ll(p[0], p[1], R * 1.012)}>
                      <sphereGeometry args={[0.2, 10, 10]} />
                      <meshBasicMaterial color={live > 0.5 ? "#7fd3ff" : "#c9674a"} transparent opacity={radioP} />
                    </mesh>
                  ))}
                </group>
              );
            })
          : null}
      </Earth>
      {wash > 0.005 ? (
        <mesh material={mat}>
          <sphereGeometry args={[R * 1.04, 96, 64]} />
        </mesh>
      ) : null}
    </SpaceCanvas>
  );
};

/** 24: "So. Ten in the morning, Eastern time." */
const Shot24: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <MorningEarth k={f} radioP={0} />
      <Clock time="10:04 a.m." tplus="T+0:00" note="EASTERN TIME" a={at(24, "S38:Ten") - 4} />
    </AbsoluteFill>
  );
};

/** 25: the flare's light arrives: a white wash over the day side, and the shortwave paths die. */
const Shot25: React.FC = () => {
  const f = useCurrentFrame();
  const hit = at(25, "S39:hits");
  const dies = at(25, "S39:dies");
  const sw = at(25, "S39:shortwave");
  return (
    <AbsoluteFill>
      <MorningEarth k={f + shotLen(24)} wash={ramp(f, hit - 6, hit + 6) * (0.85 + 0.15 * pulse(f, 40))} sweep={ramp(f, hit - 6, hit + 34)} radioP={ramp(f, sw - 10, sw + 4)} radio={1 - ramp(f, dies - 4, dies + 14)} />
      <AbsoluteFill style={{ background: "#fff", opacity: 0.22 * ramp(f, hit - 6, hit) * (1 - ramp(f, hit, hit + 22)) }} />
      <Clock time="10:04 a.m." tplus="T+0:00" note="EASTERN TIME" a={-20} />
      <CapR a={sw} out={dies - 2} text="SHORTWAVE RADIO" />
      <CapR a={dies + 4} text="SHORTWAVE RADIO: OUT ON THE SUNLIT SIDE" color="#ff9d6b" />
    </AbsoluteFill>
  );
};

const ATL: MapView = { lon: -40, lat: 48, scale: 17 };
const NYC: [number, number] = [-74, 40.7];
const LON: [number, number] = [-0.5, 51.5];
/** A flight track from North America to Europe, bowed north by `bow` px. Returns the point at u and the heading. */
const flight = (u: number, bow: number, dy: number): [number, number, number] => {
  const a = proj(ATL, NYC[0], NYC[1]);
  const b = proj(ATL, LON[0], LON[1]);
  const q = (t: number): [number, number] => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - bow * 4 * t * (1 - t) + dy];
  const p = q(u);
  const p2 = q(u + 0.01);
  return [p[0], p[1], (Math.atan2(p2[1] - p[1], p2[0] - p[0]) * 180) / Math.PI + 90];
};
const flightPath = (bow: number, dy: number) => Array.from({ length: 41 }, (_, i) => flight(i / 40, bow, dy)).map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(" ");
const zig = (x0: number, y0: number, x1: number, y1: number, ph: number) => {
  const n = 14;
  const dx = x1 - x0;
  const dy = y1 - y0;
  const len = Math.hypot(dx, dy) || 1;
  return Array.from({ length: n + 1 }, (_, i) => {
    const t = i / n;
    const s = i === 0 || i === n ? 0 : (i % 2 ? 1 : -1) * 9 * Math.cos(ph);
    return `${i ? "L" : "M"}${(x0 + dx * t + (-dy / len) * s).toFixed(1)} ${(y0 + dy * t + (dx / len) * s).toFixed(1)}`;
  }).join(" ");
};

/** 26: over the Atlantic the long-range radio drops and the planes switch to satellite links. Routine; real in May 2024. */
const Shot26: React.FC = () => {
  const f = useCurrentFrame();
  const lose = at(26, "S40:lose");
  const sw = at(26, "S40:switch");
  const sat = at(26, "S40:satellite");
  const routine = at(26, "S41:routine");
  const b1 = beatAt(26, 0);
  const b2 = beatAt(26, 1);
  const may = at(26, "S42:May");
  const hf = 1 - ramp(f, lose, lose + 18);
  const link = ramp(f, sat - 2, sat + 14);
  const stations = [proj(ATL, -54.6, 48.9), proj(ATL, -8.9, 52.7)];
  const satXY: [number, number] = [1010, 236];
  const planes = [
    { u: 0.22 + f * 0.00045, bow: 150, dy: -40, st: 0 },
    { u: 0.48 + f * 0.00045, bow: 110, dy: 0, st: 0 },
    { u: 0.66 - f * 0.00045, bow: 80, dy: 36, st: 1 },
    { u: 0.83 + f * 0.0004, bow: 150, dy: -40, st: 1 },
  ];
  return (
    <AbsoluteFill>
      <GeoMap view={ATL}>
        {() => (
          <>
            {[
              [150, -40],
              [110, 0],
              [80, 36],
            ].map(([bow, dy], i) => (
              <path key={i} d={flightPath(bow, dy)} fill="none" stroke="rgba(233,241,251,0.4)" strokeWidth={3} strokeDasharray="4 12" strokeLinecap="round" />
            ))}
            {stations.map((s, i) => (
              <RadioIcon key={i} x={s[0]} y={s[1] - 20} s={0.8} off={1 - hf} color={hf > 0.5 ? "#ff9d6b" : "#7d6a62"} />
            ))}
            <SatIcon x={satXY[0]} y={satXY[1]} s={1.1} p={ramp(f, sat - 10, sat)} />
            {planes.map((pl, i) => {
              const [x, y, rot] = flight(pl.u, pl.bow, pl.dy);
              const s = stations[pl.st];
              return (
                <g key={i}>
                  <path d={zig(x, y, s[0], s[1] - 30, f / 3 + i)} fill="none" stroke="#ff9d6b" strokeWidth={3.5} opacity={0.12 + 0.8 * hf} strokeDasharray={hf < 0.5 ? "5 12" : undefined} />
                  <line x1={x} y1={y} x2={x + (satXY[0] - x) * link} y2={y + (satXY[1] + 16 - y) * link} stroke={AC} strokeWidth={4} opacity={link} strokeDasharray="14 8" strokeDashoffset={-f * 1.6} />
                  <PlaneIcon x={x} y={y} s={0.62} rot={i === 2 ? rot + 180 : rot} />
                </g>
              );
            })}
            <g opacity={ramp(f, lose + 4, lose + 14) * (1 - ramp(f, sat + 20, sat + 32))}>
              <T x={640} y={392} size={28} color="#ff9d6b">
                LONG-RANGE RADIO: LOST
              </T>
            </g>
          </>
        )}
      </GeoMap>
      <PCard x={1500} y={676} w={640} p={ramp(f, b1 - 8, b1 + 2)} rot={-1.2} pad="18px 34px 20px">
        <div style={{ ...mono, fontSize: 22, letterSpacing: 5, color: "#5a4a30", textAlign: "left" }}>FLIGHT LOG</div>
        <div style={{ ...mono, fontSize: 28, letterSpacing: 2, textAlign: "left", borderBottom: "2px solid rgba(26,26,26,0.3)", padding: "8px 0" }}>SWITCHED TO SATELLITE LINK</div>
        <svg width={60} height={50} style={{ position: "absolute", right: 30, top: 44, overflow: "visible" }}>
          <path d="M 6 26 L 22 42 L 54 4" fill="none" stroke="#1d8a45" strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, b1 + 2, b1 + 10)} />
        </svg>
      </PCard>
      <Sticker x={1660} y={744} text="ROUTINE" p={ramp(f, routine, routine + 8)} size={46} rot={-5} />
      <Clock time="10:04 a.m." tplus="T+0:00" note="EASTERN TIME" a={-20} out={b2 - 6} />
      <RealFrame a={b2} />
      <RealTag year="MAY 2024" text="SEVERAL TIMES" a={may - 8} size={40} />
      <CapR a={sw} text="PLANES SWITCH TO SATELLITE LINKS" size={32} />
    </AbsoluteFill>
  );
};

const LANES_DONE = (cloudU: number, q = 1) => [
  { label: "1 · LIGHT", sub: "8 MINUTES", u: 1, dim: 1 },
  { label: "2 · RADIATION", sub: "WITHIN THE HOUR", u: 1, dim: 1 },
  { label: "3 · THE CLOUD", sub: "~18 HOURS", u: cloudU, q },
];

/** 27: lane 2: the protons arrive, within the hour. */
const Shot27: React.FC = () => {
  const f = useCurrentFrame();
  const arr = at(27, "S43:arrive");
  const u = interpolate(f, [0, arr + 6], [0.5, 1], C);
  return (
    <Navy>
      <Track
        frame={f}
        lanes={[
          { label: "1 · LIGHT", sub: "8 MINUTES", u: 1, dim: 1 },
          { label: "2 · RADIATION", sub: "WITHIN THE HOUR", u },
          { label: "3 · THE CLOUD", sub: "~18 HOURS", u: 0.09 + f * 0.00008, q: 1, dim: 0.5 },
        ]}
      >
        <circle cx={TRACK.earth[0]} cy={TRACK.earth[1]} r={84 + 14 * pulse(f, 24)} fill="none" stroke="#ff9d6b" strokeWidth={6} opacity={ramp(f, arr, arr + 8) * 0.9} />
      </Track>
      <Clock time="~10:45 a.m." tplus="T+0:41" a={2} />
      <CapR a={at(27, "S43:protons")} text="THE PROTONS ARRIVE" color="#ff9d6b" />
    </Navy>
  );
};

// ---- the polar map (azimuthal, centered on the North Pole) ----
const P_A: [number, number] = [-87.6, 41.9];
const P_B: [number, number] = [116.4, 39.9];
const P_VIA: [number, number][] = [P_A, [-123, 49], [-150, 60.5], [172, 52], [141, 43], P_B];
const polarProj = () => geoAzimuthalEquidistant().rotate([165.6, -90]).scale(290).translate([900, 440]).clipAngle(64);
let polarCache: { land: string; grat: string; disc: string; cap: string; direct: string; re: string } | null = null;
const polar = () => {
  if (polarCache) return polarCache;
  const path = geoPath(polarProj());
  const topo = land110 as unknown as Parameters<typeof feature>[0];
  const land = feature(topo, (topo as unknown as { objects: { land: Parameters<typeof feature>[1] } }).objects.land);
  polarCache = {
    land: path(land as never) ?? "",
    grat: path(geoGraticule().step([30, 15])()) ?? "",
    disc: path(geoCircle().center([0, 90]).radius(63.9)()) ?? "",
    cap: path(geoCircle().center([0, 90]).radius(24)()) ?? "",
    direct: path({ type: "LineString", coordinates: [P_A, P_B] }) ?? "",
    re: path({ type: "LineString", coordinates: P_VIA }) ?? "",
  };
  return polarCache;
};
const polarXY = (p: [number, number]) => polarProj()(p) as [number, number];
/** Point at t (0..1) along a multi-leg great-circle route. */
const alongRoute = (pts: [number, number][], t: number): [number, number] => {
  const n = pts.length - 1;
  const i = Math.min(n - 1, Math.floor(t * n));
  return geoInterpolate(pts[i], pts[i + 1])(t * n - i) as [number, number];
};

/** 28: polar flights are pulled off the pole: the long way, lower and farther south. */
const Shot28: React.FC = () => {
  const f = useCurrentFrame();
  const pm = useMemo(polar, []);
  const pol = at(28, "S44:polar");
  const long = at(28, "S44:long");
  const lower = at(28, "S44:lower");
  const south = at(28, "S44:farther");
  const off = ramp(f, pol - 6, pol + 16);
  const re = ramp(f, long - 10, long + 30);
  const a = polarXY(P_A);
  const b = polarXY(P_B);
  const t = (f / shotLen(28)) * 0.5 + 0.2;
  const pd = polarXY(alongRoute([P_A, P_B], Math.min(0.38, 0.1 + f * 0.004)));
  const pr = polarXY(alongRoute(P_VIA, t));
  const pr2 = polarXY(alongRoute(P_VIA, t + 0.01));
  const low = ramp(f, lower - 4, lower + 22);
  const pole = polarXY([0, 90]);
  return (
    <Navy>
      <Svg>
        <path d={pm.disc} fill={colors.sea} stroke={INK} strokeWidth={5} />
        <path d={pm.grat} fill="none" stroke="rgba(233,241,251,0.1)" strokeWidth={2} />
        <path d={pm.land} fill={colors.land} stroke={colors.landEdge} strokeWidth={2} strokeLinejoin="round" />
        {/* the polar cap, where the protons come down */}
        <path d={pm.cap} fill="rgba(255,157,107,0.22)" stroke="#ff9d6b" strokeWidth={4} strokeDasharray="10 8" />
        {Array.from({ length: 26 }, (_, i) => {
          const ang = i * 2.4;
          const rr = 16 + ((i * 53) % 100);
          const tw = (f / 20 + i * 0.37) % 1;
          return <circle key={i} cx={pole[0] + Math.cos(ang) * rr} cy={pole[1] + Math.sin(ang) * rr} r={5 * (1 - tw) + 1.5} fill="#ff9d6b" opacity={0.85 * (1 - tw)} />;
        })}
        <T x={pole[0]} y={pole[1] - 132} size={22} color="#ff9d6b">
          RADIATION
        </T>
        {/* the direct polar route, struck */}
        <path d={pm.direct} fill="none" stroke={INK} strokeWidth={6} strokeLinecap="round" opacity={1 - 0.65 * off} strokeDasharray={off > 0.5 ? "6 14" : undefined} />
        <g opacity={off} stroke={RED} strokeWidth={9} strokeLinecap="round">
          <path d={`M ${pole[0] - 24} ${pole[1] - 24} L ${pole[0] + 24} ${pole[1] + 24} M ${pole[0] + 24} ${pole[1] - 24} L ${pole[0] - 24} ${pole[1] + 24}`} />
        </g>
        {/* the long way */}
        <path d={pm.re} fill="none" stroke={OK} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - re} />
        {[a, b].map((p, i) => (
          <circle key={i} cx={p[0]} cy={p[1]} r={11} fill={INK} stroke={OUT} strokeWidth={4} />
        ))}
        {off < 0.6 ? <PlaneIcon x={pd[0]} y={pd[1]} s={0.5} rot={(Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI + 90} p={1 - ramp(f, pol + 4, pol + 14)} /> : null}
        {re > 0.6 ? <PlaneIcon x={pr[0]} y={pr[1]} s={0.5} rot={(Math.atan2(pr2[1] - pr[1], pr2[0] - pr[0]) * 180) / Math.PI + 90} p={ramp(f, long + 14, long + 24)} color={OK} /> : null}
        <g opacity={ramp(f, long, long + 10)}>
          <T x={330} y={470} size={32} color={OK}>
            THE LONG WAY
          </T>
        </g>
        <g opacity={ramp(f, south, south + 10)}>
          <T x={330} y={520} size={28} color={INK}>
            FARTHER SOUTH
          </T>
        </g>
        {/* altitude inset */}
        <g opacity={ramp(f, lower - 12, lower - 2)}>
          <rect x={1340} y={300} width={480} height={300} rx={12} fill="#0f1830" stroke={INK} strokeWidth={4} />
          <T x={1580} y={346} size={26}>
            ALTITUDE
          </T>
          <line x1={1370} x2={1790} y1={400} y2={400} stroke="rgba(233,241,251,0.35)" strokeWidth={3} strokeDasharray="8 8" />
          <line x1={1370} x2={1790} y1={500} y2={500} stroke={OK} strokeWidth={3} strokeDasharray="8 8" opacity={low} />
          <line x1={1340} x2={1820} y1={570} y2={570} stroke="#7b705c" strokeWidth={5} />
          <path d={`M 1390 400 L ${1390 + 130} 400 L ${1390 + 130 + 150 * low} ${400 + 100 * low} L ${1390 + 130 + 150 * low + 90 * ramp(f, lower + 18, lower + 40)} ${400 + 100 * low}`} fill="none" stroke={OK} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" />
          <g transform={`translate(${1520 + 150 * low + 90 * ramp(f, lower + 18, lower + 40)} ${400 + 100 * low})`}>
            <path d="M -30 0 L 16 -7 Q 30 -4 30 0 Q 30 4 16 7 Z M -26 -2 L -34 -18 L -24 -18 L -14 -3 Z" fill={INK} stroke={OUT} strokeWidth={3} strokeLinejoin="round" />
          </g>
          <g opacity={ramp(f, lower, lower + 10)}>
            <T x={1700} y={546} size={28} color={OK}>
              LOWER
            </T>
          </g>
        </g>
      </Svg>
      <Clock time="~10:45 a.m." tplus="T+0:41" a={-20} />
      <CapR a={at(28, "S44:pull")} text="POLAR FLIGHTS REROUTED" />
    </Navy>
  );
};

const ST_POS: V3 = [-1.5, 1.2, 0];
const stRot = (k: number): V3 => [0.12, 0.55 + k * 0.0007, 0.04];
const camSt = (k: number) => ({ position: [10 - k * 0.006, 6.5, 21 - k * 0.012] as V3, target: [0, 0.2, 0] as V3, fov: 40 });

/** 29: the station's crew shelters in the best-shielded module (a highlighted module; nobody shown). Both happened in October 2003. */
const Shot29: React.FC = () => {
  const f = useCurrentFrame();
  const best = at(29, "S45:best-shielded");
  const move = at(29, "S45:move");
  const b = beatAt(29, 0);
  const yr = at(29, "S46:2003");
  const hi = ramp(f, best - 4, best + 14);
  const cam = camSt(f);
  const sh = new THREE.Vector3(...STATION_SHELTER).applyEuler(new THREE.Euler(...stRot(f))).add(new THREE.Vector3(...ST_POS));
  const [sx, sy] = toScreen(cam, [sh.x, sh.y, sh.z]);
  const sunD: V3 = [0.5, 0.6, 0.8];
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={cam} sun={sunD} bg="#05070f">
        <Stars />
        <group position={[2, -31, -16]} scale={2.7}>
          <Earth spin={spinFor(-60) + f * 0.0006} sun={sunD} lights={0} />
        </group>
        <Station position={ST_POS} rotation={stRot(f)} hi={hi * (0.8 + 0.2 * pulse(f, 36))} />
      </SpaceCanvas>
      <Svg>
        <g opacity={hi}>
          <circle cx={sx} cy={sy} r={74 + 6 * pulse(f, 36)} fill="none" stroke={GOLD} strokeWidth={5} strokeDasharray="14 10" strokeDashoffset={-f * 0.8} />
          <path d={`M ${sx + 56} ${sy - 50} L ${sx + 190} ${sy - 170} L ${sx + 250} ${sy - 170}`} fill="none" stroke={GOLD} strokeWidth={4} />
          <text x={sx + 262} y={sy - 160} fontFamily={MONO} fontWeight={600} fontSize={30} fill={GOLD} letterSpacing={3} stroke={OUT} strokeWidth={7} paintOrder="stroke">
            BEST-SHIELDED MODULE
          </text>
        </g>
        <g opacity={ramp(f, b + 6, b + 16)}>
          {[
            { x: 1290, text: "POLAR FLIGHTS REROUTED", icon: <PlaneIcon x={1118} y={228} s={0.42} /> },
            { x: 1290, text: "STATION CREW SHELTERED", icon: <HelmetIcon x={1118} y={296} s={0.42} /> },
          ].map((r, i) => (
            <g key={i}>
              <rect x={1080} y={198 + i * 68} width={770} height={58} rx={6} fill="rgba(5,8,13,0.86)" stroke={REAL} strokeWidth={3} />
              {r.icon}
              <text x={1166} y={238 + i * 68} fontFamily={MONO} fontWeight={600} fontSize={30} fill={INK} letterSpacing={3}>
                {r.text}
              </text>
              <path d={`M ${1790} ${226 + i * 68} L ${1802} ${238 + i * 68} L ${1826} ${212 + i * 68}`} fill="none" stroke={OK} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, b + 14 + i * 8, b + 22 + i * 8)} />
            </g>
          ))}
        </g>
      </Svg>
      <Clock time="~10:45 a.m." tplus="T+0:41" a={-20} out={b - 8} />
      <RealFrame a={b} />
      <RealTag year="OCTOBER 2003" text="BOTH" a={yr - 10} size={40} />
      <CapR a={move} text="CREW MOVES TO THE SHIELDED MODULE" size={32} />
    </AbsoluteFill>
  );
};

const SUN30: V3 = [-34, 7, -62];
const SAT30: V3 = [-2.2, -0.6, 0];

/** 30: a camera in space watches the cloud leave: a spacecraft with a disk over the Sun, and its view as an inset. */
const Shot30: React.FC = () => {
  const f = useCurrentFrame();
  const cam = at(30, "S47:camera");
  const cl = at(30, "S47:cloud");
  const g = interpolate(f, [0, shotLen(30)], [0.12, 0.75]);
  const dir = norm([SAT30[0] - SUN30[0], SAT30[1] - SUN30[1], SAT30[2] - SUN30[2]]);
  const toSun = norm([SUN30[0] - SAT30[0], SUN30[1] - SAT30[1], SUN30[2] - SAT30[2]]);
  const cx = 1420;
  const cy = 452;
  const halo = 70 + 150 * g;
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={{ position: [5.5 - f * 0.004, 2.6, 13.5], target: [-3.3, 0.3, -7], fov: 40 }} sun={[0.5, 0.5, 1]} bg="#05070f">
        <Stars />
        <Sun position={SUN30} r={10} t={f / 30} spin={0.2} flash={0.15} />
        <Cloud position={[SUN30[0] + dir[0] * (9 + 26 * g), SUN30[1] + dir[1] * (9 + 26 * g) + 2, SUN30[2] + dir[2] * (9 + 26 * g)]} lookDir={dir} scale={7 + 12 * g} t={f / 30} opacity={0.9} />
        <CoronagraphSat position={SAT30} lookDir={toSun} scale={1.25} />
        <pointLight position={[6, 4, 14]} intensity={1.8} decay={0} />
      </SpaceCanvas>
      <Svg>
        <defs>
          <radialGradient id="b30halo" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor={GIC} stopOpacity={0} />
            <stop offset={`${Math.max(8, 100 - 9000 / halo)}%`} stopColor={GIC} stopOpacity={0.1} />
            <stop offset="82%" stopColor="#fff1b8" stopOpacity={0.85} />
            <stop offset="100%" stopColor={GIC} stopOpacity={0} />
          </radialGradient>
          <clipPath id="b30clip">
            <circle cx={cx} cy={cy} r={236} />
          </clipPath>
        </defs>
        <g opacity={ramp(f, cam - 6, cam + 6)}>
          <circle cx={cx} cy={cy} r={240} fill="#05070f" stroke={INK} strokeWidth={6} />
          <g clipPath="url(#b30clip)">
            {Array.from({ length: 14 }, (_, i) => (
              <line key={i} x1={cx} y1={cy} x2={cx + 260 * Math.cos(i * 0.449 + 0.2)} y2={cy + 260 * Math.sin(i * 0.449 + 0.2)} stroke="#c9d0de" strokeWidth={i % 3 ? 3 : 7} opacity={0.1 + 0.05 * Math.sin(f / 9 + i)} />
            ))}
            <ellipse cx={cx - 8 * g} cy={cy - 10 * g} rx={halo} ry={halo * 0.92} fill="url(#b30halo)" />
            <ellipse cx={cx - 8 * g} cy={cy - 10 * g} rx={halo * 0.8} ry={halo * 0.74} fill="none" stroke={GIC} strokeWidth={3} opacity={0.5} />
          </g>
          <line x1={cx} y1={cy} x2={cx + 150} y2={cy + 186} stroke="#2a2f3a" strokeWidth={9} />
          <circle cx={cx} cy={cy} r={62} fill="#16181d" stroke="#59627a" strokeWidth={4} />
          <circle cx={cx} cy={cy} r={24} fill="none" stroke="#ffffff" strokeWidth={3} strokeDasharray="5 6" />
          <T x={cx} y={cy - 262} size={26}>
            THE CAMERA'S VIEW
          </T>
          <T x={cx} y={cy + 8} size={18} color="#9fb0c8">
            SUN
          </T>
          <g opacity={ramp(f, cl, cl + 10)}>
            <path d={`M ${cx + halo * 0.6} ${cy - halo * 0.62} L ${cx + 130} ${cy - 204} L ${cx + 162} ${cy - 204}`} fill="none" stroke={GIC} strokeWidth={4} />
            <text x={cx + 172} y={cy - 194} fontFamily={MONO} fontWeight={600} fontSize={30} fill={GIC} letterSpacing={3}>
              THE CLOUD
            </text>
          </g>
          <T x={cx} y={cy + 286} size={22} color="#9fb0c8">
            A DISK BLOCKS THE SUN'S GLARE
          </T>
        </g>
      </Svg>
      <Clock time="LATE MORNING" a={2} />
      <CapR a={cam} text="A CAMERA WATCHES THE CLOUD LEAVE" size={32} />
    </AbsoluteFill>
  );
};

/** 31: for thirty years that job belonged to one spacecraft (weathered; slow pull back). */
const Shot31: React.FC = () => {
  const f = useCurrentFrame();
  const k = ramp(f, 0, shotLen(31), 0, 1, (x) => x);
  const sunP: V3 = [-70, 4, -130];
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={{ position: [3.6 + 2.6 * k, 2.1 + 1.3 * k, 7.2 + 5.6 * k], target: [0.3, 0.3, 0.8], fov: 40 }} sun={[0.4, 0.5, 1]} bg="#05070f">
        <Stars />
        <Sun position={sunP} r={10} t={f / 30} spin={0.2} />
        <CoronagraphSat position={[0, 0, 0]} lookDir={norm(sunP)} worn={1} scale={1.2} />
        <pointLight position={[8, 5, 16]} intensity={1.6} decay={0} />
      </SpaceCanvas>
      <CapR a={at(31, "S48:thirty")} text="ONE SPACECRAFT · 30 YEARS" />
    </AbsoluteFill>
  );
};

/** 32: launched 1995 on a two-year plan; the calendar runs far past it; the timesheet is stamped. */
const Shot32: React.FC = () => {
  const f = useCurrentFrame();
  const y95 = at(32, "S49:1995");
  const two = at(32, "S49:two-year");
  const still = at(32, "S50:still");
  const ot = at(32, "S51:overtime");
  const that = at(32, "S51:That");
  const flip = interpolate(f, [two + 26, still + 14], [1995, 2026], C);
  const year = Math.round(flip);
  const fr = flip - Math.floor(flip);
  const sheet = ramp(f, that - 6, that + 10);
  const scroll = interpolate(f, [that + 4, shotLen(32)], [0, 1], C);
  const rows = Array.from({ length: 31 }, (_, i) => 1996 + i);
  return (
    <RealBg>
      {/* mission plan */}
      <PCard x={560} y={450} w={760} p={ramp(f, 2, 12) * (1 - sheet)} rot={-1} pad="30px 48px 34px">
        <div style={{ ...serif, fontSize: 64, textAlign: "left", borderBottom: "3px solid #1a1a1a", paddingBottom: 6 }}>MISSION PLAN</div>
        {[
          { l: "LAUNCH", v: "1995", a: y95 },
          { l: "PLANNED LIFE", v: "2 YEARS", a: two },
        ].map((r) => (
          <div key={r.l} style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", borderBottom: "2px solid rgba(26,26,26,0.3)", padding: "22px 0 8px" }}>
            <span style={{ ...mono, fontSize: 32, letterSpacing: 4, color: "#5a4a30" }}>{r.l}</span>
            <span style={{ ...mono, fontSize: 60, letterSpacing: 3, opacity: ramp(f, r.a, r.a + 8) }}>{r.v}</span>
          </div>
        ))}
      </PCard>
      {/* timesheet */}
      {sheet > 0.01 ? (
        <div style={{ position: "absolute", left: 560, top: 450, width: 760, height: 540, translate: `-50% ${-50 + (1 - sheet) * 8}%`, rotate: "-1deg", opacity: sheet, background: colors.parchment, color: colors.ink, border: "2px solid #b8ab84", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", boxSizing: "border-box", padding: "26px 48px 0", overflow: "hidden" }}>
          <div style={{ ...serif, fontSize: 56, borderBottom: "3px solid #1a1a1a", paddingBottom: 4 }}>TIMESHEET</div>
          <div style={{ display: "flex", justifyContent: "space-between", ...mono, fontSize: 24, letterSpacing: 4, color: "#5a4a30", padding: "10px 0 6px" }}>
            <span>YEAR</span>
            <span>HOURS</span>
          </div>
          <div style={{ height: 380, overflow: "hidden" }}>
            <div style={{ translate: `0 ${-scroll * (rows.length * 50 - 400)}px` }}>
              {rows.map((y, i) => (
                <div key={y} style={{ display: "flex", justifyContent: "space-between", ...mono, fontSize: 32, letterSpacing: 3, height: 50, lineHeight: "50px", borderBottom: "2px solid rgba(26,26,26,0.18)", boxSizing: "border-box", color: i < 2 ? colors.ink : "#8a2a1c" }}>
                  <span>{y}</span>
                  <span>{i < 2 ? "PLANNED" : "OVERTIME"}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      ) : null}
      <Stamp text="OVERTIME APPROVED" at={ot} x={560} y={500} size={58} rot={-9} color="#b3261a" />
      {/* the calendar */}
      <div style={{ position: "absolute", left: 1380, top: 430, translate: "-50% -50%", opacity: ramp(f, two + 12, two + 22) }}>
        <div style={{ width: 520, height: 360, background: colors.parchment, border: `4px solid ${OUT}`, boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", boxSizing: "border-box", overflow: "hidden", position: "relative" }}>
          <div style={{ height: 70, background: "#8a2a1c", borderBottom: `4px solid ${OUT}`, ...mono, fontSize: 30, letterSpacing: 8, color: "#f4efe2", textAlign: "center", lineHeight: "70px" }}>YEAR</div>
          <div style={{ ...serif, fontSize: 200, lineHeight: "270px", textAlign: "center", color: colors.ink, translate: `0 ${year < 2026 ? -fr * 26 : 0}px`, opacity: year < 2026 ? 1 - fr * 0.5 : 1 }}>{year}</div>
          {[110, 390].map((x) => (
            <div key={x} style={{ position: "absolute", left: x, top: -4, width: 20, height: 40, borderRadius: 10, background: "#7b848d", border: `3px solid ${OUT}` }} />
          ))}
        </div>
      </div>
      <Sticker x={1380} y={672} text="STILL WORKING" p={ramp(f, still + 4, still + 12)} size={50} rot={-4} />
      <RealFrame a={0} />
      <RealTag year="LAUNCHED 1995" text={<span style={{ opacity: ramp(f, two, two + 8) }}>2-YEAR MISSION</span>} a={y95 - 6} size={40} />
    </RealBg>
  );
};

const G_STEPS = ["MINOR", "MODERATE", "STRONG", "SEVERE", "EXTREME"];
/** The storm scale: five steps, MINOR at the bottom. `hi` 0..1 lights step `level` (0-based). */
const StormScale: React.FC<{ x: number; y: number; p?: number; hi?: number; level?: number }> = ({ x, y, p = 1, hi = 0, level = 3 }) => (
  <g opacity={p}>
    <text x={x} y={y - 424} fontFamily={MONO} fontWeight={600} fontSize={26} fill={INK} letterSpacing={4} opacity={0.85}>
      STORM SCALE
    </text>
    {G_STEPS.map((s, i) => {
      const yy = y - i * 84;
      const w = 250 + i * 44;
      const on = i === level ? hi : 0;
      return (
        <g key={s}>
          <rect x={x} y={yy - 70} width={w} height={70} fill={on > 0.5 ? colors.amber : "#16223f"} stroke={on > 0.5 ? "#fff1b8" : INK} strokeWidth={4} opacity={0.55 + 0.45 * (i === level ? 1 : 1 - 0.5 * hi)} />
          <text x={x + 18} y={yy - 23} fontFamily={MONO} fontWeight={600} fontSize={32} fill={on > 0.5 ? colors.ink : INK} letterSpacing={3} opacity={i === level ? 1 : 1 - 0.45 * hi}>
            {s}
          </text>
          {i === level && hi > 0.01 ? <path d={`M ${x + w + 70} ${yy - 35} L ${x + w + 16} ${yy - 35} M ${x + w + 34} ${yy - 51} L ${x + w + 16} ${yy - 35} L ${x + w + 34} ${yy - 19}`} fill="none" stroke={colors.amber} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" opacity={hi} /> : null}
        </g>
      );
    })}
  </g>
);

/** The forecast bulletin (plain type, no agency mark). level/arrival 0..1 fill those fields; `blank` 0..1 pulses the empty field. */
const Bulletin: React.FC<{ x?: number; y?: number; p?: number; level?: number; arrival?: number; blank?: number; slide?: number }> = ({ x = 700, y = 490, p = 1, level = 1, arrival = 1, blank = 0, slide = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: 860, translate: `${(1 - slide) * 700 - 430}px -50%`, rotate: `${-1 + (1 - slide) * 5}deg`, opacity: p, background: colors.parchment, color: colors.ink, border: "2px solid #b8ab84", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", boxSizing: "border-box", padding: "26px 46px 30px" }}>
    <div style={{ ...mono, fontSize: 24, letterSpacing: 6, color: "#5a4a30" }}>SPACE WEATHER FORECAST</div>
    <div style={{ ...serif, fontSize: 62, lineHeight: 1.1, borderBottom: "3px solid #1a1a1a", paddingBottom: 6 }}>GEOMAGNETIC STORM WATCH</div>
    {[
      { l: "STORM LEVEL", v: "SEVERE", o: level, c: "#b3261a" },
      { l: "EXPECTED ARRIVAL", v: "~4 a.m.", o: arrival, c: colors.ink },
    ].map((r) => (
      <div key={r.l} style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", borderBottom: "2px solid rgba(26,26,26,0.3)", padding: "16px 0 6px" }}>
        <span style={{ ...mono, fontSize: 30, letterSpacing: 3, color: "#5a4a30" }}>{r.l}</span>
        <span style={{ ...mono, fontSize: 52, letterSpacing: 2, color: r.c, opacity: r.o }}>{r.v}</span>
      </div>
    ))}
    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "16px 0 0" }}>
      <span style={{ ...mono, fontSize: 30, letterSpacing: 3, color: "#5a4a30" }}>FIELD DIRECTION</span>
      <span style={{ width: 250, height: 64, boxSizing: "border-box", border: `4px dashed ${blank > 0.01 ? "#b3261a" : "#5a4a30"}`, background: `rgba(226,72,59,${0.3 * blank})`, ...mono, fontSize: 44, textAlign: "center", lineHeight: "56px", color: "#b3261a" }}>
        <span style={{ opacity: blank > 0.01 ? 0.35 + 0.65 * blank : 0 }}>?</span>
      </span>
    </div>
  </div>
);

/** 33: by lunch the forecast is out: severe storm, arriving around four in the morning. */
const Shot33: React.FC = () => {
  const f = useCurrentFrame();
  const fc = at(33, "S52:forecast");
  const sev = at(33, "S53:Severe");
  const arr = at(33, "S53:arriving");
  const four = at(33, "S53:four");
  return (
    <Navy>
      <Bulletin slide={ramp(f, fc - 14, fc + 4)} p={ramp(f, fc - 14, fc - 6)} level={ramp(f, sev, sev + 8)} arrival={ramp(f, four - 2, four + 6)} />
      <Svg>
        <StormScale x={1290} y={690} p={ramp(f, sev - 12, sev - 2)} hi={ramp(f, sev + 2, sev + 12)} />
      </Svg>
      <Clock time="12:30 p.m." tplus="T+2:26" a={2} />
      <CapR a={sev} out={arr} text="SEVERE STORM WATCH" color={colors.amber} />
      <CapR a={arr + 8} text="EXPECTED ARRIVAL: ~4 a.m." />
    </Navy>
  );
};

// =====================================================================
// The longest afternoon
// =====================================================================

/** 34: now we wait: the cloud a third of the way across, and a long countdown. */
const Shot34: React.FC = () => {
  const f = useCurrentFrame();
  const u = 0.31 + f * 0.00022;
  const left = 1 - u;
  return (
    <Navy>
      <Track frame={f} lanes={LANES_DONE(u)} l1={0.5} note={false}>
        <WarnBar x={700} y={250} w={900} frac={left - 0.04 * 0} label="UNTIL THE CLOUD ARRIVES" value="~12 HOURS" color={GIC} h={46} size={28} p={ramp(f, 6, 16)} valueP={ramp(f, 14, 22)} />
      </Track>
      <Clock time="AFTERNOON" a={2} />
      <CapR a={at(34, "S54:wait") - 8} text="NOW WE WAIT" />
    </Navy>
  );
};

/** 35: the grid has a written plan: a binder opens on the operator's desk. */
const Shot35: React.FC = () => {
  const f = useCurrentFrame();
  const w = at(35, "S56:written");
  const open = ramp(f, w + 6, w + 30);
  return (
    <AbsoluteFill>
      <Console frame={f} cup />
      <Binder x={960} y={376} s={0.92} label={"STORM\nPROCEDURE"} open={open} p={ramp(f, 0, 8)} lines={["GEOMAGNETIC STORM WATCH:", "1 ·", "2 ·", "3 ·"]} lineP={() => ramp(f, w + 22, w + 32)} />
      <div style={{ position: "absolute", left: 960, top: 172, translate: "-50% 0", opacity: ramp(f, w + 22, w + 30), background: "#2b3d5c", border: `4px solid ${OUT}`, color: "#f4efe2", padding: "4px 24px", ...mono, fontSize: 26, letterSpacing: 4, whiteSpace: "nowrap" }}>STORM PROCEDURE</div>
      <Clock time="AFTERNOON" a={-20} />
      <CapR a={w} text="THE GRID HAS A WRITTEN PLAN" />
    </AbsoluteFill>
  );
};

/** 36: step 1: cancel maintenance: the cones lift off a line and a transformer; the line is back in service. */
const Shot36: React.FC = () => {
  const f = useCurrentFrame();
  const m = at(36, "S57:maintenance");
  const line = at(36, "S57:line");
  return (
    <Navy>
      <GridLine frame={f} cones={1 - ramp(f, m + 4, m + 24)} open={1 - ramp(f, line - 2, line + 12)} labels={1} lit={1} />
      <Clock time="AFTERNOON" a={-20} />
      <CapR a={at(36, "S57:cancel") + 2} text="1 · CANCEL MAINTENANCE" />
    </Navy>
  );
};

/** 37: step 2: extra power plants come online. */
const Shot37: React.FC = () => {
  const f = useCurrentFrame();
  const e = at(37, "S58:extra");
  return (
    <Navy>
      <GridLine frame={f + shotLen(36)} extra={ramp(f, e, e + 18)} labels={1} />
      <Clock time="AFTERNOON" a={-20} />
      <CapR a={e} text="2 · EXTRA PLANTS ONLINE" />
    </Navy>
  );
};

/** 38: step 3: run the system gently: the line loading drops to a comfortable level. */
const Shot38: React.FC = () => {
  const f = useCurrentFrame();
  const g = at(38, "S59:gently");
  const run = at(38, "S59:run");
  const sl = at(38, "S59:slack");
  return (
    <Navy>
      <GridLine frame={f + shotLen(36) + shotLen(37)} extra={1} labels={1 - ramp(f, 0, 8)} loadP={ramp(f, 4, 14)} load={0.8 - 0.32 * ramp(f, g - 4, g + 26)} />
      <Clock time="AFTERNOON" a={-20} />
      <CapR a={run} out={sl - 2} text="3 · RUN IT GENTLY" />
      <CapR a={sl + 4} text="3 · RUN IT GENTLY: MORE SLACK" />
    </Navy>
  );
};

// ---- New Zealand, May 2024 ----
const NZV: MapView = { lon: 171.4, lat: -43.3, scale: 84 };
const NZ_TOWNS: [number, number][] = [
  [168.35, -46.41],
  [170.5, -45.87],
  [168.66, -45.03],
  [171.25, -44.4],
  [172.64, -43.53],
  [171.2, -42.45],
  [173.28, -41.27],
  [173.95, -41.51],
  [174.78, -41.29],
  [175.6, -40.35],
  [176.9, -39.5],
  [174.07, -39.06],
  [169.85, -46.2],
  [172.2, -42.9],
];
/** Long lines on the South Island (schematic, not the real routes). `off` = switched out in shot 40. */
const NZ_LINES: { pts: [number, number][]; off?: boolean }[] = [
  { pts: [[167.3, -45.5], [168.3, -46.3], [169.8, -46.15], [170.4, -45.85]] },
  { pts: [[168.3, -46.3], [169.3, -45.5]], off: true },
  { pts: [[169.3, -45.5], [170.1, -44.3], [171.6, -43.8], [172.5, -43.55]], off: true },
  { pts: [[170.4, -45.85], [171.2, -44.45], [172.5, -43.55]] },
  { pts: [[169.3, -45.5], [170.4, -45.85]] },
  { pts: [[172.5, -43.55], [172.75, -42.5], [172.7, -41.75], [173.4, -41.4]] },
  { pts: [[172.5, -43.55], [171.3, -42.5]], off: true },
];

/** The South Island's long lines. draw 0..1 draws them in; off 0..1 switches some out; shields 0..1; glow 0..1 (towns stay lit). */
const NZMap: React.FC<{ f: number; draw: number; off?: number; shields?: number; glow?: number }> = ({ f, draw, off = 0, shields = 0, glow = 0 }) => (
  <GeoMap view={NZV} fills={{ "New Zealand": "#33507a" }} night>
    {(v) => (
      <>
        {NZ_LINES.map((l, i) => {
          const o = l.off ? off : 0;
          const d = llPath(v, l.pts);
          const a = proj(v, ...l.pts[0]);
          const b = proj(v, ...l.pts[l.pts.length - 1]);
          return (
            <g key={i}>
              <path d={d} fill="none" stroke={OUT} strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
              <path d={d} fill="none" stroke={o > 0.5 ? "#6b748c" : "#ffd98a"} strokeWidth={5.5} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={o > 0.5 ? "0.06 0.035" : 1} strokeDashoffset={o > 0.5 ? 0 : 1 - draw} opacity={1 - 0.25 * o} />
              {o < 0.5 && draw > 0.98 ? <path d={d} fill="none" stroke="#fff" strokeWidth={3} strokeLinecap="round" strokeDasharray="6 44" strokeDashoffset={-f * 1.4} opacity={0.75} /> : null}
              {[a, b].map((p, j) => (
                <g key={j} opacity={draw}>
                  <rect x={p[0] - 9} y={p[1] - 9} width={18} height={18} fill={o > 0.5 ? "#16223f" : "#ffd98a"} stroke={OUT} strokeWidth={4} />
                  {l.off && o > 0.01 ? <circle cx={p[0]} cy={p[1]} r={22 * o} fill="none" stroke={RED} strokeWidth={4} opacity={o * (1 - shields)} /> : null}
                  {l.off && shields > 0.01 ? <ShieldIcon x={p[0] + (j ? 34 : -34)} y={p[1] - 34} s={0.72} p={shields} /> : null}
                </g>
              ))}
            </g>
          );
        })}
        {NZ_TOWNS.map((t, i) => {
          const [x, y] = proj(v, t[0], t[1]);
          const tw = 0.8 + 0.2 * Math.sin(f / 7 + i * 1.7);
          return (
            <g key={i}>
              <circle cx={x} cy={y} r={20 + 12 * glow * pulse(f + i * 5, 26)} fill={colors.window} opacity={(0.16 + 0.3 * glow) * tw} />
              <circle cx={x} cy={y} r={7} fill={colors.window} stroke={OUT} strokeWidth={3} opacity={tw} />
            </g>
          );
        })}
        <T x={1830} y={742} size={20} anchor="end" opacity={0.55 * draw}>
          LINES SHOWN SCHEMATICALLY
        </T>
      </>
    )}
  </GeoMap>
);

/** 39: not a guess: New Zealand, May 2024; the South Island's long lines draw in. */
const Shot39: React.FC = () => {
  const f = useCurrentFrame();
  const may = at(39, "S61:May");
  const nz = at(39, "S61:New");
  const grid = at(39, "S61:grid");
  return (
    <AbsoluteFill>
      <NZMap f={f} draw={ramp(f, grid - 6, grid + 40)} />
      <RealFrame a={0} />
      <RealTag year="MAY 2024" text={<span style={{ opacity: ramp(f, nz, nz + 8) }}>NEW ZEALAND</span>} a={may - 6} />
      <CapR a={at(39, "S61:storm") - 4} text="THE GRID OPERATOR SAW IT COMING" size={32} />
    </AbsoluteFill>
  );
};

/** 40: some long lines are switched out on purpose, shields at each end; every town stays lit. */
const Shot40: React.FC = () => {
  const f = useCurrentFrame();
  const sw = at(40, "S61:switched");
  const purpose = at(40, "S61:purpose");
  const prot = at(40, "S61:protect");
  const b = beatAt(40, 0);
  return (
    <AbsoluteFill>
      <NZMap f={f + shotLen(39)} draw={1} off={ramp(f, sw + 20, sw + 44)} shields={ramp(f, prot, prot + 16)} glow={ramp(f, b, b + 14)} />
      <RealFrame a={-20} />
      <RealTag year="MAY 2024" text="NEW ZEALAND" a={-20} />
      <CapR a={-20} out={purpose - 12} text="THE GRID OPERATOR SAW IT COMING" size={32} />
      <CapR a={purpose - 4} out={b - 2} text="LINES SWITCHED OUT ON PURPOSE" size={32} />
      <CapR a={b + 6} text="NOBODY LOST POWER" color={OK} size={40} />
    </AbsoluteFill>
  );
};

/** 41: satellite operators and the airlines get ready: two checklists ticking. */
const Shot41: React.FC = () => {
  const f = useCurrentFrame();
  const s = at(41, "S63:Satellite");
  const rdy = at(41, "S63:ready");
  const air = at(41, "S64:airlines");
  const so = at(41, "S64:So");
  const panel = (x: number, title: string, a: number, done: number, icon: React.ReactNode) => (
    <g opacity={ramp(f, a, a + 10)}>
      <Pane x={x} y={480} w={760} h={420} title={title} />
      {icon}
      {[0, 1, 2].map((i) => (
        <g key={i}>
          <CheckBox x={x - 300} y={420 + i * 84} kind="check" mark={ramp(f, a + 10 + i * 9, a + 18 + i * 9)} />
          <rect x={x - 250} y={408 + i * 84} width={300 + ((i * 97) % 150)} height={22} rx={6} fill="rgba(233,241,251,0.28)" />
        </g>
      ))}
      <g opacity={ramp(f, done, done + 8)}>
        <rect x={x + 150} y={590} width={190} height={62} rx={6} fill={OK} stroke={OUT} strokeWidth={4} />
        <text x={x + 245} y={634} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={38} fill={colors.ink} letterSpacing={4}>
          READY
        </text>
      </g>
    </g>
  );
  return (
    <Navy>
      <Svg>
        {panel(520, "SATELLITE OPERATIONS", s - 2, rdy + 6, <SatIcon x={770} y={420} s={1.3 + 0.02 * Math.sin(f / 9)} rot={-12 + 3 * Math.sin(f / 16)} />)}
        {panel(1400, "AIRLINE DISPATCH", so - 2, air + 12, <PlaneIcon x={1650} y={430} s={1.3} rot={40 + 3 * Math.sin(f / 14)} />)}
      </Svg>
      <Clock time="AFTERNOON" a={-20} />
      <CapR a={rdy} out={air - 2} text="SATELLITES READY" />
      <CapR a={air + 4} text="SATELLITES READY · AIRLINES READY" />
    </Navy>
  );
};

const swing = (f: number) => 90 + 82 * Math.sin(f / 7.5);

/** The scene of shot 42 (shot 43 holds its last frames under the reminder). */
const Watch: React.FC<{ f: number }> = ({ f }) => {
  const num = at(42, "S65:number");
  const ex = at(42, "S65:doesn't");
  const b = beatAt(42, 0);
  const comp = ramp(f, b - 10, b + 2);
  return (
    <Navy>
      <Bulletin x={660} blank={ramp(f, num, num + 8) * (0.45 + 0.55 * pulse(f, 28))} />
      <Svg>
        <Compass x={1470} y={470} r={190} deg={swing(f)} p={comp} label="NORTH OR SOUTH?" />
      </Svg>
      <Clock time="AFTERNOON" a={-20} />
      <CapR a={ex} text="ONE NUMBER DOESN'T EXIST YET" />
    </Navy>
  );
};

/** 42: everyone watches one number that doesn't exist yet: north or south. */
const Shot42: React.FC = () => {
  const f = useCurrentFrame();
  return <Watch f={f} />;
};

/** 43: the music-only hold: like and subscribe, then the comment card (remind.mp3 and comment.mp3 are placed by SolarStormVideo). */
const Shot43: React.FC = () => {
  const f = useCurrentFrame();
  const from = shotByNumber(43).from;
  const g = f + from - REMIND_FROM;
  const d = shotLen(43);
  const hold = 8;
  const cm = COMMENT_MID_FROM - from;
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: 1 - ramp(f, hold - 6, hold) }}>
        <Watch f={f + shotLen(42)} />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: ramp(f, hold - 2, hold + 6) * (1 - ramp(f, cm - 12, cm - 4)) }}>
        <LikeSubscribe g={g} clicks={remindClicks()} />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: ramp(f, cm - 6, cm) * interpolate(f, [d - 10, d], [1, 0], C) }}>
        <CommentCard g={f - cm} />
      </AbsoluteFill>
    </Navy>
  );
};

// =====================================================================
// Fifteen minutes of warning
// =====================================================================

const SUN_NIGHT: V3 = [-0.3, 0.1, -1];

/** 44: 3:40 a.m.: the night side, city lights across North America. */
const Shot44: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={{ position: [0.6 - f * 0.004, 13 + f * 0.004, 31 - f * 0.012], target: [0, 0.6, 0], fov: 40 }} sun={SUN_NIGHT} bg="#05070f">
        <Stars />
        <Earth spin={spinFor(-95) + f * 0.0003} sun={SUN_NIGHT} lights={1} />
      </SpaceCanvas>
      <Clock time="3:40 a.m." tplus="T+17:36" a={at(44, "S67:Three") + 2} />
    </AbsoluteFill>
  );
};

// ---- the lookout point in 3D (the end of shot 45 and shot 46 share it) ----
const LK_SUN: V3 = [-9, 7, -150];
const LK_SATS: { p: V3; r: V3; v: number }[] = [
  { p: [-5.2, 1.4, 0], r: [0.3, 0.5, 0.15], v: 0 },
  { p: [0.8, -1.6, 3.4], r: [0.2, 0.9, -0.1], v: 1 },
  { p: [4.6, 3.2, -3.2], r: [0.35, 0.2, 0.2], v: 2 },
];
const Lookout: React.FC<{ k: number }> = ({ k }) => {
  const nose = interpolate(k, [0, 54, 130, 180], [-135, 2, 46, 70]);
  const sc = 15;
  const hit = ramp(k, 50, 64);
  return (
    <SpaceCanvas camera={{ position: [3.2 - k * 0.006, 3.4, 23 - k * 0.012], target: [0, 0.6, 0], fov: 40 }} sun={norm(LK_SUN)} bg="#05070f">
      <Stars />
      <Sun position={LK_SUN} r={10} t={k / 30} spin={0.2} />
      <Cloud position={[LK_SUN[0] * 0.02, 1, nose - sc]} lookDir={[0.02, -0.01, 1]} scale={sc} t={k / 30} opacity={0.95} dir="none" />
      {LK_SATS.map((s, i) => (
        <MonitorSat key={i} position={[s.p[0], s.p[1] + 0.12 * Math.sin(k / 22 + i * 2), s.p[2]]} rotation={[s.r[0], s.r[1] + k * 0.0012 * (i % 2 ? -1 : 1), s.r[2]]} variant={s.v} hi={hit * (0.75 + 0.25 * Math.sin(k / 6 + i))} scale={1.05} />
      ))}
      <pointLight position={[2, 5, 20]} intensity={1.5} decay={0} />
    </SpaceCanvas>
  );
};

/** 45: a million miles sunward, the lookout point; we keep a few spacecraft there. */
const Shot45: React.FC = () => {
  const f = useCurrentFrame();
  const spot = at(45, "S68:spot");
  const b = beatAt(45, 0);
  const to3d = ramp(f, b - 8, b + 2);
  const z = 1.3;
  const sx = (x: number) => 1700 + (x - 1700) * z;
  const sy = (y: number) => 560 + (y - 560) * z - 50;
  const lx = sx(trackX(TRACK.l1));
  const ex = sx(TRACK.earth[0]);
  const u = 0.6 + f * 0.0009;
  return (
    <Navy>
      {to3d < 0.999 ? (
        <AbsoluteFill style={{ opacity: 1 - to3d }}>
          <AbsoluteFill style={{ transform: `translateY(-50px) scale(${z})`, transformOrigin: "1700px 560px" }}>
            <Track
              frame={f}
              lanes={[
                { u: 1, dim: 1 },
                { u: 1, dim: 1 },
                { u, q: 1 },
              ]}
              l1={1}
              l1Label=""
              note={false}
            />
          </AbsoluteFill>
          <Svg>
            <g opacity={ramp(f, 2, 12)}>
              <path d={`M ${lx + 14} ${sy(470)} L ${ex - 90} ${sy(470)} M ${lx + 34} ${sy(470) - 14} L ${lx + 14} ${sy(470)} L ${lx + 34} ${sy(470) + 14} M ${ex - 110} ${sy(470) - 14} L ${ex - 90} ${sy(470)} L ${ex - 110} ${sy(470) + 14}`} fill="none" stroke={SCN} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" />
              <text x={(lx + ex - 76) / 2 + 22} y={sy(470) - 22} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={30} fill={SCN} letterSpacing={3}>
                1 MILLION MILES
              </text>
              <text x={(lx + ex - 76) / 2} y={sy(470) + 44} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={22} fill={INK} letterSpacing={4} opacity={0.75}>
                ← SUNWARD
              </text>
            </g>
            <g opacity={ramp(f, spot, spot + 10)}>
              <circle cx={lx} cy={sy(318)} r={52 + 6 * pulse(f, 30)} fill="none" stroke={SCN} strokeWidth={5} strokeDasharray="12 9" strokeDashoffset={-f * 0.8} />
            </g>
            <T x={1830} y={748} size={20} anchor="end" opacity={0.45}>
              NOT TO SCALE
            </T>
          </Svg>
          <TagAt a={spot} text="THE LOOKOUT POINT" x={lx} y={66} anchor="center" size={36} color={SCN} />
        </AbsoluteFill>
      ) : null}
      {to3d > 0.001 ? (
        <AbsoluteFill style={{ opacity: to3d }}>
          <Lookout k={f - b} />
          <CapR a={at(45, "S69:keep")} text="WE KEEP A FEW THERE" />
        </AbsoluteFill>
      ) : null}
      <Clock time="3:40 a.m." tplus="T+17:36" a={-20} />
    </Navy>
  );
};

/** 46: the cloud's front washes over the spacecraft and a readout wakes up: the first real measurement. */
const Shot46: React.FC = () => {
  const f = useCurrentFrame();
  const k = f + shotLen(45) - beatAt(45, 0);
  const reach = at(46, "S70:reaches");
  const real = at(46, "S70:real");
  const wake = ramp(f, reach + 6, reach + 20);
  const x0 = 1250;
  const w = 590;
  const trace = Array.from({ length: 60 }, (_, i) => {
    const t = i / 59;
    const live = t < wake ? 1 : 0;
    const y = 640 + live * (26 * Math.sin(i * 0.9 + f / 4) * Math.sin(i * 0.23 + f / 11) + 10 * Math.sin(i * 2.1 - f / 3));
    return `${i ? "L" : "M"}${(x0 + 30 + t * (w - 60)).toFixed(1)} ${y.toFixed(1)}`;
  }).join(" ");
  return (
    <AbsoluteFill>
      <Lookout k={k} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 45% 45%, rgba(242,194,48,0.34), rgba(242,194,48,0.1) 70%)", opacity: ramp(f, reach - 6, reach + 10) * (0.75 + 0.25 * pulse(f, 44)) }} />
      <Svg>
        <g opacity={ramp(f, 2, 12)}>
          <rect x={x0} y={510} width={w} height={230} rx={10} fill="rgba(5,8,13,0.9)" stroke={wake > 0.5 ? GIC : "#59627a"} strokeWidth={4} />
          <text x={x0 + 26} y={556} fontFamily={MONO} fontWeight={600} fontSize={26} fill={INK} letterSpacing={3}>
            THE CLOUD'S MAGNETIC FIELD
          </text>
          <line x1={x0 + 30} x2={x0 + w - 30} y1={640} y2={640} stroke="rgba(233,241,251,0.2)" strokeWidth={2} strokeDasharray="6 8" />
          <path d={trace} fill="none" stroke={wake > 0.02 ? GIC : "#59627a"} strokeWidth={4.5} strokeLinejoin="round" />
          <text x={x0 + 26} y={716} fontFamily={MONO} fontWeight={600} fontSize={24} fill={wake > 0.5 ? GIC : "#8b95ab"} letterSpacing={3}>
            {wake > 0.5 ? "MEASURING" + ".".repeat(1 + (Math.floor(f / 8) % 3)) : "NO READING YET"}
          </text>
          <circle cx={x0 + w - 40} cy={548} r={9} fill={wake > 0.5 ? OK : "#59627a"} opacity={wake > 0.5 ? 0.5 + 0.5 * pulse(f, 16) : 1} />
        </g>
      </Svg>
      <Clock time="3:40 a.m." tplus="T+17:36" a={-20} />
      <CapR a={-20} out={reach + 2} text="WE KEEP A FEW THERE" />
      <CapR a={real - 2} text="FIRST REAL MEASUREMENT" color={GIC} />
    </AbsoluteFill>
  );
};

/** 47: the needle swings and locks: south. Hard south. */
const Shot47: React.FC = () => {
  const f = useCurrentFrame();
  const s = at(47, "S71:south");
  const b = beatAt(47, 0);
  const hard = at(47, "S72:Hard");
  const lock = ramp(f, s - 12, s + 2);
  const pin = ramp(f, hard + 2, hard + 10);
  const settle = Math.exp(-Math.max(0, f - s) / 7) * 14 * Math.sin((f - s) / 2.2) * (1 - pin);
  const deg = swing(f + 400) * (1 - lock) + 180 * lock + (f > s ? settle : 0) + pin * 7 * Math.exp(-(f - hard - 10 > 0 ? f - hard - 10 : 0) / 5);
  return (
    <Navy>
      <Svg>
        <Compass x={720} y={452} r={236} deg={deg} pin={pin} hot={pin > 0.5 ? 1 : 0} />
      </Svg>
      <div style={{ position: "absolute", left: 1080, top: 330, ...mono, fontSize: 96, letterSpacing: 8, color: "#ff6b4a", opacity: ramp(f, b - 4, hard + 6) }}>HARD</div>
      <div style={{ position: "absolute", left: 1080, top: 440, ...mono, fontSize: 170, letterSpacing: 10, lineHeight: 1, color: pin > 0.5 ? "#ff6b4a" : "#ff9d6b", opacity: ramp(f, s, s + 8), scale: String(1 + 0.04 * pin), transformOrigin: "left center" }}>SOUTH</div>
      <Clock time="3:40 a.m." tplus="T+17:36" a={-20} />
    </Navy>
  );
};

const BAR = { x: 300, w: 1100, y1: 400, y2: 590 };
const BarAxis: React.FC<{ p?: number }> = ({ p = 1 }) => (
  <g opacity={p}>
    <text x={BAR.x} y={316} fontFamily={MONO} fontWeight={600} fontSize={28} fill={SCN} letterSpacing={4}>
      WARNING TIME FROM THE LOOKOUT POINT
    </text>
    {[0, 15, 30, 45, 60].map((m) => {
      const x = BAR.x + 6 + ((BAR.w - 12) * m) / 60;
      return (
        <g key={m}>
          <line x1={x} x2={x} y1={BAR.y2 + 84} y2={BAR.y2 + 100} stroke={INK} strokeWidth={4} opacity={0.7} />
          <text x={x} y={BAR.y2 + 134} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={26} fill={INK} letterSpacing={2} opacity={0.8}>
            {m === 0 ? "0" : `${m} MIN`}
          </text>
        </g>
      );
    })}
    <line x1={BAR.x + 6} x2={BAR.x + BAR.w - 6} y1={BAR.y2 + 84} y2={BAR.y2 + 84} stroke={INK} strokeWidth={4} opacity={0.7} />
  </g>
);

/** 48: a normal storm gives up to an hour. */
const Shot48: React.FC = () => {
  const f = useCurrentFrame();
  const n = at(48, "S73:normal");
  const up = at(48, "S73:up");
  return (
    <Navy>
      <Svg>
        <BarAxis p={ramp(f, 2, 12)} />
        <WarnBar x={BAR.x} y={BAR.y1} w={BAR.w} frac={ramp(f, n + 6, up + 16)} label="A NORMAL STORM" value="UP TO AN HOUR" color={OK} p={ramp(f, n - 6, n + 4)} valueP={ramp(f, up, up + 8)} />
      </Svg>
      <Clock time="3:40 a.m." tplus="T+17:36" a={-20} />
    </Navy>
  );
};

/** 49: this one is moving too fast: about fifteen minutes. */
const Shot49: React.FC = () => {
  const f = useCurrentFrame();
  const fast = at(49, "S74:moving");
  const fif = at(49, "S75:fifteen");
  const frac = 1 - 0.75 * ramp(f, fast, fast + 38);
  return (
    <Navy>
      <Svg>
        <BarAxis />
        <WarnBar x={BAR.x} y={BAR.y1} w={BAR.w} frac={1} label="A NORMAL STORM" value="UP TO AN HOUR" color={OK} />
        <WarnBar x={BAR.x} y={BAR.y2} w={BAR.w} frac={frac} label="THIS ONE" value="ABOUT 15 MINUTES" color={RED} p={ramp(f, 0, 8)} valueP={ramp(f, fif - 2, fif + 6)} />
        <g opacity={ramp(f, fast + 6, fast + 14) * (1 - ramp(f, fif - 8, fif))}>
          <text x={BAR.x + BAR.w * frac + 30} y={BAR.y2 + 46} fontFamily={MONO} fontWeight={600} fontSize={34} fill={RED} letterSpacing={3}>
            ← TOO FAST
          </text>
        </g>
      </Svg>
      <Clock time="3:40 a.m." tplus="T+17:36" a={-20} />
    </Navy>
  );
};

/** 50: a strange kind of warning: 18 hours to know it's coming, 15 minutes to know it's bad. */
const Shot50: React.FC = () => {
  const f = useCurrentFrame();
  const e = at(50, "S77:Eighteen");
  const b = beatAt(50, 0);
  const out = ramp(f, 6, 30);
  const long = ramp(f, e, e + 34);
  const short = ramp(f, b, b + 10);
  const X = 260;
  const W = 1400;
  const sw = ((W - 12) * 15) / (18 * 60);
  return (
    <Navy>
      <Svg opacity={1 - out}>
        <BarAxis />
        <WarnBar x={BAR.x} y={BAR.y1} w={BAR.w} frac={1} label="A NORMAL STORM" value="UP TO AN HOUR" color={OK} />
        <WarnBar x={BAR.x} y={BAR.y2} w={BAR.w} frac={0.25} label="THIS ONE" value="ABOUT 15 MINUTES" color={RED} />
      </Svg>
      <Svg>
        <g opacity={ramp(f, e - 8, e + 2)}>
          <text x={X} y={384} fontFamily={MONO} fontWeight={600} fontSize={50} fill={INK} letterSpacing={3}>
            <tspan fill={GIC}>18 HOURS</tspan> TO KNOW IT'S COMING
          </text>
          <rect x={X} y={404} width={W} height={70} rx={6} fill="#05080d" stroke={INK} strokeWidth={4} />
          <rect x={X + 6} y={410} width={(W - 12) * long} height={58} rx={3} fill={GIC} />
          <rect x={X + 6 + (((f * 5) % (W + 200)) - 200)} y={410} width={120} height={58} fill="#fff" opacity={long > 0.99 ? 0.16 : 0} clipPath="url(#b50clip)" />
        </g>
        <defs>
          <clipPath id="b50clip">
            <rect x={X + 6} y={410} width={W - 12} height={58} />
          </clipPath>
        </defs>
        <g opacity={short}>
          <text x={X} y={588} fontFamily={MONO} fontWeight={600} fontSize={50} fill={INK} letterSpacing={3}>
            <tspan fill="#ff6b4a">15 MINUTES</tspan> TO KNOW IT'S BAD
          </text>
          <rect x={X} y={608} width={W} height={70} rx={6} fill="#05080d" stroke={INK} strokeWidth={4} />
          <rect x={X + 6} y={614} width={sw} height={58} fill="#ff6b4a" />
          <circle cx={X + 6 + sw / 2} cy={643} r={36 + 6 * pulse(f, 24)} fill="none" stroke="#ff6b4a" strokeWidth={6} opacity={0.9} />
          <path d={`M ${X + 180} ${722} L ${X + 76} ${722} L ${X + 44} ${694}`} fill="none" stroke="#ff6b4a" strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" />
          <text x={X + 196} y={732} fontFamily={MONO} fontWeight={600} fontSize={28} fill="#ff6b4a" letterSpacing={3}>
            THE SAME SCALE
          </text>
        </g>
      </Svg>
      <Clock time="3:40 a.m." tplus="T+17:36" a={-20} />
    </Navy>
  );
};

/** Shots of part B (see shots/index.ts). */
export const SHOTS_B: Record<number, React.FC> = {
  24: Shot24,
  25: Shot25,
  26: Shot26,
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
