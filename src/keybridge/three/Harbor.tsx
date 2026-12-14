import { Outlines } from "@react-three/drei";
import React, { createContext, useContext, useMemo } from "react";
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { rand, toonGradient } from "../../gimli/three/toon";
import { Scene3D, type CameraSpec } from "../../gimli/three/World";
import { camAt, orbit } from "../../molasses/three/Waterfront";
import { colors } from "../theme";

/*
 * The Patapsco River at the Francis Scott Key Bridge, low-poly toon. Units are meters.
 * The bridge runs along x at z = 0; the ship channel runs along z (outbound ships sail +z,
 * from the harbor at -z toward the bridge and the bay beyond). Water surface y = -0.3, land y = +0.5.
 * Main piers at x = ±183 (the southwest pier, Pier 17, is x = -183); deck at y = 56.
 */

export type V3 = [number, number, number];
export type { CameraSpec };
export { camAt, orbit };
export type Mood = "night" | "day" | "dawn";

const OUT = "#14161c";

export const BRIDGE = {
  pier: 183,
  side: 403,
  deckY: 56,
  planeZ: 11,
  deckW: 24,
  approachEnd: 1300,
  approachY: 8,
};
export const SW_PIER: V3 = [-BRIDGE.pier, 0, 0];
export const NE_PIER: V3 = [BRIDGE.pier, 0, 0];
export const MIDSPAN: V3 = [0, BRIDGE.deckY, 0];
export const DALI = { L: 300, B: 48, draft: 14, freeboard: 16 };

// ---------- Mood: sky, fog, light, and a color factor for every toon material ----------

type MoodSpec = { sky: string; fog: string; fogRange: [number, number]; sun: { position: V3; color: string; intensity: number }; k: number; tint: string };
const MOODS: Record<Mood, MoodSpec> = {
  night: {
    sky: "linear-gradient(180deg, #03050c 0%, #070d1e 45%, #111c38 78%, #1b2848 100%)",
    fog: "#0b1226",
    fogRange: [600, 5200],
    sun: { position: [-300, 400, 500], color: "#9fb4e0", intensity: 0.7 },
    k: 0.42,
    tint: "#6d82b8",
  },
  day: {
    sky: "linear-gradient(180deg, #4f86bf 0%, #8fb6d8 48%, #dbe6ea 100%)",
    fog: "#cfdde6",
    fogRange: [900, 6000],
    sun: { position: [-400, 600, 500], color: "#fff4e0", intensity: 2.5 },
    k: 1,
    tint: "#ffffff",
  },
  dawn: {
    sky: "linear-gradient(180deg, #1d2a4a 0%, #3c4f78 32%, #b97a5c 64%, #f0b070 82%, #f4c98a 100%)",
    fog: "#a98a80",
    fogRange: [800, 5600],
    sun: { position: [600, 120, 1400], color: "#ffc58a", intensity: 1.8 },
    k: 0.8,
    tint: "#ffd9b8",
  },
};
export const moodOf = (m: Mood) => MOODS[m];

const MoodCtx = createContext<Mood>("day");
const matCache = new Map<string, THREE.Material>();

/** Toon material, darkened and tinted for the scene's mood. */
export const useMat = (color: string) => {
  const mood = useContext(MoodCtx);
  const key = `${mood}|${color}`;
  let m = matCache.get(key);
  if (!m) {
    const M = MOODS[mood];
    const c = new THREE.Color(color).multiplyScalar(M.k).multiply(new THREE.Color(M.tint));
    m = new THREE.MeshToonMaterial({ color: c, gradientMap: toonGradient() });
    matCache.set(key, m);
  }
  return m;
};

/** Unlit material for lamps and windows: never darkened, never fogged. */
const glowCache = new Map<string, THREE.MeshBasicMaterial>();
const glow = (color: string, opacity = 1) => {
  const key = `${color}|${opacity.toFixed(2)}`;
  let m = glowCache.get(key);
  if (!m) {
    m = new THREE.MeshBasicMaterial({ color, fog: false, transparent: opacity < 1, opacity });
    glowCache.set(key, m);
  }
  return m;
};

// ---------- Geometry helpers ----------

const UP = new THREE.Vector3(0, 1, 0);
/** A thin box from a to b (thickness w), as a geometry with its transform baked in. */
const beam = (a: V3, b: V3, w: number, h = w) => {
  const va = new THREE.Vector3(...a);
  const vb = new THREE.Vector3(...b);
  const d = vb.clone().sub(va);
  const len = d.length();
  const g = new THREE.BoxGeometry(w, len, h);
  const q = new THREE.Quaternion().setFromUnitVectors(UP, d.normalize());
  g.applyMatrix4(new THREE.Matrix4().compose(va.add(vb).multiplyScalar(0.5), q, new THREE.Vector3(1, 1, 1)));
  return g;
};
const boxAt = (c: V3, s: V3) => {
  const g = new THREE.BoxGeometry(...s);
  g.translate(...c);
  return g;
};
const merge = (gs: THREE.BufferGeometry[]) => {
  const out = mergeGeometries(gs.map((g) => (g.index ? g.toNonIndexed() : g)), false);
  gs.forEach((g) => g.dispose());
  return out!;
};

