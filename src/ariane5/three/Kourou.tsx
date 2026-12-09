import { Outlines } from "@react-three/drei";
import React, { useLayoutEffect, useMemo, useRef } from "react";
import { useCurrentFrame } from "remotion";
import * as THREE from "three";
import { rand, toonGradient } from "../../gimli/three/toon";
import { CameraSpec, Scene3D } from "../../gimli/three/World";
import { colors } from "../theme";

/*
 * Kourou in low-poly toon: jungle, a laterite clearing with the launch pad at the origin,
 * the Atlantic to the east (+x). Units are meters; ground at y = 0. Ariane 5 stands on the
 * pad (core stage about 52 m tall with the fairing) and flies along +y, pitching east.
 */

export type V3 = [number, number, number];
const OUT = "#14161c";

export type Mood = "dawn" | "morning" | "cloudy" | "sunrise";
const MOODS: Record<Mood, { sky: string; fog: string; sun: { position: V3; color: string; intensity: number } }> = {
  dawn: { sky: "linear-gradient(180deg, #4c6a96 0%, #9db6cf 45%, #f1caa0 78%, #f4d6ae 100%)", fog: "#d9c7b0", sun: { position: [300, 120, -100], color: "#ffd9a8", intensity: 2.2 } },
  morning: { sky: "linear-gradient(180deg, #5d8fc4 0%, #9fc3e2 50%, #d6e6ef 100%)", fog: "#c9dbe6", sun: { position: [200, 300, 150], color: "#fff4e0", intensity: 2.4 } },
  cloudy: { sky: "linear-gradient(180deg, #7f93a8 0%, #b0bfcb 55%, #d3dbe0 100%)", fog: "#c3ccd3", sun: { position: [100, 300, 200], color: "#eef0f2", intensity: 1.8 } },
  sunrise: { sky: "linear-gradient(180deg, #2e3f6b 0%, #8a7fa2 40%, #f0a878 72%, #f8cf9a 100%)", fog: "#e0b89a", sun: { position: [400, 60, -50], color: "#ffc27a", intensity: 2.3 } },
};
export const moodOf = (m: Mood) => MOODS[m];

const useToon = (color: string, extra: Partial<THREE.MeshToonMaterialParameters> = {}) => {
  const g = toonGradient();
  return useMemo(() => new THREE.MeshToonMaterial({ color, gradientMap: g, ...extra }), [color, g]); // eslint-disable-line react-hooks/exhaustive-deps
};

// ---------- Ground, sea, jungle ----------

const COAST_X = 900; // sea begins east of here

const Ground: React.FC = () => {
  const jungle = useToon(colors.jungle);
  const clearing = useToon("#8a5a3c");
  const concrete = useToon("#b9b4a8");
  const sea = useToon(colors.sea);
  const sand = useToon("#d9c58e");
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-1500, -0.05, 0]} material={jungle}>
        <planeGeometry args={[COAST_X * 2 + 3000 + 400, 8000]} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[COAST_X + 40, 0.02, 0]} material={sand}>
        <planeGeometry args={[80, 8000]} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[COAST_X + 4080, -0.2, 0]} material={sea}>
        <planeGeometry args={[8000, 8000]} />
      </mesh>
      {/* the clearing and the road */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.03, 0]} material={clearing}>
        <circleGeometry args={[110, 40]} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-60, 0.04, 260]} material={clearing}>
        <planeGeometry args={[14, 420]} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.06, 0]} material={concrete}>
        <circleGeometry args={[34, 32]} />
      </mesh>
    </group>
  );
};

type Tree = { x: number; z: number; s: number; k: number };
const TREES: Tree[] = (() => {
  const out: Tree[] = [];
  let i = 0;
  for (let n = 0; n < 4200; n++) {
    const r = 150 + Math.pow(rand(n * 3 + 1), 0.7) * 1700;
    const a = rand(n * 3 + 2) * Math.PI * 2;
    const x = Math.cos(a) * r;
    const z = Math.sin(a) * r;
    if (x > COAST_X - 20) continue;
    if (Math.abs(x + 60) < 14 && z > 120 && z < 480) continue; // road
    out.push({ x, z, s: 7 + rand(n * 7 + 5) * 9, k: i++ });
  }
  return out;
})();

