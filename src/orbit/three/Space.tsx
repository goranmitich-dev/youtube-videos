import { Line, PerspectiveCamera } from "@react-three/drei";
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import React, { useEffect, useMemo } from "react";
import { AbsoluteFill, useCurrentFrame, useDelayRender, useVideoConfig } from "remotion";
import * as THREE from "three";
import type { CameraSpec } from "../../gimli/three/World";
import { colors } from "../theme";

export type V3 = [number, number, number];

/** Earth radius in scene units. Altitudes are exaggerated so the shells read. */
export const R = 10;
export const SHELL_LOW = R * 1.12; // ~340 mi (550 km)
export const SHELL_HIGH = R * 1.22; // ~500 mi (800 km)
export const GPS_R = R * 4.17;
export const GEO_R = R * 6.6;

/** Seeded random numbers (same every render: no flicker). */
export const rng = (seed: number) => {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};
const gauss = (r: () => number) => Math.sqrt(-2 * Math.log(r() + 1e-9)) * Math.cos(2 * Math.PI * r());

/** Point on a circular orbit: radius r, inclination inc, node raan, argument u (radians). */
export const orbitPoint = (r: number, inc: number, raan: number, u: number): V3 => {
  const x0 = r * Math.cos(u);
  const z0 = r * Math.sin(u);
  // tilt the orbit plane about the x axis, then turn it about y
  const y1 = z0 * Math.sin(inc);
  const z1 = z0 * Math.cos(inc);
  return [x0 * Math.cos(raan) + z1 * Math.sin(raan), y1, -x0 * Math.sin(raan) + z1 * Math.cos(raan)];
};

/** Visual orbital speed (radians per second) at radius r: inner orbits faster. */
export const omega = (r: number) => ((2 * Math.PI) / 46) * Math.pow(SHELL_LOW / r, 1.5);

// ---------- Canvas ----------

const CameraRig: React.FC<CameraSpec & { up?: V3 }> = ({ position, target, fov = 40, far = 4000, up = [0, 1, 0] }) => {
  const ref = React.useRef<THREE.PerspectiveCamera>(null);
  React.useLayoutEffect(() => {
    ref.current?.up.set(...up);
    ref.current?.lookAt(...target);
  });
  return <PerspectiveCamera ref={ref} makeDefault position={position} fov={fov} near={0.05} far={far} />;
};

const CommitSync: React.FC<{ frame: number; onDone: (frame: number) => void }> = ({ frame, onDone }) => {
  const advance = useThree((s) => s.advance);
  React.useLayoutEffect(() => {
    advance(performance.now());
    onDone(frame);
  }, [frame, advance, onDone]);
  return null;
};

export const SUN_DIR: V3 = [-0.75, 0.25, 0.6];

