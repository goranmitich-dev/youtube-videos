import React, { useMemo } from "react";
import * as THREE from "three";
import { CameraSpec, Scene3D } from "../../gimli/three/World";
import { rand, toonGradient } from "../../gimli/three/toon";
import { camAt, orbit } from "../../molasses-alt/three/Waterfront";
import { GROUND_Y, Max737, MaxProps } from "./Max737";

export { camAt, orbit };
export type { CameraSpec };
export type V3 = [number, number, number];

/*
 * 737 MAX scenes: a calm dawn sea (Java Sea), runways at dawn (Jakarta) and on a high
 * plateau (Addis Ababa), a daylight taxiway, a gate, a desert storage apron, and a plain
 * "studio" sky for side views. Ground layers sit at least 0.2 m apart (no shared planes).
 */

export type Mood = "dawn" | "plateau" | "day" | "studio" | "desert";

const SKIES: Record<Mood, { sky: string; fog: string; fogRange: [number, number]; sun: { position: V3; color: string; intensity: number }; ground: string }> = {
  dawn: {
    sky: "linear-gradient(180deg, #1b2a52 0%, #3e4f86 32%, #b0798a 58%, #f0a066 76%, #f6cf8e 100%)",
    fog: "#e8b08a",
    fogRange: [150, 1500],
    sun: { position: [80, 14, -60], color: "#ffc98a", intensity: 2.2 },
    ground: "#4f6a4a",
  },
  plateau: {
    sky: "linear-gradient(180deg, #3d6fa8 0%, #79a2c8 40%, #c9d6d8 70%, #e8dcc0 100%)",
    fog: "#d9d2bd",
    fogRange: [200, 2200],
    sun: { position: [60, 40, 30], color: "#fff1d6", intensity: 2.4 },
    ground: "#8b8a5a",
  },
  day: {
    sky: "linear-gradient(180deg, #3f78b8 0%, #7fa9d2 45%, #cfe0ea 100%)",
    fog: "#cfdce4",
    fogRange: [200, 2000],
    sun: { position: [40, 50, 40], color: "#fff6e6", intensity: 2.4 },
    ground: "#6b8a55",
  },
  studio: {
    sky: "linear-gradient(180deg, #2c4d7c 0%, #5f86b4 45%, #b8cde0 100%)",
    fog: "#b8cde0",
    fogRange: [200, 1500],
    sun: { position: [20, 40, 50], color: "#fff4e0", intensity: 2.5 },
    ground: "#5b6470",
  },
  desert: {
    sky: "linear-gradient(180deg, #4a7fb8 0%, #8fb2cf 42%, #e6d8bf 78%, #efd9b0 100%)",
    fog: "#e7d6b5",
    fogRange: [150, 900],
    sun: { position: [50, 45, 60], color: "#fff0d0", intensity: 2.5 },
    ground: "#cdb38a",
  },
};

const useToon = (color: string) => {
  const g = toonGradient();
  return useMemo(() => new THREE.MeshToonMaterial({ color, gradientMap: g }), [color, g]);
};

/** A plane in the world: position, heading (yaw, radians), pitch and roll. */
export const PlaneAt: React.FC<MaxProps & { position?: V3; yaw?: number; pitch?: number; roll?: number }> = ({ position = [0, 0, 0], yaw = 0, pitch = 0, roll = 0, ...p }) => (
  <group position={position} rotation={[0, yaw, 0]}>
    <group rotation={[roll, 0, pitch]}>
      <Max737 {...p} />
    </group>
  </group>
);

/** Plane sitting on its wheels at ground level y = 0. */
export const ON_GROUND = -GROUND_Y;

/** Flat toon sea with a few slow swell bands. */
const Sea: React.FC<{ frame: number; color?: string }> = ({ frame, color = "#5e6f8e" }) => {
  const water = useToon(color);
  const band = useToon("#8a8fa6");
  const bands = useMemo(() => Array.from({ length: 70 }, (_, i) => ({ x: (rand(i) - 0.5) * 3000, z: (rand(i + 50) - 0.5) * 3000, l: 30 + rand(i + 9) * 80 })), []);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} material={water}>
        <planeGeometry args={[8000, 8000]} />
      </mesh>
      {bands.map((b, i) => (
        <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[b.x + Math.sin(frame / 90 + i) * 3, 0.3, b.z]} material={band}>
          <planeGeometry args={[b.l, 1.6]} />
        </mesh>
      ))}
    </group>
  );
};

/** A runway along x, centered at the origin, with edge stripes and centerline dashes. */
const Runway: React.FC<{ length?: number; width?: number }> = ({ length = 3000, width = 45 }) => {
  const asphalt = useToon("#3b3f45");
  const paint = useToon("#e8e6dc");
  const dashes = useMemo(() => Array.from({ length: Math.floor(length / 60) }, (_, i) => -length / 2 + 30 + i * 60), [length]);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.2, 0]} material={asphalt}>
        <planeGeometry args={[length, width]} />
      </mesh>
      {[-1, 1].map((s) => (
        <mesh key={s} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.4, s * (width / 2 - 1.2)]} material={paint}>
          <planeGeometry args={[length, 0.9]} />
        </mesh>
      ))}
      {dashes.map((x) => (
        <mesh key={x} rotation={[-Math.PI / 2, 0, 0]} position={[x, 0.4, 0]} material={paint}>
          <planeGeometry args={[30, 0.9]} />
        </mesh>
      ))}
    </group>
  );
};

