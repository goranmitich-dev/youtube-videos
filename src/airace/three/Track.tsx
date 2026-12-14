import { Line, Outlines } from "@react-three/drei";
import React, { useMemo } from "react";
import { useCurrentFrame } from "remotion";
import * as THREE from "three";
import { toonGradient } from "../../gimli/three/toon";
import { CameraSpec, Scene3D } from "../../gimli/three/World";
import { camAt } from "../../hyatt/three/AtriumScene";
import { moodOf } from "../../aiteam/three/City";
import { LAB, LABS } from "../theme";

/*
 * The race: three low-poly toon cars (Lab A blue, Lab B amber, Lab C green) side by side on a
 * straight at dusk. The track scrolls under them (treadmill), so the cars stay near the origin.
 * Each car's brake is wired by a glowing cable to the next car's (A–B, B–C).
 * Units are meters; the track runs along x, cars face +x, lanes at z = -4, 0, 4.
 */

export type V3 = [number, number, number];
const OUT = "#10131c";
export const LANE: Record<string, number> = { A: -4.2, B: 0, C: 4.2 };

const useToon = (color: string, extra: Partial<THREE.MeshToonMaterialParameters> = {}) => {
  const g = toonGradient();
  return useMemo(() => new THREE.MeshToonMaterial({ color, gradientMap: g, ...extra }), [color, g]); // eslint-disable-line react-hooks/exhaustive-deps
};

export type CarState = { x?: number; brake?: number; lights?: number };

/** One car. Body in the lab color, dark cabin, four wheels, two brake lights at the rear. */
export const Car: React.FC<{ color: string; p: V3; brake: number; spin: number; lights?: number }> = ({ color, p, brake, spin, lights = 1 }) => {
  const body = useToon(color);
  const cabin = useToon("#1b2130");
  const tire = useToon("#15171d");
  const hub = useToon("#9aa3ad");
  const red = useMemo(() => new THREE.MeshBasicMaterial({ color: "#ff2a1f" }), []);
  const off = useMemo(() => new THREE.MeshBasicMaterial({ color: "#4a1010" }), []);
  const head = useMemo(() => new THREE.MeshBasicMaterial({ color: "#fff2c8" }), []);
  const glow = useMemo(() => new THREE.MeshBasicMaterial({ color: "#ff3b30", transparent: true, opacity: 0, depthWrite: false }), []);
  glow.opacity = 0.45 * brake;
  return (
    <group position={p}>
      <mesh material={body} position={[0, 0.75, 0]}>
        <boxGeometry args={[4.4, 0.8, 2.0]} />
        <Outlines thickness={1.6} color={OUT} />
      </mesh>
      <mesh material={body} position={[1.9, 0.62, 0]}>
        <boxGeometry args={[1.0, 0.5, 1.9]} />
      </mesh>
      <mesh material={cabin} position={[-0.3, 1.45, 0]}>
        <boxGeometry args={[1.9, 0.62, 1.7]} />
        <Outlines thickness={1.4} color={OUT} />
      </mesh>
      {/* rear wing */}
      <mesh material={body} position={[-2.0, 1.55, 0]}>
        <boxGeometry args={[0.5, 0.1, 2.1]} />
        <Outlines thickness={1.2} color={OUT} />
      </mesh>
      {[-0.7, 0.7].map((z) => (
        <mesh key={z} material={cabin} position={[-2.0, 1.3, z]}>
          <boxGeometry args={[0.12, 0.45, 0.12]} />
        </mesh>
      ))}
      {[
        [1.4, 1.05],
        [1.4, -1.05],
        [-1.4, 1.05],
        [-1.4, -1.05],
      ].map(([x, z], i) => (
        <group key={i} position={[x, 0.45, z]} rotation={[Math.PI / 2, 0, 0]}>
          <group rotation={[0, -spin, 0]}>
            <mesh material={tire}>
              <cylinderGeometry args={[0.45, 0.45, 0.4, 12]} />
              <Outlines thickness={1.2} color={OUT} />
            </mesh>
            <mesh material={hub} position={[0, z > 0 ? 0.21 : -0.21, 0]}>
              <boxGeometry args={[0.5, 0.02, 0.12]} />
            </mesh>
          </group>
        </group>
      ))}
      {[-0.7, 0.7].map((z) => (
        <mesh key={z} material={brake > 0.05 && lights > 0 ? red : off} position={[-2.21, 0.85, z]}>
          <boxGeometry args={[0.05, 0.22, 0.42]} />
        </mesh>
      ))}
      {lights > 0
        ? [-0.65, 0.65].map((z) => (
            <mesh key={z} material={head} position={[2.41, 0.7, z]}>
              <boxGeometry args={[0.04, 0.16, 0.36]} />
            </mesh>
          ))
        : null}
      {brake > 0.02 ? (
        <mesh material={glow} position={[-2.35, 0.85, 0]} scale={[0.4, 0.5, 1.4]}>
          <sphereGeometry args={[1, 12, 8]} />
        </mesh>
      ) : null}
    </group>
  );
};

