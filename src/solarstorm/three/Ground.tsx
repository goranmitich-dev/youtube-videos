import { Line } from "@react-three/drei";
import React, { useMemo } from "react";
import * as THREE from "three";
import { Scene3D } from "../../gimli/three/World";
import type { CameraSpec } from "../../gimli/three/World";
import { camAt, orbit } from "../../molasses-alt/three/Waterfront";
import { rng } from "../../orbit/three/Space";
import { Ol, useToon } from "../../soyuz11/three/Craft";

/*
 * Ground scenes: the small town at night under the aurora (and the same town in the morning), and the
 * transformer yard (a big power transformer on its pad, a pickup for scale, a heavy-haul trailer, three
 * smaller emergency units on road trailers). No people anywhere: yards have tripods and porch lights.
 */

export { camAt, orbit };
export type { CameraSpec };
export type V3 = [number, number, number];

const Box: React.FC<{ p: V3; s: V3; c: string; rot?: V3; ol?: boolean; e?: string; ei?: number }> = ({ p, s, c, rot = [0, 0, 0], ol = true, e, ei = 0 }) => {
  const m = useToon(c, e ? { emissive: new THREE.Color(e), emissiveIntensity: ei } : {});
  return (
    <mesh position={p} rotation={rot} material={m}>
      <boxGeometry args={s} />
      {ol ? <Ol /> : null}
    </mesh>
  );
};
const Cyl: React.FC<{ p: V3; r: number; h: number; c: string; rot?: V3; r2?: number; seg?: number; ol?: boolean }> = ({ p, r, h, c, rot = [0, 0, 0], r2, seg = 14, ol = true }) => {
  const m = useToon(c);
  return (
    <mesh position={p} rotation={rot} material={m}>
      <cylinderGeometry args={[r2 ?? r, r, h, seg]} />
      {ol ? <Ol /> : null}
    </mesh>
  );
};
const Glow: React.FC<{ p: V3; s: V3; c: string; o?: number }> = ({ p, s, c, o = 1 }) =>
  o > 0.01 ? (
    <mesh position={p}>
      <boxGeometry args={s} />
      <meshBasicMaterial color={c} transparent={o < 1} opacity={o} />
    </mesh>
  ) : null;

// =====================================================================
// Aurora curtains
// =====================================================================

const curtainMaterial = () =>
  new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    blending: THREE.AdditiveBlending,
    fog: false,
    uniforms: { o: { value: 1 }, t: { value: 0 }, red: { value: 0.6 }, seed: { value: 0 } },
    vertexShader: `uniform float t; uniform float seed; varying vec2 vUv;
      void main(){ vUv = uv; vec3 p = position; float w = sin(p.x*0.045 + t*0.5 + seed)*9.0 + sin(p.x*0.11 - t*0.35 + seed*2.0)*4.0; p.z += w*(0.4 + 0.6*uv.y); gl_Position = projectionMatrix*modelViewMatrix*vec4(p,1.0); }`,
    fragmentShader: `uniform float o; uniform float t; uniform float red; uniform float seed; varying vec2 vUv;
      void main(){ float rays = 0.55 + 0.45*sin(vUv.x*210.0 + seed*7.0 + sin(vUv.x*31.0 + t*0.6)*2.5); float ends = smoothstep(0.0, 0.12, vUv.x)*smoothstep(1.0, 0.88, vUv.x);
        float v = smoothstep(0.0, 0.08, vUv.y)*pow(1.0 - vUv.y, 0.8); float k = smoothstep(0.2, 0.6, vUv.y)*red; float a = v*rays*ends*o*(1.0 + 0.9*k);
        vec3 c = mix(vec3(0.22, 0.95, 0.48), vec3(1.0, 0.18, 0.24), k); gl_FragColor = vec4(c*a*1.6, a); }`,
  });

