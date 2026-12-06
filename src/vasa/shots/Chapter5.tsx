import React, { useMemo } from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { cueFrame, shotByNumber } from "../data";
import { ChoppyWater, GunportWall, SILL } from "../three/Closeups";
import { Person, Quay } from "../three/Props";
import { DECKS, HullSection } from "../three/Section";
import { GUN_ROWS, hullHalfWidth, railAt, Ship } from "../three/Ship";
import { rand, toonGradient } from "../three/toon";
import { CameraSpec, Harbor, Scene3D, toScreen, Water, waveHeight } from "../three/World";
import { colors, fonts } from "../theme";
import { DataBox, DateBox, GridBackground, Label, ParchmentCard, useEnter } from "../ui";
import { ChapterCard } from "./Chapter1_3D";
import { ArmLabel, PHYS_CAM, PhysicsOverlay } from "./Chapter3";
import { HeelGauge } from "./Chapter4";

const local = (n: number, cue: string) => cueFrame(cue) - shotByNumber(n).from;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ramp = (f: number, a: number, b: number, e = Easing.inOut(Easing.cubic)) =>
  interpolate(f, [a, b], [0, 1], { ...clamp, easing: e });
type V3 = [number, number, number];
const mix3 = (p: number, a: V3, b: V3): V3 => [a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p, a[2] + (b[2] - a[2]) * p];
const DEG = Math.PI / 180;
const STUDIO_SKY = "radial-gradient(ellipse at 50% 40%, #1c2a4f 0%, #0b1329 70%)";

/* ---------- The voyage, as functions of the absolute video frame ---------- */

const departAt = () => cueFrame("S86:starts");
/** Units sailed since leaving the quay (eases up to a steady speed). */
const sailed = (a: number) => {
  const t = Math.max(0, a - departAt());
  const v = 0.04;
  return t < 60 ? (v * t * t) / 120 : v * (t - 30);
};
/** When the ship stops making way (she is going down). */
const sinkStart = () => shotByNumber(70).from + 120;
const shipPos = (a: number): V3 => {
  const d = sailed(Math.min(a, sinkStart() + 60));
  return [-2 + d, 0, 0.25 * d];
};
/** Heel in radians: +z side (starboard, away from the quay) goes down. */
const heelAt = (a: number) => {
  const g1 = cueFrame("S89:hits");
  const g1Peak = cueFrame("S90:over") + 6;
  const g1Back = cueFrame("S90:back") + 16;
  const g2 = cueFrame("S92:gust");
  const g2Peak = cueFrame("S93:further") + 10;
  const walks = cueFrame("S94:walks");
  const s70 = shotByNumber(70).from;
  const s72 = shotByNumber(72);
  const gust1 = 10 * DEG * Math.sin(Math.PI * Math.min(1, Math.max(0, (a - g1) / (g1Back - g1)))) ** 1.4 * (a < g1Peak ? 1 : 1);
  const gust2 = interpolate(a, [g2, g2Peak, walks, s70, s70 + 200, s72.from + 40, s72.from + 200], [0, 20, 24, 28, 72, 60, 8], {
    ...clamp,
    easing: Easing.inOut(Easing.sin),
  }) * DEG;
  return gust1 + gust2;
};
/** How far she has gone down (units; mast tops still show at ~6). */
const sinkAt = (a: number) =>
  interpolate(a, [sinkStart(), shotByNumber(72).from + 40, shotByNumber(72).from + 200], [0, 2.4, 6.0], {
    ...clamp,
    easing: Easing.inOut(Easing.quad),
  });
const sailsAt = (a: number) => interpolate(a, [cueFrame("S85:four") - 4, cueFrame("S85:up") + 8], [0, 1], clamp);
const portsAt = (a: number) => interpolate(a, [cueFrame("S84:gunports") - 4, cueFrame("S84:open") + 6], [0, 1], clamp);
const distanceAt = (a: number) => 1300 * interpolate(a, [departAt(), sinkStart() + 40], [0, 1], { ...clamp, easing: Easing.inOut(Easing.sin) });

/** Vasa on the water at absolute frame a. Rolls with the swell plus the gusts; everything aboard goes with her. */
const Voyage: React.FC<{ a: number; highlight?: number; children?: React.ReactNode }> = ({ a, highlight = 0, children }) => {
  const t = a / 30;
  const [x, , z] = shipPos(a);
  const bob = waveHeight(x, z, t) * 0.8;
  const roll = Math.sin(t * 0.7 + 1) * 0.015 + heelAt(a);
  return (
    <group position={[x, bob - sinkAt(a), z]} rotation={[roll, 0, Math.sin(t * 0.9) * 0.01]}>
      <Ship sailsSet={sailsAt(a)} gunportsOpen={portsAt(a)} gunsOut={portsAt(a)} wave={t * 3} highlight={highlight} />
      {children}
    </group>
  );
};