// ---------- Bridge geometry ----------

/** Top chord height above the deck at x. */
export const topChord = (x: number) => {
  const ax = Math.abs(x);
  if (ax <= BRIDGE.pier) return 40 + 18 * (1 - (ax / BRIDGE.pier) ** 2);
  if (ax <= BRIDGE.side) return 40 - 26 * ((ax - BRIDGE.pier) / (BRIDGE.side - BRIDGE.pier));
  return 0;
};
/** Deck height at x (flat over the truss, sloping down the approaches). */
export const deckY = (x: number) => {
  const ax = Math.abs(x);
  if (ax <= BRIDGE.side) return BRIDGE.deckY;
  const t = Math.min(1, (ax - BRIDGE.side) / (BRIDGE.approachEnd - BRIDGE.side));
  return BRIDGE.deckY + (BRIDGE.approachY - BRIDGE.deckY) * t;
};

/** Truss node x positions (every ~20 m, with nodes exactly at the piers). */
const NODES: number[] = (() => {
  const xs: number[] = [];
  const add = (a: number, b: number, n: number) => {
    for (let i = 0; i < n; i++) xs.push(a + ((b - a) * i) / n);
  };
  add(-BRIDGE.side, -BRIDGE.pier, 11);
  add(-BRIDGE.pier, BRIDGE.pier, 18);
  add(BRIDGE.pier, BRIDGE.side, 11);
  xs.push(BRIDGE.side);
  return xs;
})();

/** Which part of the truss a member belongs to (for the dashed / faded spans). */
export type Span = "sw" | "main" | "ne";
const spanOf = (x: number): Span => (x < -BRIDGE.pier + 0.5 ? "sw" : x > BRIDGE.pier - 0.5 ? "ne" : "main");

const trussGeometry = (which: Span[]) => {
  const y0 = BRIDGE.deckY + 0.5;
  const gs: THREE.BufferGeometry[] = [];
  for (const z of [-BRIDGE.planeZ, BRIDGE.planeZ]) {
    for (let i = 0; i < NODES.length - 1; i++) {
      const xa = NODES[i];
      const xb = NODES[i + 1];
      if (!which.includes(spanOf((xa + xb) / 2))) continue;
      const ha = y0 + topChord(xa);
      const hb = y0 + topChord(xb);
      gs.push(beam([xa, y0, z], [xb, y0, z], 1.6, 1.4)); // bottom chord
      gs.push(beam([xa, ha, z], [xb, hb, z], 1.5, 1.3)); // top chord
      gs.push(beam([xa, y0, z], [xa, ha, z], 0.8)); // vertical
      if (i % 2 === 0) gs.push(beam([xa, y0, z], [xb, hb, z], 0.7));
      else gs.push(beam([xa, ha, z], [xb, y0, z], 0.7));
    }
    const last = NODES[NODES.length - 1];
    if (which.includes(spanOf(last - 1))) gs.push(beam([last, y0, z], [last, y0 + topChord(last - 0.01), z], 0.8));
  }
  // top laterals and sway frames across the two planes
  for (let i = 0; i < NODES.length; i += 1) {
    const x = NODES[i];
    if (!which.includes(spanOf(i === NODES.length - 1 ? x - 1 : x + 1))) continue;
    const h = y0 + topChord(x) - 0.4;
    if (topChord(x) > 18) gs.push(beam([x, h, -BRIDGE.planeZ], [x, h, BRIDGE.planeZ], 0.7));
    if (i % 2 === 0 && topChord(x) > 24) {
      gs.push(beam([x, h, -BRIDGE.planeZ], [x, h - 6, 0], 0.5));
      gs.push(beam([x, h, BRIDGE.planeZ], [x, h - 6, 0], 0.5));
    }
  }
  return merge(gs);
};

const deckGeometry = (which: Span[]) => {
  const gs: THREE.BufferGeometry[] = [];
  const parts: [number, number, Span][] = [
    [-BRIDGE.side, -BRIDGE.pier, "sw"],
    [-BRIDGE.pier, BRIDGE.pier, "main"],
    [BRIDGE.pier, BRIDGE.side, "ne"],
  ];
  for (const [a, b, s] of parts) if (which.includes(s)) gs.push(boxAt([(a + b) / 2, BRIDGE.deckY - 0.3, 0], [b - a, 1.6, BRIDGE.deckW]));
  return merge(gs);
};