/** Aurora curtains across the northern sky (toward -Z). o 0..1; `red` 0..1 adds the red upper part; `rise` 0..1 lifts them from the horizon. */
export const Aurora: React.FC<{ o?: number; t?: number; red?: number; rise?: number; n?: number }> = ({ o = 1, t = 0, red = 0.7, rise = 1, n = 5 }) => {
  const mats = useMemo(() => Array.from({ length: n }, () => curtainMaterial()), [n]);
  if (o < 0.01) return null;
  return (
    <group>
      {mats.map((m, i) => {
        m.uniforms.o.value = o * (0.55 + 0.45 * Math.sin(t * 0.4 + i * 1.7) ** 2) * (i === 0 ? 1 : 0.85);
        m.uniforms.t.value = t;
        m.uniforms.red.value = red;
        m.uniforms.seed.value = i * 2.3;
        const h = 90 + i * 16;
        return (
          <mesh key={i} material={m} position={[-40 + i * 34 - 20, 14 + i * 7 - (1 - rise) * 70 + h / 2, -150 - i * 34]} rotation={[0.18, 0.12 * (i - 2), 0]}>
            <planeGeometry args={[420, h, 120, 1]} />
          </mesh>
        );
      })}
    </group>
  );
};

// =====================================================================
// The town
// =====================================================================

type HouseSpec = { x: number; z: number; w: number; d: number; h: number; rot: number; c: string; roof: string; tripod: boolean };
const HOUSES: HouseSpec[] = (() => {
  const r = rng(42);
  const walls = ["#c9c2ad", "#b7c4cf", "#d2b99a", "#a9b8a4", "#cfc8c0", "#bfae96"];
  const roofs = ["#5b3d35", "#3f4756", "#4d4a44", "#6a4a3a"];
  const out: HouseSpec[] = [];
  for (let row = 0; row < 3; row++)
    for (let i = 0; i < 6; i++) {
      const x = -44 + i * 17.5 + (r() - 0.5) * 3 + (row % 2) * 6;
      const z = -4 - row * 20 + (r() - 0.5) * 3;
      out.push({ x, z, w: 6.5 + r() * 2.5, d: 5.5 + r() * 2, h: 3.1 + r() * 1.2, rot: (r() - 0.5) * 0.25, c: walls[Math.floor(r() * walls.length)], roof: roofs[Math.floor(r() * roofs.length)], tripod: row === 0 ? i % 2 === 0 || i === 3 : r() < 0.45 });
    }
  return out;
})();

const roofGeom = (() => {
  let g: THREE.BufferGeometry | null = null;
  return () => {
    if (!g) {
      // a gabled prism 1 wide (x), 1 high (y), 1 deep (z), base at y=0
      const s = new THREE.Shape();
      s.moveTo(-0.5, 0);
      s.lineTo(0.5, 0);
      s.lineTo(0, 1);
      s.closePath();
      g = new THREE.ExtrudeGeometry(s, { depth: 1, bevelEnabled: false });
      g.translate(0, 0, -0.5);
    }
    return g;
  };
})();

