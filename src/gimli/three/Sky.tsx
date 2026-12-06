import React, { useMemo } from "react";
import * as THREE from "three";
import { rand, toonGradient } from "./toon";

/** Sky gradients (CSS, behind the transparent canvas). */
export const SKY_CRUISE =
  "linear-gradient(180deg, #0f2147 0%, #23407a 30%, #5f7fae 55%, #e3a36a 78%, #f3c58a 100%)";
export const SKY_DUSK =
  "linear-gradient(180deg, #1a2246 0%, #3b3f73 35%, #a4607a 62%, #f08a4b 82%, #f7c06b 100%)";
export const FOG_CRUISE = "#e9b47c";
export const FOG_DUSK = "#e98d5c";

/**
 * A layer of low-poly cumulus far below the jet. Puffs scroll toward -x at
 * `speed` m/frame so the jet appears to fly forward. The pattern repeats every
 * `period` meters, so it can run for any length of shot.
 */
export const CloudLayer: React.FC<{
  frame: number;
  y?: number;
  speed?: number;
  color?: string;
  shade?: string;
  count?: number;
  spread?: number;
}> = ({ frame, y = -140, speed = 1.2, color = "#fff4e6", shade = "#e8c7a8", count = 160, spread = 700 }) => {
  const toon = toonGradient();
  const period = spread * 2;
  const puffs = useMemo(
    () =>
      Array.from({ length: count }, (_, i) => ({
        x: (rand(i) - 0.5) * period,
        z: (rand(i + 1000) - 0.5) * spread * 1.6,
        s: 18 + rand(i + 2000) * 34,
        h: 0.35 + rand(i + 3000) * 0.3,
        c: rand(i + 4000) > 0.5 ? color : shade,
      })),
    [count, period, spread, color, shade],
  );
  const shift = frame * speed;
  return (
    <group position={[0, y, 0]}>
      {puffs.map((p, i) => {
        const x = ((((p.x - shift) % period) + period * 1.5) % period) - period / 2;
        return (
          <mesh key={i} position={[x, 0, p.z]} scale={[p.s * 1.6, p.s * p.h, p.s]}>
            <icosahedronGeometry args={[1, 1]} />
            <meshToonMaterial color={p.c} gradientMap={toon} />
          </mesh>
        );
      })}
    </group>
  );
};

/** A contrail behind an engine: a fading white tube that detaches once the engine stops. */
export const Contrail: React.FC<{
  from: [number, number, number];
  frame: number;
  stopFrame?: number;
  length?: number;
  speed?: number;
}> = ({ from, frame, stopFrame = Infinity, length = 160, speed = 1.8 }) => {
  const gone = Math.max(0, frame - stopFrame) * speed;
  const len = Math.max(0, length - gone);
  // Clear right behind the engine, densest a little way back, fading out at the
  // far end; it widens as it ages.
  const geom = useMemo(() => {
    const g = new THREE.PlaneGeometry(1, 1, 40, 1);
    const pos = g.attributes.position as THREE.BufferAttribute;
    const col: number[] = [];
    for (let i = 0; i < pos.count; i++) {
      const u = pos.getX(i) + 0.5; // 0 far end → 1 engine end
      pos.setY(i, pos.getY(i) * (0.9 + 4.5 * (1 - u)));
      const a = Math.min(1, (1 - u) / 0.08) * Math.pow(u, 1.3) * 0.55;
      col.push(1, 1, 1, a);
    }
    g.setAttribute("color", new THREE.Float32BufferAttribute(col, 4));
    return g;
  }, []);
  if (len <= 0.5) return null;
  // Plane facing up and sideways (two crossed quads) so it reads from most angles.
  const x0 = from[0] - gone - len / 2;
  return (
    <group position={[x0, from[1], from[2]]}>
      {[0, Math.PI / 2].map((r) => (
        <mesh key={r} rotation={[r, 0, 0]} scale={[len, 1, 1]} geometry={geom}>
          <meshBasicMaterial vertexColors transparent depthWrite={false} side={THREE.DoubleSide} fog={false} />
        </mesh>
      ))}
    </group>
  );
};
