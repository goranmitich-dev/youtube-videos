import { Line, Outlines } from "@react-three/drei";
import React, { useMemo } from "react";
import { useCurrentFrame } from "remotion";
import * as THREE from "three";
import { rand, toonGradient } from "../../gimli/three/toon";
import { CameraSpec, Scene3D, toScreen } from "../../gimli/three/World";
import { camAt } from "../../hyatt/three/AtriumScene";

/*
 * The agent city: a low-poly toon city with AI agent "chips" glowing on rooftops.
 * Links between chips carry messages: white bubbles (readable text), orange digit
 * streams (neuralese), red (compromised). Units are meters-ish; the city is
 * centered on the origin, ground at y = 0.
 */

export type V3 = [number, number, number];
export type Mood = "dusk" | "night" | "dawn" | "dark";
export type LinkMode = "white" | "orange" | "red" | "off";

const OUT = "#10131c";
const MOODS: Record<Mood, { sky: string; fog: string; fogRange: [number, number]; sun: { position: V3; color: string; intensity: number }; ground: string; win: number }> = {
  dusk: { sky: "linear-gradient(180deg, #23345e 0%, #5d5480 35%, #b8728a 62%, #9a6a82 100%)", fog: "#9a6a82", fogRange: [80, 230], sun: { position: [-60, 18, -40], color: "#ffb27a", intensity: 2.0 }, ground: "#3a3a4a", win: 0.7 },
  night: { sky: "linear-gradient(180deg, #070b1a 0%, #111a35 55%, #1a2440 100%)", fog: "#1a2440", fogRange: [60, 240], sun: { position: [-20, 40, 20], color: "#8fa6d6", intensity: 0.7 }, ground: "#1d2130", win: 1 },
  dawn: { sky: "linear-gradient(180deg, #2b3a63 0%, #8a8fb0 45%, #d9b3a8 75%, #c9a9ad 100%)", fog: "#c9a9ad", fogRange: [70, 280], sun: { position: [60, 14, -30], color: "#ffd2a0", intensity: 1.8 }, ground: "#4a4a55", win: 0.25 },
  dark: { sky: "linear-gradient(180deg, #05070f 0%, #0a0f1e 100%)", fog: "#0a0f1e", fogRange: [50, 200], sun: { position: [-20, 40, 20], color: "#6f84b0", intensity: 0.45 }, ground: "#15171f", win: 0.08 },
};
export const moodOf = (m: Mood) => MOODS[m];

// ---------- Layout ----------

export type Building = { i: number; x: number; z: number; w: number; d: number; h: number; color: string };
const PALETTE = ["#4a5a78", "#5b6b88", "#6c5f7a", "#56708a", "#7a6a6a", "#4f6475", "#646f86"];
const GRID = 9;
const STEP = 11;

export const BUILDINGS: Building[] = (() => {
  const out: Building[] = [];
  let i = 0;
  for (let gx = 0; gx < GRID; gx++)
    for (let gz = 0; gz < GRID; gz++) {
      const s = gx * 31 + gz * 7 + 3;
      const x = (gx - (GRID - 1) / 2) * STEP;
      const z = (gz - (GRID - 1) / 2) * STEP;
      const center = 1 - Math.min(1, Math.hypot(x, z) / 55);
      const h = 4 + rand(s) * 10 + center * 22 * rand(s + 1);
      out.push({ i: i++, x, z, w: 5 + rand(s + 2) * 3, d: 5 + rand(s + 3) * 3, h, color: PALETTE[Math.floor(rand(s + 4) * PALETTE.length)] });
    }
  return out;
})();
const B = (gx: number, gz: number) => BUILDINGS[gx * GRID + gz];

/** Named buildings, by role. */
export const NAMED = {
  bank: B(3, 3),
  store: B(5, 3),
  factory: B(2, 6),
  shipping: B(6, 7),
  insurer: B(5, 5),
  logistics: B(3, 6),
  tower: B(4, 4),
  officeA: B(3, 4),
  officeB: B(5, 4),
  storeB: B(4, 2),
  storeC: B(6, 3),
  crew: B(1, 2),
};

/** Buildings with an agent chip on the roof. */
export const AGENTS: Building[] = (() => {
  const set = new Set<number>(Object.values(NAMED).map((b) => b.i));
  for (const b of BUILDINGS) if (rand(b.i * 13 + 5) < 0.42) set.add(b.i);
  return BUILDINGS.filter((b) => set.has(b.i));
})();
export const chipPos = (b: Building): V3 => [b.x, b.h + 1.1, b.z];