const House: React.FC<{ h: HouseSpec; lit: number; porch: number; night: boolean; tv?: number; idx: number }> = ({ h, lit, porch, night, tv = 0, idx }) => {
  const wall = useToon(night ? shade(h.c, 0.42) : h.c);
  const roof = useToon(night ? shade(h.roof, 0.5) : h.roof);
  const win = lit > 0.01 ? "#f4b860" : night ? "#151b2b" : "#6f8196";
  const wins: [number, number][] = [[-h.w * 0.27, 1.6], [h.w * 0.27, 1.6]];
  const litWin = (k: number) => ((idx * 7 + k * 3) % 5) / 5 < 0.25 + 0.75 * lit;
  return (
    <group position={[h.x, 0, h.z]} rotation={[0, h.rot, 0]}>
      <mesh position={[0, h.h / 2, 0]} material={wall}>
        <boxGeometry args={[h.w, h.h, h.d]} />
        <Ol />
      </mesh>
      <mesh position={[0, h.h, 0]} scale={[h.w + 0.8, 2.3, h.d + 0.8]} geometry={roofGeom()} material={roof}>
        <Ol />
      </mesh>
      {wins.map(([wx, wy], k) => (
        <Glow key={k} p={[wx, wy, h.d / 2 + 0.06]} s={[1.3, 1.2, 0.08]} c={lit > 0.01 && litWin(k) ? win : night ? "#151b2b" : "#6f8196"} />
      ))}
      {tv > 0.01 ? (
        <group position={[wins[1][0], wins[1][1], h.d / 2 + 0.12]}>
          <Glow p={[0, 0, 0]} s={[1.1, 0.8, 0.04]} c="#12203a" />
          <Glow p={[0, 0.12, 0.03]} s={[1.0, 0.22, 0.02]} c="#4be38a" o={tv} />
          <Glow p={[0, 0.3, 0.03]} s={[1.0, 0.14, 0.02]} c="#e2483b" o={tv * 0.9} />
          <Glow p={[0, -0.22, 0.03]} s={[1.0, 0.3, 0.02]} c="#0a1020" o={tv} />
        </group>
      ) : null}
      {/* door and porch light */}
      <Glow p={[0, 1.05, h.d / 2 + 0.06]} s={[1.0, 2.1, 0.08]} c={night ? "#2a2018" : "#5a4030"} />
      {porch > 0.01 ? (
        <>
          <mesh position={[0.85, 2.35, h.d / 2 + 0.3]}>
            <sphereGeometry args={[0.16, 10, 8]} />
            <meshBasicMaterial color="#ffd89a" />
          </mesh>
          <mesh position={[0.85, 2.35, h.d / 2 + 0.3]}>
            <sphereGeometry args={[0.9, 12, 10]} />
            <meshBasicMaterial color="#ffb85a" transparent opacity={0.16 * porch} depthWrite={false} />
          </mesh>
          <mesh position={[0, 0.03, h.d / 2 + 2.2]} rotation={[-Math.PI / 2, 0, 0]}>
            <circleGeometry args={[2.6, 20]} />
            <meshBasicMaterial color="#ffb85a" transparent opacity={0.1 * porch} depthWrite={false} />
          </mesh>
        </>
      ) : null}
      {h.tripod ? <Tripod position={[h.w * 0.3 + 1.4, 0, h.d / 2 + 4.2 + (idx % 3)]} glow={night ? 1 : 0} /> : null}
    </group>
  );
};

const shade = (hex: string, k: number) => {
  const c = new THREE.Color(hex).multiplyScalar(k);
  c.b = Math.min(1, c.b * 1.25 + 0.02);
  return `#${c.getHexString()}`;
};

/** A phone on a tripod, pointed up at the sky (no person). */
export const Tripod: React.FC<{ position: V3; glow?: number; scale?: number }> = ({ position, glow = 1, scale = 1 }) => (
  <group position={position} scale={scale}>
    {[0, 2.1, 4.2].map((a) => (
      <mesh key={a} position={[Math.cos(a) * 0.3, 0.62, Math.sin(a) * 0.3]} rotation={[Math.sin(a) * 0.45, 0, -Math.cos(a) * 0.45]}>
        <cylinderGeometry args={[0.025, 0.025, 1.3, 6]} />
        <meshBasicMaterial color="#1b1e26" />
      </mesh>
    ))}
    <mesh position={[0, 1.38, 0]} rotation={[-0.9, 0, 0]}>
      <boxGeometry args={[0.2, 0.38, 0.03]} />
      <meshBasicMaterial color="#0c0e14" />
    </mesh>
    <mesh position={[0, 1.38, 0.012]} rotation={[-0.9, 0, 0]}>
      <boxGeometry args={[0.16, 0.32, 0.03]} />
      <meshBasicMaterial color={glow > 0.5 ? "#7fe0a8" : "#27324a"} />
    </mesh>
  </group>
);

/** A lattice transmission tower (simplified): two legs meeting, three crossarms. */
export const Tower: React.FC<{ position: V3; h?: number; dark?: boolean; rot?: number }> = ({ position, h = 22, dark = true, rot = 0 }) => {
  const c = dark ? "#0d111c" : "#6d7480";
  const leg = (sx: number) => (
    <mesh key={sx} position={[sx * h * 0.055, h / 2, 0]} rotation={[0, 0, -sx * 0.11]}>
      <boxGeometry args={[0.28, h, 0.28]} />
      <meshBasicMaterial color={c} />
    </mesh>
  );
  return (
    <group position={position} rotation={[0, rot, 0]}>
      {leg(-1)}
      {leg(1)}
      {[0.62, 0.78, 0.94].map((k, i) => (
        <mesh key={k} position={[0, h * k, 0]}>
          <boxGeometry args={[h * (0.42 - i * 0.07), 0.22, 0.22]} />
          <meshBasicMaterial color={c} />
        </mesh>
      ))}
      {[0.2, 0.4].map((k) => (
        <mesh key={k} position={[0, h * k, 0]}>
          <boxGeometry args={[h * 0.11 * (1 - k) * 2, 0.16, 0.16]} />
          <meshBasicMaterial color={c} />
        </mesh>
      ))}
    </group>
  );
};