const approachGeometry = () => {
  const gs: THREE.BufferGeometry[] = [];
  for (const s of [-1, 1]) {
    let x = BRIDGE.side;
    while (x < BRIDGE.approachEnd) {
      const nx = Math.min(BRIDGE.approachEnd, x + 50);
      gs.push(beam([s * x, deckY(x) - 0.4, 0], [s * nx, deckY(nx) - 0.4, 0], 2.2, BRIDGE.deckW));
      // girder skirt under the deck
      gs.push(beam([s * x, deckY(x) - 2.6, 0], [s * nx, deckY(nx) - 2.6, 0], 2.4, BRIDGE.deckW - 4));
      if (nx < BRIDGE.approachEnd) {
        const top = deckY(nx) - 3.6;
        for (const z of [-7, 7]) gs.push(boxAt([s * nx, top / 2 - 0.3, z], [2.4, top + 0.6, 2.4]));
        gs.push(boxAt([s * nx, top - 0.6, 0], [2.8, 1.6, 18]));
      }
      x = nx;
    }
  }
  return merge(gs);
};

const pierGeometry = () => {
  const gs: THREE.BufferGeometry[] = [];
  for (const [x, big] of [
    [-BRIDGE.pier, true],
    [BRIDGE.pier, true],
    [-BRIDGE.side, false],
    [BRIDGE.side, false],
  ] as [number, boolean][]) {
    const top = BRIDGE.deckY - 1.2;
    const w = big ? 5.5 : 3.6;
    // footing at the waterline
    gs.push(boxAt([x, 1.2, 0], big ? [16, 5, 34] : [9, 4, 28]));
    for (const z of [-BRIDGE.planeZ, BRIDGE.planeZ]) gs.push(boxAt([x, top / 2 + 1, z], [w, top - 2, w]));
    gs.push(boxAt([x, top - 1.5, 0], [w + 1, 3, 2 * BRIDGE.planeZ + w]));
    gs.push(boxAt([x, top * 0.45, 0], [w * 0.8, 2.4, 2 * BRIDGE.planeZ]));
  }
  return merge(gs);
};

/** Four round concrete dolphins per main pier, and the fender around its base. Rise with p (0..1). */
const Protection: React.FC<{ p: number; fender: number }> = ({ p, fender }) => {
  const concrete = useMat(colors.concrete);
  const timber = useMat("#6b5640");
  if (p <= 0 && fender <= 0) return null;
  return (
    <group>
      {[-BRIDGE.pier, BRIDGE.pier].map((x) => (
        <group key={x} position={[x, 0, 0]}>
          {[
            [-22, -42],
            [22, -42],
            [-22, 42],
            [22, 42],
          ].map(([dx, dz], i) => {
            const pi = Math.max(0, Math.min(1, p * 4 - i * 0.6));
            return pi > 0 ? (
              <mesh key={i} position={[dx * Math.sign(-x), -3 + 9 * pi * 0.5, dz]} scale={[1, pi, 1]} material={concrete}>
                <cylinderGeometry args={[7, 7.5, 9, 20]} />
                <Outlines thickness={1.2} color={OUT} />
              </mesh>
            ) : null;
          })}
          {fender > 0 ? (
            <group scale={[1, fender, 1]}>
              <mesh position={[0, 1.6, 0]} material={concrete}>
                <boxGeometry args={[26, 4.4, 46]} />
                <Outlines thickness={1.2} color={OUT} />
              </mesh>
              <mesh position={[0, 4.2, 0]} material={timber}>
                <boxGeometry args={[27, 1.2, 47]} />
              </mesh>
            </group>
          ) : null}
        </group>
      ))}
    </group>
  );
};

/** Roadway lights along both edges of the deck (and the approaches). */
const RoadLights: React.FC<{ on: number; spans: Span[] }> = ({ on, spans }) => {
  const geo = useMemo(() => {
    const gs: THREE.BufferGeometry[] = [];
    for (let x = -BRIDGE.approachEnd + 20; x <= BRIDGE.approachEnd - 20; x += 24) {
      if (Math.abs(x) <= BRIDGE.side && !spans.includes(spanOf(x))) continue;
      for (const z of [-BRIDGE.deckW / 2 - 0.5, BRIDGE.deckW / 2 + 0.5]) {
        const y = deckY(x) + 1.4;
        const g = new THREE.SphereGeometry(0.7, 8, 6);
        g.translate(x, y, z);
        gs.push(g);
      }
    }
    return merge(gs);
  }, [spans.join()]); // eslint-disable-line react-hooks/exhaustive-deps
  if (on <= 0) return null;
  return <mesh geometry={geo} material={glow("#ffd99a", Math.min(1, on))} />;
};