/** Dark space canvas: one white sun, a little fill light, no fog. */
export const SpaceCanvas: React.FC<{ camera: CameraSpec & { up?: V3 }; children: React.ReactNode; sun?: V3; bg?: string }> = ({ camera, children, sun = SUN_DIR, bg }) => {
  const { width, height } = useVideoConfig();
  const frame = useCurrentFrame();
  const { delayRender, continueRender } = useDelayRender();
  const committed = React.useRef(-1);
  const handle = React.useRef<number | null>(null);
  React.useLayoutEffect(() => {
    if (committed.current === frame) return;
    const h = delayRender(`3D frame ${frame}`);
    handle.current = h;
    return () => {
      if (handle.current === h) {
        continueRender(h);
        handle.current = null;
      }
    };
  }, [frame, delayRender, continueRender]);
  const onDone = React.useCallback(
    (f: number) => {
      committed.current = f;
      if (handle.current !== null) {
        continueRender(handle.current);
        handle.current = null;
      }
    },
    [continueRender],
  );
  return (
    <AbsoluteFill style={{ background: bg ?? `radial-gradient(ellipse at 50% 45%, ${colors.spaceLight} 0%, ${colors.space} 70%)` }}>
      <ThreeCanvas width={width} height={height} dpr={1} gl={{ alpha: true, antialias: true, preserveDrawingBuffer: true }}>
        <CameraRig {...camera} />
        <ambientLight intensity={0.22} />
        <hemisphereLight args={["#9fb8ff", "#0a0f22", 0.25]} />
        <directionalLight position={sun.map((v) => v * 100) as V3} intensity={3.4} color="#fff6e8" />
        {children}
        <CommitSync frame={frame} onDone={onDone} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

// ---------- Shared textures ----------

let dotTex: THREE.Texture | null = null;
/** Soft round dot for points. */
export const dotTexture = () => {
  if (dotTex) return dotTex;
  const s = 64;
  const data = new Uint8Array(s * s * 4);
  for (let y = 0; y < s; y++)
    for (let x = 0; x < s; x++) {
      const d = Math.hypot(x - s / 2 + 0.5, y - s / 2 + 0.5) / (s / 2);
      const a = Math.max(0, Math.min(1, (1 - d) * 2.2));
      const i = (y * s + x) * 4;
      data[i] = data[i + 1] = data[i + 2] = 255;
      data[i + 3] = Math.round(a * 255);
    }
  dotTex = new THREE.DataTexture(data, s, s);
  dotTex.needsUpdate = true;
  return dotTex;
};

let glowTex: THREE.Texture | null = null;
export const glowTexture = () => {
  if (glowTex) return glowTex;
  const s = 64;
  const data = new Uint8Array(s * s * 4);
  for (let y = 0; y < s; y++)
    for (let x = 0; x < s; x++) {
      const d = Math.hypot(x - s / 2 + 0.5, y - s / 2 + 0.5) / (s / 2);
      const a = Math.pow(Math.max(0, 1 - d), 2.2);
      const i = (y * s + x) * 4;
      data[i] = data[i + 1] = data[i + 2] = 255;
      data[i + 3] = Math.round(a * 255);
    }
  glowTex = new THREE.DataTexture(data, s, s);
  glowTex.needsUpdate = true;
  return glowTex;
};

// ---------- Points helper ----------

/** A cloud of round points, rebuilt each frame from positions and colors. */
export const Dots: React.FC<{ pos: Float32Array; col: Float32Array; size: number; opacity?: number; additive?: boolean; attenuate?: boolean }> = ({ pos, col, size, opacity = 1, additive = false, attenuate = false }) => {
  const geom = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    g.setAttribute("color", new THREE.BufferAttribute(col, 3));
    return g;
  }, [pos, col]);
  useEffect(() => () => geom.dispose(), [geom]);
  return (
    <points geometry={geom} frustumCulled={false}>
      <pointsMaterial
        size={size}
        sizeAttenuation={attenuate}
        vertexColors
        map={dotTexture()}
        transparent
        opacity={opacity}
        depthWrite={false}
        alphaTest={additive ? 0 : 0.05}
        blending={additive ? THREE.AdditiveBlending : THREE.NormalBlending}
      />
    </points>
  );
};

// ---------- Earth ----------

/** Smooth pseudo-continents (generic: no real coastlines). */
export const landValue = (x: number, y: number, z: number) =>
  Math.sin(x * 2.1 + 1.3) * Math.cos(y * 1.7 - 0.4) +
  0.7 * Math.sin(z * 2.6 + x * 1.1) +
  0.45 * Math.cos(y * 3.9 + z * 1.4 + 2.0) +
  0.25 * Math.sin(x * 6.1 - z * 5.3) +
  0.6 * Math.sin(x * 1.3 - y * 2.2 + z * 0.9 + 0.8) +
  0.18 * Math.cos(x * 9.3 + y * 7.1) -
  0.2;

const cOcean = new THREE.Color(colors.ocean);
const cOceanDeep = new THREE.Color("#0c2a52");
const cLand = new THREE.Color(colors.land);
const cSand = new THREE.Color(colors.sand);
const cIce = new THREE.Color("#e8f0f6");

