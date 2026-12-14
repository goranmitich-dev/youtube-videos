import { Line, Outlines } from "@react-three/drei";
import React, { useMemo } from "react";
import { useCurrentFrame } from "remotion";
import * as THREE from "three";
import { rand, toonGradient } from "../../gimli/three/toon";
import { CameraSpec, Scene3D, toScreen } from "../../gimli/three/World";
import { camAt } from "../../hyatt/three/AtriumScene";
import { Building, City, Mood, moodOf } from "../../aiteam/three/City";
import { LAB, LabKey, LABS } from "../theme";

/*
 * The region: the low-poly toon city (AI-team video) with its links off (the rooftop chips read
 * as air-conditioner units), three data-center campuses in the lab colors behind it, two power
 * plants, and transmission lines on towers. Ground at y = 0; the city spans about ±50 m.
 */

export type V3 = [number, number, number];
const OUT = "#10131c";

const useToon = (color: string, extra: Partial<THREE.MeshToonMaterialParameters> = {}) => {
  const g = toonGradient();
  return useMemo(() => new THREE.MeshToonMaterial({ color, gradientMap: g, ...extra }), [color, g]); // eslint-disable-line react-hooks/exhaustive-deps
};

export const CAMPUS: Record<LabKey, V3> = { A: [-78, 0, -62], B: [0, 0, -92], C: [78, 0, -62] };
export const PLANTS: V3[] = [
  [-96, 0, 22],
  [96, 0, 18],
];
/** City edge points where lines come in. */
const CITY_IN: Record<string, V3> = { A: [-48, 0, -40], B: [0, 0, -52], C: [48, 0, -40], P0: [-52, 0, 18], P1: [52, 0, 14] };

export type CampusState = {
  /** Size multiplier (expansion over the quarters). */
  grow?: number;
  /** Grid connection lit (power flowing in from the grid), 0–1. */
  grid?: number;
  /** On its own generators, 0–1 (generator yard glows). */
  backup?: number;
  /** Building lights, 0–1. */
  lit?: number;
  /** Shown at all (0–1, rises from the ground). */
  show?: number;
};