export type BridgeProps = {
  /** Which spans stand (the main span and the two side spans). */
  spans?: Span[];
  /** Pier protection: dolphins rise (0..1), fender (0..1). */
  dolphins?: number;
  fender?: number;
  lights?: number;
  approaches?: boolean;
};

export const KeyBridge: React.FC<BridgeProps> = ({ spans = ["sw", "main", "ne"], dolphins = 1, fender = 1, lights = 1, approaches = true }) => {
  const steel = useMat(colors.steel);
  const deck = useMat("#4a4e55");
  const concrete = useMat(colors.concrete);
  const key = spans.join();
  const truss = useMemo(() => trussGeometry(spans), [key]); // eslint-disable-line react-hooks/exhaustive-deps
  const deckG = useMemo(() => deckGeometry(spans), [key]); // eslint-disable-line react-hooks/exhaustive-deps
  const appr = useMemo(() => approachGeometry(), []);
  const piers = useMemo(() => pierGeometry(), []);
  return (
    <group>
      {spans.length ? <mesh geometry={truss} material={steel} /> : null}
      {spans.length ? <mesh geometry={deckG} material={deck} /> : null}
      {approaches ? <mesh geometry={appr} material={concrete} /> : null}
      <mesh geometry={piers} material={concrete} />
      <Protection p={dolphins} fender={fender} />
      <RoadLights on={lights} spans={spans} />
    </group>
  );
};

// ---------- The new cable-stayed bridge (planned, 2030) ----------

export const NewBridge: React.FC = () => {
  const concrete = useMat("#cfcabe");
  const deck = useMat("#56595e");
  const cable = useMat("#e8e6e0");
  const island = useMat("#8f8a7c");
  const TX = 300; // towers set back from the channel
  const TH = 160;
  const cables = useMemo(() => {
    const gs: THREE.BufferGeometry[] = [];
    for (const tx of [-TX, TX]) {
      for (const z of [-1.5, 1.5]) {
        for (let k = 1; k <= 11; k++) {
          const top = TH - 4 - k * 3.2;
          for (const dir of [-1, 1]) gs.push(beam([tx, top, z], [tx + dir * k * 24, BRIDGE.deckY + 1, z * 8], 0.35));
        }
      }
    }
    return merge(gs);
  }, []);
  return (
    <group>
      <mesh position={[0, BRIDGE.deckY - 0.6, 0]} material={deck}>
        <boxGeometry args={[2 * BRIDGE.approachEnd, 2.4, 30]} />
      </mesh>
      {[-TX, TX].map((x) => (
        <group key={x} position={[x, 0, 0]}>
          <mesh position={[0, TH / 2, 0]} material={concrete}>
            <boxGeometry args={[7, TH, 7]} />
            <Outlines thickness={1.2} color={OUT} />
          </mesh>
          <mesh position={[0, 0.2, 0]} material={island}>
            <cylinderGeometry args={[46, 50, 4, 32]} />
            <Outlines thickness={1.2} color={OUT} />
          </mesh>
        </group>
      ))}
      <mesh geometry={cables} material={cable} />
      {[-900, -650, 650, 900].map((x) => (
        <mesh key={x} position={[x, BRIDGE.deckY / 2 - 1, 0]} material={concrete}>
          <boxGeometry args={[5, BRIDGE.deckY - 2, 5]} />
        </mesh>
      ))}
    </group>
  );
};

// ---------- Dali ----------

const CONTAINER_COLORS = ["#b33a2e", "#2f5d8a", "#c9a227", "#3e7d52", "#d8d4cb", "#6b3f7a", "#d0702e", "#4f5b66", "#8a2f3c", "#2d7f84"];

const hullShape = () => {
  const { L, B } = DALI;
  const s = new THREE.Shape();
  s.moveTo(-L / 2, -B / 2);
  s.lineTo(L / 2 - 50, -B / 2);
  s.quadraticCurveTo(L / 2 - 8, -B / 2 + 4, L / 2, 0);
  s.quadraticCurveTo(L / 2 - 8, B / 2 - 4, L / 2 - 50, B / 2);
  s.lineTo(-L / 2, B / 2);
  s.lineTo(-L / 2, -B / 2);
  return s;
};

/** Container bays: (x along the ship, z across, layers up). The deckhouse sits about a third back from the bow. */
export const DECKHOUSE_X = 50;
const FUNNEL_X = -112;