/** Wires sagging between towers (three levels). */
export const Wires: React.FC<{ pts: V3[]; h?: number; color?: string; width?: number }> = ({ pts, h = 22, color = "#0d111c", width = 1.2 }) => {
  const lines = useMemo(() => {
    const out: V3[][] = [];
    for (const [k, half] of [[0.62, 0.2], [0.78, 0.165], [0.94, 0.13]] as const)
      for (const s of [-1, 1]) {
        const line: V3[] = [];
        for (let i = 0; i < pts.length - 1; i++) {
          const a = pts[i];
          const b = pts[i + 1];
          for (let j = 0; j <= 14; j++) {
            const u = j / 14;
            line.push([a[0] + (b[0] - a[0]) * u, h * k - 0.3 - 3.2 * 4 * u * (1 - u), a[2] + (b[2] - a[2]) * u + s * h * half]);
          }
        }
        out.push(line);
      }
    return out;
  }, [pts, h]);
  return (
    <>
      {lines.map((l, i) => (
        <Line key={i} points={l} color={color} lineWidth={width} />
      ))}
    </>
  );
};

export type TownMood = "night" | "morning";
const SKY: Record<TownMood, string> = {
  night: "linear-gradient(180deg, #04060f 0%, #070d1f 45%, #0c1730 78%, #13203c 100%)",
  morning: "linear-gradient(180deg, #5f86b8 0%, #9fc0dc 45%, #f3d9ae 80%, #f6c98a 100%)",
};

/**
 * The town. `lights` 0..1: lit windows and streetlights; `porch` 0..1: porch lights; `aurora` 0..1 with `red` and `rise`;
 * `glow` 0..1: a faint green glow low in the north before the curtains rise; `tv` 0..1: a TV in one front window.
 */
