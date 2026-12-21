import React, { useLayoutEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import { rand } from "../../gimli/three/toon";
import { colors } from "../theme";
import {
  type Cut,
  type Face,
  type Layer,
  type V3,
  LAYERS,
  MAT,
  Ol,
  SOIL,
  TOWER,
  TRANSIT,
  beam,
  boxAt,
  boxB,
  clampToCut,
  cutToWorld,
  faceLocalZ,
  faceRot,
  glow,
  merge,
  useCut,
  useMat,
  worldToCut,
} from "./Tower";

/*
 * Underground parts for the Millennium Tower (feet; street level y = 0, depths negative).
 * GroundCutaway draws the soil block behind a cut face; Foundation, Fix and TransitDig are in world
 * coordinates and stay true to scale against it.
 */

const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const LAYER_COLOR: Record<Layer, string> = { fill: colors.fill, bayMud: colors.bayMud, sand: colors.sand, clay: colors.clay, rock: colors.rock };
const DECAL = 0.7; // ft in front of the face: decals never share its plane

// ---------- Ground cutaway ----------

export type GroundCutawayProps = {
  /** Which face is cut and where (world z for south/north, world x for east/west). Defaults to the scene's cut. */
  face?: Face;
  at?: number;
  /** Half-width of the block along the face (ft), and its depth behind the face. */
  span?: number;
  back?: number;
  /** Per-layer reveal 0..1 (a wipe from left to right fills the blank layer with its color). Default: all 1. */
  layers?: Partial<Record<Layer, number>>;
  /** Color of a not-yet-revealed layer (dark, unlit soil). */
  blank?: string;
  /** 0..1 warm glow over the clay band. */
  clayGlow?: number;
  /** Depth ruler: 0..1 draws down to rulerTo ft; its x along the face (cut-local). */
  ruler?: number;
  rulerTo?: number;
  rulerX?: number;
  /** 0..1 opacity of the soil (ghost soil to see piles inside). */
  opacity?: number;
  /** Bottom of the block (ft below street). */
  bottom?: number;
};

/** Cut-local position on the face (for 2D labels via toScreen): x along the face, depth in ft (positive down). */
export const facePoint = (cut: Cut, x: number, depth: number, out = 1): V3 => cutToWorld(cut.face, [x, -depth, faceLocalZ(cut) + out]);
/** Where the ruler's label for a depth sits (just right of the ruler). */
export const rulerPoint = (cut: Cut, depth: number, rulerX = -170): V3 => facePoint(cut, rulerX + 12, depth, 2);
/** Middle of a layer band on the face (for layer labels). */
export const layerPoint = (cut: Cut, layer: Layer, x = -260): V3 => facePoint(cut, x, layer === "rock" ? SOIL.rock[0] + 40 : (SOIL[layer][0] + SOIL[layer][1]) / 2);

const LayerBand: React.FC<{ layer: Layer; reveal: number; span: number; z0: number; z1: number; bottom: number; blank: string; opacity: number }> = ({ layer, reveal, span, z0, z1, bottom, blank, opacity }) => {
  const [d0, d1raw] = SOIL[layer];
  const d1 = layer === "rock" ? bottom : d1raw;
  const y1 = layer === "fill" ? -0.5 : -d0;
  const y0 = -d1;
  const r = clamp01(reveal);
  const split = -span + 2 * span * r;
  const col = useMat(LAYER_COLOR[layer], opacity, true);
  const bl = useMat(blank, opacity, true);
  return (
    <group>
      {r > 0.001 ? (
        <mesh position={[(-span + split) / 2, (y0 + y1) / 2, (z0 + z1) / 2]} material={col}>
          <boxGeometry args={[split + span, y1 - y0, z1 - z0]} />
        </mesh>
      ) : null}
      {r < 0.999 ? (
        <mesh position={[(split + span) / 2, (y0 + y1) / 2, (z0 + z1) / 2]} material={bl}>
          <boxGeometry args={[span - split, y1 - y0, z1 - z0]} />
        </mesh>
      ) : null}
    </group>
  );
};

/** Texture marks on the face: fill debris, sand grains, clay streaks, rock cracks. */
const useDecals = (span: number, z: number) =>
  useMemo(() => {
    const out: Record<Layer, THREE.BufferGeometry> = {} as never;
    const K = span / 700;
    const zz = z + DECAL;
    // fill: brick and rubble flecks
    const f: THREE.BufferGeometry[] = [];
    for (let i = 0; i < 260 * K; i++) {
      const x = -span + rand(i + 1) * 2 * span, y = -2.5 - rand(i + 300) * 15.5;
      const g = new THREE.PlaneGeometry(1.5 + rand(i + 7) * 3, 0.8 + rand(i + 9) * 1.4);
      g.rotateZ(rand(i + 11) * 3);
      g.translate(x, y, zz);
      f.push(g);
    }
    out.fill = merge(f);
    // bay mud: soft wavy streaks
    const m: THREE.BufferGeometry[] = [];
    for (let i = 0; i < 70 * K; i++) {
      const g = new THREE.PlaneGeometry(14 + rand(i + 40) * 30, 0.5);
      g.translate(-span + rand(i + 41) * 2 * span, -23 - rand(i + 42) * 14, zz);
      m.push(g);
    }
    out.bayMud = merge(m);
    // sand: grains
    const s: THREE.BufferGeometry[] = [];
    for (let i = 0; i < 700 * K; i++) {
      const g = new THREE.CircleGeometry(0.5 + rand(i + 500) * 0.6, 5);
      g.translate(-span + rand(i + 501) * 2 * span, -42 - rand(i + 502) * 46, zz);
      s.push(g);
    }
    out.sand = merge(s);
    // clay: long flat laminations
    const c: THREE.BufferGeometry[] = [];
    for (let i = 0; i < 140 * K; i++) {
      const g = new THREE.PlaneGeometry(30 + rand(i + 800) * 80, 0.7);
      g.translate(-span + rand(i + 801) * 2 * span, -93 - rand(i + 802) * 124, zz);
      c.push(g);
    }
    out.clay = merge(c);
    // rock: cracks (jagged polylines as thin quads)
    const r: THREE.BufferGeometry[] = [];
    for (let i = 0; i < 60 * K; i++) {
      let x = -span + rand(i + 900) * 2 * span, y = -224 - rand(i + 901) * 90;
      for (let k = 0; k < 4; k++) {
        const nx = x + (rand(i * 7 + k) - 0.5) * 30, ny = y - 4 - rand(i * 5 + k + 3) * 10;
        const g = beam([x, y, zz], [nx, ny, zz], 0.8, 0.05);
        r.push(g);
        x = nx;
        y = ny;
      }
    }
    out.rock = merge(r);
    return out;
  }, [span, z]);

const DECAL_COLOR: Record<Layer, string> = { fill: "#5b4a38", bayMud: "#38412f", sand: "#b39a5e", clay: "#6f5644", rock: "#3e3e44" };

export const GroundCutaway: React.FC<GroundCutawayProps> = (p) => {
  const ctx = useCut();
  const face = p.face ?? ctx?.face ?? "south";
  const cut: Cut = { face, at: p.at ?? ctx?.at ?? 0 };
  const z1 = faceLocalZ(cut);
  const span = p.span ?? 2500;
  const z0 = z1 - (p.back ?? 3000);
  const bottom = p.bottom ?? 700;
  const opacity = p.opacity ?? 1;
  const reveal = (l: Layer) => p.layers?.[l] ?? 1;
  const decals = useDecals(span, z1);
  const lineM = useMat("#1e1f24", opacity, true);
  const blankM = useMat(p.blank ?? "#2b2f36", opacity, true);
  const rulerM = useMat("#efe8d6");
  const tickM = useMat("#1a1a1a");
  const rulerTo = p.rulerTo ?? 300;
  const rulerX = p.rulerX ?? -170;
  const ruler = clamp01(p.ruler ?? 0);
  const rulerGeo = useMemo(() => {
    const gs: THREE.BufferGeometry[] = [];
    for (let d = 10; d <= rulerTo; d += 10) {
      const big = d % 50 === 0;
      gs.push(boxAt([rulerX + (big ? 4 : 2.5), -d, z1 + 2.2], [big ? 8 : 5, big ? 1.4 : 0.9, 0.4]));
    }
    return merge(gs);
  }, [rulerTo, rulerX, z1]);
  const bounds = useMemo(() => {
    // dark boundary lines between layers, on the face
    const gs: THREE.BufferGeometry[] = [];
    for (const l of LAYERS.slice(1)) gs.push(boxAt([0, -SOIL[l][0], z1 + DECAL / 2], [2 * span, 0.9, DECAL]));
    return merge(gs);
  }, [span, z1]);
  const glowA = clamp01(p.clayGlow ?? 0);
  const clayRevealed = reveal("clay") > 0.999;
  return (
    <group rotation={[0, faceRot(face), 0]}>
      {LAYERS.every((l) => reveal(l) <= 0.001) ? (
        // nothing revealed yet: one solid block, no seams between bands to flicker
        <mesh position={[0, (-0.5 - bottom) / 2, (z0 + z1) / 2]} material={blankM}>
          <boxGeometry args={[2 * span, bottom - 0.5, z1 - z0]} />
        </mesh>
      ) : LAYERS.map((l) => (
        <LayerBand key={l} layer={l} reveal={reveal(l)} span={span} z0={z0} z1={z1} bottom={bottom} blank={p.blank ?? "#2b2f36"} opacity={opacity} />
      ))}
      {LAYERS.map((l) => {
        const r = reveal(l);
        const o = clamp01(r * 4 - 3) * opacity;
        return o > 0.02 ? <mesh key={l} geometry={decals[l]} material={useDecalMat(l, o)} /> : null;
      })}
      {opacity > 0.5 && LAYERS.some((l) => reveal(l) > 0) ? <mesh geometry={bounds} material={lineM} /> : null}
      {glowA > 0.01 && clayRevealed ? (
        <group>
          <mesh position={[0, -(SOIL.clay[0] + SOIL.clay[1]) / 2, z1 + DECAL * 1.6]} material={glow("#ffb04a", 0.28 * glowA)}>
            <planeGeometry args={[2 * span, SOIL.clay[1] - SOIL.clay[0]]} />
          </mesh>
          {[-SOIL.clay[0], -SOIL.clay[1]].map((y) => (
            <mesh key={y} position={[0, y, z1 + DECAL * 2]} material={glow("#ffcf6a", glowA)}>
              <planeGeometry args={[2 * span, 2.2]} />
            </mesh>
          ))}
        </group>
      ) : null}
      {ruler > 0.01 ? (
        <group>
          <mesh position={[rulerX, (-rulerTo * ruler) / 2, z1 + 1.6]} material={rulerM}>
            <boxGeometry args={[3, rulerTo * ruler, 0.8]} />
          </mesh>
          <mesh geometry={rulerGeo} material={tickM} scale={1} visible={ruler > 0.999} />
        </group>
      ) : null}
    </group>
  );
};
const decalMats = new Map<string, THREE.MeshBasicMaterial>();
/** Plain-color unlit decal (not a hook despite the name: cached by layer and opacity). */
function useDecalMat(l: Layer, o: number) {
  const k = `${l}|${Math.round(o * 20)}`;
  let m = decalMats.get(k);
  if (!m) {
    m = new THREE.MeshBasicMaterial({ color: DECAL_COLOR[l], transparent: true, opacity: Math.round(o * 20) / 20, side: THREE.DoubleSide, depthWrite: false });
    decalMats.set(k, m);
  }
  return m;
}

// ---------- Foundation: mat and ~950 precast piles ----------

const NX = 27, NZ = 35; // 945 piles ≈ "about 950"
export const PILE = { n: NX * NZ, size: 1.17, len: 75, top: MAT.bottom + 0.5, tip: MAT.bottom - 75 };
const PILE_POS = (() => {
  const a: { x: number; z: number; u: number }[] = [];
  for (let i = 0; i < NX; i++)
    for (let j = 0; j < NZ; j++) a.push({ x: MAT.x0 + 2 + (i * (MAT.x1 - MAT.x0 - 4)) / (NX - 1), z: MAT.z0 + 2 + (j * (MAT.z1 - MAT.z0 - 4)) / (NZ - 1), u: 0 });
  // drop order: random
  const order = a.map((_, i) => i).sort((p, q) => rand(p * 3 + 1) - rand(q * 3 + 1));
  order.forEach((idx, rank) => (a[idx].u = rank / a.length));
  return a;
})();

export type FoundationProps = {
  /** 0..1 the mat appears (grows down from its top). */
  mat?: number;
  /** 0..1 piles drive down (staggered, random order). */
  piles?: number;
  /** How many piles are shown (counter), default all 945. */
  count?: number;
  /** 0..1 friction arrows along the front row. */
  friction?: number;
  /** 0..1 pressure bulb in the clay below the tips (drawn on the cut face). */
  bulb?: number;
  /** 0..1 settlement heat map over the slab (an x-ray plane just above street level; deeper = red, northwest). */
  heat?: number;
  /** 0..1 down arrows (load) from the tower through the piles to the clay. */
  load?: number;
  /** Highlight pile tips (0..1, a warm dot at each front tip). */
  tips?: number;
  opacity?: number;
};

export const Foundation: React.FC<FoundationProps> = ({ mat = 1, piles = 1, count = PILE.n, friction = 0, bulb = 0, heat = 0, load = 0, tips = 0, opacity = 1 }) => {
  const cut = useCut();
  const matM = useMat(colors.concrete, opacity);
  const pileM = useMat(colors.pile, opacity);
  const ref = useRef<THREE.InstancedMesh>(null);
  const tmp = useMemo(() => new THREE.Object3D(), []);
  useLayoutEffect(() => {
    const m = ref.current;
    if (!m) return;
    let n = 0;
    for (let i = 0; i < PILE_POS.length; i++) {
      const p = PILE_POS[i];
      if (p.u * PILE.n >= count) continue;
      const f = clamp01((piles - 0.5 * p.u) / 0.5);
      if (f <= 0.001) continue;
      const len = PILE.len * f;
      tmp.position.set(p.x, PILE.top - len / 2, p.z);
      tmp.scale.set(1, len, 1);
      tmp.updateMatrix();
      m.setMatrixAt(n++, tmp.matrix);
    }
    m.count = n;
    m.instanceMatrix.needsUpdate = true;
  });
  const mt = clamp01(mat);
  const arrows = useMemo(() => {
    const gs: THREE.BufferGeometry[] = [];
    const zf = MAT.z1 - 2 + 2.2;
    for (let i = 1; i < NX; i += 3) {
      const x = MAT.x0 + 2 + (i * (MAT.x1 - MAT.x0 - 4)) / (NX - 1);
      for (const y of [-30, -52, -74]) {
        const c = new THREE.ConeGeometry(0.9, 2.8, 8);
        c.translate(x + 1.9, y + 2.4, zf);
        gs.push(c, boxAt([x + 1.9, y - 1.5, zf], [0.5, 5, 0.5]));
      }
    }
    return merge(gs);
  }, []);
  const loadGeo = useMemo(() => {
    const gs: THREE.BufferGeometry[] = [];
    for (const x of [-40, -20, 0, 20, 40]) {
      gs.push(boxAt([x, -55, MAT.z1 + 4], [2.2, 50, 0.6]));
      const c = new THREE.ConeGeometry(4, 9, 3);
      c.rotateX(Math.PI);
      c.translate(x, -84, MAT.z1 + 4);
      gs.push(c);
    }
    return merge(gs);
  }, []);
  const tipGeo = useMemo(() => {
    const gs: THREE.BufferGeometry[] = [];
    for (const p of PILE_POS) if (p.z > MAT.z1 - 3) gs.push(boxAt([p.x, PILE.tip, p.z + 1], [2.4, 2.4, 0.3]));
    return merge(gs);
  }, []);
  // bulb: concentric half-ellipses on the cut face under the tower
  const bulbGeo = useMemo(() => {
    if (!cut) return null;
    const c = worldToCut(cut.face, [0, 0, 0]);
    const zz = faceLocalZ(cut) + DECAL;
    return [1, 0.72, 0.45].map((s, k) => {
      const sh = new THREE.Shape();
      const rx = 150 * s, ry = 95 * s;
      sh.moveTo(c[0] - rx, -SOIL.clay[0]);
      for (let i = 0; i <= 32; i++) {
        const a = Math.PI + (i / 32) * Math.PI;
        sh.lineTo(c[0] + Math.cos(a) * rx, -SOIL.clay[0] + Math.sin(a) * ry);
      }
      sh.lineTo(c[0] - rx, -SOIL.clay[0]);
      const g = new THREE.ShapeGeometry(sh, 2);
      g.translate(0, 0, zz + 0.5 + k * 0.3);
      return g;
    });
  }, [cut?.face, cut?.at]); // eslint-disable-line react-hooks/exhaustive-deps
  const heatGeo = useMemo(() => {
    const g = new THREE.PlaneGeometry(MAT.x1 - MAT.x0, MAT.z1 - MAT.z0, 24, 24);
    g.rotateX(-Math.PI / 2);
    const p = g.attributes.position;
    const col = new Float32Array(p.count * 3);
    const lo = new THREE.Color("#f6d36b"), hi = new THREE.Color("#c0392b"), c = new THREE.Color();
    for (let i = 0; i < p.count; i++) {
      // deeper toward the northwest corner (x0, z0)
      const t = clamp01(((MAT.x1 - p.getX(i)) / (MAT.x1 - MAT.x0)) * 0.6 + ((MAT.z1 - p.getZ(i)) / (MAT.z1 - MAT.z0)) * 0.4);
      c.copy(lo).lerp(hi, t * t);
      col.set([c.r, c.g, c.b], i * 3);
    }
    g.setAttribute("color", new THREE.BufferAttribute(col, 3));
    return g;
  }, []);
  return (
    <group>
      {mt > 0.01 ? (
        <mesh position={[(MAT.x0 + MAT.x1) / 2, MAT.top - ((MAT.top - MAT.bottom) * mt) / 2, (MAT.z0 + MAT.z1) / 2]} material={matM}>
          <boxGeometry args={[MAT.x1 - MAT.x0, (MAT.top - MAT.bottom) * mt, MAT.z1 - MAT.z0]} />
          <Ol opacity={opacity} />
        </mesh>
      ) : null}
      <instancedMesh ref={ref} args={[undefined, undefined, PILE.n]} material={pileM} frustumCulled={false}>
        <boxGeometry args={[PILE.size, 1, PILE.size]} />
      </instancedMesh>
      {friction > 0.02 ? <mesh geometry={arrows} material={glow("#f2a531", clamp01(friction))} /> : null}
      {load > 0.02 ? <mesh geometry={loadGeo} material={glow("#ff7a3c", clamp01(load))} /> : null}
      {tips > 0.02 ? <mesh geometry={tipGeo} material={glow("#ffd35a", clamp01(tips))} /> : null}
      {bulb > 0.01 && bulbGeo && cut
        ? bulbGeo.map((g, k) => (
            <mesh key={k} geometry={g} rotation={[0, faceRot(cut.face), 0]} material={glow(k === 2 ? "#ff5a3c" : "#ff8a3c", clamp01(bulb) * (0.22 + 0.12 * k))} />
          ))
        : null}
      {heat > 0.01 ? (
        <mesh geometry={heatGeo} position={[(MAT.x0 + MAT.x1) / 2, 1.2, (MAT.z0 + MAT.z1) / 2]}>
          <meshBasicMaterial vertexColors transparent opacity={0.9 * clamp01(heat)} depthWrite={false} fog={false} />
        </mesh>
      ) : null}
    </group>
  );
};

// ---------- The fix: perimeter piles to rock, collar, jacks ----------

export const FIX = { missionZ: -74, fremontX: -63, head: -17, tip: -300, casingTo: -100, pipeR: 1, casingR: 1.5, collarTop: -2, collarBottom: -12 };
/** The 52 planned pile spots: Mission (20, from the northeast end west to the corner), then Fremont (32, north to south). Final 18 = 6 + 12 of them. */
const MISSION_FINAL = Array.from({ length: 6 }, (_, k) => Math.round((k * 19) / 5));
const FREMONT_FINAL = Array.from({ length: 12 }, (_, k) => Math.round((k * 31) / 11));
export const FIX_PILES = (() => {
  const a: { x: number; z: number; side: "mission" | "fremont"; final: boolean }[] = [];
  for (let i = 0; i < 20; i++) a.push({ x: 50 - (i * 108) / 19, z: FIX.missionZ, side: "mission", final: MISSION_FINAL.includes(i) });
  for (let i = 0; i < 32; i++) a.push({ x: FIX.fremontX, z: -66 + (i * 130) / 31, side: "fremont", final: FREMONT_FINAL.includes(i) });
  return a;
})();

export type FixProps = {
  /** 52 (first plan) or 18 (final: 6 on Mission, 12 on Fremont). */
  plan?: 52 | 18;
  /** How many piles appear (in order along Mission then down Fremont); fractional = the last one dropping in. */
  count?: number;
  /** 0..1 drilling depth (all shown piles drill from the head to the tip together, a little staggered). */
  drill?: number;
  /** 0..1 fade out the 34 piles the final plan dropped (plan 52 → 18). */
  trim?: number;
  /** 0..1 the collar pours along Mission (from the east), then down Fremont. */
  collar?: number;
  /** 0..1 jacks appear on the final 18 pile heads. */
  jacks?: number;
  /** 0..1 load on the jacks per side (pistons glow orange). */
  load?: { mission?: number; fremont?: number };
  /** Pile tip depth (ft). */
  tipDepth?: number;
  /** Width exaggeration for readability (1 = true 24-in pipe / 36-in casing). */
  fat?: number;
  /** 0..1 glowing dots at street level over each shown pile (for the top-down street plan). */
  markers?: number;
  opacity?: number;
};

export const Fix: React.FC<FixProps> = ({ markers = 0, plan = 52, count = 52, drill = 1, trim = 0, collar = 1, jacks = 0, load = {}, tipDepth = 300, fat = 1.5, opacity = 1 }) => {
  const pipe = useMat(colors.newPile, opacity);
  const casing = useMat("#9aa3ab", opacity);
  const colM = useMat("#d8d1bf", opacity);
  const jackM = useMat("#30343b", opacity);
  const fullLen = tipDepth + FIX.head;
  const piles = FIX_PILES.map((p, i) => ({ ...p, i })).filter((p) => (plan === 18 ? p.final : true));
  const c = clamp01(collar);
  const cm = clamp01(c * 2), cf = clamp01(c * 2 - 1);
  return (
    <group>
      {piles.map((p, k) => {
        const appear = clamp01(count - (plan === 18 ? k : p.i));
        if (appear <= 0) return null;
        const keep = p.final ? 1 : 1 - clamp01(trim);
        if (keep <= 0.02) return null;
        const d = clamp01(drill * 1.15 - (k / piles.length) * 0.15);
        const len = Math.max(0.5, fullLen * d * appear);
        const m = keep < 1 ? glow(colors.newPile, keep * 0.8) : pipe;
        const csLen = Math.min(len, FIX.head - FIX.casingTo);
        const mk = markers * keep * clamp01(appear * 1.5);
        return (
          <group key={p.i} position={[p.x, FIX.head, p.z]}>
            {mk > 0.02 ? (
              <mesh position={[0, -FIX.head + 1.6, 0]} rotation={[-Math.PI / 2, 0, 0]} material={glow(p.final && trim > 0 ? colors.newPile : "#ffcf6a", mk)}>
                <circleGeometry args={[2.6 * Math.min(1, appear * 1.4), 20]} />
              </mesh>
            ) : null}
            <mesh position={[0, -len / 2, 0]} material={m}>
              <cylinderGeometry args={[FIX.pipeR * fat, FIX.pipeR * fat, len, 10]} />
            </mesh>
            {keep >= 1 ? (
              <mesh position={[0, -csLen / 2 + 0.2, 0]} material={casing}>
                <cylinderGeometry args={[FIX.casingR * fat, FIX.casingR * fat, csLen, 12]} />
              </mesh>
            ) : null}
          </group>
        );
      })}
      {/* collar: along Mission (north edge) from the east, then Fremont (west edge) from the north */}
      {cm > 0.01 ? (
        <mesh position={[55 - (125 * cm) / 2, (FIX.collarTop + FIX.collarBottom) / 2, -74.25]} material={colM}>
          <boxGeometry args={[125 * cm, FIX.collarTop - FIX.collarBottom, 15.5]} />
          <Ol opacity={opacity} />
        </mesh>
      ) : null}
      {cf > 0.01 ? (
        <mesh position={[-62.75, (FIX.collarTop + FIX.collarBottom) / 2 - 0.25, -66.2 + (132.2 * cf) / 2]} material={colM}>
          <boxGeometry args={[14.5, FIX.collarTop - FIX.collarBottom - 0.5, 132.2 * cf]} />
          <Ol opacity={opacity} />
        </mesh>
      ) : null}
      {jacks > 0.01
        ? FIX_PILES.filter((p) => p.final).map((p, k) => {
            const L = p.side === "mission" ? (load.mission ?? 0) : (load.fremont ?? 0);
            const s = clamp01(jacks * 1.3 - (k / 18) * 0.3);
            return (
              <group key={k} position={[p.x, FIX.head, p.z]} scale={[1, Math.max(0.01, s), 1]}>
                <mesh position={[0, 1.6, 0]} material={jackM}>
                  <cylinderGeometry args={[1.9, 1.9, 3.2, 12]} />
                </mesh>
                <mesh position={[0, 3.2 + 0.85 + 0.2 * L, 0]} material={L > 0.02 ? glow(L > 0.98 ? colors.newPile : "#ffcf6a", 1) : jackM}>
                  <cylinderGeometry args={[1.1, 1.1, 1.3, 10]} />
                </mesh>
              </group>
            );
          })
        : null}
    </group>
  );
};

// ---------- Transit center dig ----------

export type TransitDigProps = {
  /** 0..1 the 181 wall piles drill down to rock (one after another, west to east). */
  wall?: number;
  /** Wall pile depth (ft). */
  wallTo?: number;
  /** 0..1 excavation depth (pit floor from street level down to 60 ft). */
  dig?: number;
  /** 0..1 pumps and discharge pipes. */
  pumps?: number;
  /** 0..1 old timber piles in the pit floor: 1 = standing, then `pull` lifts them out. */
  timber?: number;
  pull?: number;
  frame?: number;
};

export const TransitDig: React.FC<TransitDigProps> = ({ wall = 1, wallTo = 230, dig = 1, pumps = 1, timber = 0, pull = 0, frame = 0 }) => {
  const cut = useCut();
  const soilWall = useMat(colors.fill);
  const floorM = useMat(colors.sand);
  const pileM = useMat("#cfc8b8");
  const pumpM = useMat("#2f6fa5");
  const pipeM = useMat("#1f4f7a");
  const woodM = useMat("#6b4a2c");
  const T = TRANSIT;
  const depth = T.depth * clamp01(dig);
  const pit = useMemo(() => {
    const gs: THREE.BufferGeometry[] = [];
    if (depth > 0.5) {
      const walls = [
        { x0: T.x0 - 6, x1: T.x0, z0: T.z0, z1: T.z1 + 6 },
        { x0: T.x1, x1: T.x1 + 6, z0: T.z0, z1: T.z1 + 6 },
        { x0: T.x0, x1: T.x1, z0: T.z1, z1: T.z1 + 6 },
        { x0: T.x0, x1: T.x1, z0: T.wallZ - 8, z1: T.wallZ - 1 }, // soil behind the pile wall (fills gaps between piles)
      ];
      for (const w of walls) {
        const c = clampToCut(cut, w);
        if (c) gs.push(boxB(c.x0, c.x1, -depth - 2, -0.5, c.z0, c.z1));
      }
    }
    return merge(gs);
  }, [depth, cut?.face, cut?.at]); // eslint-disable-line react-hooks/exhaustive-deps
  const floor = useMemo(() => {
    const c = clampToCut(cut, { x0: T.x0, x1: T.x1, z0: T.z0, z1: T.z1 });
    return c && depth > 0.5 ? boxB(c.x0, c.x1, -depth - 4, -depth, c.z0, c.z1) : null;
  }, [depth, cut?.face, cut?.at]); // eslint-disable-line react-hooks/exhaustive-deps
  const wallRef = useRef<THREE.InstancedMesh>(null);
  const shadeA = useMemo(() => new THREE.Color("#ffffff"), []);
  const shadeB = useMemo(() => new THREE.Color("#c9c4ba"), []);
  const tmp = useMemo(() => new THREE.Object3D(), []);
  useLayoutEffect(() => {
    const m = wallRef.current;
    if (!m) return;
    let n = 0;
    for (let i = 0; i < T.n; i++) {
      const x = T.x0 + T.pileD / 2 + i * T.pileD;
      if (cut && (cut.face === "east" ? x > cut.at : cut.face === "west" ? x < cut.at : false)) continue;
      const f = clamp01((wall - (i / T.n) * 0.7) / 0.3);
      if (f <= 0.001) continue;
      const len = (wallTo + 0.9) * f;
      tmp.position.set(x, 0.9 - len / 2, T.wallZ);
      tmp.scale.set(1, len, 1);
      tmp.updateMatrix();
      m.setColorAt(n, i % 2 ? shadeA : shadeB);
      m.setMatrixAt(n++, tmp.matrix);
    }
    m.count = n;
    m.instanceMatrix.needsUpdate = true;
    if (m.instanceColor) m.instanceColor.needsUpdate = true;
  });
  const showPit = !cut || cut.face === "east" || cut.face === "west";
  const pumpGeo = useMemo(() => {
    const gs: THREE.BufferGeometry[] = [];
    for (const x of [60, 220, 420, 700]) {
      gs.push(boxB(x - 5, x + 5, 0, 6, 200, 212));
    }
    return merge(gs);
  }, []);
  const pipeGeo = useMemo(() => {
    const gs: THREE.BufferGeometry[] = [];
    for (const x of [60, 220, 420, 700]) {
      gs.push(boxB(x - 1, x + 1, 3, T.depth + 6, 236, 238.5));
      gs.push(boxB(x - 1, x + 1, T.depth + 4, T.depth + 6, 206, 238.5));
      gs.push(boxB(x - 1, x + 1, 5, 7, 206, 238.5));
    }
    return merge(gs);
  }, []);
  const timberGeo = useMemo(() => {
    const gs: THREE.BufferGeometry[] = [];
    for (let i = 0; i < 120; i++) {
      const x = T.x0 + 30 + rand(i + 1200) * 800, z = T.z0 + 25 + rand(i + 1300) * 100;
      gs.push(boxB(x - 0.6, x + 0.6, 0, 6 + rand(i) * 4, z - 0.6, z + 0.6));
    }
    return merge(gs);
  }, []);
  const water = 0.5 + 0.5 * Math.sin(frame * 0.4);
  return (
    <group>
      {showPit ? <mesh geometry={pit} material={soilWall} /> : null}
      {showPit && floor ? <mesh geometry={floor} material={floorM} /> : null}
      <instancedMesh ref={wallRef} args={[undefined, undefined, T.n]} material={pileM} frustumCulled={false}>
        <cylinderGeometry args={[T.pileD / 2, T.pileD / 2, 1, 14]} />
      </instancedMesh>
      {showPit && pumps > 0.02 && depth > 5 ? (
        <group position={[0, -depth, 0]} scale={[1, 1, 1]}>
          <mesh geometry={pumpGeo} material={pumpM}><Ol /></mesh>
          <mesh geometry={pipeGeo} material={pipeM} />
          {[60, 220, 420, 700].map((x) => (
            <mesh key={x} position={[x, T.depth + 5, 246]} material={glow("#7fc8ff", 0.35 + 0.4 * water)}>
              <boxGeometry args={[3, 2, 12]} />
            </mesh>
          ))}
        </group>
      ) : null}
      {showPit && timber > 0.02 && depth > 5 ? (
        <mesh geometry={timberGeo} material={woodM} position={[0, -depth + pull * 30, 0]} visible={pull < 0.98} />
      ) : null}
    </group>
  );
};

// ---------- Small props ----------

/** A drilling rig: tracked base, mast, an auger `depth` ft into the ground; `frame` spins the auger. */
export const DrillRig: React.FC<{ position: V3; heading?: number; depth?: number; frame?: number; mast?: number }> = ({ position, heading = 0, depth = 0, frame = 0, mast = 70 }) => {
  const body = useMat("#e3a52a");
  const dark = useMat("#2b2e34");
  const steel = useMat("#8c949c");
  const flight = useMemo(() => {
    const gs: THREE.BufferGeometry[] = [];
    for (let i = 0; i < 24; i++) {
      const g = new THREE.BoxGeometry(3.6, 0.5, 0.8);
      g.rotateY((i * Math.PI) / 4);
      g.translate(0, -i * 1.5, 0);
      gs.push(g);
    }
    return merge(gs);
  }, []);
  return (
    <group position={position} rotation={[0, heading, 0]}>
      <mesh position={[0, 2, 0]} material={dark}><boxGeometry args={[18, 4, 12]} /><Ol /></mesh>
      <mesh position={[-2, 8, 0]} material={body}><boxGeometry args={[12, 8, 9]} /><Ol /></mesh>
      <mesh position={[6, mast / 2 + 4, 0]} material={body}><boxGeometry args={[2.4, mast, 2.4]} /><Ol /></mesh>
      <mesh position={[8.4, mast / 2 - depth / 2 + 4, 0]} material={steel}>
        <cylinderGeometry args={[0.7, 0.7, mast + depth - 4, 8]} />
      </mesh>
      <mesh geometry={flight} material={steel} position={[8.4, 10 - depth + 30, 0]} rotation={[0, frame * 0.5, 0]} />
    </group>
  );
};

/** A faceless worker figure (hard hat, vest), about 5.8 ft tall. */
export const Worker: React.FC<{ position: V3; heading?: number; vest?: string }> = ({ position, heading = 0, vest = "#f07f1a" }) => {
  const body = useMat("#3c4656");
  const v = useMat(vest);
  const head = useMat("#a7b0bb");
  const hat = useMat("#f2d23c");
  return (
    <group position={position} rotation={[0, heading, 0]}>
      <mesh position={[0, 1.4, 0]} material={body}><boxGeometry args={[1.2, 2.8, 0.8]} /></mesh>
      <mesh position={[0, 3.6, 0]} material={v}><boxGeometry args={[1.5, 1.8, 0.95]} /><Ol t={1} /></mesh>
      <mesh position={[0, 5.0, 0]} material={head}><sphereGeometry args={[0.5, 10, 8]} /></mesh>
      <mesh position={[0, 5.35, 0]} material={hat}><sphereGeometry args={[0.62, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2]} /></mesh>
    </group>
  );
};

/** Survey tripod with a level on top; `laser` draws a red beam of that length along local +x. */
export const SurveyLevel: React.FC<{ position: V3; heading?: number; laser?: number }> = ({ position, heading = 0, laser = 0 }) => {
  const leg = useMat("#d8b04a");
  const inst = useMat("#e8e6df");
  const legs = useMemo(() => merge([0, 1, 2].map((i) => beam([Math.cos((i * 2 * Math.PI) / 3) * 1.6, 0, Math.sin((i * 2 * Math.PI) / 3) * 1.6], [0, 4.6, 0], 0.18))), []);
  return (
    <group position={position} rotation={[0, heading, 0]}>
      <mesh geometry={legs} material={leg} />
      <mesh position={[0, 5.0, 0]} material={inst}><boxGeometry args={[1.2, 0.7, 0.6]} /><Ol t={1} /></mesh>
      <mesh position={[0.75, 5.05, 0]} rotation={[0, 0, Math.PI / 2]} material={inst}><cylinderGeometry args={[0.22, 0.26, 0.5, 8]} /></mesh>
      {laser > 0.1 ? (
        <mesh position={[1 + laser / 2, 5.05, 0]} material={glow("#ff2a2a", 0.9)}>
          <boxGeometry args={[laser, 0.12, 0.12]} />
        </mesh>
      ) : null}
    </group>
  );
};

/** A basement corner (floor + north and west walls, 12 ft tall) with crack gauges popping on (count 0..103). */
export const Basement: React.FC<{ position?: V3; count?: number; length?: number }> = ({ position = [0, 0, 0], count = 0, length = 70 }) => {
  const wallM = useMat("#b9b3a6");
  const floorM = useMat("#9d978a");
  const plate = useMat("#f4f1e8");
  const H = 12, T = 2;
  const spots = useMemo(() => {
    const a: { p: V3; r: number }[] = [];
    for (let i = 0; i < 103; i++) {
      const onNorth = i % 2 === 0;
      const t = (Math.floor(i / 2) + 0.5) / 52;
      const along = 4 + t * (length - 8) + (rand(i + 40) - 0.5) * 1.2;
      const y = 2 + rand(i + 70) * 8.5;
      a.push({ p: onNorth ? [along, y, T + 0.35] : [T + 0.35, y, along], r: onNorth ? 0 : Math.PI / 2 });
    }
    return a;
  }, [length]);
  return (
    <group position={position}>
      <mesh position={[length / 2, -0.5, length / 2]} material={floorM}><boxGeometry args={[length, 1, length]} /></mesh>
      <mesh position={[length / 2, H / 2, T / 2]} material={wallM}><boxGeometry args={[length, H, T]} /><Ol /></mesh>
      <mesh position={[T / 2, H / 2, length / 2]} material={wallM}><boxGeometry args={[T, H, length]} /><Ol /></mesh>
      {/* hairline cracks the gauges straddle */}
      {spots.slice(0, Math.ceil(count)).map((s, i) => {
        const pop = i === Math.ceil(count) - 1 ? clamp01(count - i) : 1;
        const sc = pop < 1 ? pop * (1.25 - 0.25 * pop) : 1;
        return (
          <group key={i} position={s.p} rotation={[0, s.r, 0]} scale={sc}>
            <mesh material={plate}><boxGeometry args={[1.2, 0.8, 0.12]} /></mesh>
            <mesh position={[0, 0, 0.08]} material={glow("#c0392b")}><boxGeometry args={[0.06, 0.7, 0.02]} /></mesh>
            <mesh position={[0, 0, 0.08]} material={glow("#c0392b")}><boxGeometry args={[1.1, 0.06, 0.02]} /></mesh>
            <mesh position={[0.2, 0, 0.0]} rotation={[0, 0, 1.2]} material={glow("#2a2a2a")}><boxGeometry args={[0.04, 2.2, 0.16]} /></mesh>
          </group>
        );
      })}
    </group>
  );
};

/** 32 motion sensors on 10 floors (put it inside <Tower opacity={0.35}>). `n` = how many shown; `frame` pulses them. */
export const SENSOR_FLOORS = [2, 8, 14, 20, 26, 32, 38, 44, 50, 56];
export const Sensors: React.FC<{ n?: number; frame?: number }> = ({ n = 32, frame = 0 }) => {
  const pts = useMemo(() => {
    const a: V3[] = [];
    SENSOR_FLOORS.forEach((f, k) => {
      const per = k < 2 ? 4 : 3;
      for (let i = 0; i < per; i++) {
        const ang = (i / per) * Math.PI * 2 + k * 0.7;
        a.push([Math.cos(ang) * 32, f * TOWER.floorH + 4, Math.sin(ang) * 40]);
      }
    });
    return a;
  }, []);
  return (
    <group>
      {pts.slice(0, Math.ceil(n)).map((p, i) => {
        const pulse = 0.6 + 0.4 * Math.sin(frame * 0.25 + i);
        return (
          <group key={i} position={p}>
            <mesh material={glow("#3cff8a")}><sphereGeometry args={[3.2, 12, 8]} /></mesh>
            <mesh material={glow("#3cff8a", 0.25 * pulse)}><sphereGeometry args={[7, 12, 8]} /></mesh>
          </group>
        );
      })}
      {SENSOR_FLOORS.map((f) => (
        <mesh key={f} position={[0, f * TOWER.floorH, 0]} material={glow("#3cff8a", 0.18)}>
          <boxGeometry args={[92, 0.6, 116]} />
        </mesh>
      ))}
    </group>
  );
};

/** One floor of an apartment, cut open on the south (+z) side: a calm living room and thick concrete core walls. Floor at y = 0. */
export const FloorInterior: React.FC<{ position?: V3; lamp?: number; ceiling?: number }> = ({ position = [0, 0, 0], lamp = 1, ceiling = 0 }) => {
  const slab = useMat("#cfc8b8");
  const core = useMat("#a9a397");
  const floorM = useMat("#b88a5c");
  const rug = useMat("#5f7f8f");
  const sofa = useMat("#46556a");
  const wood = useMat("#7a5634");
  const plant = useMat("#4f8a4a");
  const glassM = useMat("#9fc3d8", 0.35);
  const ceilM = useMat("#cfc8b8", ceiling);
  const mull = useMat("#5e6a76");
  const W = 96, D = 120, H = 10;
  return (
    <group position={position}>
      <mesh position={[0, -0.6, 0]} material={slab}><boxGeometry args={[W, 1.2, D]} /><Ol /></mesh>
      <mesh position={[0, 0.15, 0]} material={floorM}><boxGeometry args={[W - 4, 0.3, D - 4]} /></mesh>
      {/* ceiling slab (0..1 opacity; off by default so the room reads from above) */}
      {ceiling > 0.02 ? <mesh position={[0, H + 0.6, -10]} material={ceilM}><boxGeometry args={[W, 1.2, D - 20]} /></mesh> : null}
      {/* thick core walls (elevators, stairs) */}
      {[
        [0, -18, 30, 3],
        [0, 18, 30, 3],
        [-15, 0, 3, 39],
        [15, 0, 3, 39],
      ].map(([x, z, w, d], i) => (
        <mesh key={i} position={[x, H / 2 + 0.3, z]} material={core}><boxGeometry args={[w, H, d]} /><Ol /></mesh>
      ))}
      {/* glass walls on the far sides, with mullions */}
      <mesh position={[0, H / 2 + 0.3, -D / 2 + 1]} material={glassM}><boxGeometry args={[W - 2, H, 0.4]} /></mesh>
      <mesh position={[-W / 2 + 1, H / 2 + 0.3, 0]} material={glassM}><boxGeometry args={[0.4, H, D - 2]} /></mesh>
      {Array.from({ length: 13 }, (_, i) => (
        <mesh key={i} position={[-W / 2 + 1 + i * 7.8, H / 2 + 0.3, -D / 2 + 1.4]} material={mull}><boxGeometry args={[0.4, H, 0.4]} /></mesh>
      ))}
      {/* living room in the southwest quarter */}
      <group position={[-28, 0.3, 30]}>
        <mesh position={[0, 0.1, 0]} material={rug}><boxGeometry args={[18, 0.2, 13]} /></mesh>
        <mesh position={[0, 1.2, -6]} material={sofa}><boxGeometry args={[14, 2.2, 3.4]} /><Ol t={1} /></mesh>
        <mesh position={[0, 2.6, -7.4]} material={sofa}><boxGeometry args={[14, 2.4, 1]} /></mesh>
        <mesh position={[-8, 1.2, -1]} material={sofa}><boxGeometry args={[3.4, 2.2, 8]} /><Ol t={1} /></mesh>
        <mesh position={[0, 0.9, 0]} material={wood}><boxGeometry args={[6, 1.4, 3.2]} /><Ol t={1} /></mesh>
        <mesh position={[7.5, 2.8, -6.5]} material={wood}><cylinderGeometry args={[0.15, 0.15, 5.6, 6]} /></mesh>
        <mesh position={[7.5, 5.8, -6.5]} material={glow("#ffe2a6", lamp)}><cylinderGeometry args={[0.9, 1.3, 1.4, 10]} /></mesh>
        <mesh position={[10, 1.2, 2]} material={wood}><cylinderGeometry args={[1.2, 0.9, 2.2, 8]} /></mesh>
        <mesh position={[10, 3.6, 2]} material={plant}><sphereGeometry args={[2, 8, 6]} /></mesh>
        <mesh position={[18, 1.4, -2]} material={wood}><boxGeometry args={[6, 0.4, 4]} /></mesh>
      </group>
    </group>
  );
};