/** A data-center campus: long low halls with roof units, a colored band, a generator yard. */
const Campus: React.FC<{ lab: LabKey; s: CampusState; t: number }> = ({ lab, s, t }) => {
  const hall = useToon("#c9ced8");
  const dark = useToon("#8d94a1");
  const gen = useToon("#59606e");
  const genOn = useMemo(() => new THREE.MeshToonMaterial({ color: "#59606e", gradientMap: toonGradient(), emissive: new THREE.Color("#ff9a2e"), emissiveIntensity: 0 }), []);
  const puff = useMemo(() => new THREE.MeshToonMaterial({ color: "#9aa0aa", gradientMap: toonGradient(), transparent: true, opacity: 0 }), []);
  const band = useMemo(() => new THREE.MeshBasicMaterial({ color: LAB[lab] }), [lab]);
  const bandOff = useMemo(() => new THREE.MeshBasicMaterial({ color: new THREE.Color(LAB[lab]).multiplyScalar(0.25) }), [lab]);
  const glow = useMemo(() => new THREE.MeshBasicMaterial({ color: "#ffb347", transparent: true, opacity: 0, depthWrite: false }), []);
  const grow = s.grow ?? 1;
  const show = s.show ?? 1;
  const lit = s.lit ?? 1;
  const backup = s.backup ?? 0;
  glow.opacity = 0.18 * backup * (0.85 + 0.15 * Math.sin(t * 8));
  genOn.emissiveIntensity = 0.9 * backup;
  puff.opacity = 0.7 * backup;
  if (show <= 0.01) return null;
  const halls = Math.max(1, Math.round(2 * grow));
  const [x, , z] = CAMPUS[lab];
  return (
    <group position={[x, 0, z]} scale={[1.3, 1.3 * show, 1.3]}>
      {Array.from({ length: halls }, (_, i) => {
        const hx = (i - (halls - 1) / 2) * 16;
        return (
          <group key={i} position={[hx, 0, 0]}>
            <mesh material={hall} position={[0, 3.5, 0]}>
              <boxGeometry args={[13, 7, 30]} />
              <Outlines thickness={1.6} color={OUT} />
            </mesh>
            <mesh material={lit > 0.5 ? band : bandOff} position={[0, 5.4, 0]}>
              <boxGeometry args={[13.1, 0.9, 30.1]} />
            </mesh>
            {Array.from({ length: 6 }, (_, k) => (
              <mesh key={k} material={dark} position={[k % 2 ? 3 : -3, 7.5, -12 + k * 4.8]}>
                <boxGeometry args={[4, 1.0, 3]} />
              </mesh>
            ))}
          </group>
        );
      })}
      {/* generator yard */}
      <group position={[(halls * 16) / 2 + 6, 0, 8]}>
        {Array.from({ length: 6 }, (_, k) => (
          <group key={k} position={[(k % 2) * 4, 0, Math.floor(k / 2) * 5 - 5]}>
            <mesh material={backup > 0.02 ? genOn : gen} position={[0, 1.2, 0]}>
              <boxGeometry args={[3, 2.4, 4]} />
              <Outlines thickness={1.2} color={OUT} />
            </mesh>
            {backup > 0.02 ? (
              <mesh material={puff} position={[0, 3.2 + ((t * 1.5 + k * 0.37) % 1) * 3, 0]} scale={0.8 + ((t * 1.5 + k * 0.37) % 1)}>
                <icosahedronGeometry args={[1, 0]} />
              </mesh>
            ) : null}
          </group>
        ))}
        {backup > 0.02 ? (
          <mesh material={glow} position={[2, 1.5, 0]} scale={[1, 0.4, 1]}>
            <sphereGeometry args={[7, 14, 10]} />
          </mesh>
        ) : null}
      </group>
    </group>
  );
};

/** A power plant: two cooling towers and a turbine hall. on: 0–1 (steam and lights). */
const Plant: React.FC<{ p: V3; on: number; t: number }> = ({ p, on, t }) => {
  const tower = useToon("#b9bcc4");
  const hallM = useToon("#7c8290");
  const steam = useMemo(() => new THREE.MeshToonMaterial({ color: "#e8ecf2", gradientMap: toonGradient(), transparent: true, opacity: 0.8 }), []);
  steam.opacity = 0.75 * on;
  return (
    <group position={p}>
      {[-8, 8].map((dx) => (
        <group key={dx} position={[dx, 0, 0]}>
          <mesh material={tower} position={[0, 9, 0]}>
            <cylinderGeometry args={[4.2, 6, 18, 14, 1, true]} />
            <Outlines thickness={1.4} color={OUT} />
          </mesh>
          {on > 0.02
            ? [0, 1, 2].map((k) => {
                const u = (t * 0.25 + k / 3) % 1;
                return (
                  <mesh key={k} material={steam} position={[0, 19 + u * 10, 0]} scale={2.5 + u * 3}>
                    <icosahedronGeometry args={[1, 0]} />
                  </mesh>
                );
              })
            : null}
        </group>
      ))}
      <mesh material={hallM} position={[0, 3, 12]}>
        <boxGeometry args={[22, 6, 10]} />
        <Outlines thickness={1.4} color={OUT} />
      </mesh>
    </group>
  );
};

/** A lattice-ish transmission tower: two legs, a waist, a crossarm. */
const TowerMesh: React.FC<{ p: V3; rot: number; mat: THREE.Material }> = ({ p, rot, mat }) => (
  <group position={p} rotation={[0, rot, 0]}>
    {[-1, 1].map((s) => (
      <mesh key={s} material={mat} position={[s * 0.9, 5.5, 0]} rotation={[0, 0, -s * 0.12]}>
        <boxGeometry args={[0.3, 11, 0.3]} />
      </mesh>
    ))}
    <mesh material={mat} position={[0, 11.2, 0]}>
      <boxGeometry args={[6, 0.3, 0.3]} />
    </mesh>
    <mesh material={mat} position={[0, 6, 0]}>
      <boxGeometry args={[1.6, 0.25, 0.25]} />
    </mesh>
  </group>
);