const useContainers = () =>
  useMemo(() => {
    const gs: Record<number, THREE.BufferGeometry[]> = {};
    const deck = DALI.freeboard;
    let seed = 1;
    for (let bx = -DALI.L / 2 + 14; bx < DALI.L / 2 - 30; bx += 13.2) {
      if (Math.abs(bx - DECKHOUSE_X) < 13 || Math.abs(bx - FUNNEL_X) < 9) continue;
      const fwd = bx > DALI.L / 2 - 70;
      const half = fwd ? 7 : 9;
      for (let r = -half; r < half; r++) {
        const n = Math.round(4 + rand(seed++) * 3 - (fwd ? 1 : 0));
        for (let k = 0; k < n; k++) {
          const c = Math.floor(rand(seed++) * CONTAINER_COLORS.length);
          (gs[c] ||= []).push(boxAt([bx, deck + 1.3 + k * 2.6, r * 2.5 + 1.25], [12.2, 2.5, 2.4]));
        }
      }
    }
    return Object.entries(gs).map(([c, list]) => ({ color: CONTAINER_COLORS[Number(c)], geo: merge(list) }));
  }, []);

const ContainerStacks: React.FC = () => {
  const groups = useContainers();
  return (
    <group>
      {groups.map((g) => (
        <ContainerGroup key={g.color} color={g.color} geo={g.geo} />
      ))}
    </group>
  );
};
const ContainerGroup: React.FC<{ color: string; geo: THREE.BufferGeometry }> = ({ color, geo }) => {
  const m = useMat(color);
  return <mesh geometry={geo} material={m} />;
};

export type DaliProps = { position?: V3; heading?: number; lit?: number; nav?: number; dim?: number };

/**
 * Dali, ~300 m (984 ft), 48 m beam. Built along local +x (bow at +x), then turned by heading
 * (radians about y; heading 0 = bow toward +x, -PI/2 = bow toward +z, sailing out toward the bridge).
 * lit: 0..1 windows and deck lights; dim: lights at partial strength (after the first blackout).
 */
export const Dali: React.FC<DaliProps> = ({ position = [0, 0, 0], heading = -Math.PI / 2, lit = 1, nav, dim = 1 }) => {
  const hull = useMat(colors.hull);
  const red = useMat(colors.hullRed);
  const white = useMat(colors.deckhouse);
  const funnelM = useMat("#c7c3ba");
  const deckM = useMat("#5d6168");
  const hullGeo = useMemo(() => {
    const g = new THREE.ExtrudeGeometry(hullShape(), { depth: DALI.draft + DALI.freeboard, bevelEnabled: false, curveSegments: 24 });
    g.rotateX(-Math.PI / 2);
    g.translate(0, -DALI.draft, 0);
    return g;
  }, []);
  const bootGeo = useMemo(() => {
    const g = new THREE.ExtrudeGeometry(hullShape(), { depth: 2.2, bevelEnabled: false, curveSegments: 24 });
    g.rotateX(-Math.PI / 2);
    g.scale(1.004, 1, 1.01);
    g.translate(0, -1.4, 0);
    return g;
  }, []);
  const L = lit * dim;
  const windowsGeo = useMemo(() => {
    const gs: THREE.BufferGeometry[] = [];
    for (let k = 0; k < 7; k++) {
      const y = DALI.freeboard + 4 + k * 3.6;
      gs.push(boxAt([DECKHOUSE_X - 7.1, y, 0], [0.3, 1.2, 40]));
      gs.push(boxAt([DECKHOUSE_X + 7.1, y, 0], [0.3, 1.2, 40]));
    }
    gs.push(boxAt([DECKHOUSE_X + 7.3, DALI.freeboard + 30.5, 0], [0.3, 1.8, 46]));
    return merge(gs);
  }, []);
  const deckLights = useMemo(() => {
    const gs: THREE.BufferGeometry[] = [];
    for (let x = -DALI.L / 2 + 10; x < DALI.L / 2 - 20; x += 22) {
      for (const z of [-DALI.B / 2 + 0.5, DALI.B / 2 - 0.5]) {
        const g = new THREE.SphereGeometry(0.9, 6, 5);
        g.translate(x, DALI.freeboard + 1, z);
        gs.push(g);
      }
    }
    return merge(gs);
  }, []);
  const navOn = nav ?? lit;
  return (
    <group position={position} rotation={[0, heading, 0]}>
      <mesh geometry={hullGeo} material={hull}>
        <Outlines thickness={1.5} color={OUT} angle={0} />
      </mesh>
      <mesh geometry={bootGeo} material={red} />
      <mesh position={[0, DALI.freeboard + 0.05, 0]} material={deckM}>
        <boxGeometry args={[DALI.L - 40, 0.2, DALI.B - 2]} />
      </mesh>
      <ContainerStacks />
      {/* deckhouse (bridge) forward, with wings */}
      <mesh position={[DECKHOUSE_X, DALI.freeboard + 15, 0]} material={white}>
        <boxGeometry args={[14, 30, 42]} />
        <Outlines thickness={1.2} color={OUT} />
      </mesh>
      <mesh position={[DECKHOUSE_X + 1, DALI.freeboard + 30.5, 0]} material={white}>
        <boxGeometry args={[12, 3, DALI.B + 2]} />
        <Outlines thickness={1.2} color={OUT} />
      </mesh>
      <mesh position={[DECKHOUSE_X - 2, DALI.freeboard + 38, 0]} material={white}>
        <boxGeometry args={[1, 12, 1]} />
      </mesh>
      {/* funnel aft */}
      <mesh position={[FUNNEL_X, DALI.freeboard + 12, 0]} material={funnelM}>
        <boxGeometry args={[10, 24, 14]} />
        <Outlines thickness={1.2} color={OUT} />
      </mesh>
      {/* forecastle */}
      <mesh position={[DALI.L / 2 - 18, DALI.freeboard + 1.5, 0]} material={hull}>
        <boxGeometry args={[30, 3, DALI.B - 14]} />
      </mesh>
      {L > 0 ? (
        <>
          <mesh geometry={windowsGeo} material={glow("#ffe2a8", Math.min(1, L))} />
          <mesh geometry={deckLights} material={glow("#fff0c8", Math.min(1, L))} />
        </>
      ) : null}
      {navOn > 0 ? (
        <>
          <mesh position={[DECKHOUSE_X - 2, DALI.freeboard + 44.5, 0]} material={glow("#ffffff", navOn)}>
            <sphereGeometry args={[1, 8, 6]} />
          </mesh>
          <mesh position={[DECKHOUSE_X + 1, DALI.freeboard + 32.5, DALI.B / 2 + 1]} material={glow("#4cff7a", navOn)}>
            <sphereGeometry args={[0.9, 8, 6]} />
          </mesh>
          <mesh position={[DECKHOUSE_X + 1, DALI.freeboard + 32.5, -DALI.B / 2 - 1]} material={glow("#ff4a4a", navOn)}>
            <sphereGeometry args={[0.9, 8, 6]} />
          </mesh>
        </>
      ) : null}
    </group>
  );
};

