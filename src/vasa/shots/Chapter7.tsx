import React from "react";
import * as THREE from "three";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { cueFrame, shotByNumber } from "../data";
import { BalticMap, PLACES, project } from "../map";
import { GUN_ROWS, hullHalfWidth, railAt, Ship } from "../three/Ship";
import { rand, toonGradient } from "../three/toon";
import { CameraSpec, Harbor, Scene3D, toScreen, Water } from "../three/World";
import { Person } from "../three/Props";
import { colors, fonts } from "../theme";
import { DataBox, DateBox, GridBackground, Label, ParchmentCard, useEnter } from "../ui";
import { ChapterCard } from "./Chapter1_3D";
import { Stamp } from "./Chapter2";
import { SEABED, Silt, UNDERWATER_SKY, WRECK_Y } from "./Chapter5";

const local = (n: number, cue: string) => cueFrame(cue) - shotByNumber(n).from;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ramp = (f: number, a: number, b: number, e = Easing.inOut(Easing.cubic)) =>
  interpolate(f, [a, b], [0, 1], { ...clamp, easing: e });
type V3 = [number, number, number];
const mix3 = (p: number, a: V3, b: V3): V3 => [a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p, a[2] + (b[2] - a[2]) * p];
const GREEN = "#2e7d32";
const STUDIO_SKY = "radial-gradient(ellipse at 50% 40%, #1c2a4f 0%, #0b1329 70%)";
const DEEP_SKY = "linear-gradient(180deg, #123844 0%, #0a222b 50%, #040d11 100%)";
const RISE_SKY = "linear-gradient(180deg, #8fc7b8 0%, #3f8a80 30%, #1d4f52 65%, #0b2328 100%)";

const Centered: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", ...style }}>{children}</AbsoluteFill>
);

/* ---------- Underwater set ---------- */

const Seabed: React.FC = () => {
  const toon = toonGradient();
  return (
    <group>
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
    </group>
  );
};

/** The surface seen from below. */
const Surface: React.FC<{ opacity?: number }> = ({ opacity = 0.55 }) => (
  <mesh position={[0, 0, 0]} rotation={[Math.PI / 2, 0, 0]}>
    <planeGeometry args={[200, 200]} />
    <meshBasicMaterial color="#6fb2bf" transparent opacity={opacity} side={2} />
  </mesh>
);

const Deep: React.FC<{ cam: CameraSpec; sky?: string; fog?: string; children: React.ReactNode }> = ({ cam, sky = UNDERWATER_SKY, fog = "#0d2a35", children }) => (
  <Scene3D camera={cam} sky={sky} fog={fog} studio>
    <Surface />
    <Seabed />
    {children}
  </Scene3D>
);

/** Vasa with everything above `cut` (local height) clipped away: the rig lost to salvors and time. */
const CutShip: React.FC<{ y: number; cut: number; t: number; guns?: boolean; outline?: boolean }> = ({ y, cut, t, guns = true, outline = false }) => {
  const ref = React.useRef<THREE.Group>(null);
  React.useLayoutEffect(() => {
    const plane = new THREE.Plane(new THREE.Vector3(0, -1, 0), y + cut);
    ref.current?.traverse((o) => {
      const m = (o as THREE.Mesh).material as THREE.Material | THREE.Material[] | undefined;
      if (!m) return;
      for (const mat of Array.isArray(m) ? m : [m]) {
        mat.clippingPlanes = [plane];
        mat.needsUpdate = true;
      }
    });
  });
  return (
    <group ref={ref} position={[0, y, 0]}>
      <Ship sailsSet={0} gunportsOpen={guns ? 1 : 0} gunsOut={guns ? 1 : 0} wave={t} outline={outline} ensign={0} />
    </group>
  );
};

/** The wreck, upright, rig cut down to stumps. */
const Wreck: React.FC<{ y?: number; t: number }> = ({ y = WRECK_Y, t }) => <CutShip y={y} cut={3.8} t={t} />;

/* ---------- The diving bell ---------- */

const BELL_H = 2.0;
const BELL_RT = 0.85;
const BELL_RB = 1.05;
const LEAD = "#5d6366";

/** A lead diving bell, open at the bottom. `cut` shows only the back half (a cutaway). */
const DivingBell: React.FC<{ cut?: boolean; diver?: boolean; waterline?: number }> = ({ cut = false, diver = false, waterline = 1.25 }) => {
  const toon = toonGradient();
  const theta: [number, number] = cut ? [Math.PI / 2, Math.PI] : [0, Math.PI * 2];
  const rAt = (y: number) => BELL_RB + (BELL_RT - BELL_RB) * (y / BELL_H);
  return (
    <group>
      {/* Shell */}
      <mesh position={[0, BELL_H / 2, 0]}>
        <cylinderGeometry args={[BELL_RT, BELL_RB, BELL_H, 32, 1, true, theta[0], theta[1]]} />
        <meshToonMaterial color={LEAD} gradientMap={toon} side={2} />
      </mesh>
      {/* Top: domed cap */}
      <mesh position={[0, BELL_H, 0]} scale={[1, 0.35, 1]}>
        <sphereGeometry args={[BELL_RT, 32, 12, theta[0], theta[1], 0, Math.PI / 2]} />
        <meshToonMaterial color={LEAD} gradientMap={toon} side={2} />
      </mesh>
      {/* Heavy rim at the mouth */}
      <mesh position={[0, 0.06, 0]} rotation={[Math.PI / 2, 0, 0]}>
        <torusGeometry args={[BELL_RB, 0.07, 6, 32, cut ? Math.PI : Math.PI * 2]} />
        <meshToonMaterial color="#3e4346" gradientMap={toon} />
      </mesh>
      {/* Lifting eye and rope */}
      <mesh position={[0, BELL_H + 0.36, 0]}>
        <torusGeometry args={[0.12, 0.035, 6, 16]} />
        <meshToonMaterial color="#3e4346" gradientMap={toon} />
      </mesh>
      <mesh position={[0, BELL_H + 0.48 + 15, 0]}>
        <cylinderGeometry args={[0.03, 0.03, 30, 6]} />
        <meshToonMaterial color="#b49a6a" gradientMap={toon} />
      </mesh>
      {cut ? (
        <>
          {/* Cut edges, dark so the half-shell reads as a section */}
          {[-1, 1].map((s) => (
            <mesh key={s} position={[s * (BELL_RT + BELL_RB) / 2, BELL_H / 2, 0]} rotation={[0, 0, (s * Math.atan2(BELL_RB - BELL_RT, BELL_H))]}>
              <boxGeometry args={[0.07, BELL_H, 0.05]} />
              <meshBasicMaterial color="#25292b" />
            </mesh>
          ))}
          {/* Trapped air: pale pocket above the waterline */}
          <mesh position={[0, (waterline + BELL_H) / 2, -0.02]}>
            <cylinderGeometry args={[BELL_RT - 0.05, rAt(waterline) - 0.05, BELL_H - waterline, 32, 1, true, theta[0], theta[1]]} />
            <meshBasicMaterial color="#dff1f3" transparent opacity={0.55} side={2} depthWrite={false} />
          </mesh>
          {/* The waterline inside the bell */}
          <mesh position={[0, waterline, 0]} rotation={[-Math.PI / 2, 0, 0]}>
            <circleGeometry args={[rAt(waterline) - 0.04, 32, 0, Math.PI]} />
            <meshBasicMaterial color="#5fb3c4" transparent opacity={0.7} side={2} depthWrite={false} />
          </mesh>
        </>
      ) : null}
      {diver ? (
        <group>
          {/* Plank he stands on, slung under the bell */}
          <mesh position={[0, -0.08, 0.1]}>
            <boxGeometry args={[1.2, 0.08, 0.5]} />
            <meshToonMaterial color={colors.oakLight} gradientMap={toon} />
          </mesh>
          {[-0.55, 0.55].map((x) => (
            <mesh key={x} position={[x, 0.0, 0.1]}>
              <cylinderGeometry args={[0.015, 0.015, 0.25, 4]} />
              <meshToonMaterial color="#b49a6a" gradientMap={toon} />
            </mesh>
          ))}
          <Person position={[0, -0.04, 0.12]} coat="#4a3b2c" hat={false} />
        </group>
      ) : null}
    </group>
  );
};