/** Links between nearby agents (each agent to its two nearest neighbors), plus the named pairs. */
export type Link = { a: Building; b: Building; k: number };
export const LINKS: Link[] = (() => {
  const key = new Set<string>();
  const out: Link[] = [];
  const add = (a: Building, b: Building) => {
    const id = [a.i, b.i].sort((p, q) => p - q).join("-");
    if (a.i === b.i || key.has(id)) return;
    key.add(id);
    out.push({ a, b, k: out.length });
  };
  add(NAMED.bank, NAMED.store);
  add(NAMED.factory, NAMED.shipping);
  add(NAMED.officeA, NAMED.officeB);
  add(NAMED.storeB, NAMED.store);
  add(NAMED.storeC, NAMED.store);
  for (const a of AGENTS) {
    const near = AGENTS.filter((b) => b !== a)
      .map((b) => ({ b, d: Math.hypot(a.x - b.x, a.z - b.z) }))
      .sort((p, q) => p.d - q.d)
      .slice(0, 2);
    for (const n of near) add(a, n.b);
  }
  return out;
})();
export const linkBetween = (a: Building, b: Building) => LINKS.find((l) => (l.a === a && l.b === b) || (l.a === b && l.b === a))!;

/** Point along a link's arc, u in [0, 1]. */
export const arcPoint = (l: Link, u: number): V3 => {
  const [ax, ay, az] = chipPos(l.a);
  const [bx, by, bz] = chipPos(l.b);
  const lift = 4 + Math.hypot(ax - bx, az - bz) * 0.25;
  return [ax + (bx - ax) * u, ay + (by - ay) * u + Math.sin(Math.PI * u) * lift, az + (bz - az) * u];
};

// ---------- Materials ----------

const useToon = (color: string, extra: Partial<THREE.MeshToonMaterialParameters> = {}) => {
  const g = toonGradient();
  return useMemo(() => new THREE.MeshToonMaterial({ color, gradientMap: g, ...extra }), [color, g]); // eslint-disable-line react-hooks/exhaustive-deps
};

let winTex: THREE.Texture | null = null;
/** Window texture: one tile = 4 columns × 6 floors of windows, lit at random (seeded). */
const windowTexture = () => {
  if (winTex) return winTex;
  const W = 64;
  const H = 96;
  const data = new Uint8Array(W * H * 4);
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++) {
      const cx = Math.floor(x / 16);
      const cy = Math.floor(y / 16);
      const lx = x % 16;
      const ly = y % 16;
      const isWin = lx >= 4 && lx < 12 && ly >= 4 && ly < 12;
      const on = isWin && rand(cx * 97 + cy * 13 + 5) < 0.55;
      const v = on ? 255 : 0;
      const i = (y * W + x) * 4;
      data[i] = v;
      data[i + 1] = Math.round(v * 0.82);
      data[i + 2] = Math.round(v * 0.55);
      data[i + 3] = 255;
    }
  winTex = new THREE.DataTexture(data, W, H);
  winTex.magFilter = THREE.LinearFilter;
  winTex.minFilter = THREE.LinearMipmapLinearFilter;
  winTex.generateMipmaps = true;
  winTex.anisotropy = 8;
  winTex.wrapS = winTex.wrapT = THREE.RepeatWrapping;
  winTex.needsUpdate = true;
  return winTex;
};

let textTex: THREE.Texture | null = null;
/** A message bubble: white card with three gray text lines. */
const bubbleTexture = () => {
  if (textTex) return textTex;
  const W = 32;
  const H = 20;
  const data = new Uint8Array(W * H * 4);
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++) {
      const line = [4, 9, 14].some((r) => y >= r && y < r + 2) && x >= 4 && x < (y >= 14 ? 20 : 28);
      const v = line ? 90 : 248;
      const i = (y * W + x) * 4;
      data[i] = v;
      data[i + 1] = v;
      data[i + 2] = line ? 110 : 255;
      data[i + 3] = 255;
    }
  textTex = new THREE.DataTexture(data, W, H);
  textTex.magFilter = THREE.LinearFilter;
  textTex.minFilter = THREE.LinearMipmapLinearFilter;
  textTex.generateMipmaps = true;
  textTex.needsUpdate = true;
  return textTex;
};