/** Point on Dali in world space (local x along the ship, bow +x). */
export const onDali = (pos: V3, heading: number, local: V3): V3 => {
  const c = Math.cos(heading);
  const s = Math.sin(heading);
  return [pos[0] + local[0] * c + local[2] * s, pos[1] + local[1], pos[2] - local[0] * s + local[2] * c];
};

// ---------- Small craft and vehicles ----------

export const Tug: React.FC<{ position?: V3; heading?: number; lit?: number }> = ({ position = [0, 0, 0], heading = 0, lit = 1 }) => {
  const hull = useMat("#2a2f38");
  const red = useMat("#9b2b22");
  const white = useMat("#e8e4da");
  const geo = useMemo(() => {
    const s = new THREE.Shape();
    s.moveTo(-14, -5);
    s.lineTo(8, -5);
    s.quadraticCurveTo(15, -4, 16, 0);
    s.quadraticCurveTo(15, 4, 8, 5);
    s.lineTo(-14, 5);
    s.lineTo(-14, -5);
    const g = new THREE.ExtrudeGeometry(s, { depth: 6, bevelEnabled: false });
    g.rotateX(-Math.PI / 2);
    g.translate(0, -3, 0);
    return g;
  }, []);
  return (
    <group position={position} rotation={[0, heading, 0]}>
      <mesh geometry={geo} material={hull}>
        <Outlines thickness={1} color={OUT} />
      </mesh>
      <mesh position={[0, 3.2, 0]} material={red}>
        <boxGeometry args={[28, 0.6, 9.6]} />
      </mesh>
      <mesh position={[2, 5.5, 0]} material={white}>
        <boxGeometry args={[9, 4.5, 6.5]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      <mesh position={[3, 9, 0]} material={white}>
        <boxGeometry args={[5, 2.6, 6.5]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      {lit > 0 ? (
        <mesh position={[5.6, 9.2, 0]} material={glow("#ffe2a8", lit)}>
          <boxGeometry args={[0.3, 1, 5.6]} />
        </mesh>
      ) : null}
    </group>
  );
};

/** On the deck: position x along the bridge, lane z, heading 0 = facing +x. */
export const PoliceCar: React.FC<{ x: number; z: number; heading?: number; frame: number; lit?: boolean }> = ({ x, z, heading = 0, frame, lit = true }) => {
  const body = useMat("#e9ecef");
  const dark = useMat("#22262d");
  const y = deckY(x) + 0.6;
  const phase = Math.floor(frame / 6) % 2;
  return (
    <group position={[x, y, z]} rotation={[0, heading, 0]}>
      <mesh position={[0, 0.7, 0]} material={body}>
        <boxGeometry args={[4.8, 1.0, 1.9]} />
        <Outlines thickness={0.8} color={OUT} />
      </mesh>
      <mesh position={[-0.2, 1.5, 0]} material={dark}>
        <boxGeometry args={[2.6, 0.7, 1.7]} />
      </mesh>
      {lit ? (
        <>
          <mesh position={[-0.2, 2.0, -0.45]} material={glow(phase ? "#3d7dff" : "#1a2a55")}>
            <boxGeometry args={[0.5, 0.3, 0.8]} />
          </mesh>
          <mesh position={[-0.2, 2.0, 0.45]} material={glow(phase ? "#5a1010" : "#ff3030")}>
            <boxGeometry args={[0.5, 0.3, 0.8]} />
          </mesh>
          <mesh position={[-0.2, 2.0, 0]} scale={1} material={glow(phase ? "#3d7dff" : "#ff3030", 0.25)}>
            <sphereGeometry args={[1.6, 12, 8]} />
          </mesh>
        </>
      ) : null}
    </group>
  );
};

/** A road-crew work truck, parked, amber beacon turning. */
export const WorkTruck: React.FC<{ x: number; z: number; heading?: number; frame: number }> = ({ x, z, heading = 0, frame }) => {
  const cab = useMat("#e8c23a");
  const bed = useMat("#5a5e66");
  const y = deckY(x) + 0.6;
  const on = 0.55 + 0.45 * Math.max(0, Math.sin(frame * 0.35));
  return (
    <group position={[x, y, z]} rotation={[0, heading, 0]}>
      <mesh position={[1.8, 1.2, 0]} material={cab}>
        <boxGeometry args={[2.4, 2.0, 2.3]} />
        <Outlines thickness={0.8} color={OUT} />
      </mesh>
      <mesh position={[-1.6, 0.9, 0]} material={bed}>
        <boxGeometry args={[4.4, 1.4, 2.3]} />
        <Outlines thickness={0.8} color={OUT} />
      </mesh>
      <mesh position={[1.8, 2.45, 0]} material={glow(colors.amber, on)}>
        <boxGeometry args={[0.5, 0.4, 0.5]} />
      </mesh>
      <mesh position={[1.8, 2.45, 0]} material={glow(colors.amber, 0.18 * on)}>
        <sphereGeometry args={[2.6, 12, 8]} />
      </mesh>
    </group>
  );
};

/** A plain car (traffic), with head- or taillights at night. */
export const Car: React.FC<{ x: number; z: number; heading?: number; color?: string; lights?: number }> = ({ x, z, heading = 0, color = "#8a96a6", lights = 0 }) => {
  const body = useMat(color);
  const y = deckY(x) + 0.6;
  return (
    <group position={[x, y, z]} rotation={[0, heading, 0]}>
      <mesh position={[0, 0.7, 0]} material={body}>
        <boxGeometry args={[4.4, 1.1, 1.8]} />
      </mesh>
      {lights > 0 ? (
        <>
          <mesh position={[-2.25, 0.8, 0]} material={glow("#ff3a2a", lights)}>
            <boxGeometry args={[0.2, 0.35, 1.5]} />
          </mesh>
          <mesh position={[2.25, 0.8, 0]} material={glow("#fff4d0", lights)}>
            <boxGeometry args={[0.2, 0.35, 1.5]} />
          </mesh>
        </>
      ) : null}
    </group>
  );
};

// ---------- Port: quay and ship-to-shore cranes ----------

/** Ship-to-shore container crane, legs on the quay (x along the quay), boom out over the water (+z). */
export const Crane: React.FC<{ position: V3; h?: number; boom?: number; color?: string }> = ({ position, h = 1, boom = 1, color = "#c94a2e" }) => {
  const m = useMat(color);
  const geo = useMemo(() => {
    const H = 48;
    const gs: THREE.BufferGeometry[] = [];
    for (const x of [-9, 9]) for (const z of [-10, 10]) gs.push(beam([x, 0, z], [x, H, z], 1.6));
    for (const z of [-10, 10]) gs.push(beam([-9, H, z], [9, H, z], 1.4));
    for (const x of [-9, 9]) gs.push(beam([x, H * 0.55, -10], [x, H * 0.55, 10], 1.2));
    gs.push(beam([0, H + 1, -40], [0, H + 1, 70], 2.2, 3)); // boom
    gs.push(beam([0, H, -10], [0, H + 22, 0], 1.2));
    gs.push(beam([0, H + 22, 0], [0, H + 2, 68], 0.5));
    gs.push(beam([0, H + 22, 0], [0, H + 2, -38], 0.5));
    gs.push(boxAt([0, H + 3, -34], [8, 6, 8]));
    return merge(gs);
  }, []);
  return (
    <group position={position} scale={[1, Math.max(0.001, h), 1]}>
      <group scale={[1, 1, Math.max(0.001, boom)]}>
        <mesh geometry={geo} material={m} />
      </group>
    </group>
  );
};

/** A container terminal along x at z = zEdge (water at z > zEdge); berth water depth shading with deep (0..1). */
export const Terminal: React.FC<{ zEdge?: number; deep?: number; cranes?: number; craneH?: number; x0?: number; x1?: number }> = ({ zEdge = 0, deep = 1, cranes = 4, craneH = 1, x0 = -400, x1 = 400 }) => {
  const quay = useMat("#8f8a80");
  const yard = useMat("#77736b");
  const shallow = useMat("#4f8aa6");
  const deepM = useMat("#22506e");
  return (
    <group>
      <mesh position={[(x0 + x1) / 2, 0.5 - 2, zEdge - 150]} material={yard}>
        <boxGeometry args={[x1 - x0, 4, 300]} />
      </mesh>
      <mesh position={[(x0 + x1) / 2, 0.75 - 2, zEdge - 10]} material={quay}>
        <boxGeometry args={[x1 - x0, 4.5, 20]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      {/* berth: a darker strip of water as it is dredged deeper */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[(x0 + x1) / 2, -0.1, zEdge + 40]} material={deep > 0.5 ? deepM : shallow}>
        <planeGeometry args={[x1 - x0, 80]} />
      </mesh>
      {Array.from({ length: cranes }, (_, i) => (
        <Crane key={i} position={[x0 + ((i + 1) * (x1 - x0)) / (cranes + 1), 2.5, zEdge - 10]} h={craneH} />
      ))}
    </group>
  );
};

// ---------- Water, land, sky ----------

const Ground: React.FC<{ mood: Mood }> = ({ mood }) => {
  const water = useMat(mood === "night" ? "#3a5f88" : mood === "dawn" ? "#86a4c0" : colors.waterDay);
  const land = useMat("#6f7a5a");
  const shore = useMat("#8c8470");
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.3, 0]} material={water}>
        <planeGeometry args={[12000, 12000]} />
      </mesh>
      {/* shores beyond the approaches: southwest (Hawkins Point) and northeast (Sollers Point) */}
      {[-1, 1].map((s) => (
        <group key={s}>
          <mesh position={[s * (BRIDGE.approachEnd + 1400), -1.5, 0]} material={land}>
            <boxGeometry args={[2800, 4, 6000]} />
          </mesh>
          <mesh position={[s * (BRIDGE.approachEnd + 2), -1.4, 0]} material={shore}>
            <boxGeometry args={[6, 3.6, 6000]} />
          </mesh>
        </group>
      ))}
    </group>
  );
};