/** Jungle canopy: instanced toon blobs in three greens. */
const Jungle: React.FC = () => {
  const shades = ["#2f6b3a", "#3e7d43", "#4f8a4a"];
  const geo = useMemo(() => new THREE.IcosahedronGeometry(1, 0), []);
  const mats = shades.map((c) => useToon(c)); // eslint-disable-line react-hooks/rules-of-hooks
  const refs = [useRef<THREE.InstancedMesh>(null), useRef<THREE.InstancedMesh>(null), useRef<THREE.InstancedMesh>(null)];
  const groups = useMemo(() => [0, 1, 2].map((g) => TREES.filter((t) => t.k % 3 === g)), []);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    groups.forEach((list, g) => {
      const mesh = refs[g].current;
      if (!mesh) return;
      list.forEach((t, i) => {
        m.compose(new THREE.Vector3(t.x, t.s * 0.75, t.z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, rand(t.k) * 6, 0)), new THREE.Vector3(t.s, t.s * 0.8, t.s));
        mesh.setMatrixAt(i, m);
      });
      mesh.instanceMatrix.needsUpdate = true;
    });
  }, [groups]); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <group>
      {groups.map((list, g) => (
        <instancedMesh key={g} ref={refs[g]} args={[geo, mats[g], list.length]} frustumCulled={false} />
      ))}
    </group>
  );
};

// ---------- Launch pad ----------

const Mast: React.FC<{ p: V3; h: number }> = ({ p, h }) => {
  const steel = useToon("#8e9399");
  return (
    <mesh position={[p[0], h / 2, p[2]]} material={steel}>
      <cylinderGeometry args={[0.6, 1.2, h, 6]} />
      <Outlines thickness={1.2} color={OUT} />
    </mesh>
  );
};

/** Concrete deck, flame trench, the umbilical tower and four lightning masts. */
export const Pad: React.FC = () => {
  const concrete = useToon("#c7c1b3");
  const dark = useToon("#3b3a38");
  const tower = useToon("#d8d2c4");
  const red = useToon("#b4473a");
  return (
    <group>
      <mesh position={[0, 2, 0]} material={concrete}>
        <boxGeometry args={[28, 4, 28]} />
        <Outlines thickness={1.4} color={OUT} />
      </mesh>
      <mesh position={[0, 0.2, 22]} material={dark}>
        <boxGeometry args={[12, 0.6, 20]} />
      </mesh>
      {/* umbilical mast */}
      <mesh position={[-16, 32, 0]} material={tower}>
        <boxGeometry args={[6, 64, 6]} />
        <Outlines thickness={1.4} color={OUT} />
      </mesh>
      {[14, 28, 42, 56].map((y) => (
        <mesh key={y} position={[-11, y, 0]} material={red}>
          <boxGeometry args={[6, 1.2, 2]} />
          <Outlines thickness={1} color={OUT} />
        </mesh>
      ))}
      {(
        [
          [60, 60],
          [-60, 60],
          [60, -60],
          [-60, -60],
        ] as const
      ).map(([x, z]) => (
        <Mast key={`${x}${z}`} p={[x, 0, z]} h={90} />
      ))}
    </group>
  );
};

// ---------- Rockets ----------

const CORE_R = 2.7;
const CORE_H = 30.5;
const UPPER_H = 7;
const FAIRING_H = 12;
const BOOST_R = 1.55;
const BOOST_H = 31;
const BOOST_X = CORE_R + BOOST_R + 0.4;
/** Height of the whole stack (base of the main engine nozzle at y = 0). */
export const A5_HEIGHT = 3.5 + CORE_H + UPPER_H + FAIRING_H;