/** Bubbles rising (2D overlay). */
const Bubbles: React.FC<{ f: number; x: number; y: number; spread?: number; n?: number }> = ({ f, x, y, spread = 60, n = 14 }) => (
  <svg width={1920} height={1080} style={{ position: "absolute" }}>
    {Array.from({ length: n }, (_, i) => {
      const life = 60 + rand(i) * 40;
      const age = (f + rand(i + 7) * life) % life;
      const by = y - age * (3 + rand(i + 3) * 2);
      const bx = x + (rand(i + 11) - 0.5) * spread + Math.sin((f + i * 9) / 8) * 6;
      return <circle key={i} cx={bx} cy={by} r={3 + rand(i + 5) * 5} fill="none" stroke="#d9f1f4" strokeWidth={2} opacity={0.7 * (1 - age / life)} />;
    })}
  </svg>
);

/** A straight line (rope, cable) between two points. */
const Rope: React.FC<{ a: V3; b: V3; r?: number; color?: string }> = ({ a, b, r = 0.02, color = "#b49a6a" }) => {
  const va = new THREE.Vector3(...a);
  const vb = new THREE.Vector3(...b);
  const dir = vb.clone().sub(va);
  const len = dir.length();
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
  const mid = va.add(vb).multiplyScalar(0.5);
  return (
    <mesh position={mid} quaternion={q}>
      <cylinderGeometry args={[r, r, len, 5]} />
      <meshBasicMaterial color={color} />
    </mesh>
  );
};

/* ---------- Shots ---------- */

/** Shot 84: chapter card, then the wreck on the seabed. */
export const Shot84: React.FC = () => {
  const f = useCurrentFrame();
  const t = (f + shotByNumber(84).from) / 30;
  const ang = 2.0 + f * 0.003;
  const cam: CameraSpec = { position: [Math.cos(ang) * 15, SEABED + 3.0, Math.sin(ang) * 15], target: [-0.5, SEABED + 2.4, 0], fov: 42 };
  return (
    <AbsoluteFill>
      <Deep cam={cam}>
        <Wreck t={t} />
      </Deep>
      <Silt f={f} />
      <ChapterCard number={7} title="THE SHIP THAT CAME BACK" outAt={40} />
    </AbsoluteFill>
  );
};

/** Shot 85: bronze cannons on the wreck glint: a fortune. */
export const Shot85: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(85);
  const t = (f + shot.from) / 30;
  const k = ramp(f, 0, shot.durationInFrames, Easing.inOut(Easing.sin));
  const cam: CameraSpec = { position: mix3(k, [4.5, WRECK_Y + 1.6, 7.5], [1.0, WRECK_Y + 1.2, 6.0]), target: mix3(k, [0.5, WRECK_Y + 0.9, 0], [-1.2, WRECK_Y + 0.9, 0]), fov: 40 };
  const glintAt = local(85, "S118:bronze") - 4;
  const muzzles: V3[] = GUN_ROWS.flatMap((row, r) =>
    row.xs.filter((_, i) => i % 2 === r % 2).map((x) => [x, WRECK_Y + row.y + 0.08, hullHalfWidth(x, row.y) + 0.32] as V3),
  );
  return (
    <AbsoluteFill>
      <Deep cam={cam}>
        <Wreck t={t} />
      </Deep>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {muzzles.map((m, i) => {
          const [x, y] = toScreen(cam, m);
          const ph = f - glintAt - i * 3;
          const g = ph < 0 ? 0 : Math.max(0, Math.sin((ph / 22) * Math.PI)) * (ph < 60 ? 1 : 0.5 + 0.5 * Math.sin(ph / 9 + i));
          if (g <= 0.02 || x < 0 || x > 1920) return null;
          const s = 10 + 16 * g;
          return (
            <g key={i} transform={`translate(${x} ${y})`} opacity={g}>
              <circle r={s * 0.9} fill="rgba(255,214,120,0.35)" />
              <path d={`M 0 ${-s * 1.6} L ${s * 0.22} ${-s * 0.22} L ${s * 1.6} 0 L ${s * 0.22} ${s * 0.22} L 0 ${s * 1.6} L ${-s * 0.22} ${s * 0.22} L ${-s * 1.6} 0 L ${-s * 0.22} ${-s * 0.22} Z`} fill="#ffe9b0" />
            </g>
          );
        })}
      </svg>
      <Silt f={f + 100} amount={0.7} />
      <DateBox text="1660s · SALVAGE" from={local(85, "S118:1660s") - 4} />
      <AbsoluteFill style={{ alignItems: "center", top: 110 }}>
        <div style={{ height: "fit-content" }}>
          <ParchmentCard from={local(85, "S118:fortune") - 6} style={{ fontSize: 56, fontWeight: 700, letterSpacing: 4, padding: "12px 40px" }}>
            BRONZE = A FORTUNE
          </ParchmentCard>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Shot 86: a diving bell lowers on a rope into dark water. */
export const Shot86: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(86);
  const t = (f + shot.from) / 30;
  const bellY = interpolate(f, [0, shot.durationInFrames], [-0.6, -3.6], clamp);
  const cam: CameraSpec = { position: [3.5, -2.2 - 0.6 * ramp(f, 0, 77), 11.5], target: [3.2, bellY + 0.6, 4.0], fov: 42 };
  const pin = toScreen(cam, [3.2 + BELL_RB * 0.9, bellY + 0.9, 4.0]);
  return (
    <AbsoluteFill>
      <Deep cam={cam} sky={DEEP_SKY}>
        <Wreck t={t} />
        <group position={[3.2, bellY, 4.0]}>
          <DivingBell />
        </group>
      </Deep>
      <Silt f={f + 200} amount={0.8} />
      <Label text="DIVING BELL" sub="lead, open at the bottom" x={Math.min(pin[0] + 420, 1420)} y={pin[1] - 160} pinX={pin[0]} pinY={pin[1]} from={local(86, "S120:diving") - 4} fontSize={46} />
    </AbsoluteFill>
  );
};