const HarborScene: React.FC<{ cam: CameraSpec; a: number; quay?: boolean; crowd?: boolean; highlight?: number; children?: React.ReactNode }> = ({
  cam,
  a,
  quay = true,
  crowd = true,
  highlight,
  children,
}) => (
  <Scene3D camera={cam}>
    <Water t={a / 30} />
    <Harbor />
    {quay ? <Quay /> : null}
    {crowd ? <Crowd /> : null}
    <Voyage a={a} highlight={highlight}>
      {children}
    </Voyage>
  </Scene3D>
);

/* ---------- Crowd on the quay ---------- */

const CROWD_SCALE = 0.2;
const CROWD_COATS = ["#4a3b2c", "#6b4a2e", "#3d3a44", "#7a1f1a", "#2f3a40", "#8a7350", "#5b4636"];
/** Quay top surface height (Quay: box centered at y 0.2, 1.4 tall). */
const QUAY_TOP = 0.9;
export const DIPLOMATS: V3[] = [
  [2.75, QUAY_TOP, -4.75],
  [3.35, QUAY_TOP, -4.85],
  [3.95, QUAY_TOP, -4.75],
  [4.55, QUAY_TOP, -4.9],
];
const Crowd: React.FC = () => {
  const toon = toonGradient();
  const people = useMemo(
    () =>
      Array.from({ length: 70 }, (_, i) => ({
        x: -13 + (i % 35) * 0.78 + rand(i + 3) * 0.3,
        z: -5.0 - Math.floor(i / 35) * 0.7 - rand(i + 50) * 0.3,
        coat: CROWD_COATS[i % CROWD_COATS.length],
        hat: rand(i + 90) > 0.4,
        rot: (rand(i + 20) - 0.5) * 0.6,
      })).filter((p) => !(p.x > 2.3 && p.x < 5.0 && p.z > -5.5)),
    [],
  );
  return (
    <group>
      {people.map((p, i) => (
        <group key={i} position={[p.x, QUAY_TOP, p.z]} scale={CROWD_SCALE}>
          <Person position={[0, 0, 0]} coat={p.coat} rotY={Math.PI / 2 + p.rot} hat={p.hat} />
        </group>
      ))}
      {/* Foreign diplomats at the front, in finer clothes */}
      {DIPLOMATS.map((d, i) => (
        <group key={`d${i}`} position={d} scale={CROWD_SCALE * 1.05}>
          <Person position={[0, 0, 0]} coat={["#5b2a6e", "#1f4e6b", "#8c1c2c", "#2c5a3a"][i]} rotY={Math.PI / 2} />
        </group>
      ))}
      {/* Small flags along the quay */}
      {Array.from({ length: 7 }, (_, i) => -11 + i * 3.6).map((x) => (
        <group key={x} position={[x, QUAY_TOP, -6.6]}>
          <mesh position={[0, 0.6, 0]}>
            <cylinderGeometry args={[0.02, 0.02, 1.2, 5]} />
            <meshToonMaterial color="#8a6a45" gradientMap={toon} />
          </mesh>
          <mesh position={[0.22, 1.05, 0]}>
            <boxGeometry args={[0.42, 0.26, 0.015]} />
            <meshToonMaterial color={colors.swedenBlue} gradientMap={toon} />
          </mesh>
          <mesh position={[0.15, 1.05, 0.012]}>
            <boxGeometry args={[0.06, 0.26, 0.012]} />
            <meshToonMaterial color={colors.swedenYellow} gradientMap={toon} />
          </mesh>
          <mesh position={[0.22, 1.05, 0.012]}>
            <boxGeometry args={[0.42, 0.06, 0.012]} />
            <meshToonMaterial color={colors.swedenYellow} gradientMap={toon} />
          </mesh>
        </group>
      ))}
    </group>
  );
};

/* ---------- People on deck (shot 62) ---------- */