const Nozzle: React.FC<{ r: number; h: number; tilt: number; flame: number; y: number; x?: number; long?: number }> = ({ r, h, tilt, flame, y, x = 0, long = 1 }) => {
  const mat = useToon(colors.nozzle);
  const fl = useMemo(() => new THREE.MeshBasicMaterial({ color: colors.flame, transparent: true, opacity: 0.95 }), []);
  const core = useMemo(() => new THREE.MeshBasicMaterial({ color: "#fff3c4", transparent: true, opacity: 1 }), []);
  return (
    <group position={[x, y, 0]} rotation={[0, 0, tilt]}>
      <mesh position={[0, -h / 2, 0]} material={mat}>
        <cylinderGeometry args={[r * 0.45, r, h, 14, 1, true]} />
        <Outlines thickness={1.2} color={OUT} />
      </mesh>
      {flame > 0 ? (
        <>
          <mesh position={[0, -h - (h * 2.2 * long * flame) / 2, 0]} rotation={[Math.PI, 0, 0]} material={fl}>
            <coneGeometry args={[r * 1.05, h * 2.2 * long * flame, 12]} />
          </mesh>
          <mesh position={[0, -h - (h * 1.2 * long * flame) / 2, 0]} rotation={[Math.PI, 0, 0]} material={core}>
            <coneGeometry args={[r * 0.6, h * 1.2 * long * flame, 10]} />
          </mesh>
        </>
      ) : null}
    </group>
  );
};

/** Low-poly Ariane 5: core stage, upper stage, fairing, two solid boosters. Origin at the bottom of the core stage. */
export const Ariane5: React.FC<{
  /** Nozzle deflection in radians (all nozzles together). */
  nozzle?: number;
  /** Flames 0–1 (main engine, boosters). */
  main?: number;
  boosters?: number;
  /** Flame of the second booster (defaults to `boosters`). */
  boosters2?: number;
  /** Break-up 0–1: boosters peel away, fairing tilts. */
  breakup?: number;
  /** Cutaway: hide the fairing to show the four Cluster satellites. */
  cutaway?: boolean;
  /** Highlight the equipment bay (where the SRIs live). */
  bayGlow?: number;
}> = ({ nozzle = 0, main = 0, boosters = 0, boosters2, breakup = 0, cutaway = false, bayGlow = 0 }) => {
  const white = useToon(colors.rocket);
  const panel = useToon(colors.panel);
  const blue = useToon(colors.esaBlue);
  const dark = useToon("#2c2f36");
  const glow = useMemo(() => new THREE.MeshBasicMaterial({ color: colors.amber, transparent: true, opacity: 0 }), []);
  glow.opacity = 0.85 * bayGlow;
  const b = breakup;
  const coreTop = CORE_H;
  return (
    <group>
      {/* core stage */}
      <mesh position={[0, CORE_H / 2, 0]} material={white}>
        <cylinderGeometry args={[CORE_R, CORE_R, CORE_H, 20]} />
        <Outlines thickness={1.6} color={OUT} />
      </mesh>
      <mesh position={[0, CORE_H * 0.62, 0]} material={blue}>
        <cylinderGeometry args={[CORE_R + 0.03, CORE_R + 0.03, 1.4, 20]} />
      </mesh>
      {/* equipment bay + upper stage */}
      <group position={[0, coreTop, 0]} rotation={[0, 0, b * 0.6]}>
        <mesh position={[0, 1.2, 0]} material={dark}>
          <cylinderGeometry args={[CORE_R, CORE_R, 2.4, 20]} />
          <Outlines thickness={1.4} color={OUT} />
        </mesh>
        {bayGlow > 0 ? (
          <mesh position={[0, 1.2, 0]} material={glow}>
            <cylinderGeometry args={[CORE_R + 0.25, CORE_R + 0.25, 2.6, 20]} />
          </mesh>
        ) : null}
        <mesh position={[0, 2.4 + (UPPER_H - 2.4) / 2, 0]} material={panel}>
          <cylinderGeometry args={[CORE_R, CORE_R, UPPER_H - 2.4, 20]} />
          <Outlines thickness={1.4} color={OUT} />
        </mesh>
        {/* fairing */}
        {cutaway ? (
          <group position={[0, UPPER_H, 0]}>
            {[0, 1, 2, 3].map((k) => (
              <ClusterSat key={k} p={[0, 1.6 + k * 2.4, 0]} rot={k * 0.4} scale={1.3} />
            ))}
            <mesh position={[0, FAIRING_H * 0.4, 0]} material={white}>
              <cylinderGeometry args={[CORE_R + 0.05, CORE_R + 0.05, FAIRING_H * 0.8, 20, 1, true, Math.PI * 0.15, Math.PI * 1.1]} />
              <Outlines thickness={1.4} color={OUT} />
            </mesh>
          </group>
        ) : (
          <group position={[0, UPPER_H, 0]}>
            <mesh position={[0, FAIRING_H * 0.32, 0]} material={white}>
              <cylinderGeometry args={[CORE_R + 0.05, CORE_R + 0.05, FAIRING_H * 0.64, 20]} />
              <Outlines thickness={1.4} color={OUT} />
            </mesh>
            <mesh position={[0, FAIRING_H * 0.64 + (FAIRING_H * 0.36) / 2, 0]} material={white}>
              <coneGeometry args={[CORE_R + 0.05, FAIRING_H * 0.36, 20]} />
              <Outlines thickness={1.4} color={OUT} />
            </mesh>
          </group>
        )}
      </group>
      {/* main engine */}
      <Nozzle r={1.1} h={3.5} y={0} tilt={nozzle} flame={main} long={2.6} />
      {/* boosters */}
      {[-1, 1].map((side) => (
        <group key={side} position={[side * (BOOST_X + b * 9), b * -4, b * side * 2]} rotation={[b * 0.3 * side, 0, side * b * 0.9]}>
          <mesh position={[0, BOOST_H / 2, 0]} material={white}>
            <cylinderGeometry args={[BOOST_R, BOOST_R, BOOST_H, 16]} />
            <Outlines thickness={1.4} color={OUT} />
          </mesh>
          <mesh position={[0, BOOST_H + 2, 0]} material={white}>
            <coneGeometry args={[BOOST_R, 4, 16]} />
            <Outlines thickness={1.4} color={OUT} />
          </mesh>
          <mesh position={[0, BOOST_H * 0.15, 0]} material={dark}>
            <cylinderGeometry args={[BOOST_R + 0.03, BOOST_R + 0.03, 0.8, 16]} />
          </mesh>
          <Nozzle r={1.3} h={3} y={0} tilt={nozzle} flame={(side > 0 && boosters2 !== undefined ? boosters2 : boosters) * (1 - b)} long={4.5} />
        </group>
      ))}
    </group>
  );
};