/** Shot 87: cutaway of the bell: the diver stands inside, head in a pocket of trapped air. */
export const Shot87: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(87);
  const k = ramp(f, 0, shot.durationInFrames, Easing.inOut(Easing.sin));
  const cam: CameraSpec = { position: mix3(k, [1.6, 1.4, 6.8], [0.9, 1.3, 5.8]), target: [0, 1.0, 0], fov: 40 };
  const waterline = 1.25;
  const air = toScreen(cam, [0.35, 1.78, -0.2]);
  const diver = toScreen(cam, [0.15, 0.8, 0.12]);
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky={DEEP_SKY} fog="#0a222b" studio>
        <spotLight position={[2, 6, 5]} angle={0.5} penumbra={0.6} intensity={45} color="#cfe9ee" />
        <DivingBell cut diver waterline={waterline} />
      </Scene3D>
      <Silt f={f + 300} amount={0.6} />
      <Bubbles f={f} x={toScreen(cam, [0, BELL_H + 0.5, 0])[0]} y={toScreen(cam, [0, BELL_H + 0.5, 0])[1]} n={8} spread={30} />
      <Label text="A DIVER" x={diver[0] - 560} y={diver[1] + 120} pinX={diver[0]} pinY={diver[1]} from={local(87, "S121:diver") - 4} fontSize={44} />
      <Label text="TRAPPED AIR" sub="breathing what the bell holds" x={air[0] - 620} y={air[1] - 200} pinX={air[0]} pinY={air[1]} from={local(87, "S121:air") - 6} fontSize={48} />
      <DataBox from={local(87, "S121:thirty-two") - 6} rows={[{ label: "DEPTH", value: "105 ft (32 m)" }]} />
    </AbsoluteFill>
  );
};

/** Shot 88: in the dark, cold water, a gun is worked loose and sent up on a line. */
export const Shot88: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(88);
  const t = (f + shot.from) / 30;
  const toon = toonGradient();
  const gx = GUN_ROWS[1].xs[7];
  const gy = WRECK_Y + GUN_ROWS[1].y + 0.08;
  const gz = hullHalfWidth(gx, GUN_ROWS[1].y) + 0.35;
  const loose = local(88, "S122:loose");
  const sent = local(88, "S122:sent");
  const wiggle = f > loose - 20 && f < sent ? Math.sin(f * 0.9) * 0.05 : 0;
  const pull = ramp(f, loose, sent - 4);
  const rise = ramp(f, sent - 4, shot.durationInFrames + 40, Easing.in(Easing.quad));
  const gunPos: V3 = [gx, gy + rise * 5.5 + pull * 0.15, gz + pull * 0.5];
  const cam: CameraSpec = { position: [gx + 3.2, gy + 0.6 + rise * 1.2, gz + 4.4], target: [gx, gy + 0.3 + rise * 1.6, gz], fov: 42 };
  const tongsOpen = 1 - ramp(f, loose - 30, loose - 10);
  return (
    <AbsoluteFill>
      <Deep cam={cam} sky={DEEP_SKY} fog="#061317">
        <Wreck t={t} />
        {/* Bell hanging just above, out of frame-left */}
        <group position={[gx - 1.6, gy + 1.4, gz + 1.2]}>
          <DivingBell />
        </group>
        {/* The gun, on its line */}
        <group position={gunPos} rotation={[0, Math.PI / 2 + wiggle, 0]}>
          <mesh rotation={[Math.PI / 2, 0, 0]}>
            <cylinderGeometry args={[0.07, 0.11, 0.9, 10]} />
            <meshToonMaterial color="#b08a3e" gradientMap={toon} />
          </mesh>
          <mesh position={[0, 0.0, 0]}>
            <cylinderGeometry args={[0.012, 0.012, 0.25 + 30 * Math.min(1, pull * 2), 4]} />
            <meshToonMaterial color="#b49a6a" gradientMap={toon} />
          </mesh>
        </group>
        {/* Hooks and tongs from above */}
        {[-1, 1].map((s) => (
          <group key={s} position={[gunPos[0] + s * (0.12 + 0.2 * tongsOpen), gunPos[1] + 1.2, gunPos[2]]} rotation={[0, 0, s * (0.12 + 0.25 * tongsOpen)]}>
            <mesh>
              <cylinderGeometry args={[0.02, 0.02, 2.2, 5]} />
              <meshToonMaterial color="#2a2522" gradientMap={toon} />
            </mesh>
            <mesh position={[-s * 0.05, -1.12, 0]} rotation={[0, 0, s * 1.2]}>
              <torusGeometry args={[0.08, 0.018, 5, 10, Math.PI]} />
              <meshToonMaterial color="#2a2522" gradientMap={toon} />
            </mesh>
          </group>
        ))}
      </Deep>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 30%, rgba(0,0,0,0.65) 100%)" }} />
      <Silt f={f + 500} amount={0.6} />
      <DataBox from={local(88, "S122:freezing") - 8} rows={[{ label: "WATER", value: "≈ 39 °F (4 °C)" }, { label: "LIGHT", value: "NONE" }]} />
    </AbsoluteFill>
  );
};