const earthGeometry = (() => {
  let g: THREE.BufferGeometry | null = null;
  return () => {
    if (g) return g;
    const base = new THREE.IcosahedronGeometry(R, 22).toNonIndexed();
    const p = base.getAttribute("position");
    const col = new Float32Array(p.count * 3);
    for (let i = 0; i < p.count; i += 3) {
      // color per face (flat, low-poly)
      let cx = 0, cy = 0, cz = 0;
      for (let k = 0; k < 3; k++) {
        cx += p.getX(i + k) / 3;
        cy += p.getY(i + k) / 3;
        cz += p.getZ(i + k) / 3;
      }
      const n = Math.hypot(cx, cy, cz);
      const [ux, uy, uz] = [cx / n, cy / n, cz / n];
      const v = landValue(ux * 2.2, uy * 2.2, uz * 2.2);
      let c: THREE.Color;
      if (Math.abs(uy) > 0.88) c = cIce;
      else if (v > -0.05) c = cLand.clone().lerp(cSand, Math.max(0, Math.min(1, (v - 0.75) * 1.3 + 0.2 * Math.sin(ux * 9))));
      else c = cOcean.clone().lerp(cOceanDeep, Math.max(0, Math.min(1, -v)));
      for (let k = 0; k < 3; k++) col.set([c.r, c.g, c.b], (i + k) * 3);
    }
    base.setAttribute("color", new THREE.BufferAttribute(col, 3));
    base.computeVertexNormals();
    g = base;
    return g;
  };
})();

/** City-light sites on land (unit vectors). */
const CITY_SITES = (() => {
  const r = rng(7);
  const out: V3[] = [];
  while (out.length < 1400) {
    const u = r() * 2 - 1;
    const th = r() * Math.PI * 2;
    const s = Math.sqrt(1 - u * u);
    const v: V3 = [s * Math.cos(th), u, s * Math.sin(th)];
    if (Math.abs(u) > 0.8) continue;
    if (landValue(v[0] * 2.2, v[1] * 2.2, v[2] * 2.2) > 0.05) out.push(v);
  }
  return out;
})();