/** Where a car's cable attaches: on top of the rear wing. */
export const cableEnd = (lab: string, x: number): V3 => [x - 2.0, 1.62, LANE[lab]];

/** A sagging-then-lifted cable between two cars. lit: glow 0–1; draw: how much is drawn (0–1); cut: snapped in the middle. */
export const Cable: React.FC<{ a: V3; b: V3; lit: number; draw?: number; cut?: number; color?: string; t: number }> = ({ a, b, lit, draw = 1, cut = 0, color = "#ffd27a", t }) => {
  const N = 28;
  const pts = useMemo(() => {
    const out: V3[] = [];
    for (let i = 0; i <= N; i++) {
      const u = i / N;
      const lift = 1.3 * Math.sin(Math.PI * u);
      out.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + lift + 0.06 * Math.sin(t * 6 + u * 9), a[2] + (b[2] - a[2]) * u]);
    }
    return out;
  }, [a, b, t]);
  if (draw <= 0) return null;
  const c = new THREE.Color("#3a3f4c").lerp(new THREE.Color(color), lit);
  if (cut > 0) {
    // two dangling halves, falling away from the middle
    const half = Math.floor(N / 2);
    const drop = (p: V3, k: number): V3 => [p[0], p[1] - cut * 1.2 * k, p[2]];
    const left = pts.slice(0, half - 1).map((p, i) => drop(p, i / half));
    const right = pts.slice(half + 2).map((p, i, arr) => drop(p, 1 - i / arr.length));
    return (
      <>
        <Line points={left} color={c} lineWidth={4} />
        <Line points={right} color={c} lineWidth={4} />
      </>
    );
  }
  const n = Math.max(2, Math.round(draw * N) + 1);
  return <Line points={pts.slice(0, n)} color={c} lineWidth={3 + 2 * lit} transparent opacity={0.6 + 0.4 * lit} />;
};

/** Start gantry with three lights: red count 0–3, then green when go = 1. */
const Gantry: React.FC<{ x: number; red: number; go: number }> = ({ x, red, go }) => {
  const frame = useToon("#2a2f3a");
  const on = useMemo(() => new THREE.MeshBasicMaterial({ color: "#ff3b30" }), []);
  const green = useMemo(() => new THREE.MeshBasicMaterial({ color: "#3ccf6e" }), []);
  const off = useMemo(() => new THREE.MeshBasicMaterial({ color: "#20242e" }), []);
  return (
    <group position={[x, 0, 0]}>
      {[-10.5, 10.5].map((z) => (
        <mesh key={z} material={frame} position={[0, 4, z]}>
          <boxGeometry args={[0.5, 8, 0.5]} />
          <Outlines thickness={1.2} color={OUT} />
        </mesh>
      ))}
      <mesh material={frame} position={[0, 7.6, 0]}>
        <boxGeometry args={[0.8, 1.4, 21.5]} />
        <Outlines thickness={1.2} color={OUT} />
      </mesh>
      {[-2, 0, 2].map((z, i) => (
        <mesh key={z} material={go > 0.5 ? green : red > i ? on : off} position={[-0.45, 7.6, z]}>
          <sphereGeometry args={[0.5, 12, 8]} />
        </mesh>
      ))}
    </group>
  );
};