/** Ariane 4 (44L-style): slimmer core with four strap-on boosters. Origin at the bottom. */
export const Ariane4: React.FC<{ main?: number }> = ({ main = 0 }) => {
  const white = useToon(colors.rocket);
  const blue = useToon(colors.a4);
  const panel = useToon(colors.panel);
  return (
    <group>
      <mesh position={[0, 14, 0]} material={white}>
        <cylinderGeometry args={[1.9, 1.9, 28, 16]} />
        <Outlines thickness={1.4} color={OUT} />
      </mesh>
      <mesh position={[0, 33, 0]} material={panel}>
        <cylinderGeometry args={[1.3, 1.9, 10, 16]} />
        <Outlines thickness={1.4} color={OUT} />
      </mesh>
      <mesh position={[0, 41, 0]} material={white}>
        <cylinderGeometry args={[2, 2, 6, 16]} />
        <Outlines thickness={1.4} color={OUT} />
      </mesh>
      <mesh position={[0, 46.5, 0]} material={white}>
        <coneGeometry args={[2, 5, 16]} />
        <Outlines thickness={1.4} color={OUT} />
      </mesh>
      <mesh position={[0, 20, 0]} material={blue}>
        <cylinderGeometry args={[1.93, 1.93, 1.2, 16]} />
      </mesh>
      {[0, 1, 2, 3].map((k) => {
        const a = (k * Math.PI) / 2 + Math.PI / 4;
        return (
          <group key={k} position={[Math.cos(a) * 2.9, 0, Math.sin(a) * 2.9]}>
            <mesh position={[0, 9.5, 0]} material={white}>
              <cylinderGeometry args={[1, 1, 19, 12]} />
              <Outlines thickness={1.2} color={OUT} />
            </mesh>
            <mesh position={[0, 20.2, 0]} material={white}>
              <coneGeometry args={[1, 2.4, 12]} />
              <Outlines thickness={1.2} color={OUT} />
            </mesh>
          </group>
        );
      })}
      <Nozzle r={1.2} h={2.5} y={0} tilt={0} flame={main} long={1.6} />
    </group>
  );
};