/** Low hills or mountains on the horizon (cones in a ring). */
const Hills: React.FC<{ color: string; height: number; r: number; n?: number; seed?: number }> = ({ color, height, r, n = 40, seed = 1 }) => {
  const mat = useToon(color);
  const hills = useMemo(
    () =>
      Array.from({ length: n }, (_, i) => {
        const a = (i / n) * Math.PI * 2 + rand(i + seed) * 0.1;
        const rr = r * (0.9 + rand(i + 7 + seed) * 0.25);
        return { x: Math.cos(a) * rr, z: Math.sin(a) * rr, h: height * (0.5 + rand(i + 3 + seed)), w: height * (2 + rand(i + 11 + seed) * 2) };
      }),
    [n, r, height, seed],
  );
  return (
    <group>
      {hills.map((h, i) => (
        <mesh key={i} position={[h.x, h.h / 2 - 2, h.z]} material={mat}>
          <coneGeometry args={[h.w, h.h, 6]} />
        </mesh>
      ))}
    </group>
  );
};

/** Trees and low buildings scattered beyond the runway (Jakarta). */
const Scatter: React.FC<{ color: string; n?: number; minZ?: number; seed?: number }> = ({ color, n = 120, minZ = 90, seed = 3 }) => {
  const mat = useToon(color);
  const items = useMemo(
    () =>
      Array.from({ length: n }, (_, i) => {
        const side = rand(i + seed) > 0.5 ? 1 : -1;
        return { x: (rand(i + 20 + seed) - 0.5) * 2400, z: side * (minZ + rand(i + 40 + seed) * 500), s: 6 + rand(i + 60 + seed) * 10 };
      }),
    [n, minZ, seed],
  );
  return (
    <group>
      {items.map((t, i) => (
        <mesh key={i} position={[t.x, t.s * 0.6, t.z]} material={mat}>
          <icosahedronGeometry args={[t.s, 0]} />
        </mesh>
      ))}
    </group>
  );
};

/** Terminal and gate (for the parked shot). */
const Terminal: React.FC = () => {
  const wall = useToon("#c9ccd1");
  const glass = useToon("#33465e");
  const bridge = useToon("#9aa1a8");
  return (
    <group>
      <mesh position={[0, 7, -34]} material={wall}>
        <boxGeometry args={[160, 14, 16]} />
      </mesh>
      <mesh position={[0, 8, -25.9]} material={glass}>
        <boxGeometry args={[150, 6, 0.4]} />
      </mesh>
      <mesh position={[14, 4.6, -16]} material={bridge} rotation={[0, 0.25, 0]}>
        <boxGeometry args={[3, 3, 20]} />
      </mesh>
    </group>
  );
};

export const World: React.FC<{
  mood: Mood;
  camera: CameraSpec;
  frame: number;
  children?: React.ReactNode;
  ground?: "sea" | "runway" | "apron" | "none";
  supersample?: boolean;
}> = ({ mood, camera, frame, children, ground = "runway", supersample }) => {
  const s = SKIES[mood];
  const g = useToon(s.ground);
  const apron = useToon(mood === "desert" ? "#bfa57c" : "#8c9097");
  return (
    <Scene3D camera={{ ...camera, far: camera.far ?? 4000 }} sky={s.sky} fog={s.fog} fogRange={s.fogRange} sun={s.sun} supersample={supersample}>
      {ground === "sea" ? <Sea frame={frame} /> : null}
      {ground === "runway" || ground === "apron" ? (
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} material={g}>
          <planeGeometry args={[9000, 9000]} />
        </mesh>
      ) : null}
      {ground === "runway" ? <Runway /> : null}
      {ground === "apron" ? (
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.2, 0]} material={apron}>
          <planeGeometry args={[600, 400]} />
        </mesh>
      ) : null}
      {mood === "plateau" ? <Hills color="#7d7a66" height={160} r={1700} n={36} /> : null}
      {mood === "plateau" ? <Hills color="#9a9473" height={70} r={1100} n={30} seed={9} /> : null}
      {mood === "dawn" && ground === "runway" ? <Scatter color="#2f4a33" /> : null}
      {mood === "day" && ground === "runway" ? <Scatter color="#4b6e3f" n={80} /> : null}
      {mood === "desert" ? <Hills color="#b9946a" height={60} r={900} n={30} seed={4} /> : null}
      {children}
    </Scene3D>
  );
};

export const GateScene: React.FC<{ camera: CameraSpec; frame: number; children?: React.ReactNode }> = ({ camera, frame, children }) => (
  <World mood="day" camera={camera} frame={frame} ground="apron">
    <Terminal />
    {children}
  </World>
);

/** Rows of parked MAXes with engine covers (storage). */
export const StorageRows: React.FC<{ rows?: number; cols?: number }> = ({ rows = 3, cols = 6 }) => (
  <group>
    {Array.from({ length: rows * cols }, (_, i) => {
      const r = Math.floor(i / cols);
      const c = i % cols;
      const livery = (["white", "red", "stripe"] as const)[(i * 7 + r) % 3];
      return <PlaneAt key={i} position={[c * 44 - ((cols - 1) * 44) / 2, ON_GROUND, r * 52 - ((rows - 1) * 52) / 2]} yaw={0.5} livery={livery} covers outline={r < 2} />;
    })}
  </group>
);

/** Fan angle for a turning engine. */
export const fanAt = (frame: number, rpm = 0.25) => frame * rpm;