export type TrackProps = {
  t: number;
  /** Meters the track has scrolled under the cars. */
  scroll: number;
  cars?: Partial<Record<"A" | "B" | "C", CarState>>;
  /** Cables A–B and B–C: lit 0–1, drawn 0–1, cut 0–1. */
  cables?: { lit?: number; draw?: number; cut?: number; ab?: number; bc?: number };
  gantry?: { x: number; red: number; go: number };
  children?: React.ReactNode;
};

const LEN = 480;
const wrap = (v: number) => ((((v + LEN / 2) % LEN) + LEN) % LEN) - LEN / 2;

export const Track: React.FC<TrackProps> = ({ t, scroll, cars = {}, cables = {}, gantry, children }) => {
  const grass = useToon("#3c4a3a");
  const asphalt = useToon("#30333d");
  const line = useToon("#e8e4d8");
  const kerbR = useToon("#b3332b");
  const kerbW = useToon("#e8e4d8");
  const wall = useToon("#6a7080");
  const stand = useToon("#4b4f62");
  const roof = useToon("#2c3040");
  const crowd = useToon("#8a7a90");
  const lampPole = useToon("#2a2d38");
  const lamp = useMemo(() => new THREE.MeshBasicMaterial({ color: "#fff1c4" }), []);
  const dashes = Array.from({ length: 60 }, (_, k) => wrap(k * 8 - scroll));
  const kerbs = Array.from({ length: 120 }, (_, k) => ({ x: wrap(k * 4 - scroll), red: k % 2 === 0 }));
  const lamps = Array.from({ length: 12 }, (_, k) => wrap(k * 40 - scroll * 0.999));
  const stands = Array.from({ length: 8 }, (_, k) => wrap(k * 60 + 20 - scroll));
  const spin = scroll / 0.45;
  const X = (l: "A" | "B" | "C") => cars[l]?.x ?? 0;
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.04, 0]} material={grass}>
        <planeGeometry args={[2000, 2000]} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.0, 0]} material={asphalt}>
        <planeGeometry args={[LEN, 16]} />
      </mesh>
      {dashes.flatMap((x) =>
        [-2.1, 2.1].map((z) => (
          <mesh key={`${x}-${z}`} rotation={[-Math.PI / 2, 0, 0]} position={[x, 0.03, z]} material={line}>
            <planeGeometry args={[3, 0.22]} />
          </mesh>
        )),
      )}
      {kerbs.flatMap(({ x, red }) =>
        [-8.4, 8.4].map((z) => (
          <mesh key={`k${x}-${z}`} rotation={[-Math.PI / 2, 0, 0]} position={[x, 0.025, z]} material={red ? kerbR : kerbW}>
            <planeGeometry args={[4, 0.8]} />
          </mesh>
        )),
      )}
      {[-10.4, 10.4].map((z) => (
        <mesh key={z} material={wall} position={[0, 0.6, z]}>
          <boxGeometry args={[LEN, 1.2, 0.5]} />
          <Outlines thickness={1.2} color={OUT} />
        </mesh>
      ))}
      {lamps.map((x) => (
        <group key={`l${x}`} position={[x, 0, 13]}>
          <mesh material={lampPole} position={[0, 6, 0]}>
            <boxGeometry args={[0.3, 12, 0.3]} />
          </mesh>
          <mesh material={lamp} position={[0, 12.2, -0.6]}>
            <boxGeometry args={[1.4, 0.4, 1.0]} />
          </mesh>
        </group>
      ))}
      {stands.map((x) => (
        <group key={`s${x}`} position={[x, 0, -26]}>
          <mesh material={stand} position={[0, 4, 0]} rotation={[0.45, 0, 0]}>
            <boxGeometry args={[48, 1.2, 16]} />
            <Outlines thickness={1.2} color={OUT} />
          </mesh>
          <mesh material={crowd} position={[0, 5.2, 0.4]} rotation={[0.45, 0, 0]}>
            <boxGeometry args={[46, 0.6, 13]} />
          </mesh>
          <mesh material={roof} position={[0, 12, -2]}>
            <boxGeometry args={[50, 0.6, 12]} />
            <Outlines thickness={1.2} color={OUT} />
          </mesh>
        </group>
      ))}
      {gantry ? <Gantry x={wrap(gantry.x - scroll)} red={gantry.red} go={gantry.go} /> : null}
      {LABS.map((l) => (
        <Car key={l} color={LAB[l]} p={[X(l), 0, LANE[l]]} brake={cars[l]?.brake ?? 0} lights={cars[l]?.lights ?? 1} spin={spin} />
      ))}
      <Cable a={cableEnd("A", X("A"))} b={cableEnd("B", X("B"))} lit={cables.ab ?? cables.lit ?? 0} draw={cables.draw ?? 0} cut={cables.cut ?? 0} t={t} />
      <Cable a={cableEnd("B", X("B"))} b={cableEnd("C", X("C"))} lit={cables.bc ?? cables.lit ?? 0} draw={cables.draw ?? 0} cut={cables.cut ?? 0} t={t + 1.3} />
      {children}
    </group>
  );
};