/** Shot 89: counter: more than fifty guns recovered. */
export const Shot89: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.round(interpolate(f, [4, local(89, "S123:fifty") + 4], [0, 50], { ...clamp, easing: Easing.out(Easing.quad) }));
  const plus = f > local(89, "S123:fifty") + 6;
  return (
    <GridBackground>
      <Centered style={{ paddingBottom: 90 }}>
        <ParchmentCard style={{ textAlign: "center", padding: "30px 90px 40px" }}>
          <div style={{ fontFamily: fonts.mono, fontSize: 40, letterSpacing: 8, opacity: 0.7 }}>GUNS RECOVERED</div>
          <div style={{ fontFamily: fonts.mono, fontSize: 200, fontWeight: 600, lineHeight: 1.05 }}>
            {n}
            <span style={{ opacity: plus ? 1 : 0, color: colors.redBright }}>+</span>
          </div>
        </ParchmentCard>
      </Centered>
    </GridBackground>
  );
};

const Missing: React.FC<{ text: string; at: number }> = ({ text, at }) => {
  const f = useCurrentFrame();
  const p = useEnter(at - 4, 14, 12);
  const strike = ramp(f, at + 6, at + 16);
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 34, opacity: p, translate: `${interpolate(p, [0, 1], [-40, 0])}px 0px` }}>
      <div style={{ position: "relative", fontFamily: fonts.mono, fontSize: 84, fontWeight: 600, color: colors.white }}>
        {text}
        <div style={{ position: "absolute", left: -10, top: "52%", height: 9, width: `calc(${strike * 100}% + 20px)`, background: colors.redBright }} />
      </div>
      <div style={{ fontFamily: fonts.sans, fontSize: 80, fontWeight: 700, color: colors.redBright, opacity: strike }}>✗</div>
    </div>
  );
};

/** Shot 90: no lights, no air supply, no dry suit. */
export const Shot90: React.FC = () => (
  <GridBackground>
    <Centered style={{ paddingBottom: 100 }}>
      <div style={{ display: "flex", flexDirection: "column", gap: 34 }}>
        <Missing text="LIGHTS" at={local(90, "S124:lights")} />
        <Missing text="AIR SUPPLY" at={local(90, "S125:air")} />
        <Missing text="DRY SUIT" at={local(90, "S126:dry")} />
      </div>
    </Centered>
  </GridBackground>
);

/** Shot 91: hero shot of the bell. */
export const Shot91: React.FC = () => {
  const f = useCurrentFrame();
  const ang = 0.6 + f * 0.008;
  const cam: CameraSpec = { position: [Math.cos(ang) * 7.4, 1.0, Math.sin(ang) * 7.4], target: [0, 1.5, 0], fov: 40 };
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky={STUDIO_SKY} fog="#0b1329" studio>
        <spotLight position={[3, 8, 4]} angle={0.5} penumbra={0.6} intensity={70} color="#ffe2a8" />
        <group position={[0, 0.2 + Math.sin(f / 20) * 0.04, 0]}>
          <DivingBell />
        </group>
      </Scene3D>
      <AbsoluteFill style={{ alignItems: "center", top: 120 }}>
        <div style={{ height: "fit-content" }}>
          <ParchmentCard from={local(91, "S127:best") - 6} style={{ fontSize: 54, fontWeight: 700, letterSpacing: 4, padding: "12px 40px" }}>
            BEST ENGINEERING IN THE STORY
          </ParchmentCard>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Shot 92: time-lapse: silt settles over the wreck while the years run. */
export const Shot92: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(92);
  const t = (f + shot.from) / 30;
  const p = ramp(f, 6, shot.durationInFrames - 10, Easing.inOut(Easing.sin));
  const year = Math.round(1665 + (1956 - 1665) * p);
  const ang = 2.5 + f * 0.004;
  const cam: CameraSpec = { position: [Math.cos(ang) * 14, SEABED + 3.2, Math.sin(ang) * 14], target: [-0.5, SEABED + 2.0, 0], fov: 42 };
  const toon = toonGradient();
  return (
    <AbsoluteFill>
      <Deep cam={cam}>
        <Wreck t={t} />
        {/* Mud and silt building up around the hull */}
        <mesh position={[0, SEABED + 0.05 + p * 0.9, 0]} scale={[1, 1, 1]}>
          <cylinderGeometry args={[9, 11, 0.1 + p * 1.8, 24]} />
          <meshToonMaterial color="#4a4636" gradientMap={toon} transparent opacity={0.92} />
        </mesh>
      </Deep>
      <AbsoluteFill style={{ background: `rgba(8,20,18,${0.35 * p})` }} />
      <Silt f={f * 6} amount={1.2} />
      <DataBox rows={[{ label: "YEAR", value: String(year) }]} from={-30} />
    </AbsoluteFill>
  );
};