/** One Cluster satellite: a squat gold-foil drum with booms. */
export const ClusterSat: React.FC<{ p: V3; rot?: number; scale?: number }> = ({ p, rot = 0, scale = 1 }) => {
  const foil = useToon("#c9a54a");
  const top = useToon("#3b4a6b");
  const boom = useToon("#d8d8d8");
  return (
    <group position={p} rotation={[0, rot, 0]} scale={scale}>
      <mesh material={foil}>
        <cylinderGeometry args={[1.45, 1.45, 1.3, 12]} />
        <Outlines thickness={1.2} color={OUT} />
      </mesh>
      <mesh position={[0, 0.7, 0]} material={top}>
        <cylinderGeometry args={[1.45, 1.45, 0.12, 12]} />
      </mesh>
      {[0, 1].map((k) => (
        <mesh key={k} position={[k ? 2.4 : -2.4, 0, 0]} rotation={[0, 0, Math.PI / 2]} material={boom}>
          <cylinderGeometry args={[0.06, 0.06, 2.2, 4]} />
        </mesh>
      ))}
    </group>
  );
};

// ---------- Exhaust, smoke and debris ----------

/** Toon smoke puffs: an instanced cloud. Each puff: position, radius, shade 0–1. */
export type Puff = { p: V3; r: number; shade?: number };

export const Puffs: React.FC<{ puffs: Puff[]; color?: string; dark?: string }> = ({ puffs, color = colors.plume, dark = "#b9ad98" }) => {
  const geo = useMemo(() => new THREE.IcosahedronGeometry(1, 1), []);
  const light = useToon(color);
  const shadow = useToon(dark);
  const refA = useRef<THREE.InstancedMesh>(null);
  const refB = useRef<THREE.InstancedMesh>(null);
  const a = puffs.filter((p) => (p.shade ?? 0) < 0.5);
  const b = puffs.filter((p) => (p.shade ?? 0) >= 0.5);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    const q = new THREE.Quaternion();
    for (const [ref, list] of [
      [refA, a],
      [refB, b],
    ] as const) {
      const mesh = ref.current;
      if (!mesh) continue;
      list.forEach((pf, i) => {
        m.compose(new THREE.Vector3(...pf.p), q, new THREE.Vector3(pf.r, pf.r, pf.r));
        mesh.setMatrixAt(i, m);
      });
      mesh.count = list.length;
      mesh.instanceMatrix.needsUpdate = true;
    }
  });
  const cap = Math.max(1, puffs.length);
  return (
    <group>
      <instancedMesh ref={refA} args={[geo, light, cap]} frustumCulled={false} />
      <instancedMesh ref={refB} args={[geo, shadow, cap]} frustumCulled={false} />
    </group>
  );
};

/** Flight path used by every launch shot: altitude and downrange (east) after liftoff, seconds. */
export const flight = (t: number): { p: V3; pitch: number } => {
  const tt = Math.max(0, t);
  const y = 2.6 * tt * tt + 0.8 * tt; // ~3.6 km at 37 s
  const x = 0.035 * tt * tt * tt; // slow pitch-over to the east
  const pitch = Math.min(0.5, 0.0055 * tt * tt * 0.5); // radians from vertical, toward +x
  return { p: [x, y, 0], pitch };
};