export const Town: React.FC<{ camera: CameraSpec; frame: number; mood?: TownMood; lights?: number; porch?: number; aurora?: number; red?: number; rise?: number; glow?: number; tv?: number; tractor?: number; children?: React.ReactNode }> = ({ camera, frame, mood = "night", lights = 0.5, porch = 0, aurora = 0, red = 0.7, rise = 1, glow = 0, tv = 0, tractor = 0, children }) => {
  const night = mood === "night";
  const t = frame / 30;
  const stars = useMemo(() => {
    const r = rng(8);
    const pos: number[] = [];
    for (let i = 0; i < 500; i++) {
      const a = r() * Math.PI * 2;
      const e = 0.08 + r() * 1.3;
      pos.push(Math.cos(a) * Math.cos(e) * 700, Math.sin(e) * 700, Math.sin(a) * Math.cos(e) * 700);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(pos), 3));
    return g;
  }, []);
  const towerPts: V3[] = [[-150, 0, -92], [-90, 0, -96], [-30, 0, -99], [30, 0, -99], [90, 0, -96], [150, 0, -92]];
  const aur = aurora * (0.9 + 0.1 * Math.sin(t * 0.7));
  return (
    <Scene3D camera={{ far: 3000, ...camera }} sky={SKY[mood]} fog={night ? "#0a1226" : "#e9d3ae"} fogRange={night ? [90, 520] : [120, 600]} sun={night ? { position: [-20, 40, -60], color: aurora > 0.2 ? "#8fe8b0" : "#8aa0d0", intensity: 0.5 + 0.9 * aurora } : { position: [60, 26, 30], color: "#ffe2b0", intensity: 2.2 }}>
      {night ? (
        <points geometry={stars}>
          <pointsMaterial color="#dfe8ff" size={1.6} sizeAttenuation={false} transparent opacity={0.9 - 0.45 * aurora} fog={false} />
        </points>
      ) : null}
      {night && glow > 0.01 ? (
        <mesh position={[0, 16, -420]}>
          <planeGeometry args={[1400, 90]} />
          <meshBasicMaterial color="#3fe08a" transparent opacity={0.14 * glow} depthWrite={false} fog={false} />
        </mesh>
      ) : null}
      <Aurora o={night ? aur : 0} t={t} red={red} rise={rise} />
      {/* ground, road, yards */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.2, -60]}>
        <planeGeometry args={[1400, 900]} />
        <meshToonMaterial color={night ? "#0d1a1c" : "#7f9a5c"} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 12]}>
        <planeGeometry args={[400, 7]} />
        <meshToonMaterial color={night ? "#161a24" : "#5d6068"} />
      </mesh>
      {/* far hills */}
      {[-260, -120, 40, 190, 330].map((x, i) => (
        <mesh key={x} position={[x, -6, -260 - (i % 2) * 40]} scale={[1, 0.22, 0.5]}>
          <sphereGeometry args={[110 + (i % 3) * 30, 16, 10]} />
          <meshBasicMaterial color={night ? "#060a14" : "#6f8a6a"} />
        </mesh>
      ))}
      {HOUSES.map((h, i) => (
        <House key={i} h={h} idx={i} night={night} lit={lights} porch={porch * (i % 4 === 1 ? 0.6 : 1)} tv={i === 2 ? tv : 0} />
      ))}
      {/* street lights along the road */}
      {[-52, -26, 0, 26, 52].map((x) => (
        <group key={x} position={[x, 0, 8]}>
          <mesh position={[0, 2.6, 0]}>
            <cylinderGeometry args={[0.07, 0.09, 5.2, 6]} />
            <meshBasicMaterial color={night ? "#0e121c" : "#4b505a"} />
          </mesh>
          <mesh position={[0, 5.15, 0.5]}>
            <boxGeometry args={[0.25, 0.12, 1.1]} />
            <meshBasicMaterial color={night ? "#0e121c" : "#4b505a"} />
          </mesh>
          {night && lights > 0.05 ? (
            <>
              <mesh position={[0, 5.05, 0.95]}>
                <sphereGeometry args={[0.18, 8, 6]} />
                <meshBasicMaterial color="#ffe1a8" />
              </mesh>
              <mesh position={[0, 0.05, 1.6]} rotation={[-Math.PI / 2, 0, 0]}>
                <circleGeometry args={[4.2, 20]} />
                <meshBasicMaterial color="#ffc978" transparent opacity={0.13 * lights} depthWrite={false} />
              </mesh>
            </>
          ) : null}
        </group>
      ))}
      {/* water tower */}
      <group position={[46, 0, -62]}>
        {[[-2.6, -2.6], [2.6, -2.6], [-2.6, 2.6], [2.6, 2.6]].map(([x, z], i) => (
          <mesh key={i} position={[x, 9, z]}>
            <cylinderGeometry args={[0.22, 0.3, 18, 6]} />
            <meshBasicMaterial color={night ? "#0c101a" : "#7d8490"} />
          </mesh>
        ))}
        <mesh position={[0, 21, 0]}>
          <cylinderGeometry args={[5.2, 5.2, 6.5, 16]} />
          <meshToonMaterial color={night ? "#1a2233" : "#c9d2dc"} />
          <Ol />
        </mesh>
        <mesh position={[0, 25.6, 0]}>
          <coneGeometry args={[5.5, 2.8, 16]} />
          <meshToonMaterial color={night ? "#141b2a" : "#a9b4c0"} />
          <Ol />
        </mesh>
      </group>
      {/* the transmission line on the horizon */}
      {towerPts.map((p, i) => (
        <Tower key={i} position={p} dark={night} />
      ))}
      <Wires pts={towerPts} color={night ? "#0d111c" : "#5a606c"} />
      {/* a few trees */}
      {[[-60, -14], [-33, -30], [14, -34], [62, -12], [70, -40], [-70, -44], [-8, -52]].map(([x, z], i) => (
        <group key={i} position={[x, 0, z]}>
          <mesh position={[0, 1.6, 0]}>
            <cylinderGeometry args={[0.25, 0.35, 3.2, 6]} />
            <meshBasicMaterial color={night ? "#0a0d14" : "#5a4532"} />
          </mesh>
          <mesh position={[0, 5.2, 0]}>
            <icosahedronGeometry args={[2.8 + (i % 3) * 0.5, 0]} />
            <meshToonMaterial color={night ? "#0c1a18" : "#4f8a4a"} />
          </mesh>
        </group>
      ))}
      {tractor > 0.01 ? <Tractor position={[-64, 0, 2]} night={night} /> : null}
      {children}
    </Scene3D>
  );
};