const BuildingMesh: React.FC<{ b: Building; win: number; dim: number }> = ({ b, win, dim }) => {
  const mat = useMemo(() => {
    const t = windowTexture().clone();
    t.needsUpdate = true;
    t.repeat.set(Math.max(1, Math.round(b.w / 5)), Math.max(1, Math.round(b.h / 6)));
    t.offset.set(Math.floor(rand(b.i) * 4) / 4, Math.floor(rand(b.i + 9) * 6) / 6);
    return new THREE.MeshToonMaterial({ color: b.color, gradientMap: toonGradient(), emissive: new THREE.Color("#ffcf8a"), emissiveMap: t, emissiveIntensity: 0 });
  }, [b]);
  mat.emissiveIntensity = win * (1 - dim);
  return (
    <mesh position={[b.x, b.h / 2, b.z]} material={mat}>
      <boxGeometry args={[b.w, b.h, b.d]} />
      <Outlines thickness={1.6} color={OUT} />
    </mesh>
  );
};

export const CHIP = { white: "#e8f4ff", cyan: "#5fd4ff", orange: "#ff9a2e", red: "#ff3b30", off: "#2a2f3a" };

/** An agent chip: a small glowing block with pins, on a roof. */
export const Chip: React.FC<{ p: V3; color: string; glow?: number; scale?: number; t?: number }> = ({ p, color, glow = 1, scale = 1, t = 0 }) => {
  const body = useToon("#1c2230");
  const mat = useMemo(() => new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 1 }), [color]);
  const halo = useMemo(() => new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.25, depthWrite: false }), [color]);
  halo.opacity = 0.22 * glow * (0.85 + 0.15 * Math.sin(t * 3 + p[0]));
  mat.opacity = 0.35 + 0.65 * glow;
  return (
    <group position={p} scale={scale}>
      <mesh material={body}>
        <boxGeometry args={[1.8, 0.5, 1.8]} />
        <Outlines thickness={1.4} color={OUT} />
      </mesh>
      <mesh material={mat} position={[0, 0.28, 0]}>
        <boxGeometry args={[1.1, 0.12, 1.1]} />
      </mesh>
      {[-0.6, 0, 0.6].flatMap((o) => [
        <mesh key={`a${o}`} material={body} position={[o, -0.05, 1.05]}>
          <boxGeometry args={[0.16, 0.12, 0.35]} />
        </mesh>,
        <mesh key={`b${o}`} material={body} position={[o, -0.05, -1.05]}>
          <boxGeometry args={[0.16, 0.12, 0.35]} />
        </mesh>,
      ])}
      {glow > 0.02 ? (
        <mesh material={halo} position={[0, 0.3, 0]}>
          <sphereGeometry args={[1.7, 16, 12]} />
        </mesh>
      ) : null}
    </group>
  );
};

/** Packets moving along a link. White: chunky readable bubbles. Orange: dense digit streams. */
const Packets: React.FC<{ l: Link; mode: LinkMode; t: number; p: number; speed?: number }> = ({ l, mode, t, p, speed = 1 }) => {
  const white = useMemo(() => new THREE.MeshBasicMaterial({ map: bubbleTexture() }), []);
  const orange = useMemo(() => new THREE.MeshBasicMaterial({ color: "#ffa640" }), []);
  const red = useMemo(() => new THREE.MeshBasicMaterial({ color: "#ff4b3e" }), []);
  if (mode === "off" || p <= 0) return null;
  const n = mode === "white" ? 2 : 9;
  const rate = (mode === "white" ? 0.22 : 0.55) * speed;
  const items = [];
  for (let k = 0; k < n; k++) {
    const dir = k % 2 === 0 || mode !== "white" ? 1 : -1;
    let u = (t * rate + k / n + l.k * 0.137) % 1;
    if (dir < 0) u = 1 - u;
    if (u > p) continue;
    const pos = arcPoint(l, u);
    items.push(
      mode === "white" ? (
        <mesh key={k} position={pos} material={white}>
          <boxGeometry args={[1.8, 1.1, 0.25]} />
          <Outlines thickness={1.2} color={OUT} />
        </mesh>
      ) : (
        <mesh key={k} position={pos} material={mode === "red" ? red : orange}>
          <boxGeometry args={[0.38, 0.38, 0.38]} />
        </mesh>
      ),
    );
  }
  return <>{items}</>;
};

export type LinkState = { mode: LinkMode; p?: number; speed?: number };

export type CityProps = {
  mood?: Mood;
  /** Window light (0–1), overrides the mood's default. */
  win?: number;
  /** Per-link state; default for all links. */
  link?: (l: Link) => LinkState;
  /** Chip color and glow by building. */
  chip?: (b: Building) => { color: string; glow: number };
  /** Darken a building's windows (0–1). */
  dim?: (b: Building) => number;
  t: number;
  children?: React.ReactNode;
};