/** Distant city lights on the shores at night (a few glowing dots, unfogged). */
const ShoreLights: React.FC = () => {
  const geo = useMemo(() => {
    const gs: THREE.BufferGeometry[] = [];
    for (let i = 0; i < 260; i++) {
      const s = rand(i) < 0.5 ? -1 : 1;
      const x = s * (BRIDGE.approachEnd + 60 + rand(i + 900) * 1800);
      const z = -3000 + rand(i + 400) * 6000;
      const g = new THREE.SphereGeometry(1.6 + rand(i + 77) * 1.6, 6, 4);
      g.translate(x, 2 + rand(i + 55) * 8, z);
      gs.push(g);
    }
    return merge(gs);
  }, []);
  return <mesh geometry={geo} material={glow("#ffcf86", 0.9)} />;
};

export type HarborProps = {
  camera: CameraSpec;
  mood?: Mood;
  /** true = the Key Bridge (or a span list), "new" = the planned cable-stayed bridge, false = none. */
  bridge?: boolean | "new";
  bridgeProps?: BridgeProps;
  children?: React.ReactNode;
};

export const HarborScene: React.FC<HarborProps> = ({ camera, mood = "night", bridge = true, bridgeProps, children }) => {
  const M = MOODS[mood];
  return (
    <Scene3D camera={{ far: 7000, ...camera }} sky={M.sky} fog={M.fog} fogRange={M.fogRange} sun={M.sun} logDepth>
      <MoodCtx.Provider value={mood}>
        <Ground mood={mood} />
        {mood === "night" ? <ShoreLights /> : null}
        {bridge === true ? <KeyBridge lights={mood === "night" ? 1 : 0} {...bridgeProps} /> : null}
        {bridge === "new" ? <NewBridge /> : null}
        {children}
      </MoodCtx.Provider>
    </Scene3D>
  );
};