/** A parked tractor beside a small barn. */
export const Tractor: React.FC<{ position: V3; night?: boolean }> = ({ position, night = true }) => (
  <group position={position}>
    <Box p={[-7, 3, -3]} s={[9, 6, 8]} c={night ? "#3a1c1c" : "#a03a2e"} />
    <mesh position={[-7, 6, -3]} scale={[9.8, 3, 8.8]} geometry={roofGeom()}>
      <meshToonMaterial color={night ? "#1b1f2a" : "#5b6470"} />
      <Ol />
    </mesh>
    <Box p={[1.2, 1.5, 0]} s={[3.2, 1.3, 1.5]} c={night ? "#1f4a2a" : "#3f9a4a"} />
    <Box p={[0.2, 2.7, 0]} s={[1.5, 1.6, 1.4]} c={night ? "#16243a" : "#9fb8d0"} />
    {[[0.1, 0.95, 1.05], [0.1, 0.95, -1.05], [2.3, 0.6, -0.8], [2.3, 0.6, 0.8]].map(([x, r, z], i) => (
      <mesh key={i} position={[x, r, z]} rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[r, r, 0.5, 14]} />
        <meshBasicMaterial color="#0b0c10" />
      </mesh>
    ))}
  </group>
);

// =====================================================================
// The transformer yard
// =====================================================================

/** One porcelain bushing standing on +Y. */
const Bushing: React.FC<{ p: V3; h?: number; tilt?: number }> = ({ p, h = 3.2, tilt = 0 }) => (
  <group position={p} rotation={[0, 0, tilt]}>
    <Cyl p={[0, 0.25, 0]} r={0.42} h={0.5} c="#7b848d" />
    {Array.from({ length: 6 }, (_, i) => (
      <Cyl key={i} p={[0, 0.7 + i * (h - 1) / 6, 0]} r={0.36 - i * 0.025} r2={0.2 - i * 0.012} h={(h - 1) / 6 - 0.04} c="#8a4a2e" ol={false} />
    ))}
    <Cyl p={[0, h - 0.05, 0]} r={0.09} h={0.5} c="#c9ced4" />
  </group>
);

/**
 * A large power transformer: tank about 9 m long, radiator banks on both sides, an oil conservator on top,
 * three high-voltage bushings. `hot` 0..1 tints the tank; `live` 0..1 lights a small status lamp.
 */