const towersBetween = (a: V3, b: V3, n: number): V3[] => Array.from({ length: n + 1 }, (_, i) => [a[0] + ((b[0] - a[0]) * i) / n, 0, a[2] + ((b[2] - a[2]) * i) / n] as V3);

/** A power line: towers from a to b, wires sagging between tops. lit 0–1 (warm glow); flash: arc at the middle tower. */
const PowerLine: React.FC<{ a: V3; b: V3; lit: number; mat: THREE.Material; flash?: number; flow?: number; t: number }> = ({ a, b, lit, mat, flash = 0, flow = 0, t }) => {
  const n = Math.max(2, Math.round(Math.hypot(b[0] - a[0], b[2] - a[2]) / 14));
  const tw = towersBetween(a, b, n);
  const rot = Math.atan2(b[0] - a[0], b[2] - a[2]) + Math.PI / 2;
  const color = new THREE.Color("#30343f").lerp(new THREE.Color("#ffd27a"), lit);
  const flashMat = useMemo(() => new THREE.MeshBasicMaterial({ color: "#bfe4ff", transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending }), []);
  flashMat.opacity = flash;
  const wires = [-2.8, 2.8].map((o) => {
    const pts: V3[] = [];
    for (let i = 0; i < tw.length - 1; i++) {
      const p = tw[i];
      const q = tw[i + 1];
      for (let k = 0; k <= 8; k++) {
        const u = k / 8;
        const ox = Math.cos(rot) * o;
        const oz = -Math.sin(rot) * o;
        pts.push([p[0] + (q[0] - p[0]) * u + ox, 11.2 - 1.6 * Math.sin(Math.PI * u), p[2] + (q[2] - p[2]) * u + oz]);
      }
    }
    return pts;
  });
  const mid = tw[Math.floor(tw.length / 2)];
  // energy pulses along the line
  const pulses = flow > 0 && lit > 0.3 ? Array.from({ length: 4 }, (_, k) => (t * 0.35 + k / 4) % 1) : [];
  return (
    <group>
      {tw.map((p, i) => (
        <TowerMesh key={i} p={p} rot={rot} mat={mat} />
      ))}
      {wires.map((pts, i) => (
        <Line key={i} points={pts} color={color} lineWidth={1.4 + 1.6 * lit} transparent opacity={0.55 + 0.45 * lit} />
      ))}
      {pulses.map((u, k) => {
        const idx = Math.min(wires[0].length - 1, Math.floor(u * wires[0].length));
        return (
          <mesh key={k} position={wires[0][idx]}>
            <sphereGeometry args={[0.6, 8, 6]} />
            <meshBasicMaterial color="#fff0b0" />
          </mesh>
        );
      })}
      {flash > 0.01 ? (
        <mesh material={flashMat} position={[mid[0], 11, mid[2]]}>
          <icosahedronGeometry args={[1.8 + 0.6 * Math.sin(t * 40), 0]} />
        </mesh>
      ) : null}
    </group>
  );
};

export type RegionProps = {
  mood?: Mood;
  t: number;
  campus?: Partial<Record<LabKey, CampusState>>;
  /** City window light 0–1. */
  win?: number;
  /** Blackout sweep 0–1: districts go dark west to east. */
  dark?: number;
  /** Plants on (0–1). */
  plants?: [number, number];
  /** Line glow: campus lines follow each campus's grid value; plant lines follow the plants. */
  lineFlow?: number;
  /** Arc flash on the plant-0 line (the fault), 0–1. */
  fault?: number;
  /** Rooftop chips (AC units) color/glow. */
  units?: number;
  children?: React.ReactNode;
};

