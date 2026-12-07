import React, { useMemo } from "react";
import * as THREE from "three";
import { rand, toonGradient } from "./toon";

type V3 = [number, number, number];

/**
 * A plume of puffs (smoke, dust, tire smoke, extinguisher spray). Each puff is
 * born at `origin` on a staggered cycle, drifts with `drift` (m per unit age)
 * and grows. `age` is in frames since the plume started; `life` is how long a
 * puff lives. `strength` 0..1 scales how many puffs are visible.
 */
export const Plume: React.FC<{
  origin: V3;
  age: number;
  life?: number;
  count?: number;
  drift?: V3;
  spread?: number;
  size?: [number, number];
  color?: string;
  opacity?: number;
  strength?: number;
  seed?: number;
  once?: boolean;
}> = ({ origin, age, life = 60, count = 18, drift = [0, 4, 0], spread = 1, size = [0.6, 3], color = "#d8d4cc", opacity = 0.6, strength = 1, seed = 0, once = false }) => {
  const mat = useMemo(
    () => new THREE.MeshToonMaterial({ color, gradientMap: toonGradient(), transparent: true, opacity, depthWrite: false }),
    [color, opacity],
  );
  if (age < 0 || strength <= 0) return null;
  const shown = Math.round(count * Math.min(1, strength));
  return (
    <group>
      {Array.from({ length: shown }, (_, i) => {
        const born = once ? (i / count) * life * 0.3 : (i / count) * life;
        let a = age - born;
        if (!once) a = ((a % life) + life) % life;
        if (a < 0 || a > life) return null;
        const t = a / life;
        const s = size[0] + (size[1] - size[0]) * Math.sqrt(t);
        const jx = (rand(i + seed) - 0.5) * spread;
        const jz = (rand(i + seed + 100) - 0.5) * spread;
        return (
          <mesh
            key={i}
            position={[origin[0] + jx + drift[0] * t, origin[1] + drift[1] * t, origin[2] + jz + drift[2] * t]}
            scale={[s, s * 0.85, s]}
            material={mat}
          >
            <icosahedronGeometry args={[1, 0]} />
          </mesh>
        );
      })}
    </group>
  );
};

/** Sparks spraying from a point: bright streaks thrown backward along `dir` and falling. */
export const Sparks: React.FC<{ origin: V3; dir: V3; age: number; strength?: number; count?: number }> = ({ origin, dir, age, strength = 1, count = 46 }) => {
  const mats = useMemo(
    () => ["#fff2b0", "#ffc04a", "#ff8a1e"].map((c) => new THREE.MeshBasicMaterial({ color: c })),
    [],
  );
  if (strength <= 0 || age < 0) return null;
  const life = 14;
  return (
    <group>
      {Array.from({ length: Math.round(count * strength) }, (_, i) => {
        const a = ((age + i * 0.37) % life + life) % life;
        const t = a / life;
        const sp = 6 + rand(i) * 10;
        const side = (rand(i + 50) - 0.5) * 10;
        const up = 2 + rand(i + 90) * 5;
        const x = origin[0] + dir[0] * sp * t;
        const z = origin[2] + dir[2] * sp * t + side * t;
        const y = origin[1] + up * t - 9 * t * t;
        if (y < 0) return null;
        return (
          <mesh key={i} position={[x, y, z]} material={mats[i % 3]}>
            <boxGeometry args={[0.12 + 0.3 * (1 - t), 0.08, 0.08]} />
          </mesh>
        );
      })}
    </group>
  );
};