export type TrackShotProps = Omit<TrackProps, "t" | "scroll" | "cars"> & {
  d: number;
  from: CameraSpec;
  to?: CameraSpec;
  /** Track speed in m/s (0 = parked). */
  speed?: number;
  cars?: (f: number) => TrackProps["cars"];
  cablesAt?: (f: number) => TrackProps["cables"];
  gantryAt?: (f: number) => TrackProps["gantry"];
  overlay?: (cam: CameraSpec, f: number) => React.ReactNode;
  mood?: "dusk" | "night";
  f0?: number;
};

/** The track with a smooth camera move. */
export const TrackShot: React.FC<TrackShotProps> = ({ d, from, to = from, speed = 0, cars, cablesAt, gantryAt, overlay, mood = "dusk", f0 = 0, ...rest }) => {
  const f = useCurrentFrame() + f0;
  const cam = { ...camAt(from, to, d, f), far: 900 };
  const M = moodOf(mood);
  const t = f / 30;
  return (
    <>
      <Scene3D camera={cam} sky={M.sky} fog={M.fog} fogRange={[60, 320]} sun={M.sun}>
        <Track t={t} scroll={speed * t} cars={cars?.(f)} cables={cablesAt?.(f) ?? rest.cables} gantry={gantryAt?.(f) ?? rest.gantry}>
          {rest.children}
        </Track>
      </Scene3D>
      {overlay?.(cam, f)}
    </>
  );
};

/** Camera presets for the track. */
export const TCAM = {
  /** Low behind-left, all three cars and their rear wings. */
  rear: { position: [-16, 4.5, -11], target: [0, 1.2, 0], fov: 40 } as CameraSpec,
  rearHigh: { position: [-20, 11, -14], target: [0, 1, 0], fov: 40 } as CameraSpec,
  /** Close on Lab A's rear wing and brake light. */
  brakeA: { position: [-7.5, 2.4, -7.5], target: [-2.1, 1.0, -4.2], fov: 34 } as CameraSpec,
  side: { position: [2, 9, -26], target: [0, 1.0, 0], fov: 36 } as CameraSpec,
  front: { position: [16, 3.0, -9], target: [0, 1.2, 0], fov: 40 } as CameraSpec,
  low: { position: [10, 1.1, -7.6], target: [-2, 1.4, 0], fov: 50 } as CameraSpec,
  top: { position: [-6, 26, -2], target: [0, 0, 0], fov: 40 } as CameraSpec,
};