const darkOf = (b: Building, p: number) => {
  if (p <= 0) return 0;
  const k = (b.x + 55) / 110 + 0.15 * rand(b.i * 3 + 1);
  return Math.min(1, Math.max(0, (p * 1.3 - k) / 0.15));
};

export const Region: React.FC<RegionProps> = ({ mood = "dusk", t, campus = {}, win, dark = 0, plants = [1, 1], lineFlow = 0, fault = 0, units = 0, children }) => {
  const steel = useToon("#4a505e");
  const M = moodOf(mood);
  const w = win ?? M.win;
  return (
    <group>
      <City mood={mood} t={t} win={w} link={() => ({ mode: "off" })} chip={() => ({ color: "#ffd27a", glow: units })} dim={(b) => darkOf(b, dark)} />
      {LABS.map((l) => (
        <Campus key={l} lab={l} s={campus[l] ?? {}} t={t} />
      ))}
      {PLANTS.map((p, i) => (
        <Plant key={i} p={p} on={plants[i]} t={t} />
      ))}
      {LABS.map((l) => {
        const c = CAMPUS[l];
        const s = campus[l] ?? {};
        if ((s.show ?? 1) < 0.5) return null;
        return <PowerLine key={l} a={[c[0] + (l === "B" ? 0 : l === "A" ? 10 : -10), 0, c[2] + 18]} b={CITY_IN[l]} lit={s.grid ?? 1} mat={steel} flow={lineFlow} t={t} />;
      })}
      {PLANTS.map((p, i) => (
        <PowerLine key={`p${i}`} a={[p[0] + (i === 0 ? 14 : -14), 0, p[2]]} b={CITY_IN[`P${i}`]} lit={plants[i]} mat={steel} flow={lineFlow} t={t + i} flash={i === 0 ? fault : 0} />
      ))}
      {children}
    </group>
  );
};

/** Screen position of the fault (middle tower of the plant-0 line). */
export const FAULT_POINT: V3 = [(-82 + -52) / 2, 11, (22 + 18) / 2];

export type RegionShotProps = Omit<RegionProps, "t"> & {
  d: number;
  from: CameraSpec;
  to?: CameraSpec;
  f0?: number;
  /** Per-frame state. */
  at?: (f: number) => Partial<RegionProps>;
  overlay?: (cam: CameraSpec, f: number) => React.ReactNode;
};

export const RegionShot: React.FC<RegionShotProps> = ({ d, from, to = from, f0 = 0, at, overlay, mood = "dusk", ...props }) => {
  const f = useCurrentFrame() + f0;
  const cam = { ...camAt(from, to, d, f), far: 1200 };
  const M = moodOf(mood);
  const extra = at?.(f) ?? {};
  return (
    <>
      <Scene3D camera={cam} sky={M.sky} fog={M.fog} fogRange={[120, 420]} sun={M.sun}>
        <Region mood={mood} t={f / 30} {...props} {...extra} />
      </Scene3D>
      {overlay?.(cam, f)}
    </>
  );
};

export { toScreen };

const campusCam = (l: LabKey, dx = 0, back = 62, up = 30): CameraSpec => {
  const c = CAMPUS[l];
  return { position: [c[0] + dx, up, c[2] + back], target: [c[0], 4, c[2]], fov: 40 };
};

/** Camera presets. */
export const RCAM = {
  wide: { position: [0, 120, 170], target: [0, 0, -25], fov: 42 } as CameraSpec,
  wider: { position: [0, 170, 230], target: [0, 0, -30], fov: 42 } as CameraSpec,
  campuses: { position: [0, 70, 40], target: [0, 4, -75], fov: 46 } as CameraSpec,
  campus: campusCam,
  rooftops: { position: [22, 34, 38], target: [0, 18, 0], fov: 42 } as CameraSpec,
  fault: { position: [-40, 26, 64], target: [-67, 9, 20], fov: 40 } as CameraSpec,
  plants: { position: [-60, 40, 80], target: [-96, 10, 22], fov: 42 } as CameraSpec,
};