export const Transformer: React.FC<{ position?: V3; rotation?: V3; scale?: number; hot?: number; live?: number; small?: boolean }> = ({ position = [0, 0, 0], rotation = [0, 0, 0], scale = 1, hot = 0, live = 0, small = false }) => {
  const tank = new THREE.Color("#7f8f86").lerp(new THREE.Color("#c2603a"), hot);
  const tc = `#${tank.getHexString()}`;
  const L = small ? 5 : 9;
  return (
    <group position={position} rotation={rotation} scale={scale}>
      <Box p={[0, 2.4, 0]} s={[L, 4.2, 3.6]} c={tc} />
      <Box p={[0, 4.65, 0]} s={[L + 0.3, 0.3, 3.9]} c="#6c7a72" />
      <Box p={[0, 0.2, 0]} s={[L + 0.4, 0.4, 3.2]} c="#4e5850" />
      {/* stiffener ribs */}
      {Array.from({ length: small ? 3 : 5 }, (_, i) => {
        const x = -L / 2 + (L / ((small ? 3 : 5) + 1)) * (i + 1);
        return [-1, 1].map((s) => <Box key={`${i}${s}`} p={[x, 2.4, s * 1.86]} s={[0.22, 4, 0.14]} c="#6c7a72" ol={false} />);
      })}
      {/* radiator banks */}
      {[-1, 1].map((s) => (
        <group key={s} position={[0, 2.3, s * (small ? 2.5 : 2.9)]}>
          {Array.from({ length: small ? 8 : 14 }, (_, i) => (
            <Box key={i} p={[-L / 2 + 0.5 + i * ((L - 1) / ((small ? 8 : 14) - 1)), 0, 0]} s={[0.12, 3.3, small ? 1.0 : 1.5]} c="#aab4ae" ol={false} />
          ))}
          <Box p={[0, 1.75, 0]} s={[L - 0.4, 0.22, 0.3]} c="#7b848d" ol={false} />
          <Box p={[0, -1.75, 0]} s={[L - 0.4, 0.22, 0.3]} c="#7b848d" ol={false} />
        </group>
      ))}
      {/* conservator */}
      <Cyl p={[-L * 0.18, 6.3, -0.9]} r={0.75} h={L * 0.55} c="#aab4ae" rot={[0, 0, Math.PI / 2]} />
      <Box p={[-L * 0.4, 5.5, -0.9]} s={[0.2, 1.4, 0.2]} c="#6c7a72" ol={false} />
      <Box p={[L * 0.06, 5.5, -0.9]} s={[0.2, 1.4, 0.2]} c="#6c7a72" ol={false} />
      {[-0.3, 0, 0.3].map((k, i) => (
        <Bushing key={i} p={[k * L * 0.8 + L * 0.06, 4.8, 0.9]} h={small ? 2.4 : 3.4} tilt={(i - 1) * -0.14} />
      ))}
      {[-0.2, 0.05, 0.3].map((k, i) => (
        <Bushing key={i} p={[k * L * 0.7 + L * 0.2, 4.8, -0.2]} h={1.5} />
      ))}
      <Box p={[L / 2 + 0.35, 2, 0.9]} s={[0.7, 1.9, 1.2]} c="#59625c" />
      <mesh position={[L / 2 + 0.72, 2.5, 0.9]}>
        <sphereGeometry args={[0.13, 8, 6]} />
        <meshBasicMaterial color={live > 0.5 ? "#3ccf6e" : "#3a4048"} />
      </mesh>
    </group>
  );
};

/** A pickup truck (about 5.5 m long), for scale. Faces +X. */
export const Pickup: React.FC<{ position?: V3; rotation?: V3; color?: string }> = ({ position = [0, 0, 0], rotation = [0, 0, 0], color = "#d8dde2" }) => (
  <group position={position} rotation={rotation}>
    <Box p={[0, 0.85, 0]} s={[5.4, 0.8, 1.9]} c={color} />
    <Box p={[0.7, 1.6, 0]} s={[1.9, 0.75, 1.75]} c={color} />
    <Glow p={[0.7, 1.62, 0]} s={[1.6, 0.5, 1.8]} c="#22303f" />
    <Box p={[-1.7, 1.3, 0]} s={[1.95, 0.12, 1.7]} c="#3a3f46" ol={false} />
    {[[-1.7, 1], [-1.7, -1], [1.7, 1], [1.7, -1]].map(([x, z], i) => (
      <mesh key={i} position={[x, 0.42, z * 0.92]} rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[0.42, 0.42, 0.3, 14]} />
        <meshBasicMaterial color="#0b0c10" />
      </mesh>
    ))}
  </group>
);