const deckY = (x: number) => railAt(x) - 0.3;
const PASSENGERS = Array.from({ length: 44 }, (_, i) => {
  const x = -3.2 + rand(i + 11) * 6.4;
  const near = Math.abs(x - 0.2) < 0.35 || Math.abs(x - 3.7) < 0.35 || Math.abs(x + 3.7) < 0.35;
  const w = hullHalfWidth(x, deckY(x)) * 0.8;
  const kind = i % 5 === 0 ? "child" : i % 4 === 0 ? "woman" : "crew";
  return {
    x: near ? x + 0.5 : x,
    z: (rand(i + 31) * 2 - 1) * w,
    kind,
    coat: kind === "woman" ? ["#8c1c2c", "#3a5a7a", "#6b5a2e", "#5b2a6e"][i % 4] : CROWD_COATS[i % CROWD_COATS.length],
    rot: rand(i + 61) * Math.PI * 2,
  };
});
const Passengers: React.FC = () => (
  <group>
    {PASSENGERS.map((p, i) => (
      <group key={i} position={[p.x, deckY(p.x) + 0.02, p.z]} scale={CROWD_SCALE * (p.kind === "child" ? 0.62 : 1)}>
        <Person position={[0, 0, 0]} coat={p.coat} rotY={p.rot} hat={p.kind === "crew"} />
      </group>
    ))}
  </group>
);

/* ---------- Overlays ---------- */

/** Schematic route inset: Stockholm harbor, the quay to Beckholmen. */
const RouteInset: React.FC<{ a: number; from: number; x?: number; y?: number }> = ({ a, from, x = 70, y = 70 }) => {
  const f = useCurrentFrame();
  const p = useEnter(from, 200, 14);
  const prog = distanceAt(a) / 1300;
  const sunk = a > sinkStart() + 40;
  const d = "M 70 70 C 150 90 220 150 330 170";
  const end: [number, number] = [330, 170];
  return (
    <svg width={440} height={270} viewBox="0 0 440 270" style={{ position: "absolute", left: x, top: y, opacity: p }}>
      <rect x={2} y={2} width={436} height={266} fill="#a3b8b6" stroke={colors.ink} strokeWidth={3} />
      <path d="M 0 0 L 440 0 L 440 40 C 330 50 250 30 180 55 C 120 30 60 40 0 30 Z" fill={colors.parchment} stroke="#8c7f5f" strokeWidth={2} />
      <path d="M 0 268 L 0 210 C 80 200 140 236 230 226 C 300 216 360 240 440 230 L 440 268 Z" fill={colors.parchment} stroke="#8c7f5f" strokeWidth={2} />
      <path d="M 360 140 C 390 128 425 138 432 160 C 420 182 380 186 360 172 Z" fill={colors.parchment} stroke="#8c7f5f" strokeWidth={2} />
      <path d={d} fill="none" stroke={colors.ink} strokeWidth={4} strokeDasharray="10 8" pathLength={1} opacity={0.25} />
      <path d={d} fill="none" stroke={colors.ink} strokeWidth={5} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - prog} />
      <circle cx={70} cy={70} r={8} fill={colors.swedenBlue} stroke={colors.white} strokeWidth={2} />
      <text x={20} y={100} fontFamily={fonts.mono} fontSize={18} fill={colors.ink}>
        QUAY
      </text>
      <text x={318} y={206} fontFamily={fonts.mono} fontSize={18} fill={colors.ink}>
        BECKHOLMEN
      </text>
      {sunk ? (
        <g transform={`translate(${end[0]} ${end[1]})`} opacity={ramp(f + 1000, 0, 1)}>
          <line x1={-16} y1={-16} x2={16} y2={16} stroke={colors.redBright} strokeWidth={7} />
          <line x1={16} y1={-16} x2={-16} y2={16} stroke={colors.redBright} strokeWidth={7} />
        </g>
      ) : null}
      <text x={20} y={258} fontFamily={fonts.mono} fontSize={15} fill={colors.ink} opacity={0.7}>
        STOCKHOLM HARBOR · SCHEMATIC
      </text>
    </svg>
  );
};

const distText = (a: number) => `${(Math.round(distanceAt(a) / 10) * 10).toLocaleString("en-US")} m`;

/** White wind streaks sweeping across the frame. */
const WindLines: React.FC<{ p: number; strength?: number }> = ({ p, strength = 1 }) => {
  if (p <= 0 || p >= 1) return null;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      {Array.from({ length: Math.round(10 + 8 * strength) }, (_, i) => {
        const y = 120 + rand(i + 5) * 700;
        const x = -500 + p * 2900 - rand(i + 9) * 600;
        const len = 240 + rand(i + 13) * 260 * strength;
        return (
          <path
            key={i}
            d={`M ${x} ${y} q ${len / 2} ${-26 * strength} ${len} 0`}
            fill="none"
            stroke={colors.white}
            strokeWidth={3 + 2 * strength}
            strokeLinecap="round"
            opacity={0.55 * Math.sin(Math.PI * p)}
          />
        );
      })}
    </svg>
  );
};