/** Shot 93: 1956: from a boat, Anders Franzén's core sampler drops on a line and strikes black oak. */
export const Shot93: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(93);
  const t = (f + shot.from) / 30;
  const toon = toonGradient();
  const boat: V3 = [3.0, 0, 3.2];
  const deckY = WRECK_Y + railAt(1.5) - 0.3;
  const hitAt = local(93, "S129:found") + 2;
  const drop = ramp(f, local(93, "S129:anders") - 30, hitAt, Easing.in(Easing.quad));
  const tipY = interpolate(drop, [0, 1], [-0.4, deckY + 0.05]);
  const tip: V3 = [interpolate(drop, [0, 1], [boat[0], 1.5]), tipY, interpolate(drop, [0, 1], [boat[2], 0.3])];
  const hit = f >= hitAt;
  const cam: CameraSpec = { position: [11, -2.8, 15], target: [1.8, -2.6, 1], fov: 44 };
  const boatS = toScreen(cam, [boat[0], 0.3, boat[2]]);
  const tipS = toScreen(cam, tip);
  return (
    <AbsoluteFill>
      <Deep cam={cam}>
        <group position={[0, SEABED + 0.9, 0]}>
          <mesh>
            <cylinderGeometry args={[9, 11, 1.8, 24]} />
            <meshToonMaterial color="#4a4636" gradientMap={toon} />
          </mesh>
        </group>
        <Wreck t={t} />
        {/* The boat on the surface */}
        <group position={[boat[0], 0.1, boat[2]]} rotation={[0, 0.5, 0]}>
          <mesh>
            <boxGeometry args={[2.0, 0.35, 0.8]} />
            <meshToonMaterial color="#6b5a45" gradientMap={toon} />
          </mesh>
          <mesh position={[0, 0.5, 0]}>
            <cylinderGeometry args={[0.03, 0.03, 1.2, 5]} />
            <meshToonMaterial color="#d8d2c0" gradientMap={toon} />
          </mesh>
        </group>
        {/* The line and the sampler */}
        <Rope a={[boat[0], 0.1, boat[2]]} b={[tip[0], tip[1] + 0.5, tip[2]]} r={0.015} color="#e8e0c8" />
        <mesh position={[tip[0], tip[1] + 0.25, tip[2]]}>
          <cylinderGeometry args={[0.07, 0.05, 0.5, 8]} />
          <meshToonMaterial color="#9aa1a4" gradientMap={toon} />
        </mesh>
      </Deep>
      {hit ? (
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          {Array.from({ length: 8 }, (_, i) => {
            const a = (i / 8) * Math.PI * 2;
            const r = 20 + (f - hitAt) * 2.5;
            return <line key={i} x1={tipS[0] + Math.cos(a) * r * 0.5} y1={tipS[1] + Math.sin(a) * r * 0.5} x2={tipS[0] + Math.cos(a) * r} y2={tipS[1] + Math.sin(a) * r} stroke="#f2e6c8" strokeWidth={4} opacity={Math.max(0, 1 - (f - hitAt) / 18)} />;
          })}
        </svg>
      ) : null}
      <Silt f={f + 700} amount={0.6} />
      <DateBox text="1956" from={local(93, "S129:1956") - 4} />
      <Label text="ANDERS FRANZÉN" sub="amateur researcher" x={boatS[0] - 640} y={boatS[1] - 40} pinX={boatS[0]} pinY={boatS[1]} from={local(93, "S129:anders") - 4} fontSize={44} />
      <Label text="BLACK OAK" x={tipS[0] + 260} y={tipS[1] + 120} pinX={tipS[0]} pinY={tipS[1]} from={hitAt + 6} fontSize={46} />
    </AbsoluteFill>
  );
};

/** Shot 94: the Baltic: cold and low in salt. */
export const Shot94: React.FC = () => {
  const f = useCurrentFrame();
  const shade = ramp(f, local(94, "S130:low-salt") - 10, local(94, "S130:low-salt") + 20);
  const sto = PLACES.stockholm;
  const ocean = project(10.2, 57.9);
  return (
    <AbsoluteFill>
      <BalticMap view={{ cx: 1000, cy: 560, scale: 1.0 }}>
        {/* Salt gradient over the sea: salty out west, fresh-ish in the Baltic */}
        <defs>
          <linearGradient id="salt" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor="#1d4f91" stopOpacity={0.55} />
            <stop offset="0.3" stopColor="#3d7fa3" stopOpacity={0.3} />
            <stop offset="0.55" stopColor="#bfe3e0" stopOpacity={0.2} />
            <stop offset="1" stopColor="#e9f6f1" stopOpacity={0.25} />
          </linearGradient>
        </defs>
        <rect x={0} y={0} width={1920} height={1080} fill="url(#salt)" opacity={0.6 * shade} style={{ mixBlendMode: "multiply" }} />
        <circle cx={sto[0]} cy={sto[1]} r={10} fill={colors.redBright} stroke={colors.white} strokeWidth={3} />
      </BalticMap>
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: shade }}>
        <text x={ocean[0]} y={ocean[1]} fontFamily={fonts.mono} fontSize={30} fontWeight={600} fill="#0b2a52" textAnchor="middle">
          OCEAN ≈ 3.5% SALT
        </text>
      </svg>
      <div style={{ position: "absolute", left: sto[0] + 260, top: sto[1] - 330 }}>
        <ParchmentCard from={local(94, "S130:low-salt") - 2} style={{ fontSize: 50, fontWeight: 700, letterSpacing: 3, padding: "10px 30px", width: "fit-content" }}>
          LOW SALT · COLD
          <div style={{ fontFamily: fonts.mono, fontSize: 28, fontWeight: 500, letterSpacing: 1, marginTop: 4 }}>STOCKHOLM ≈ 0.6% SALT</div>
        </ParchmentCard>
      </div>
    </AbsoluteFill>
  );
};

/** A stylized shipworm: a long pale body with a small shell at the head. */
const Shipworm: React.FC<{ f: number }> = ({ f }) => {
  const pts = Array.from({ length: 16 }, (_, i) => {
    const x = -300 + i * 38;
    const y = Math.sin(i * 0.55 + f / 10) * 26;
    return [x, y];
  });
  const d = pts.map((p, i) => `${i ? "L" : "M"} ${p[0]} ${p[1]}`).join(" ");
  const head = pts[pts.length - 1];
  return (
    <g>
      <path d={d} fill="none" stroke={colors.ink} strokeWidth={58} strokeLinecap="round" strokeLinejoin="round" />
      <path d={d} fill="none" stroke="#e9d9c2" strokeWidth={48} strokeLinecap="round" strokeLinejoin="round" />
      {pts.slice(1, -2).map((p, i) => (
        <line key={i} x1={p[0]} y1={p[1] - 22} x2={p[0]} y2={p[1] + 22} stroke="#c9b394" strokeWidth={3} />
      ))}
      <g transform={`translate(${head[0] + 18} ${head[1]})`}>
        <path d="M -10 -34 C 30 -40 52 -14 52 0 C 52 14 30 40 -10 34 C 6 18 6 -18 -10 -34 Z" fill="#cfc3a6" stroke={colors.ink} strokeWidth={5} />
        <path d="M 4 -26 C 22 -20 34 -8 36 0 M 4 26 C 22 20 34 8 36 0" fill="none" stroke={colors.ink} strokeWidth={3} />
      </g>
    </g>
  );
};