const atmosphereMaterial = () =>
  new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.FrontSide,
    uniforms: { color: { value: new THREE.Color(colors.rim) }, sun: { value: new THREE.Vector3(...SUN_DIR).normalize() } },
    vertexShader: `varying vec3 vN; varying vec3 vV; varying vec3 vW;
      void main(){ vec4 wp = modelMatrix*vec4(position,1.0); vW = normalize(wp.xyz); vN = normalize(normalMatrix*normal); vec4 mv = viewMatrix*wp; vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `uniform vec3 color; uniform vec3 sun; varying vec3 vN; varying vec3 vV; varying vec3 vW;
      void main(){ float f = pow(1.0 - max(dot(vN, vV), 0.0), 3.0); float day = 0.25 + 0.75*smoothstep(-0.35, 0.4, dot(vW, sun)); gl_FragColor = vec4(color*f*day*1.4, f*day); }`,
  });

/** The planet: low-poly globe, atmosphere rim, and city lights on the night side. */
export const Earth: React.FC<{ spin?: number; lights?: number; sun?: V3 }> = ({ spin = 0, lights = 1, sun = SUN_DIR }) => {
  const geom = earthGeometry();
  const atmo = useMemo(atmosphereMaterial, []);
  const sunV = useMemo(() => new THREE.Vector3(...sun).normalize(), [sun]);
  const [pos, col] = useMemo(() => {
    const pos = new Float32Array(CITY_SITES.length * 3);
    const col = new Float32Array(CITY_SITES.length * 3);
    const c = new THREE.Color(colors.cityLight);
    CITY_SITES.forEach((v, i) => {
      // rotate with the planet
      const x = v[0] * Math.cos(spin) + v[2] * Math.sin(spin);
      const z = -v[0] * Math.sin(spin) + v[2] * Math.cos(spin);
      const y = v[1];
      pos.set([x * R * 1.003, y * R * 1.003, z * R * 1.003], i * 3);
      const night = Math.max(0, Math.min(1, (-(x * sunV.x + y * sunV.y + z * sunV.z) - 0.05) * 4));
      const b = 1.3 * night * lights * (0.55 + 0.45 * ((i * 37) % 10) / 10);
      col.set([c.r * b, c.g * b, c.b * b], i * 3);
    });
    return [pos, col];
  }, [spin, lights, sunV]);
  return (
    <group>
      <mesh geometry={geom} rotation={[0, spin, 0]}>
        <meshStandardMaterial vertexColors flatShading roughness={0.9} metalness={0} />
      </mesh>
      {lights > 0 ? <Dots pos={pos} col={col} size={4} additive /> : null}
      <mesh material={atmo}>
        <sphereGeometry args={[R * 1.035, 96, 64]} />
      </mesh>
    </group>
  );
};

/** Static star field. */
const STARS = (() => {
  const r = rng(99);
  const n = 1800;
  const pos = new Float32Array(n * 3);
  const col = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const u = r() * 2 - 1;
    const th = r() * Math.PI * 2;
    const s = Math.sqrt(1 - u * u);
    pos.set([s * Math.cos(th) * 1500, u * 1500, s * Math.sin(th) * 1500], i * 3);
    const b = 0.25 + 0.6 * Math.pow(r(), 3);
    col.set([b, b, b * 1.08], i * 3);
  }
  return { pos, col };
})();
export const Stars: React.FC = () => <Dots pos={STARS.pos} col={STARS.col} size={2.2} />;

// ---------- Satellites ----------

export type Sat = { r: number; inc: number; raan: number; u: number; k: number; big: boolean };

/** The constellations: two shells plus scattered older objects. Same every frame. */
export const SATS: Sat[] = (() => {
  const r = rng(42);
  const out: Sat[] = [];
  const planes = (n: number, perPlane: number, rad: number, inc: number, jit = 0.02) => {
    for (let p = 0; p < n; p++)
      for (let s = 0; s < perPlane; s++)
        out.push({ r: rad * (1 + (r() - 0.5) * jit), inc: inc + (r() - 0.5) * 0.04, raan: (p / n) * Math.PI * 2 + r() * 0.05, u: (s / perPlane) * Math.PI * 2 + p * 0.37, k: r(), big: false });
  };
  planes(36, 34, SHELL_LOW, 0.93); // ~53°
  planes(18, 30, SHELL_LOW * 1.01, 1.22); // ~70°
  planes(16, 28, SHELL_HIGH, 1.73, 0.03); // sun-synchronous-ish
  // scattered dead objects and rocket stages around the high shell
  for (let i = 0; i < 520; i++) out.push({ r: SHELL_HIGH * (0.97 + r() * 0.08), inc: r() * Math.PI, raan: r() * Math.PI * 2, u: r() * Math.PI * 2, k: r(), big: true });
  return out;
})();

export const satPos = (s: Sat, t: number): V3 => orbitPoint(s.r, s.inc, s.raan, s.u + omega(s.r) * t);

const cWhite = new THREE.Color(colors.sat);
const cDead = new THREE.Color(colors.dead);
const cHot = new THREE.Color(colors.hot);

export type SatsProps = {
  t: number;
  /** 0..1 of the regular constellations shown (lets the sky fill up). */
  fill?: number;
  /** Fraction of working satellites shown dead (orange). */
  dead?: number;
  /** Show the scattered old dead objects (orange). */
  oldDead?: number;
  /** Fraction of working satellites that are "lost" and become small debris (hidden). */
  lost?: number;
  /** Lower the low shell by this amount (constellations dodging down). */
  lower?: number;
  size?: number;
  /** Extra brightness of the working satellites. */
  glow?: number;
  /** Only show satellites at or below this radius factor (to clear a shell). */
  maxR?: number;
  hideLow?: number;
};

/** All the satellites as round dots: white = working, orange = dead. */
export const Satellites: React.FC<SatsProps> = ({ t, fill = 1, dead = 0, oldDead = 1, lost = 0, lower = 0, size = 3.2, glow = 1, hideLow = 0 }) => {
  const [pos, col] = useMemo(() => {
    const list = SATS.filter((s) => (s.big ? oldDead > 0 : s.k < fill && s.k >= lost && !(hideLow > 0 && s.r < SHELL_HIGH * 0.95 && s.k < hideLow)));
    const pos = new Float32Array(list.length * 3);
    const col = new Float32Array(list.length * 3);
    list.forEach((s, i) => {
      const rr = s.r < SHELL_HIGH * 0.95 ? s.r - lower * (0.4 + 0.6 * s.k) : s.r;
      pos.set(orbitPoint(rr, s.inc, s.raan, s.u + omega(s.r) * t), i * 3);
      let c: THREE.Color;
      if (s.big) c = cDead.clone().multiplyScalar(0.85 * oldDead);
      else if (s.k < fill * dead || (s.k * 7.3) % 1 < dead * 0.6) c = cDead;
      else c = cWhite.clone().multiplyScalar(glow);
      col.set([c.r, c.g, c.b], i * 3);
    });
    return [pos, col];
  }, [t, fill, dead, oldDead, lost, lower, glow, hideLow]);
  return <Dots pos={pos} col={col} size={size} />;
};

/** Fine haze of untracked small debris in both shells. */
export const Haze: React.FC<{ t: number; amount: number; shells?: ("low" | "high")[]; color?: string; count?: number }> = ({ t, amount, shells = ["low", "high"], color = "#c9a57a", count = 5000 }) => {
  const [pos, col] = useMemo(() => {
    const r = rng(5);
    const pos = new Float32Array(count * 3);
    const col = new Float32Array(count * 3);
    const c = new THREE.Color(color);
    for (let i = 0; i < count; i++) {
      const sh = shells[i % shells.length];
      const rad = (sh === "low" ? SHELL_LOW : SHELL_HIGH) * (0.96 + r() * 0.08);
      const inc = r() * Math.PI;
      const raan = r() * Math.PI * 2;
      const u = r() * Math.PI * 2 + omega(rad) * t;
      pos.set(orbitPoint(rad, inc, raan, u), i * 3);
      const b = amount * (0.4 + 0.6 * r());
      col.set([c.r * b, c.g * b, c.b * b], i * 3);
    }
    return [pos, col];
  }, [t, amount, shells, color, count]);
  return <Dots pos={pos} col={col} size={1.8} additive />;
};

// ---------- Debris clouds ----------

export type CloudSpec = { r: number; inc: number; raan: number; u0: number; seed: number; n?: number };

/** A cloud whose hit point (at t = 0) is straight above unit direction `dir`, on an orbit of inclination inc. */
export const cloudAt = (dir: V3, r: number, inc: number, seed: number, n?: number): CloudSpec => {
  const L = Math.hypot(...dir);
  const [x, y, z] = dir.map((v) => v / L);
  const si = Math.sin(inc);
  const u = Math.asin(Math.max(-0.999, Math.min(0.999, y / si)));
  const x0 = Math.cos(u);
  const z1 = Math.sin(u) * Math.cos(inc);
  const raan = Math.atan2(z1, x0) - Math.atan2(z, x);
  return { r, inc, raan, u0: u, seed, n };
};

/** Where the hit happens (at time t0), for labels and missile targets. */
export const cloudCenter = (c: CloudSpec, t: number): V3 => orbitPoint(c.r, c.inc, c.raan, c.u0 + omega(c.r) * t);

/**
 * Fragments from one hit. `spread` 0 = a tight swarm, 1 = a ring around the planet.
 * `heat` 1 = fresh red, 0 = cooled orange. `burst` 0..1 grows the cloud from the hit point.
 */
export const DebrisCloud: React.FC<{ c: CloudSpec; t: number; spread: number; heat?: number; burst?: number; size?: number; opacity?: number }> = ({ c, t, spread, heat = 1, burst = 1, size = 3.4, opacity = 1 }) => {
  const n = c.n ?? 900;
  const frag = useMemo(() => {
    const r = rng(c.seed);
    return Array.from({ length: n }, () => ({ du: gauss(r), di: gauss(r) * 0.03, dr: gauss(r) * 0.18, dx: [gauss(r), gauss(r), gauss(r)] as V3, b: 0.6 + 0.4 * r() }));
  }, [c.seed, n]);
  const [pos, col] = useMemo(() => {
    const pos = new Float32Array(n * 3);
    const col = new Float32Array(n * 3);
    const col0 = cDead.clone().lerp(cHot, heat);
    const blob = 0.35 * burst;
    frag.forEach((f, i) => {
      const along = f.du * (0.06 * burst + spread * spread * 2.2);
      const u = c.u0 + omega(c.r) * t + along;
      const p = orbitPoint(c.r + f.dr * (0.3 + spread), c.inc + f.di * (0.3 + spread), c.raan, u);
      const fade = 1 - spread * 0.5;
      pos.set([p[0] + f.dx[0] * blob * fade, p[1] + f.dx[1] * blob * fade, p[2] + f.dx[2] * blob * fade], i * 3);
      const b = 1.25 * f.b * Math.min(1, burst * 3);
      col.set([col0.r * b, col0.g * b, col0.b * b], i * 3);
    });
    return [pos, col];
  }, [frag, c, t, spread, heat, burst, n]);
  return <Dots pos={pos} col={col} size={size} opacity={opacity} additive />;
};

/** A bright flash (collision or impact) at a point. */
export const Flash: React.FC<{ at: V3; p: number; scale?: number; color?: string }> = ({ at, p, scale = 3, color = "#ffd9a0" }) => {
  if (p <= 0 || p >= 1) return null;
  const s = scale * (0.4 + 1.2 * Math.sqrt(p));
  const o = p < 0.15 ? p / 0.15 : 1 - (p - 0.15) / 0.85;
  return (
    <sprite position={at} scale={[s, s, s]}>
      <spriteMaterial map={glowTexture()} color={color} transparent opacity={o} depthWrite={false} blending={THREE.AdditiveBlending} />
    </sprite>
  );
};

// ---------- Lines ----------

/** A whole orbit drawn as a thin line (ring). */
export const OrbitLine: React.FC<{ r: number; inc?: number; raan?: number; color: string; opacity?: number; width?: number; dashed?: boolean; from?: number; to?: number }> = ({ r, inc = 0, raan = 0, color, opacity = 1, width = 2, dashed = false, from = 0, to = 1 }) => {
  const pts = useMemo(() => {
    const n = 240;
    const out: V3[] = [];
    for (let i = 0; i <= n; i++) {
      const a = from * Math.PI * 2 + ((to - from) * Math.PI * 2 * i) / n;
      out.push(orbitPoint(r, inc, raan, a));
    }
    return out;
  }, [r, inc, raan, from, to]);
  if (opacity <= 0) return null;
  return <Line points={pts} color={color} lineWidth={width} transparent opacity={opacity} dashed={dashed} dashSize={0.6} gapSize={0.4} depthWrite={false} />;
};

/** A missile trail from the ground up to a target, drawn to progress p (0..1). */
export const Trail: React.FC<{ from: V3; to: V3; p: number; color?: string; width?: number; opacity?: number }> = ({ from, to, p, color = "#ffd27a", width = 3, opacity = 1 }) => {
  const pts = useMemo(() => {
    const out: V3[] = [];
    const n = 60;
    const m = Math.max(0.001, Math.min(1, p));
    for (let i = 0; i <= n; i++) {
      const s = (i / n) * m;
      // arc: interpolate, push outward
      const x = from[0] + (to[0] - from[0]) * s;
      const y = from[1] + (to[1] - from[1]) * s;
      const z = from[2] + (to[2] - from[2]) * s;
      const len = Math.hypot(x, y, z);
      const want = Math.hypot(...from) * (1 - s) + Math.hypot(...to) * s + Math.sin(s * Math.PI) * 1.2;
      out.push([(x / len) * want, (y / len) * want, (z / len) * want]);
    }
    return out;
  }, [from, to, p]);
  if (p <= 0 || opacity <= 0) return null;
  return <Line points={pts} color={color} lineWidth={width} transparent opacity={opacity} depthWrite={false} />;
};

/** Ground point (on the surface) for latitude/longitude in radians, rotated with the planet's spin. */
export const ground = (lat: number, lon: number, spin = 0, h = 1.004): V3 => {
  const x = Math.cos(lat) * Math.cos(lon);
  const z = Math.cos(lat) * Math.sin(lon);
  const y = Math.sin(lat);
  return [(x * Math.cos(spin) + z * Math.sin(spin)) * R * h, y * R * h, (-x * Math.sin(spin) + z * Math.cos(spin)) * R * h];
};

// ---------- Models ----------

const foil = "#c9a24a";

/** A small low-poly satellite: gold body, two blue solar wings. */
export const SatModel: React.FC<{ position?: V3; rotation?: V3; scale?: number; dead?: number; wing?: number; lit?: number }> = ({ position = [0, 0, 0], rotation = [0, 0, 0], scale = 1, dead = 0, wing = 1, lit = 1 }) => {
  const panel = new THREE.Color(colors.panel).lerp(new THREE.Color("#3a3f4a"), dead);
  return (
    <group position={position} rotation={rotation} scale={scale}>
      <mesh>
        <boxGeometry args={[1, 1, 1.4]} />
        <meshStandardMaterial color={foil} metalness={0.4} roughness={0.45} flatShading />
      </mesh>
      {[-1, 1].map((s) => (
        <group key={s}>
          <mesh position={[s * 0.75, 0, 0]}>
            <boxGeometry args={[0.5, 0.08, 0.08]} />
            <meshStandardMaterial color="#9aa3ad" />
          </mesh>
          <mesh position={[s * (1 + 1.3 * wing), 0, 0]}>
            <boxGeometry args={[2.6 * wing, 0.05, 1.1]} />
            <meshStandardMaterial color={panel} metalness={0.3} roughness={0.35} emissive={colors.panel} emissiveIntensity={0.08 * lit * (1 - dead)} />
          </mesh>
        </group>
      ))}
      <mesh position={[0, 0.65, 0.2]} rotation={[0.4, 0, 0]}>
        <coneGeometry args={[0.35, 0.25, 12, 1, true]} />
        <meshStandardMaterial color="#e6e6e6" side={THREE.DoubleSide} />
      </mesh>
      <mesh position={[0, -0.2, 0.75]}>
        <sphereGeometry args={[0.07, 8, 8]} />
        <meshBasicMaterial color={dead > 0.5 ? "#222" : "#ff4b3e"} />
      </mesh>
    </group>
  );
};

/** An orbital data center: long body with very large solar wings. */
export const DataCenterSat: React.FC<{ position?: V3; rotation?: V3; scale?: number }> = ({ position = [0, 0, 0], rotation = [0, 0, 0], scale = 1 }) => (
  <group position={position} rotation={rotation} scale={scale}>
    <mesh>
      <boxGeometry args={[1.4, 1.2, 3.4]} />
      <meshStandardMaterial color="#d8dde3" metalness={0.5} roughness={0.35} flatShading />
    </mesh>
    {[-1, 0, 1].map((k) => (
      <mesh key={k} position={[0.72, 0, k * 1.05]}>
        <boxGeometry args={[0.06, 0.9, 0.8]} />
        <meshStandardMaterial color="#20262f" emissive="#3fa9ff" emissiveIntensity={0.25} />
      </mesh>
    ))}
    {[-1, 1].map((s) => (
      <group key={s}>
        <mesh position={[s * 0.9, 0, 0]}>
          <boxGeometry args={[0.5, 0.1, 0.1]} />
          <meshStandardMaterial color="#9aa3ad" />
        </mesh>
        <mesh position={[s * 3.6, 0, 0]}>
          <boxGeometry args={[5, 0.06, 2.6]} />
          <meshStandardMaterial color={colors.panel} metalness={0.3} roughness={0.35} />
        </mesh>
      </group>
    ))}
    {[-1, 1].map((s) => (
      <mesh key={s} position={[0, s * 0.9, -0.6]}>
        <boxGeometry args={[1.0, 0.6, 0.05]} />
        <meshStandardMaterial color="#eef2f6" />
      </mesh>
    ))}
  </group>
);

/** A generic space station: truss, modules, eight solar wings, a docked capsule. */
export const Station: React.FC<{ position?: V3; rotation?: V3; scale?: number; alert?: number; capsuleLight?: number; capsuleAway?: number }> = ({ position = [0, 0, 0], rotation = [0, 0, 0], scale = 1, alert = 0, capsuleLight = 0, capsuleAway = 0 }) => (
  <group position={position} rotation={rotation} scale={scale}>
    <mesh>
      <boxGeometry args={[11, 0.35, 0.35]} />
      <meshStandardMaterial color="#b9bec5" flatShading />
    </mesh>
    {[-1, 1].map((s) =>
      [-1, 1].map((k) => (
        <mesh key={`${s}${k}`} position={[s * 4.6, 0, k * 1.9]}>
          <boxGeometry args={[1.5, 0.04, 3.2]} />
          <meshStandardMaterial color="#c79a3c" metalness={0.3} roughness={0.4} />
        </mesh>
      )),
    )}
    {[-1, 1].map((s) =>
      [-1, 1].map((k) => (
        <mesh key={`b${s}${k}`} position={[s * 2.9, 0, k * 1.9]}>
          <boxGeometry args={[1.5, 0.04, 3.2]} />
          <meshStandardMaterial color="#c79a3c" metalness={0.3} roughness={0.4} />
        </mesh>
      )),
    )}
    <mesh position={[0, -0.6, 0]} rotation={[Math.PI / 2, 0, 0]}>
      <cylinderGeometry args={[0.55, 0.55, 3.6, 16]} />
      <meshStandardMaterial color="#e9ebee" flatShading />
    </mesh>
    <mesh position={[0, -0.6, 2.6]} rotation={[0, 0, Math.PI / 2]}>
      <cylinderGeometry args={[0.5, 0.5, 2.2, 16]} />
      <meshStandardMaterial color="#e1e4e8" flatShading />
    </mesh>
    <mesh position={[0, -0.6, -2.4]} rotation={[Math.PI / 2, 0, 0]}>
      <cylinderGeometry args={[0.5, 0.5, 1.4, 16]} />
      <meshStandardMaterial color="#e1e4e8" flatShading />
    </mesh>
    {/* docked crew capsule */}
    <group position={[0, -0.6, -3.55 - capsuleAway * 6]} rotation={[-Math.PI / 2, 0, 0]}>
      <mesh>
        <cylinderGeometry args={[0.32, 0.62, 0.9, 16]} />
        <meshStandardMaterial color="#f2f2f2" flatShading />
      </mesh>
      <mesh position={[0, -0.75, 0]}>
        <cylinderGeometry args={[0.62, 0.62, 0.6, 16]} />
        <meshStandardMaterial color="#20232a" />
      </mesh>
      <mesh position={[0, 0.1, 0.5]}>
        <sphereGeometry args={[0.09, 8, 8]} />
        <meshBasicMaterial color={capsuleLight > 0.5 ? "#7dff9a" : "#333"} />
      </mesh>
    </group>
    {alert > 0 ? (
      <mesh position={[0, 0.4, 0]}>
        <sphereGeometry args={[0.14, 8, 8]} />
        <meshBasicMaterial color="#ff4b3e" transparent opacity={alert} />
      </mesh>
    ) : null}
  </group>
);

/** A chunk of debris for close-ups (tumbling shard). */
export const Shard: React.FC<{ position: V3; rot: V3; scale?: number; color?: string }> = ({ position, rot, scale = 0.3, color = "#8d7a66" }) => (
  <mesh position={position} rotation={rot} scale={scale}>
    <tetrahedronGeometry args={[1, 0]} />
    <meshStandardMaterial color={color} flatShading metalness={0.5} roughness={0.5} />
  </mesh>
);