/** Cannon smoke puffs at a few starboard lower ports. */
const Salute: React.FC<{ f: number }> = ({ f }) => (
  <group>
    {[2, 5, 8, 10].map((pi, k) => {
      const age = f - k * 7;
      if (age < 0 || age > 60) return null;
      const x = GUN_ROWS[0].xs[pi];
      const z = hullHalfWidth(x, GUN_ROWS[0].y) + 0.3 + age * 0.012;
      const s = 0.15 + age * 0.018;
      return (
        <group key={pi} position={[x, GUN_ROWS[0].y + age * 0.008, z]}>
          {[0, 1, 2].map((j) => (
            <mesh key={j} position={[(j - 1) * s * 0.6, j === 1 ? s * 0.4 : 0, j * 0.08]} scale={s * (1 - j * 0.15)}>
              <sphereGeometry args={[1, 8, 6]} />
              <meshStandardMaterial color="#efe9dc" transparent opacity={Math.max(0, 0.85 - age / 60)} depthWrite={false} />
            </mesh>
          ))}
        </group>
      );
    })}
  </group>
);

/* ---------- Shots ---------- */

/** Shot 60: chapter card, then the calm harbor in the sun. */
export const Shot60: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(60);
  const a = f + shot.from;
  const cam: CameraSpec = { position: mix3(ramp(f, 0, 73), [24, 2.4, 30], [21, 2.2, 27]), target: [0, 3.5, -4], fov: 38 };
  return (
    <AbsoluteFill>
      <HarborScene cam={cam} a={a} />
      <DateBox text="10 AUGUST 1628 · STOCKHOLM" from={32} />
      <ChapterCard number={5} title="10 AUGUST 1628" outAt={28} />
    </AbsoluteFill>
  );
};

/** Shot 61: the crowd on the quay; the camera drifts along and settles on the foreign diplomats. */
export const Shot61: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(61);
  const beat = shot.beats[0].at;
  const k = ramp(f, 0, beat + 20, Easing.inOut(Easing.sin));
  const cam: CameraSpec = {
    position: mix3(k, [-6, 2.6, -1.4], [3.7, 2.1, -1.9]),
    target: mix3(k, [-2, 1.2, -5.6], [3.65, 1.2, -4.8]),
    fov: 40,
  };
  const pin = toScreen(cam, [3.65, QUAY_TOP + 0.42, -4.8]);
  return (
    <AbsoluteFill>
      <HarborScene cam={cam} a={f + shot.from} />
      <Label text="FOREIGN DIPLOMATS" sub="watching" x={pin[0] + 380} y={pin[1] - 260} pinX={pin[0]} pinY={pin[1]} from={beat} fontSize={44} />
    </AbsoluteFill>
  );
};

/** Shot 62: on deck: crew, wives and children. About 150 aboard. */
export const Shot62: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(62);
  const cam: CameraSpec = {
    position: mix3(ramp(f, 0, shot.durationInFrames), [5.5, 5.2, 6.5], [3.0, 4.6, 5.5]),
    target: [-0.5, 1.8, 0],
    fov: 40,
  };
  return (
    <AbsoluteFill>
      <HarborScene cam={cam} a={f + shot.from}>
        <Passengers />
      </HarborScene>
      <DataBox
        from={local(62, "S83:150") - 6}
        rows={[
          { label: "ON BOARD", value: "≈ 150" },
          { label: "", value: f > local(62, "S83:wives") ? "crew + families" : " " },
        ]}
      />
    </AbsoluteFill>
  );
};

/** Shot 63: the lower gunports swing open; a salute. */
export const Shot63: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(63);
  const a = f + shot.from;
  const k = ramp(f, 0, shot.durationInFrames, Easing.inOut(Easing.sin));
  const cam: CameraSpec = { position: mix3(k, [-3.5, 1.0, 9.0], [-1.5, 1.1, 8.2]), target: [0.2, 0.9, 0], fov: 42 };
  const saluteAt = local(63, "S84:salute") - 6;
  const port = toScreen(cam, [GUN_ROWS[0].xs[6], GUN_ROWS[0].y + 0.2, hullHalfWidth(GUN_ROWS[0].xs[6], GUN_ROWS[0].y)]);
  return (
    <AbsoluteFill>
      <HarborScene cam={cam} a={a}>
        <Salute f={f - saluteAt} />
      </HarborScene>
      <Label text="LOWER GUNPORTS: OPEN" x={port[0] + 120} y={port[1] - 300} pinX={port[0]} pinY={port[1]} from={local(63, "S84:open") - 4} fontSize={44} />
    </AbsoluteFill>
  );
};