/** Shot 95: the shipworm can't survive in the Baltic. */
export const Shot95: React.FC = () => {
  const f = useCurrentFrame();
  const p = useEnter(0, 200, 16);
  const no = ramp(f, local(95, "S131:can't") - 4, local(95, "S131:can't") + 8);
  return (
    <GridBackground>
      <Centered style={{ paddingBottom: 140 }}>
        <svg width={900} height={520} viewBox="-450 -260 900 520" style={{ opacity: p }}>
          <Shipworm f={f} />
          <circle r={230} fill="none" stroke={colors.redBright} strokeWidth={26} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - no} />
          <line x1={-163} y1={163} x2={163} y2={-163} stroke={colors.redBright} strokeWidth={26} strokeLinecap="round" opacity={no > 0.6 ? 1 : 0} />
        </svg>
      </Centered>
      <AbsoluteFill style={{ alignItems: "center", top: 690 }}>
        <div style={{ height: "fit-content", textAlign: "center" }}>
          <ParchmentCard from={local(95, "S131:shipworm") - 2} style={{ fontSize: 46, fontWeight: 700, letterSpacing: 3, padding: "10px 34px" }}>
            SHIPWORM: <span style={{ color: no > 0.5 ? colors.redBright : colors.ink }}>CAN'T SURVIVE HERE</span>
          </ParchmentCard>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Shot 96: the wreck, nearly whole, lit softly. */
export const Shot96: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(96);
  const t = (f + shot.from) / 30;
  const cam: CameraSpec = { position: [8 - f * 0.02, SEABED + 2.6, 11], target: [-0.5, SEABED + 2.4, 0], fov: 42 };
  return (
    <AbsoluteFill>
      <Deep cam={cam}>
        <spotLight position={[2, 4, 8]} angle={0.7} penumbra={0.8} intensity={40} color="#ffe2b0" />
        <Wreck t={t} />
      </Deep>
      <Silt f={f + 800} amount={0.6} />
      <AbsoluteFill style={{ alignItems: "center", top: 110 }}>
        <div style={{ height: "fit-content" }}>
          <ParchmentCard from={local(96, "S132:almost") - 4} style={{ fontSize: 60, fontWeight: 700, letterSpacing: 5, padding: "12px 44px" }}>
            ALMOST INTACT
          </ParchmentCard>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Pontoons on the surface with lifting cables down to the hull. */
const LiftRig: React.FC<{ shipY: number; far?: boolean }> = ({ shipY, far = false }) => {
  const toon = toonGradient();
  const cables = [-3.2, -1.2, 0.8, 2.8];
  return (
    <group>
      {(far ? [-1] : [-1, 1]).map((s) => (
        <mesh key={s} position={[0, 0.05, s * 3.2]} rotation={[0, 0, Math.PI / 2]}>
          <cylinderGeometry args={[0.6, 0.6, 12, 16]} />
          <meshToonMaterial color="#5a5f62" gradientMap={toon} />
        </mesh>
      ))}
      {cables.flatMap((x) =>
        (far ? [-1] : [-1, 1]).map((s) => <Rope key={`${x}${s}`} a={[x, shipY + 0.3, s * 1.5]} b={[x, 0, s * 3.0]} r={0.03} color="#2a2a28" />),
      )}
    </group>
  );
};

/** Shot 97: 1961: cables and pontoons lift her off the seabed. */
export const Shot97: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(97);
  const t = (f + shot.from) / 30;
  const shipY = WRECK_Y + 0.6 * ramp(f, 10, shot.durationInFrames + 30, Easing.in(Easing.quad));
  const cam: CameraSpec = { position: [12, -2.6, 14], target: [0, -3.0, 0], fov: 46 };
  return (
    <AbsoluteFill>
      <Deep cam={cam}>
        <group position={[0, SEABED + 0.6, 0]}>
          <mesh>
            <cylinderGeometry args={[9, 11, 1.2, 24]} />
            <meshToonMaterial color="#4a4636" gradientMap={toonGradient()} />
          </mesh>
        </group>
        <Wreck y={shipY} t={t} />
        <LiftRig shipY={shipY} />
      </Deep>
      <Silt f={f + 900} amount={0.9} />
      <DateBox text="24 APRIL 1961" from={local(97, "S133:1961") - 4} />
    </AbsoluteFill>
  );
};

/** Shot 98: she rises through green water toward the light. */
export const Shot98: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(98);
  const t = (f + shot.from) / 30;
  const shipY = interpolate(f, [0, shot.durationInFrames], [-5.2, -2.4], { ...clamp, easing: Easing.inOut(Easing.sin) });
  const cam: CameraSpec = { position: [7, shipY - 3.5, 9], target: [-0.5, shipY + 2.5, 0], fov: 46 };
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky={RISE_SKY} fog="#2a6a66" studio>
        <Surface opacity={0.7} />
        <spotLight position={[0, 20, 0]} angle={0.6} penumbra={0.9} intensity={80} color="#e8fff4" />
        <Wreck y={shipY} t={t} />
      </Scene3D>
      {/* Light shafts from the surface */}
      <svg width={1920} height={1080} style={{ position: "absolute", mixBlendMode: "screen" }}>
        {Array.from({ length: 7 }, (_, i) => {
          const x = 200 + i * 260 + Math.sin(f / 40 + i) * 30;
          return <path key={i} d={`M ${x} -20 L ${x + 90} -20 L ${x + 260} 1100 L ${x + 40} 1100 Z`} fill="#d9fff0" opacity={0.06 + 0.03 * Math.sin(f / 25 + i * 2)} />;
        })}
      </svg>
      <Silt f={f + 1100} amount={0.6} />
      <AbsoluteFill style={{ alignItems: "center", top: 110 }}>
        <div style={{ height: "fit-content" }}>
          <ParchmentCard from={local(98, "S134:three") - 6} style={{ fontSize: 58, fontWeight: 700, letterSpacing: 4, padding: "12px 44px" }}>
            332 YEARS UNDERWATER
          </ParchmentCard>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** An archival photo, full frame, with a slow Ken Burns move, a vignette and a credit line. */
export const ArchivePhoto: React.FC<{
  src: string;
  f: number;
  dur: number;
  zoom: [number, number];
  pan: [[number, number], [number, number]];
  credit: string;
  tag?: string;
}> = ({ src, f, dur, zoom, pan, credit, tag }) => {
  const k = interpolate(f, [0, dur], [0, 1], clamp);
  const z = zoom[0] + (zoom[1] - zoom[0]) * k;
  const x = pan[0][0] + (pan[1][0] - pan[0][0]) * k;
  const y = pan[0][1] + (pan[1][1] - pan[0][1]) * k;
  // Driven by the photo's own frame (not the shot's), so a photo carried over a cut doesn't re-animate its tag
  const tagIn = ramp(f, 8, 22, Easing.out(Easing.cubic));
  return (
    <AbsoluteFill style={{ background: "#0b0d12", overflow: "hidden" }}>
      <Img
        src={staticFile(src)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          scale: String(z),
          translate: `${x}% ${y}%`,
          filter: "saturate(0.8) contrast(1.06) sepia(0.12)",
        }}
      />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.6) 100%)" }} />
      {tag ? (
        <div
          style={{
            position: "absolute",
            top: 80,
            left: 80,
            opacity: tagIn,
            translate: `0px ${interpolate(tagIn, [0, 1], [-16, 0])}px`,
            background: colors.parchment,
            color: colors.ink,
            fontFamily: fonts.mono,
            fontWeight: 600,
            fontSize: 40,
            letterSpacing: 3,
            padding: "12px 26px",
            boxShadow: "0 8px 24px rgba(0,0,0,0.45)",
          }}
        >
          {tag}
        </div>
      ) : null}
      <div
        style={{
          position: "absolute",
          right: 40,
          bottom: 34,
          fontFamily: fonts.mono,
          fontSize: 22,
          letterSpacing: 2,
          color: "rgba(255,255,255,0.82)",
          textShadow: "0 1px 4px rgba(0,0,0,0.9)",
        }}
      >
        {credit}
      </div>
    </AbsoluteFill>
  );
};