/** A heavy-haul trailer: a long low deck on many axles with a tractor unit at +X. `axles` per bogie. */
export const HeavyHaul: React.FC<{ position?: V3; rotation?: V3; len?: number; axles?: number; truck?: boolean; children?: React.ReactNode }> = ({ position = [0, 0, 0], rotation = [0, 0, 0], len = 26, axles = 9, truck = true, children }) => (
  <group position={position} rotation={rotation}>
    <Box p={[0, 1.15, 0]} s={[len, 0.5, 3.4]} c="#b8442e" />
    <Box p={[0, 0.85, 0]} s={[len - 1, 0.3, 1.2]} c="#6a2a1e" ol={false} />
    {Array.from({ length: axles * 2 }, (_, i) => {
      const k = i < axles ? i : i - axles;
      const x = (i < axles ? -1 : 1) * (len / 2 - 1 - k * 1.25);
      return [-1.35, -0.6, 0.6, 1.35].map((z) => (
        <mesh key={`${i}${z}`} position={[x, 0.5, z]} rotation={[Math.PI / 2, 0, 0]}>
          <cylinderGeometry args={[0.5, 0.5, 0.42, 12]} />
          <meshBasicMaterial color="#0b0c10" />
        </mesh>
      ));
    })}
    {truck ? (
      <group position={[len / 2 + 4.2, 0, 0]}>
        <Box p={[0, 1.1, 0]} s={[7, 0.6, 2.3]} c="#3a3f46" />
        <Box p={[1.9, 2.74, 0]} s={[2.6, 2.6, 2.5]} c="#d9a02b" />
        <Glow p={[2.6, 3.14, 0]} s={[1.3, 1.1, 2.56]} c="#22303f" />
        <Box p={[-1.6, 2.04, 0]} s={[2.4, 1.2, 2.1]} c="#5a6068" />
        {[-2.6, -1.3, 2.4].map((x) =>
          [-1.15, 1.15].map((z) => (
            <mesh key={`${x}${z}`} position={[x, 0.6, z]} rotation={[Math.PI / 2, 0, 0]}>
              <cylinderGeometry args={[0.6, 0.6, 0.5, 14]} />
              <meshBasicMaterial color="#0b0c10" />
            </mesh>
          )),
        )}
      </group>
    ) : null}
    <group position={[0, 1.4, 0]}>{children}</group>
  </group>
);

/** A substation gantry bay and fence behind the pad. */
export const Substation: React.FC<{ position?: V3 }> = ({ position = [0, 0, 0] }) => (
  <group position={position}>
    {[-18, -6, 6, 18].map((x) => (
      <group key={x}>
        <Box p={[x, 6, 0]} s={[0.5, 12, 0.5]} c="#8d949d" ol={false} />
      </group>
    ))}
    <Box p={[0, 12, 0]} s={[37, 0.6, 0.6]} c="#8d949d" ol={false} />
    {[-12, 0, 12].map((x) => (
      <Cyl key={x} p={[x, 10.9, 0]} r={0.16} h={1.8} c="#8a4a2e" ol={false} />
    ))}
    {Array.from({ length: 31 }, (_, i) => (
      <Box key={i} p={[-45 + i * 3, 1.1, -9]} s={[0.12, 2.2, 0.12]} c="#6f7680" ol={false} />
    ))}
    <Box p={[0, 2.15, -9]} s={[90, 0.08, 0.08]} c="#6f7680" ol={false} />
    <Box p={[0, 1.2, -9]} s={[90, 0.08, 0.08]} c="#6f7680" ol={false} />
  </group>
);

/** The yard: gravel, a concrete pad at the origin, a day sky. Children are placed on the ground (y = 0). */
export const Yard: React.FC<{ camera: CameraSpec; children?: React.ReactNode; substation?: boolean; pad?: boolean }> = ({ camera, children, substation = true, pad = true }) => (
  <Scene3D camera={{ far: 3000, ...camera }} sky="linear-gradient(180deg, #5d86b6 0%, #a5c3dc 50%, #e6dcc2 82%, #d9cfb4 100%)" fog="#d9d2bc" fogRange={[120, 520]} sun={{ position: [40, 60, 50], color: "#fff0d0", intensity: 2.5 }}>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.3, 0]}>
      <planeGeometry args={[1600, 1200]} />
      <meshToonMaterial color="#b9b29a" />
    </mesh>
    {pad ? <Box p={[0, -0.02, 0]} s={[15, 0.4, 9]} c="#cfcabb" /> : null}
    {substation ? <Substation position={[0, 0, -16]} /> : null}
    {[-200, -80, 60, 210].map((x, i) => (
      <mesh key={x} position={[x, -8, -300 - (i % 2) * 40]} scale={[1, 0.2, 0.5]}>
        <sphereGeometry args={[120 + (i % 3) * 30, 16, 10]} />
        <meshBasicMaterial color="#9fae94" />
      </mesh>
    ))}
    {children}
  </Scene3D>
);