/** Shot 64: four sails go up; she gets under way. */
export const Shot64: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(64);
  const a = f + shot.from;
  const beat = shot.beats[0].at;
  const [sx, , sz] = shipPos(a);
  const cam: CameraSpec = { position: [sx + 12, 4.2, sz + 21], target: [sx, 4.5, sz], fov: 40 };
  return (
    <AbsoluteFill>
      <HarborScene cam={cam} a={a} />
      <AbsoluteFill style={{ alignItems: "center", top: 100 }}>
        <div style={{ height: "fit-content" }}>
          <ParchmentCard from={local(64, "S85:sails")} style={{ fontSize: 50, fontWeight: 700, letterSpacing: 3, padding: "12px 36px" }}>
            4 SAILS SET
          </ParchmentCard>
        </div>
      </AbsoluteFill>
      {f >= beat - 4 ? <RouteInset a={a} from={beat - 4} /> : null}
      <DataBox from={beat} rows={[{ label: "DISTANCE", value: distText(a) }]} />
    </AbsoluteFill>
  );
};

/** Shot 65: the hero orbit: bright colors, gilding, lions, emperors and sea monsters. */
export const Shot65: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(65);
  const a = f + shot.from;
  const [sx, , sz] = shipPos(a);
  const ang = 0.9 + f * 0.0055;
  const r = 15 - 2 * ramp(f, 0, shot.durationInFrames);
  const cam: CameraSpec = { position: [sx + Math.cos(ang) * r, 3.4, sz + Math.sin(ang) * r], target: [sx - 1, 3.6, sz], fov: 40 };
  const lions = local(65, "S88:lions");
  const glow = ramp(f, lions - 30, lions) * (0.6 + 0.4 * Math.sin(f / 6));
  return (
    <AbsoluteFill>
      <HarborScene cam={cam} a={a} highlight={glow} />
      <AbsoluteFill style={{ alignItems: "center", top: 100 }}>
        <div style={{ height: "fit-content" }}>
          <ParchmentCard from={lions} style={{ fontSize: 46, fontWeight: 700, letterSpacing: 4, padding: "12px 36px" }}>
            LIONS · EMPERORS · SEA MONSTERS
          </ParchmentCard>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const chaseCam = (a: number, k = 0): CameraSpec => {
  const [sx, , sz] = shipPos(a);
  return { position: [sx + 17 - 2 * k, 3.2, sz + 10 - 1.5 * k], target: [sx - 0.5, 3.4, sz], fov: 40 };
};

/** Shot 66: gust 1: wind sweeps in; she heels ~10° and rights; cut-in to the relieved crowd. */
export const Shot66: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(66);
  const a = f + shot.from;
  const crowdBeat = shot.beats[1].at;
  const wind = ramp(f, local(66, "S89:gust") - 20, local(66, "S89:hits") + 30, Easing.linear);
  const inCrowd = f >= crowdBeat;
  const [sx, , sz] = shipPos(a);
  const cam: CameraSpec = inCrowd
    ? { position: [3.0, 1.35, -5.6], target: [sx, 3.2, sz], fov: 40 }
    : chaseCam(a, ramp(f, 0, crowdBeat));
  return (
    <AbsoluteFill>
      <HarborScene cam={cam} a={a} />
      {!inCrowd ? <WindLines p={wind} /> : null}
      <DataBox from={local(66, "S89:gust") - 6} rows={[{ label: "GUST", value: "1" }, { label: "HEEL", value: `${Math.round(heelAt(a) / DEG)}°` }]} />
      <HeelGauge roll={-heelAt(a)} from={local(66, "S90:heels") - 4} x={1640} y={480} />
      {!inCrowd ? <RouteInset a={a} from={-30} /> : null}
    </AbsoluteFill>
  );
};