const LinkLine: React.FC<{ l: Link; mode: LinkMode; p: number }> = ({ l, mode, p }) => {
  const pts = useMemo(() => Array.from({ length: 25 }, (_, i) => arcPoint(l, i / 24)), [l]);
  if (mode === "off" || p <= 0) return null;
  const cut = Math.max(2, Math.round(p * 25));
  const color = mode === "white" ? "#cfe6ff" : mode === "orange" ? "#ff9a2e" : "#ff4b3e";
  return <Line points={pts.slice(0, cut)} color={color} lineWidth={mode === "white" ? 1.6 : 2.4} transparent opacity={mode === "white" ? 0.5 : 0.75} />;
};

export const City: React.FC<CityProps> = ({ mood = "dusk", win, link = (): LinkState => ({ mode: "white" }), chip = () => ({ color: CHIP.cyan, glow: 1 }), dim = () => 0, t, children }) => {
  const M = MOODS[mood];
  const ground = useToon(M.ground);
  const road = useToon("#2a2d38");
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.02, 0]} material={ground}>
        <planeGeometry args={[1600, 1600]} />
      </mesh>
      {Array.from({ length: GRID + 1 }, (_, k) => (k - GRID / 2) * STEP).flatMap((c) => [
        <mesh key={`x${c}`} rotation={[-Math.PI / 2, 0, 0]} position={[c, 0, 0]} material={road}>
          <planeGeometry args={[2.4, GRID * STEP + 20]} />
        </mesh>,
        <mesh key={`z${c}`} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.005, c]} material={road}>
          <planeGeometry args={[GRID * STEP + 20, 2.4]} />
        </mesh>,
      ])}
      {BUILDINGS.map((b) => (
        <BuildingMesh key={b.i} b={b} win={win ?? M.win} dim={dim(b)} />
      ))}
      {AGENTS.map((b) => {
        const c = chip(b);
        return <Chip key={b.i} p={chipPos(b)} color={c.color} glow={c.glow} t={t} />;
      })}
      {LINKS.map((l) => {
        const s = link(l);
        return (
          <group key={l.k}>
            <LinkLine l={l} mode={s.mode} p={s.p ?? 1} />
            <Packets l={l} mode={s.mode} p={s.p ?? 1} t={t} speed={s.speed} />
          </group>
        );
      })}
      {children}
    </group>
  );
};

export type CityShotProps = Omit<CityProps, "t"> & { d: number; from: CameraSpec; to?: CameraSpec; f0?: number; t0?: number; overlay?: (cam: CameraSpec, f: number) => React.ReactNode };

/** The city with a smooth camera move; overlay gets the camera for 2D labels pinned to 3D points. */
export const CityShot: React.FC<CityShotProps> = ({ d, from, to = from, f0 = 0, t0 = 0, overlay, mood = "dusk", ...props }) => {
  const f = useCurrentFrame() + f0;
  const cam = camAt(from, to, d, f);
  const M = MOODS[mood];
  return (
    <>
      <Scene3D camera={cam} sky={M.sky} fog={M.fog} fogRange={M.fogRange} sun={M.sun}>
        <City mood={mood} t={t0 + f / 30} {...props} />
      </Scene3D>
      {overlay?.(cam, f)}
    </>
  );
};

export { toScreen };
export type { CameraSpec };

/** Camera presets. */
export const CAM = {
  high: { position: [70, 85, 95], target: [0, 4, 0], fov: 40 } as CameraSpec,
  higher: { position: [90, 120, 130], target: [0, 0, 0], fov: 40 } as CameraSpec,
  street: (b: Building, dx = 32, dy = 14, dz = 44): CameraSpec => ({ position: [b.x + dx, b.h + dy, b.z + dz], target: [b.x, b.h * 0.7, b.z], fov: 42 }),
  between: (a: Building, b: Building, back = 34, up = 14): CameraSpec => {
    const mx = (a.x + b.x) / 2;
    const mz = (a.z + b.z) / 2;
    const dx = b.x - a.x;
    const dz = b.z - a.z;
    const len = Math.hypot(dx, dz) || 1;
    const nx = -dz / len;
    const nz = dx / len;
    const y = Math.max(a.h, b.h);
    return { position: [mx + nx * back, y + up, mz + nz * back], target: [mx, y + 2, mz], fov: 40 };
  },
};