/** Photo sequence at the end of shot 99: the real thing, 24 April 1961. */
const PHOTO_A = 40; // start of the crossfade to the 9:03 photo
const PHOTO_B = 88; // start of the crossfade to the pontoon photo
const PHOTO_C = 136; // start of the crossfade to the 14 May photo (runs on into shot 100)
const XF = 12;
const AFLOAT_LEN = 64; // frames of the 14 May photo's move, shared across the cut
/** Shot 100: the modern exterior photo dissolves into the 3D interior over these local frames. */
const MUSEUM_EXT: [number, number] = [local(100, "S135:complete") - 16, local(100, "S135:complete") - 2];
/** Shot 100 dissolves from the 1961 photo to the museum exterior over these local frames. */
const AFLOAT_OUT: [number, number] = [20, 34];

const AfloatPhoto: React.FC<{ f: number }> = ({ f }) => (
  <ArchivePhoto
    src="vasa/photos/vasa-1961-afloat.jpg"
    f={f}
    dur={AFLOAT_LEN}
    zoom={[1.05, 1.13]}
    pan={[[2, -2], [0, -4.5]]}
    tag="14 MAY 1961"
    credit="PHOTO: PRESSENS BILD, 14 MAY 1961 · PUBLIC DOMAIN"
  />
);