/** Shot 67 (music only): calm sailing again; the route keeps drawing. */
export const Shot67: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(67);
  const a = f + shot.from;
  const [sx, , sz] = shipPos(a);
  const cam: CameraSpec = { position: [sx - 16 + f * 0.02, 5.5, sz + 26], target: [sx, 3.5, sz], fov: 36 };
  return (
    <AbsoluteFill>
      <HarborScene cam={cam} a={a} />
      <RouteInset a={a} from={-30} />
      <DataBox from={-30} rows={[{ label: "DISTANCE", value: distText(a) }]} />
    </AbsoluteFill>
  );
};

/** Shot 68: gust 2, stronger; she heels further, the gauge goes into the red. */
export const Shot68: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(68);
  const a = f + shot.from;
  const wind = ramp(f, 0, 60, Easing.linear);
  const cam = chaseCam(a, -1 + ramp(f, 0, shot.durationInFrames));
  return (
    <AbsoluteFill>
      <HarborScene cam={cam} a={a} />
      <WindLines p={wind} strength={1.8} />
      <DataBox from={local(68, "S92:second") - 4} rows={[{ label: "GUST", value: "2", color: colors.orange }, { label: "HEEL", value: `${Math.round(heelAt(a) / DEG)}°`, color: colors.redBright }]} />
      <HeelGauge roll={-heelAt(a)} from={local(68, "S93:heels") - 6} x={1640} y={480} />
      <RouteInset a={a} from={-30} />
    </AbsoluteFill>
  );
};

/** Shot 69: close-up of a lower gunport; the water reaches the sill and pours in. */
export const Shot69: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(69);
  const t = (f + shot.from) / 30;
  const reaches = local(69, "S94:reaches");
  const walks = local(69, "S94:walks");
  const level = interpolate(f, [0, reaches, walks, shot.durationInFrames], [0.0, 0.22, 0.45, 0.62], clamp);
  const pour = ramp(f, reaches + 6, walks);
  const tilt = 8 * DEG + 6 * DEG * ramp(f, 0, shot.durationInFrames);
  const cam: CameraSpec = { position: [2.2, 0.95, 3.0], target: [0, SILL + 0.1, 0], fov: 42 };
  return (
    <AbsoluteFill>
      <Scene3D camera={cam}>
        <group rotation={[0, 0, tilt]}>
          <GunportWall lidOpen={1} />
        </group>
        <ChoppyWater t={t} level={level} surge={0.4 * pour} />
        <group position={[0, -0.25, 0]}>
          <Water t={t} color="#4f8090" />
        </group>
        {/* Sea pouring over the sill into the dark gun deck */}
        {pour > 0.01 ? (
          <mesh position={[0, SILL + 0.06, -0.1]} rotation={[0.5, 0, 0]} scale={[0.62, 0.08 + 0.3 * pour, 0.4]}>
            <boxGeometry args={[1, 1, 1]} />
            <meshStandardMaterial color="#d6edf2" transparent opacity={0.8} depthWrite={false} />
          </mesh>
        ) : null}
      </Scene3D>
    </AbsoluteFill>
  );
};

/** Shot 70 (music only): the cutaway floods and rolls; then outside, the masts go under. */
export const Shot70: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(70);
  const a = f + shot.from;
  const split = 112;
  if (f < split) {
    // Cutaway: the lower gun deck flooding as she rolls (heel shown on the section: −x side down)
    const heel = interpolate(f, [0, split], [24, 44], clamp) * DEG;
    const flood = interpolate(f, [0, split], [-0.9, 0.1], { ...clamp, easing: Easing.out(Easing.quad) });
    const cam: CameraSpec = { position: mix3(ramp(f, 0, split), [2.4, 1.5, 8.6], [1.6, 1.2, 7.6]), target: [-0.3, 0.3, 0], fov: 40 };
    return (
      <AbsoluteFill>
        <Scene3D camera={cam} sky={STUDIO_SKY} fog="#0b1329" studio>
          <HullSection gunDecks={2} heel={heel} sink={0.25 * ramp(f, 0, split)} flood={flood} jet={1} t={a / 30} />
        </Scene3D>
      </AbsoluteFill>
    );
  }
  const g = f - split;
  const [sx, , sz] = shipPos(a);
  const cam: CameraSpec = { position: [sx + 6, 4.5, sz + 30 - g * 0.02], target: [sx, 2.5, sz], fov: 38 };
  return (
    <AbsoluteFill>
      <HarborScene cam={cam} a={a} crowd={false} />
    </AbsoluteFill>
  );
};