/** Smoke trail from the pad up to the rocket at flight time t (seconds after liftoff). */
export const trailPuffs = (t: number, opts: { scale?: number; padCloud?: number } = {}): Puff[] => {
  const s = opts.scale ?? 1;
  const out: Puff[] = [];
  // Sample the path by distance (not time), so the trail stays continuous at speed.
  const steps = 400;
  const pts: { te: number; p: V3 }[] = [];
  let len = 0;
  let prev = flight(0).p;
  for (let k = 1; k <= steps; k++) {
    const te = (k / steps) * t;
    const p = flight(te).p;
    len += Math.hypot(p[0] - prev[0], p[1] - prev[1]);
    pts.push({ te, p });
    prev = p;
  }
  const n = Math.min(700, Math.max(1, Math.floor(len / 5)));
  const spacing = len / n;
  let acc = 0;
  let j = 0;
  let last = flight(0).p;
  for (let i = 0; i < n && j < pts.length; i++) {
    const target = i * spacing;
    while (j < pts.length - 1 && acc + Math.hypot(pts[j].p[0] - last[0], pts[j].p[1] - last[1]) < target) {
      acc += Math.hypot(pts[j].p[0] - last[0], pts[j].p[1] - last[1]);
      last = pts[j].p;
      j++;
    }
    const { te, p } = pts[j];
    const age = t - te;
    if (te < 0.3 || age < 0.5) continue;
    const r = (2.6 + Math.min(age, 40) * 0.9 + rand(i) * 1.5) * s;
    out.push({ p: [p[0] + (rand(i + 7) - 0.5) * age * 1.5, p[1] - 8, p[2] + (rand(i + 9) - 0.5) * age * 1.5], r, shade: rand(i + 3) < 0.35 ? 1 : 0 });
  }
  // ground cloud at the pad
  const pc = opts.padCloud ?? Math.min(1, t / 6);
  for (let i = 0; i < 46; i++) {
    const a = rand(i * 5) * Math.PI * 2;
    const d = (8 + rand(i * 5 + 1) * 60) * pc;
    out.push({ p: [Math.cos(a) * d, 4 + rand(i * 5 + 2) * 14 * pc, Math.sin(a) * d + 10], r: (8 + rand(i * 5 + 3) * 10) * Math.max(0.2, pc), shade: rand(i * 5 + 4) < 0.4 ? 1 : 0 });
  }
  return out;
};

/** The explosion: a growing ball of puffs plus fragments, k = seconds since break-up. */
export const blastPuffs = (center: V3, k: number, scale = 1): Puff[] => {
  const out: Puff[] = [];
  const g = 1 - Math.exp(-k * 0.9);
  for (let i = 0; i < 70; i++) {
    const th = rand(i * 3) * Math.PI * 2;
    const ph = Math.acos(2 * rand(i * 3 + 1) - 1);
    const d = (14 + rand(i * 3 + 2) * 90) * g * scale;
    out.push({
      p: [center[0] + Math.sin(ph) * Math.cos(th) * d, center[1] + Math.cos(ph) * d * 0.8 - k * 6 * scale, center[2] + Math.sin(ph) * Math.sin(th) * d],
      r: (3 + rand(i + 40) * 8) * (0.3 + g) * scale,
      shade: rand(i + 77) < 0.45 ? 1 : 0,
    });
  }
  return out;
};

/** Burning fragments falling from a break-up point. */
export const Fragments: React.FC<{ center: V3; k: number; n?: number; scale?: number }> = ({ center, k, n = 40, scale = 1 }) => {
  const white = useToon(colors.rocket);
  const hot = useMemo(() => new THREE.MeshBasicMaterial({ color: colors.flame }), []);
  return (
    <group>
      {Array.from({ length: n }, (_, i) => {
        const th = rand(i * 11) * Math.PI * 2;
        const v = (20 + rand(i * 11 + 1) * 60) * scale;
        const x = center[0] + Math.cos(th) * v * k;
        const z = center[2] + Math.sin(th) * v * k * 0.6;
        const y = center[1] + (rand(i * 11 + 2) * 30 - 5) * scale * k - 9.8 * k * k * scale * 2;
        const sz = (2 + rand(i * 11 + 3) * 4) * scale;
        return (
          <mesh key={i} position={[x, y, z]} rotation={[k * 3 + i, k * 2 + i * 0.5, 0]} material={i % 3 === 0 ? hot : white}>
            <boxGeometry args={[sz, sz * 0.4, sz * 1.6]} />
          </mesh>
        );
      })}
    </group>
  );
};