/** Shot 99 (music only): she breaks the surface, water streaming off her sides; then the real 1961 photos. */
export const Shot99: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(99);
  const t = (f + shot.from) / 30;
  const rise = ramp(f, 0, 44, Easing.out(Easing.cubic));
  const shipY = interpolate(rise, [0, 1], [-2.9, -0.7]);
  const cam: CameraSpec = { position: [9 - f * 0.015, 1.0, 13], target: [-0.5, 0.9, 0], fov: 42 };
  const stream = 1 - ramp(f, 24, 50);
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky="linear-gradient(180deg, #7d93a8 0%, #b9c3c6 45%, #d9cdb3 70%, #e4d6b8 100%)" fog="#cfc8b4">
        <Water t={t} amp={0.4} color="#3f5f66" />
        <Harbor />
        <CutShip y={shipY} cut={3.8} t={t * 2} guns={false} outline />
        <LiftRig shipY={shipY} far />
      </Scene3D>
      {/* Water streaming off the hull */}
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {Array.from({ length: 22 }, (_, i) => {
          const x = -5.2 + i * 0.5;
          const top = toScreen(cam, [x, shipY + railAt(x) - 0.1, hullHalfWidth(x, 0.6) + 0.05]);
          const bot = toScreen(cam, [x, 0.05, hullHalfWidth(x, 0) + 0.05]);
          if (bot[1] <= top[1]) return null;
          const off = ((f * 6 + rand(i) * 80) % 40) - 20;
          return (
            <line
              key={i}
              x1={top[0]}
              y1={top[1] + off}
              x2={bot[0]}
              y2={bot[1]}
              stroke="#e8f4f4"
              strokeWidth={1.5 + rand(i + 3) * 2}
              strokeDasharray="10 26"
              strokeDashoffset={-f * 8}
              opacity={0.45 * stream}
            />
          );
        })}
      </svg>
      {f >= PHOTO_A ? (
        <AbsoluteFill style={{ opacity: ramp(f, PHOTO_A, PHOTO_A + XF, Easing.inOut(Easing.sin)) }}>
          <ArchivePhoto
            src="vasa/photos/vasa-1961-0903.jpg"
            f={f - PHOTO_A}
            dur={PHOTO_B + XF - PHOTO_A}
            zoom={[1.04, 1.14]}
            pan={[[1.5, 0.5], [3, -1]]}
            tag="24 APRIL 1961 · 9:03 AM"
            credit="PHOTO: VASAMUSEET, 1961 · PUBLIC DOMAIN"
          />
        </AbsoluteFill>
      ) : null}
      {f >= PHOTO_B ? (
        <AbsoluteFill style={{ opacity: ramp(f, PHOTO_B, PHOTO_B + XF, Easing.inOut(Easing.sin)) }}>
          <ArchivePhoto
            src="vasa/photos/vasa-1961-pontoons.jpg"
            f={f - PHOTO_B}
            dur={PHOTO_C + XF - PHOTO_B}
            zoom={[1.02, 1.1]}
            pan={[[0, 3], [0, -1.5]]}
            credit="PHOTO: VASAMUSEET, 24 APRIL 1961 · PUBLIC DOMAIN"
          />
        </AbsoluteFill>
      ) : null}
      {f >= PHOTO_C ? (
        <AbsoluteFill style={{ opacity: ramp(f, PHOTO_C, PHOTO_C + XF, Easing.inOut(Easing.sin)) }}>
          <AfloatPhoto f={f - PHOTO_C} />
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** The museum hall: the ship on her cradle in a dark hall, warm light. */
export const Museum: React.FC<{ cam: CameraSpec; t: number; dim?: number }> = ({ cam, t, dim = 1 }) => {
  const toon = toonGradient();
  return (
    <Scene3D camera={cam} sky="linear-gradient(180deg, #120d0a 0%, #1d1510 60%, #2a1d14 100%)" fog="#1a120d" studio>
      <spotLight position={[6, 14, 8]} angle={0.55} penumbra={0.8} intensity={140 * dim} color="#ffcf8a" />
      <spotLight position={[-8, 12, -6]} angle={0.6} penumbra={0.8} intensity={70 * dim} color="#ffb86b" />
      <mesh position={[0, -1.6, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[80, 80]} />
        <meshToonMaterial color="#2b2018" gradientMap={toon} />
      </mesh>
      {[-4, -1.5, 1, 3.5].map((x) => (
        <mesh key={x} position={[x, -1.2, 0]}>
          <boxGeometry args={[0.3, 0.8, 3.2]} />
          <meshToonMaterial color="#3a3a3a" gradientMap={toon} />
        </mesh>
      ))}
      {[3, 5.5].map((y) => (
        <mesh key={y} position={[0, y, -5]}>
          <boxGeometry args={[30, 0.08, 0.08]} />
          <meshBasicMaterial color="#6b4c2f" />
        </mesh>
      ))}
      <group position={[0, -0.2, 0]}>
        <Ship sailsSet={0} wave={t} outline={false} />
      </group>
    </Scene3D>
  );
};

/** Shot 100: the museum: the ship in a dark hall, warm light. */
export const Shot100: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(100);
  const t = (f + shot.from) / 30;
  const k = ramp(f, 0, shot.durationInFrames, Easing.inOut(Easing.sin));
  const cam: CameraSpec = { position: mix3(k, [15, 4.5, 15], [10, 3.4, 11]), target: [-0.5, 3.4, 0], fov: 42 };
  return (
    <AbsoluteFill>
      <Museum cam={cam} t={t} />
      {/* Today, from outside: the museum seen from the water, dissolving inside on "the most complete…" */}
      {f < MUSEUM_EXT[1] ? (
        <AbsoluteFill style={{ opacity: 1 - ramp(f, MUSEUM_EXT[0], MUSEUM_EXT[1], Easing.inOut(Easing.sin)) }}>
          <ArchivePhoto
            src="vasa/photos/vasa-museum-exterior.jpg"
            f={f - AFLOAT_OUT[0]}
            dur={MUSEUM_EXT[1] - AFLOAT_OUT[0]}
            zoom={[1.02, 1.1]}
            pan={[[0, -1], [0, 2.5]]}
            credit="PHOTO: HANAY, 2017 · CC BY-SA 3.0"
          />
        </AbsoluteFill>
      ) : null}
      {/* 1961 → today: the 14 May photo carries over the cut and dissolves into the museum on "Today she sits…" */}
      {f < AFLOAT_OUT[1] ? (
        <AbsoluteFill style={{ opacity: 1 - ramp(f, AFLOAT_OUT[0], AFLOAT_OUT[1], Easing.inOut(Easing.sin)) }}>
          <AfloatPhoto f={f + shotByNumber(99).durationInFrames - PHOTO_C} />
        </AbsoluteFill>
      ) : null}
      <DateBox text="VASA MUSEUM · STOCKHOLM" from={local(100, "S135:museum") - 6} />
      <DataBox
        from={local(100, "S135:complete") - 4}
        rows={[
          { label: "MOST COMPLETE", value: "17TH-C. SHIP" },
          { label: "WOOD", value: f > local(100, "S136:original") - 4 ? "MOSTLY ORIGINAL" : " " },
        ]}
      />
    </AbsoluteFill>
  );
};

/** Shot 101: biggest failure → among the most-visited museums. */
export const Shot101: React.FC = () => {
  const f = useCurrentFrame();
  const a = useEnter(local(101, "S137:failure") - 6, 200, 16);
  const b = useEnter(local(101, "S137:visited") - 6, 200, 16);
  const arrow = ramp(f, local(101, "S137:became") - 4, local(101, "S137:visited"));
  return (
    <GridBackground>
      <Centered style={{ paddingBottom: 100, flexDirection: "row", gap: 50 }}>
        <div style={{ opacity: a, translate: `${interpolate(a, [0, 1], [-60, 0])}px 0px`, rotate: "-2deg" }}>
          <ParchmentCard style={{ textAlign: "center", width: 560, padding: "30px 30px" }}>
            <div style={{ fontFamily: fonts.mono, fontSize: 28, letterSpacing: 5, opacity: 0.7 }}>1628</div>
            <div style={{ fontSize: 60, fontWeight: 700, lineHeight: 1.1, color: colors.red }}>BIGGEST NAVAL FAILURE</div>
          </ParchmentCard>
        </div>
        <svg width={200} height={80}>
          <line x1={10} y1={40} x2={10 + 160 * arrow} y2={40} stroke={colors.gold} strokeWidth={10} />
          {arrow > 0.9 ? <path d="M 160 14 L 194 40 L 160 66 Z" fill={colors.gold} /> : null}
        </svg>
        <div style={{ opacity: b, translate: `${interpolate(b, [0, 1], [60, 0])}px 0px`, rotate: "2deg" }}>
          <ParchmentCard style={{ textAlign: "center", width: 560, padding: "30px 30px" }}>
            <div style={{ fontFamily: fonts.mono, fontSize: 28, letterSpacing: 5, opacity: 0.7 }}>TODAY</div>
            <div style={{ fontSize: 60, fontWeight: 700, lineHeight: 1.1, color: GREEN }}>AMONG ITS MOST-VISITED MUSEUMS</div>
          </ParchmentCard>
        </div>
      </Centered>
    </GridBackground>
  );
};

/** Shot 102: a better recovery plan than most projects get. */
export const Shot102: React.FC = () => {
  const f = useCurrentFrame();
  const card = useEnter(0, 200, 14);
  const at = local(102, "S138:recovery");
  const check = useEnter(local(102, "S138:plan"), 12, 12);
  return (
    <GridBackground>
      <Centered style={{ paddingBottom: 100 }}>
        <div style={{ position: "relative", opacity: card }}>
          <ParchmentCard style={{ fontSize: 96, fontWeight: 700, letterSpacing: 6, padding: "30px 80px", display: "flex", alignItems: "center", gap: 40 }}>
            <span style={{ opacity: interpolate(f, [at - 6, at + 4], [0.25, 1], clamp) }}>RECOVERY PLAN</span>
            <span style={{ fontFamily: fonts.sans, color: GREEN, fontSize: 120, opacity: check, scale: String(interpolate(check, [0, 1], [2.4, 1])), display: "inline-block" }}>✓</span>
          </ParchmentCard>
          <div style={{ position: "absolute", right: -40, bottom: -70 }}>
            <Stamp text="BETTER THAN MOST" from={local(102, "S138:projects") - 2} size={44} rotate={-8} style={{ borderColor: GREEN, color: GREEN }} />
          </div>
        </div>
      </Centered>
    </GridBackground>
  );
};