/** Shot 71: the diagram again, flooded: the forces no longer bring her back. */
export const Shot71: React.FC = () => {
  const f = useCurrentFrame();
  const heel = (40 + 6 * ramp(f, 0, 66)) * DEG;
  const phys = { heel, gY: 2.3 };
  return (
    <AbsoluteFill>
      <Scene3D camera={PHYS_CAM} sky={STUDIO_SKY} fog="#0b1329" studio>
        <HullSection gunDecks={2} heel={heel} sink={0.3} flood={0.05} />
      </Scene3D>
      <PhysicsOverlay phys={phys} arm={1} />
      <ArmLabel phys={phys} from={4} text="NO RIGHTING ARM" color={colors.redBright} />
    </AbsoluteFill>
  );
};

/** Shot 72: wide: she goes down in the harbor; the route ends in a red X. */
export const Shot72: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(72);
  const a = f + shot.from;
  const [sx, , sz] = shipPos(a);
  const cam: CameraSpec = { position: mix3(ramp(f, 0, shot.durationInFrames), [sx - 10, 3.0, sz + 34], [sx - 8, 2.6, sz + 30]), target: [sx, 2.6, sz], fov: 38 };
  return (
    <AbsoluteFill>
      <HarborScene cam={cam} a={a} crowd={false} />
      <RouteInset a={a} from={-30} />
      <DataBox
        from={local(72, "S96:meters") - 30}
        rows={[
          { label: "DISTANCE", value: "1,300 m", color: colors.redBright },
          { label: "", value: "(0.8 mi)" },
        ]}
      />
    </AbsoluteFill>
  );
};

/** Shot 73: a clock sweeps to twenty minutes. */
export const Shot73: React.FC = () => {
  const f = useCurrentFrame();
  const sweep = ramp(f, 4, 56, Easing.inOut(Easing.quad));
  const ang = sweep * 120; // 20 minutes = a third of the dial
  const r = 220;
  const pt = (deg: number, rr: number) => [rr * Math.sin(deg * DEG), -rr * Math.cos(deg * DEG)];
  const [ex, ey] = pt(ang, r - 10);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 100 }}>
        <svg width={600} height={600} viewBox="-300 -300 600 600">
          <circle r={r + 20} fill={colors.parchment} stroke={colors.ink} strokeWidth={6} />
          <path d={`M 0 0 L 0 ${-(r - 10)} A ${r - 10} ${r - 10} 0 0 1 ${ex} ${ey} Z`} fill="rgba(192,57,43,0.35)" />
          {Array.from({ length: 60 }, (_, i) => {
            const [x1, y1] = pt(i * 6, r);
            const [x2, y2] = pt(i * 6, i % 5 === 0 ? r - 30 : r - 14);
            return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={colors.ink} strokeWidth={i % 5 === 0 ? 6 : 2} />;
          })}
          <line x1={0} y1={0} x2={pt(ang, r - 40)[0]} y2={pt(ang, r - 40)[1]} stroke={colors.ink} strokeWidth={10} strokeLinecap="round" />
          <circle r={14} fill={colors.ink} />
        </svg>
      </AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 100, paddingLeft: 900 }}>
        <ParchmentCard from={40} style={{ fontFamily: fonts.mono, fontSize: 64, fontWeight: 600, padding: "14px 34px" }}>
          ≈ 20 MIN
        </ParchmentCard>
      </AbsoluteFill>
    </GridBackground>
  );
};

/* ---------- Underwater (shots 74–75) ---------- */

export const SEABED = -7.2;
export const WRECK_Y = SEABED + 1.2;
export const UNDERWATER_SKY = "linear-gradient(180deg, #1e5566 0%, #0f3240 45%, #07161d 100%)";