// ---------- Swamp ----------

/** Mangrove swamp with scattered white fragments (for the recovery chapter). */
export const Swamp: React.FC<{ fragments?: number }> = ({ fragments = 1 }) => {
  const water = useToon("#4b6a52");
  const mud = useToon("#5b4a34");
  const leaf = useToon("#356b3c");
  const leaf2 = useToon("#4a7d3f");
  const root = useToon("#6b5640");
  const white = useToon(colors.rocket);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} material={water}>
        <planeGeometry args={[2000, 2000]} />
      </mesh>
      {Array.from({ length: 160 }, (_, i) => {
        const x = (rand(i * 4) - 0.5) * 400;
        const z = (rand(i * 4 + 1) - 0.5) * 400 - 60;
        if (Math.abs(x) < 16 && z > -40 && z < 40) return null;
        const s = 4 + rand(i * 4 + 2) * 5;
        return (
          <group key={i} position={[x, 0, z]}>
            <mesh position={[0, s * 0.5, 0]} material={root}>
              <coneGeometry args={[s * 0.35, s, 5]} />
            </mesh>
            <mesh position={[0, s * 1.2, 0]} material={i % 2 ? leaf : leaf2} scale={[s, s * 0.6, s]}>
              <icosahedronGeometry args={[1, 0]} />
              <Outlines thickness={1} color={OUT} />
            </mesh>
          </group>
        );
      })}
      {Array.from({ length: 30 }, (_, i) => {
        const x = (rand(i * 9 + 100) - 0.5) * 120;
        const z = (rand(i * 9 + 101) - 0.5) * 120 - 10;
        return (
          <mesh key={`f${i}`} position={[x, 0.3, z]} rotation={[0, rand(i) * 6, rand(i + 1) * 0.5]} material={i % 4 === 0 ? mud : white} scale={fragments}>
            <boxGeometry args={[1 + rand(i + 3) * 3, 0.4, 1 + rand(i + 4) * 4]} />
            <Outlines thickness={1} color={OUT} />
          </mesh>
        );
      })}
    </group>
  );
};

// ---------- The scene ----------

const mix = (a: V3, b: V3, t: number): V3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
/** Camera eased from `from` to `to` over `d` frames (gentle, no holds). */
export const camAt = (from: CameraSpec, to: CameraSpec, d: number, f: number): CameraSpec => {
  const t = Math.min(1, Math.max(0, f / d));
  const e = t * t * (3 - 2 * t) * 0.6 + t * 0.4;
  return { position: mix(from.position, to.position, e), target: mix(from.target, to.target, e), fov: (from.fov ?? 40) + ((to.fov ?? 40) - (from.fov ?? 40)) * e, far: Math.max(from.far ?? 6000, to.far ?? 6000) };
};

export const KourouScene: React.FC<{ camera: CameraSpec; mood?: Mood; children?: React.ReactNode; ground?: boolean; pad?: boolean; fogRange?: [number, number] }> = ({ camera, mood = "morning", children, ground = true, pad = true, fogRange = [500, 4200] }) => {
  const M = MOODS[mood];
  return (
    <Scene3D camera={{ far: 6000, ...camera }} sky={M.sky} fog={M.fog} fogRange={fogRange} sun={M.sun}>
      {ground ? (
        <>
          <Ground />
          <Jungle />
        </>
      ) : null}
      {pad ? <Pad /> : null}
      {children}
    </Scene3D>
  );
};

/** The rocket placed on its flight path at time t (seconds after liftoff), with an optional extra pitch. */
export const FlyingA5: React.FC<React.ComponentProps<typeof Ariane5> & { t: number; extraPitch?: number }> = ({ t, extraPitch = 0, ...rest }) => {
  const { p, pitch } = flight(t);
  return (
    <group position={[p[0], p[1] + 7.5, p[2]]} rotation={[0, 0, -(pitch + extraPitch)]}>
      <Ariane5 {...rest} />
    </group>
  );
};

export const useT = () => useCurrentFrame() / 30;