const Underwater: React.FC<{ cam: CameraSpec; shipY: number; tilt: number; t: number; dark?: number }> = ({ cam, shipY, tilt, t, dark = 0 }) => {
  const toon = toonGradient();
  return (
    <Scene3D camera={cam} sky={UNDERWATER_SKY} fog={dark > 0.5 ? "#061016" : "#0d2a35"} studio>
      {/* The surface seen from below */}
      <mesh position={[0, 0, 0]} rotation={[Math.PI / 2, 0, 0]}>
        <planeGeometry args={[200, 200]} />
        <meshBasicMaterial color="#5fa3b3" transparent opacity={0.55} side={2} />
      </mesh>
      <mesh position={[0, SEABED, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[200, 200]} />
        <meshToonMaterial color="#3b4a40" gradientMap={toon} />
      </mesh>
      {Array.from({ length: 24 }, (_, i) => (
        <mesh key={i} position={[(rand(i) - 0.5) * 30, SEABED + 0.1, (rand(i + 40) - 0.5) * 24]} scale={0.25 + rand(i + 70) * 0.5}>
          <dodecahedronGeometry args={[1, 0]} />
          <meshToonMaterial color="#4c564c" gradientMap={toon} />
        </mesh>
      ))}
      <group position={[0, shipY, 0]} rotation={[tilt, 0, 0]}>
        <Ship sailsSet={0.06} gunportsOpen={1} gunsOut={1} wave={t} outline={false} />
      </group>
    </Scene3D>
  );
};

/** Drifting silt specks (2D overlay, deterministic). */
export const Silt: React.FC<{ f: number; amount?: number }> = ({ f, amount = 1 }) => (
  <svg width={1920} height={1080} style={{ position: "absolute" }}>
    {Array.from({ length: 90 }, (_, i) => {
      const x = (rand(i) * 1920 + f * (0.3 + rand(i + 1) * 0.5)) % 1920;
      const y = (rand(i + 2) * 1080 + f * (0.5 + rand(i + 3) * 0.8)) % 1080;
      return <circle key={i} cx={x} cy={y} r={1.5 + rand(i + 4) * 2.5} fill="#cfe3e3" opacity={(0.15 + rand(i + 5) * 0.35) * amount} />;
    })}
  </svg>
);

/** Shot 74: underwater she settles upright on the bottom; at the surface, the mast tops show. */
export const Shot74: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(74);
  const t = (f + shot.from) / 30;
  const surfaceAt = local(74, "S98:tops") - 14;
  const beat = shot.beats[0].at;
  const dark = ramp(f, beat - 10, beat + 16);
  const settle = ramp(f, 0, surfaceAt, Easing.out(Easing.quad));
  let scene: React.ReactNode;
  if (f < surfaceAt) {
    const cam: CameraSpec = { position: [9, SEABED + 3.2, 14], target: [0, SEABED + 2.6, 0], fov: 42 };
    scene = (
      <>
        <Underwater cam={cam} shipY={interpolate(settle, [0, 1], [WRECK_Y + 3.5, WRECK_Y])} tilt={interpolate(settle, [0, 1], [0.35, 0])} t={t} />
        <Silt f={f} />
      </>
    );
  } else {
    const g = f - surfaceAt;
    const cam: CameraSpec = { position: [8 - g * 0.01, 2.0, 22], target: [0, 3.2, 0], fov: 40 };
    scene = (
      <Scene3D camera={cam} sky="linear-gradient(180deg, #3f5876 0%, #8796a3 45%, #d6ab78 66%, #e2b984 100%)" fog="#c7a77c">
        <Water t={t} amp={0.6} color="#34505a" />
        <Harbor />
        <group position={[0, WRECK_Y, 0]}>
          <Ship sailsSet={0.06} wave={t * 2} />
        </group>
      </Scene3D>
    );
  }
  return (
    <AbsoluteFill>
      {scene}
      <DataBox
        from={local(74, "S98:meters") - 10}
        rows={[
          { label: "DEPTH", value: "105 ft (32 m)" },
          { label: "POSITION", value: "UPRIGHT" },
        ]}
      />
      <AbsoluteFill style={{ background: `rgba(0,0,0,${0.75 * dark})` }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 120, opacity: ramp(f, beat + 4, beat + 20) }}>
        <div style={{ fontFamily: fonts.serif, fontSize: 92, fontWeight: 600, letterSpacing: 10, color: colors.white }}>AT LEAST 30 DIED</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Shot 75 (music only): the wreck in dark water, a slow drift, silt settling. */
export const Shot75: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(75);
  const t = (f + shot.from) / 30;
  const ang = 2.3 + f * 0.0022;
  const cam: CameraSpec = { position: [Math.cos(ang) * 13, SEABED + 2.4, Math.sin(ang) * 13], target: [-1, SEABED + 2.2, 0], fov: 42 };
  const fadeIn = ramp(f, 0, 30);
  const fadeOut = 1 - ramp(f, shot.durationInFrames - 20, shot.durationInFrames);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ opacity: Math.min(fadeIn, fadeOut) }}>
        <Underwater cam={cam} shipY={WRECK_Y} tilt={0} t={t} dark={1} />
        <AbsoluteFill style={{ background: "rgba(0,8,14,0.45)" }} />
        <Silt f={f + 300} amount={0.8} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Keep for the record: this chapter's lower deck height (used by the cutaway). */
export const LOWER_DECK = DECKS.lower;
