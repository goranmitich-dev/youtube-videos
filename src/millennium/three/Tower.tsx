import { Outlines } from "@react-three/drei";
import React, { createContext, useContext, useMemo } from "react";
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { rand, toonGradient } from "../../gimli/three/toon";
import { Scene3D, toScreen, type CameraSpec } from "../../gimli/three/World";
import { camAt, orbit } from "../../molasses/three/Waterfront";
import { colors } from "../theme";

/*
 * Millennium Tower, San Francisco, low-poly toon. UNITS ARE FEET (1 scene unit = 1 ft), true scale:
 * tower, soil layers and piles all measure against each other.
 * Axes: +x = east, -z = north (Mission Street runs along x on the north side, z < -85),
 * Fremont Street runs along z on the west side (x < -75). Street level y = 0; depths are negative y.
 * The tower's footprint is centered on the origin; its northwest corner is (-48, 0, -60).
 * The transit center dig is south of the tower (z > 91).
 */

export type V3 = [number, number, number];
export type { CameraSpec };
export { camAt, orbit, toScreen };
export type Mood = "dusk" | "day" | "night" | "underground";

export const OUT = "#14161c";

// ---------- Dimensions (feet) ----------

export const TOWER = { x0: -48, x1: 48, z0: -60, z1: 60, chamfer: 14, floors: 58, floorH: 9.8, roof: 605, top: 645, notch: 3 };
/** The 10-ft concrete mat under the tower. */
export const MAT = { x0: -55, x1: 55, z0: -66, z1: 66, top: -1.5, bottom: -11.5 };
/** Soil layers, depth in feet below street level [top, bottom]. */
export const SOIL = { fill: [0, 20], bayMud: [20, 40], sand: [40, 90], clay: [90, 220], rock: [220, 360] } as const;
export type Layer = keyof typeof SOIL;
export const LAYERS: Layer[] = ["fill", "bayMud", "sand", "clay", "rock"];
export const MIDRISE = { x0: 68, x1: 150, z0: -70, z1: -5, h: 138 };
export const ATRIUM = { x0: 49, x1: 67.5, z0: -58, z1: -20, h: 28 };
export const STREET = { missionZ: [-155, -85] as [number, number], fremontX: [-145, -75] as [number, number], sidewalk: 15 };
/** Transit center dig: open pit south of the tower; its north wall is the row of 181 big piles at z = wallZ. */
export const TRANSIT = { x0: -60, x1: 1207, z0: 91.5, z1: 240, depth: 60, wallZ: 95, pileD: 7, n: 181 };

// ---------- Mood ----------

type MoodSpec = { sky: string; fog: string; fogRange: [number, number]; sun: { position: V3; color: string; intensity: number }; k: number; tint: string; windows: number };
const MOODS: Record<Mood, MoodSpec> = {
  dusk: {
    sky: "linear-gradient(180deg, #17203f 0%, #33416c 34%, #8a6475 60%, #e09464 84%, #f3c68a 100%)",
    fog: "#7d7186",
    fogRange: [2600, 15000],
    sun: { position: [-3000, 900, 1600], color: "#ffd2a8", intensity: 2.0 },
    k: 0.85,
    tint: "#e4dce2",
    windows: 0.3,
  },
  day: {
    sky: "linear-gradient(180deg, #4f86bf 0%, #8fb6d8 48%, #dbe6ea 100%)",
    fog: "#cfdde6",
    fogRange: [3500, 18000],
    sun: { position: [-2000, 3000, 2500], color: "#fff4e0", intensity: 2.5 },
    k: 1,
    tint: "#ffffff",
    windows: 0,
  },
  night: {
    sky: "linear-gradient(180deg, #03050c 0%, #070d1e 45%, #111c38 78%, #1b2848 100%)",
    fog: "#0b1226",
    fogRange: [2200, 13000],
    sun: { position: [-1500, 3000, 2500], color: "#9fb4e0", intensity: 0.7 },
    k: 0.45,
    tint: "#7d90c0",
    windows: 1,
  },
  underground: {
    sky: "radial-gradient(ellipse at 50% 28%, #1d2744 0%, #0c1223 62%, #05070f 100%)",
    fog: "#0c1223",
    fogRange: [6000, 30000],
    sun: { position: [900, 1600, 2400], color: "#fff4e6", intensity: 2.3 },
    k: 0.95,
    tint: "#ffffff",
    windows: 0.3,
  },
};
export const moodOf = (m: Mood) => MOODS[m];

export const MoodCtx = createContext<Mood>("day");
export const useMood = () => useContext(MoodCtx);
const matCache = new Map<string, THREE.Material>();

/** Toon material, darkened and tinted for the scene's mood; opacity < 1 makes a see-through ghost. */
export const useMat = (color: string, opacity = 1, neutral = false) => {
  const sceneMood = useContext(MoodCtx);
  const mood: Mood = neutral ? "underground" : sceneMood;
  const o = Math.round(Math.max(0, Math.min(1, opacity)) * 50) / 50;
  const key = `${mood}|${color}|${o}`;
  let m = matCache.get(key);
  if (!m) {
    const M = MOODS[mood];
    const c = new THREE.Color(color).multiplyScalar(M.k).multiply(new THREE.Color(M.tint));
    m = new THREE.MeshToonMaterial({ color: c, gradientMap: toonGradient(), transparent: o < 1, opacity: o, depthWrite: o >= 1 });
    matCache.set(key, m);
  }
  return m;
};

/** Unlit material for lights, glows and overlays: never darkened, never fogged. */
const glowCache = new Map<string, THREE.MeshBasicMaterial>();
export const glow = (color: string, opacity = 1) => {
  const o = Math.round(Math.max(0, Math.min(1, opacity)) * 50) / 50;
  const key = `${color}|${o}`;
  let m = glowCache.get(key);
  if (!m) {
    m = new THREE.MeshBasicMaterial({ color, fog: false, transparent: o < 1, opacity: o, depthWrite: o >= 1, side: THREE.DoubleSide });
    glowCache.set(key, m);
  }
  return m;
};

/** Ink outline in pixels; the polygon offset keeps it from tying with the surface it wraps. */
export const Ol: React.FC<{ t?: number; opacity?: number }> = ({ t = 1.4, opacity = 1 }) =>
  opacity < 0.99 ? null : <Outlines thickness={t} color={OUT} polygonOffset polygonOffsetFactor={4} transparent={opacity < 1} opacity={opacity} />;

// ---------- Geometry helpers ----------

const UP = new THREE.Vector3(0, 1, 0);
export const beam = (a: V3, b: V3, w: number, h = w) => {
  const va = new THREE.Vector3(...a);
  const vb = new THREE.Vector3(...b);
  const d = vb.clone().sub(va);
  const len = d.length();
  const g = new THREE.BoxGeometry(w, len, h);
  const q = new THREE.Quaternion().setFromUnitVectors(UP, d.normalize());
  g.applyMatrix4(new THREE.Matrix4().compose(va.add(vb).multiplyScalar(0.5), q, new THREE.Vector3(1, 1, 1)));
  return g;
};
export const boxAt = (c: V3, s: V3) => {
  const g = new THREE.BoxGeometry(...s);
  g.translate(...c);
  return g;
};
/** Box from corner bounds. */
export const boxB = (x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) => boxAt([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], [x1 - x0, y1 - y0, z1 - z0]);
export const merge = (gs: THREE.BufferGeometry[]) => {
  if (!gs.length) return new THREE.BufferGeometry();
  const out = mergeGeometries(gs.map((g) => (g.index ? g.toNonIndexed() : g)), false);
  gs.forEach((g) => g.dispose());
  return out!;
};

/** World-space UVs for vertical faces (u along the face, v up), so a window texture tiles at a fixed size. Tops get uv (0,0). */
export const worldUV = (g0: THREE.BufferGeometry, tileW: number, tileH: number) => {
  const g = g0.index ? g0.toNonIndexed() : g0;
  const p = g.attributes.position;
  const uv = new Float32Array(p.count * 2);
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3();
  for (let i = 0; i < p.count; i += 3) {
    a.fromBufferAttribute(p, i);
    b.fromBufferAttribute(p, i + 1);
    c.fromBufferAttribute(p, i + 2);
    n.subVectors(b, a).cross(c.clone().sub(a)).normalize();
    for (let j = 0; j < 3; j++) {
      const v = j === 0 ? a : j === 1 ? b : c;
      if (Math.abs(n.y) > 0.6) {
        uv[(i + j) * 2] = 0.01;
        uv[(i + j) * 2 + 1] = 0.01;
      } else {
        const tx = n.z, tz = -n.x;
        const tl = Math.hypot(tx, tz) || 1;
        uv[(i + j) * 2] = (v.x * tx + v.z * tz) / tl / tileW;
        uv[(i + j) * 2 + 1] = v.y / tileH;
      }
    }
  }
  g.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
  g.computeVertexNormals();
  return g;
};

// ---------- Window textures (8 windows × 8 floors per tile, pure data, deterministic) ----------

const texCache = new Map<string, THREE.DataTexture>();
const makeTex = (kind: "glass" | "lit" | "facade" | "facadeLit") => {
  let t = texCache.get(kind);
  if (t) return t;
  const S = 128, cell = 16;
  const d = new Uint8Array(S * S * 4);
  for (let y = 0; y < S; y++)
    for (let x = 0; x < S; x++) {
      const cx = Math.floor(x / cell), cy = Math.floor(y / cell);
      const lx = x % cell, ly = y % cell;
      const frame = kind === "glass" || kind === "lit" ? ly < 2 || lx < 1 : ly < 5 || lx < 4;
      const seed = cx * 31 + cy * 7 + 3;
      const on = rand(seed) < (kind === "lit" ? 0.4 : 0.3);
      const warm = 0.75 + 0.25 * rand(seed + 99);
      let r = 255, gg = 255, bb = 255;
      if (kind === "glass") {
        const v = frame ? 150 : 235 + Math.floor(20 * rand(seed + 5));
        r = v; gg = v; bb = Math.min(255, v + 6);
      } else if (kind === "facade") {
        if (!frame) { r = 150; gg = 162; bb = 176; }
      } else {
        // emissive: black frames, some cells lit warm
        if (frame || !on) { r = 0; gg = 0; bb = 0; }
        else { r = Math.floor(255 * warm); gg = Math.floor(220 * warm); bb = Math.floor(150 * warm); }
      }
      const i = (y * S + x) * 4;
      d[i] = r; d[i + 1] = gg; d[i + 2] = bb; d[i + 3] = 255;
    }
  t = new THREE.DataTexture(d, S, S, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.anisotropy = 8;
  t.colorSpace = THREE.SRGBColorSpace;
  t.needsUpdate = true;
  texCache.set(kind, t);
  return t;
};

/** A window-textured toon material (tower glass or building facade), lit windows by an emissive map. */
const useWindowMat = (color: string, kind: "glass" | "facade", lit: number, opacity = 1, litTop?: number) => {
  const byFloor = litTop !== undefined;
  const mood = useContext(MoodCtx);
  const m = useMemo(() => {
    const M = MOODS[mood];
    const c = new THREE.Color(color).multiplyScalar(M.k).multiply(new THREE.Color(M.tint));
    const mat = new THREE.MeshToonMaterial({
      color: c,
      gradientMap: toonGradient(),
      map: makeTex(kind),
      emissiveMap: makeTex(kind === "glass" ? "lit" : "facadeLit"),
      emissive: new THREE.Color(colors.glassLit),
      emissiveIntensity: 0,
      transparent: opacity < 1,
      opacity,
      depthWrite: opacity >= 1,
    });
    if (byFloor) {
      // windows are lit only below uLitTop (ft), so the lights can climb the tower
      const u = { value: 0 };
      mat.userData.uLitTop = u;
      mat.customProgramCacheKey = () => "litTop";
      mat.onBeforeCompile = (sh) => {
        sh.uniforms.uLitTop = u;
        sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying float vFeet;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvFeet = position.y;");
        sh.fragmentShader = sh.fragmentShader
          .replace("#include <common>", "#include <common>\nvarying float vFeet;\nuniform float uLitTop;")
          .replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\ntotalEmissiveRadiance *= step(vFeet, uLitTop);");
      };
    }
    return mat;
  }, [mood, color, kind, opacity, byFloor]);
  m.emissiveIntensity = lit;
  if (byFloor) m.userData.uLitTop.value = litTop;
  return m;
};

// ---------- Cut (cutaway) context ----------

export type Face = "south" | "north" | "east" | "west";
/** A cutaway: everything on the camera's side of the face (the `face` side, beyond `at`) is removed from the ground. */
export type Cut = { face: Face; at: number };
export const CutCtx = createContext<Cut | null>(null);
export const useCut = () => useContext(CutCtx);

const ROT: Record<Face, number> = { south: 0, east: Math.PI / 2, north: Math.PI, west: -Math.PI / 2 };
export const faceRot = (f: Face) => ROT[f];
/** Cutaway-local (x along the face, y, z toward the camera) to world. */
export const cutToWorld = (face: Face, p: V3): V3 => {
  const a = ROT[face];
  const [x, y, z] = p;
  return [x * Math.cos(a) + z * Math.sin(a), y, -x * Math.sin(a) + z * Math.cos(a)];
};
export const worldToCut = (face: Face, p: V3): V3 => {
  const a = -ROT[face];
  const [x, y, z] = p;
  return [x * Math.cos(a) + z * Math.sin(a), y, -x * Math.sin(a) + z * Math.cos(a)];
};
/** The world coordinate value `at` of a face is: z for south/north, x for east/west. Local z of the face plane: */
export const faceLocalZ = (c: Cut) => (c.face === "south" || c.face === "east" ? c.at : -c.at);

/** Clamp an axis-aligned box [x0,x1]×[z0,z1] to the kept side of a cut (pulled back `pad` ft). Null if nothing remains. */
export const clampToCut = (cut: Cut | null, b: { x0: number; x1: number; z0: number; z1: number }, pad = 0.3) => {
  if (!cut) return b;
  const r = { ...b };
  if (cut.face === "south") r.z1 = Math.min(r.z1, cut.at - pad);
  if (cut.face === "north") r.z0 = Math.max(r.z0, cut.at + pad);
  if (cut.face === "east") r.x1 = Math.min(r.x1, cut.at - pad);
  if (cut.face === "west") r.x0 = Math.max(r.x0, cut.at + pad);
  return r.x1 - r.x0 > 0.01 && r.z1 - r.z0 > 0.01 ? r : null;
};
const kept = (cut: Cut | null, x: number, z: number) => {
  if (!cut) return true;
  if (cut.face === "south") return z < cut.at;
  if (cut.face === "north") return z > cut.at;
  if (cut.face === "east") return x < cut.at;
  return x > cut.at;
};

// ---------- The tower ----------

type Pt = [number, number];
/** Chamfered-rectangle footprint (x, z), clipped to x in [xa, xb]. */
const footprint = (xa: number, xb: number, grow = 0): Pt[] => {
  const { x0, x1, z0, z1, chamfer: c } = TOWER;
  const X0 = x0 - grow, X1 = x1 + grow, Z0 = z0 - grow, Z1 = z1 + grow;
  const full: Pt[] = [[X0 + c, Z0], [X1 - c, Z0], [X1, Z0 + c], [X1, Z1 - c], [X1 - c, Z1], [X0 + c, Z1], [X0, Z1 - c], [X0, Z0 + c]];
  // clip polygon to xa <= x <= xb (Sutherland-Hodgman, two planes)
  const clip = (poly: Pt[], keep: (p: Pt) => boolean, xc: number) => {
    const out: Pt[] = [];
    for (let i = 0; i < poly.length; i++) {
      const a = poly[i], b = poly[(i + 1) % poly.length];
      const ka = keep(a), kb = keep(b);
      if (ka) out.push(a);
      if (ka !== kb) {
        const t = (xc - a[0]) / (b[0] - a[0]);
        out.push([xc, a[1] + t * (b[1] - a[1])]);
      }
    }
    return out;
  };
  let p = clip(full, (q) => q[0] >= xa, xa);
  p = clip(p, (q) => q[0] <= xb, xb);
  return p;
};

/** A prism over a footprint from y = 0 to topY(x, z). Flat faces, world UVs. */
const prism = (pts: Pt[], topY: (x: number, z: number) => number, tileW: number, tileH: number) => {
  const shape = new THREE.Shape(pts.map(([x, z]) => new THREE.Vector2(x, -z)));
  const g = new THREE.ExtrudeGeometry(shape, { depth: 1, bevelEnabled: false, steps: 1 });
  g.rotateX(-Math.PI / 2);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    if (p.getY(i) > 0.5) p.setY(i, topY(p.getX(i), p.getZ(i)));
  }
  p.needsUpdate = true;
  return worldUV(g, tileW, tileH);
};

/** The crystal-cut crown: the west half rises to 645 ft at its north edge, the east half falls to 575 ft. */
const westTop = (z: number) => 605 + 40 * ((TOWER.z1 - z) / (TOWER.z1 - TOWER.z0));
const eastTop = (z: number) => 575 + 30 * ((z - TOWER.z0) / (TOWER.z1 - TOWER.z0));

export type TowerProps = {
  /** Lean in degrees, about the base's northwest edge (draw it exaggerated, e.g. 3–6°, and label TILT EXAGGERATED). */
  tilt?: number;
  /** Feet the whole tower is lowered into the ground (negative = risen). */
  sink?: number;
  /** 0..58 floors built (time-lapse; fractional ok). The crown appears at 58. */
  floors?: number;
  /** 0..1 lit windows (night / dusk). */
  lit?: number;
  /** Only the windows below this height (ft) are lit, floor by floor. Default: all. */
  litTop?: number;
  /** 0..1 opacity: < 1 makes a see-through ghost (for sensors or piles inside). */
  opacity?: number;
  /** Wireframe computer-model look (cyan lines, faint faces). */
  wire?: boolean;
  /** Roof sway in feet (earthquake; the tower shears, base fixed). */
  sway?: number;
  /** Tower crane on top while building (default on when floors < 58). */
  crane?: boolean;
  /** Lean direction (radians, 0 = west, positive toward north). Default: 14 W : 6 N, as the surveys. */
  leanDir?: number;
  children?: React.ReactNode;
};

/** Where the tower's lean pivots (northwest base corner) and its axis, for labels and plumb lines. */
export const towerFrame = (tilt = 0, sink = 0, leanDir = Math.atan2(6, 14)) => {
  const d = new THREE.Vector3(-Math.cos(leanDir), 0, -Math.sin(leanDir));
  const axis = new THREE.Vector3().crossVectors(UP, d).normalize();
  const pivot = new THREE.Vector3(TOWER.x0, 0, TOWER.z0);
  const q = new THREE.Quaternion().setFromAxisAngle(axis, (tilt * Math.PI) / 180);
  const m = new THREE.Matrix4()
    .makeTranslation(0, -sink, 0)
    .multiply(new THREE.Matrix4().makeTranslation(pivot.x, pivot.y, pivot.z))
    .multiply(new THREE.Matrix4().makeRotationFromQuaternion(q))
    .multiply(new THREE.Matrix4().makeTranslation(-pivot.x, -pivot.y, -pivot.z));
  /** A point on the (upright) tower moved by the lean and sink. */
  const at = (p: V3): V3 => {
    const v = new THREE.Vector3(...p).applyMatrix4(m);
    return [v.x, v.y, v.z];
  };
  return { matrix: m, at, pivot: [pivot.x, -sink, pivot.z] as V3 };
};

export const Tower: React.FC<TowerProps> = ({ tilt = 0, sink = 0, floors = 58, lit, litTop, opacity = 1, wire = false, sway = 0, crane, leanDir, children }) => {
  const mood = useMood();
  const litV = lit ?? MOODS[mood].windows;
  const buildH = floors >= 58 ? 10000 : Math.max(0.5, floors * TOWER.floorH);
  const key = floors >= 58 ? 58 : Math.round(floors * 4) / 4;
  const geo = useMemo(() => {
    const n = TOWER.notch;
    const w = prism(footprint(-1000, -n), (x, z) => Math.min(buildH, westTop(z)), 44, TOWER.floorH * 8);
    const e = prism(footprint(n, 1000), (x, z) => Math.min(buildH, eastTop(z)), 44, TOWER.floorH * 8);
    return { w, e };
  }, [key]); // eslint-disable-line react-hooks/exhaustive-deps
  const notchGeo = useMemo(() => {
    const top = Math.min(buildH, 585);
    return boxB(-TOWER.notch - 0.5, TOWER.notch + 0.5, 0, top, TOWER.z0 + 2.5, TOWER.z1 - 2.5);
  }, [key]); // eslint-disable-line react-hooks/exhaustive-deps
  const glass = useWindowMat(colors.glass, "glass", litV * (wire ? 0 : 1), wire ? 0.12 : opacity, litTop === undefined ? undefined : Math.floor(litTop / TOWER.floorH) * TOWER.floorH);
  const notchM = useMat("#c9d6df", wire ? 0.1 : opacity);
  const lobby = useMat(colors.glassDark, opacity);
  const lobbyGeo = useMemo(() => prism(footprint(-1000, 1000, 0.6), () => 18, 80, 80), []);
  const edges = useMemo(() => {
    if (!wire) return null;
    const gs = [new THREE.EdgesGeometry(geo.w, 20), new THREE.EdgesGeometry(geo.e, 20)];
    // floor rings every 2 floors
    const pts: number[] = [];
    const ring = footprint(-1000, 1000);
    for (let k = 2; k < 58; k += 2) {
      const y = k * TOWER.floorH;
      for (let i = 0; i < ring.length; i++) {
        const a = ring[i], b = ring[(i + 1) % ring.length];
        pts.push(a[0], y, a[1], b[0], y, b[1]);
      }
    }
    const rings = new THREE.BufferGeometry();
    rings.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
    return [...gs, rings];
  }, [wire, geo]);
  const { matrix } = useMemo(() => towerFrame(tilt, sink, leanDir), [tilt, sink, leanDir]);
  const shear = useMemo(() => new THREE.Matrix4().makeShear(0, 0, sway / TOWER.roof, 0, 0, 0), [sway]);
  const showCrane = crane ?? floors < 58;
  return (
    <group matrixAutoUpdate={false} matrix={matrix}>
      <group matrixAutoUpdate={false} matrix={shear}>
        <mesh geometry={geo.w} material={glass}>{wire ? null : <Ol opacity={opacity} />}</mesh>
        <mesh geometry={geo.e} material={glass}>{wire ? null : <Ol opacity={opacity} />}</mesh>
        <mesh geometry={notchGeo} material={notchM} />
        {/* lobby: darker glass band at the base, set back under a canopy line */}
        {opacity > 0.5 && !wire ? (
          <mesh material={lobby}>
            <primitive object={lobbyGeo} attach="geometry" />
          </mesh>
        ) : null}
        {edges
          ? edges.map((g, i) => (
              <lineSegments key={i} geometry={g}>
                <lineBasicMaterial color="#5fe3ff" transparent opacity={i < 2 ? 1 : 0.55} fog={false} />
              </lineSegments>
            ))
          : null}
        {showCrane ? <TowerCrane y={Math.min(buildH, 600)} /> : null}
        {children}
      </group>
    </group>
  );
};

/** A tower crane standing beside the building, its jib just above the current top. */
const TowerCrane: React.FC<{ y: number }> = ({ y }) => {
  const m = useMat("#e0a42c");
  const geo = useMemo(() => {
    const H = y + 50;
    const gs = [boxB(56, 62, 0, H, -3, 3), boxB(-60, 150, H, H + 5, -2.5, 2.5), boxB(-60, -40, H - 8, H, -4, 4), boxB(57, 61, H + 5, H + 25, -2, 2)];
    gs.push(beam([59, H + 25, 0], [148, H + 5, 0], 0.7), beam([59, H + 25, 0], [-58, H + 5, 0], 0.7));
    return merge(gs);
  }, [y]);
  return <mesh geometry={geo} material={m} />;
};

// ---------- Neighbors ----------

/** The 12-story mid-rise on the northeast, with the two-story glass atrium between it and the tower. */
export const MidRise: React.FC<{ lit?: number; opacity?: number }> = ({ lit, opacity = 1 }) => {
  const mood = useMood();
  const geo = useMemo(() => worldUV(boxB(MIDRISE.x0, MIDRISE.x1, 0, MIDRISE.h, MIDRISE.z0, MIDRISE.z1), 96, 92), []);
  const roof = useMemo(() => boxB(MIDRISE.x0 + 14, MIDRISE.x0 + 40, MIDRISE.h, MIDRISE.h + 12, MIDRISE.z0 + 14, MIDRISE.z0 + 34), []);
  const m = useWindowMat(colors.midrise, "facade", (lit ?? MOODS[mood].windows) * 0.8, opacity);
  const roofM = useMat("#9b958a", opacity);
  const atr = useMat("#9fc3d8", Math.min(opacity, 0.55));
  const frame = useMat("#5e6a76", opacity);
  const A = ATRIUM;
  return (
    <group>
      <mesh geometry={geo} material={m}><Ol opacity={opacity} /></mesh>
      <mesh geometry={roof} material={roofM} />
      <mesh position={[(A.x0 + A.x1) / 2, A.h / 2, (A.z0 + A.z1) / 2]} material={atr}>
        <boxGeometry args={[A.x1 - A.x0, A.h, A.z1 - A.z0]} />
      </mesh>
      <mesh position={[(A.x0 + A.x1) / 2, A.h + 0.6, (A.z0 + A.z1) / 2]} material={frame}>
        <boxGeometry args={[A.x1 - A.x0 + 0.4, 1.2, A.z1 - A.z0 + 0.4]} />
      </mesh>
    </group>
  );
};

/** A generic tall downtown tower (no real building), optional piles under it and ghost opacity. */
export const NeighborTower: React.FC<{
  x: number;
  z: number;
  w?: number;
  d?: number;
  h?: number;
  color?: string;
  opacity?: number;
  lit?: number;
  /** Pile depth in feet (0 = none). With a cutaway, the front piles show in the soil. */
  pileTo?: number;
  /** 0..1 piles grow down. */
  piles?: number;
  /** 0..1 friction arrows along the piles. */
  friction?: number;
  pileColor?: string;
}> = ({ x, z, w = 90, d = 90, h = 500, color = "#8f9aa5", opacity = 1, lit, pileTo = 0, piles = 1, friction = 0, pileColor = colors.pile }) => {
  const mood = useMood();
  const geo = useMemo(() => {
    const gs = [boxB(-w / 2, w / 2, 0, h * 0.82, -d / 2, d / 2), boxB(-w / 2 + 8, w / 2 - 8, h * 0.82 - 1, h, -d / 2 + 8, d / 2 - 8)];
    return worldUV(merge(gs), 96, 96);
  }, [w, d, h]);
  const win = useWindowMat(color, "facade", (lit ?? MOODS[mood].windows) * 0.8, 1);
  const ghost = useMat("#c9d3dc", opacity, true);
  const m = opacity < 1 ? ghost : win;
  return (
    <group position={[x, 0, z]}>
      <mesh geometry={geo} material={m}><Ol opacity={Math.max(opacity, 0.6)} /></mesh>
      {pileTo > 0 ? <PileGroup w={w} d={d} to={pileTo} grow={piles} friction={friction} color={pileColor} opacity={Math.max(opacity, 0.85)} /> : null}
    </group>
  );
};

/** A small grid of round piles under a footprint, from -12 ft down to `to` ft. */
export const PileGroup: React.FC<{ w: number; d: number; to: number; grow?: number; friction?: number; color?: string; opacity?: number; r?: number }> = ({ w, d, to, grow = 1, friction = 0, color = colors.pile, opacity = 1, r = 2.2 }) => {
  const m = useMat(color, opacity);
  const cap = useMat(colors.concrete, opacity);
  const arrowM = glow("#f2a531", friction);
  const cols = 6, rows = 4;
  const len = Math.max(0.1, (to - 12) * Math.max(0, Math.min(1, grow)));
  const geo = useMemo(() => {
    const gs: THREE.BufferGeometry[] = [];
    for (let i = 0; i < cols; i++)
      for (let j = 0; j < rows; j++) {
        const g = new THREE.CylinderGeometry(r, r, 1, 10);
        g.translate((i / (cols - 1) - 0.5) * (w - 12), -0.5, (j / (rows - 1) - 0.5) * (d - 12));
        gs.push(g);
      }
    return merge(gs);
  }, [w, d, r]);
  const arrows = useMemo(() => {
    const gs: THREE.BufferGeometry[] = [];
    for (let i = 0; i < cols; i++) {
      const px = (i / (cols - 1) - 0.5) * (w - 12);
      for (let k = 1; k <= 3; k++) {
        const y = -12 - ((to - 12) * k) / 4;
        for (const s of [-1, 1]) {
          const c = new THREE.ConeGeometry(3.2, 8, 8);
          c.translate(px + s * (r + 3.5), y + 6, d / 2 - 6 + r + 1.5);
          gs.push(c, boxAt([px + s * (r + 3.5), y - 3, d / 2 - 6 + r + 1.5], [1.6, 12, 1.6]));
        }
      }
    }
    return merge(gs);
  }, [w, d, to, r]);
  return (
    <group>
      <mesh position={[0, -6, 0]} material={cap}>
        <boxGeometry args={[w + 4, 10, d + 4]} />
      </mesh>
      <mesh geometry={geo} material={m} position={[0, -11, 0]} scale={[1, len, 1]} />
      {friction > 0.02 ? <mesh geometry={arrows} material={arrowM} /> : null}
    </group>
  );
};

// ---------- Streets and the city around ----------

type Rect = { x0: number; x1: number; z0: number; z1: number };
const minusRect = (a: Rect, h: Rect | null): Rect[] => {
  if (!h || h.x1 <= a.x0 || h.x0 >= a.x1 || h.z1 <= a.z0 || h.z0 >= a.z1) return [a];
  const out: Rect[] = [];
  if (h.z0 > a.z0) out.push({ ...a, z1: h.z0 });
  if (h.z1 < a.z1) out.push({ ...a, z0: h.z1 });
  const zz0 = Math.max(a.z0, h.z0), zz1 = Math.min(a.z1, h.z1);
  if (h.x0 > a.x0) out.push({ x0: a.x0, x1: h.x0, z0: zz0, z1: zz1 });
  if (h.x1 < a.x1) out.push({ x0: h.x1, x1: a.x1, z0: zz0, z1: zz1 });
  return out;
};
const PIT: Rect = { x0: TRANSIT.x0, x1: TRANSIT.x1, z0: TRANSIT.z0, z1: TRANSIT.z1 };
/** Block grid: streets 70 ft wide, centered on Fremont (x = -110) and Mission (z = -120). */
const PITCH_X = 545, PITCH_Z = 410;
const blockRect = (i: number, j: number): Rect => ({ x0: -110 + 35 + PITCH_X * i, x1: -110 + PITCH_X * (i + 1) - 35, z0: -120 + 35 + PITCH_Z * j, z1: -120 + PITCH_Z * (j + 1) - 35 });
const BAY_X = 2600;

export type StreetsProps = {
  /** Generic downtown buildings around (off by default: about 5x slower). */
  context?: boolean;
  /** 0..1 opacity of the context buildings (ghost them to focus on the tower). */
  contextOpacity?: number;
  /** Leave out context buildings within this many feet of the tower (clear sight lines). */
  clearRadius?: number;
  /** Generic tall neighbor towers (off by default: about 5x slower). */
  towers?: boolean;
  /** The transit center pit is dug (hole in the ground south of the tower). */
  pit?: boolean;
  lit?: number;
};

/** Street level: asphalt, sidewalk blocks, the bay to the east, generic buildings. Cut-aware (cutaway removes the near side). */
export const Streets: React.FC<StreetsProps> = ({ context = true, contextOpacity = 1, clearRadius = 0, towers = true, pit = false, lit }) => {
  const cut = useCut();
  const mood = useMood();
  const asphalt = useMat(colors.street);
  const walk = useMat(colors.sidewalk);
  const lot = useMat("#8d877d");
  const bay = useMat(mood === "night" ? "#24456a" : mood === "dusk" ? "#4f6584" : colors.water);
  const hole: Rect | null = pit ? PIT : null;
  const ground = useMemo(() => {
    const a: THREE.BufferGeometry[] = [];
    const holeA = hole ? { x0: hole.x0 - 0.3, x1: hole.x1 + 0.3, z0: hole.z0 - 0.3, z1: hole.z1 + 0.3 } : null;
    for (const r of minusRect({ x0: -9000, x1: BAY_X, z0: -9000, z1: 9000 }, holeA)) {
      const c = clampToCut(cut, r);
      if (c) a.push(boxB(c.x0, c.x1, -0.45, 0, c.z0, c.z1));
    }
    const w: THREE.BufferGeometry[] = [];
    const l: THREE.BufferGeometry[] = [];
    for (let i = -6; i <= 4; i++)
      for (let j = -8; j <= 8; j++) {
        const b = blockRect(i, j);
        if (b.x0 > BAY_X - 60) continue;
        b.x1 = Math.min(b.x1, BAY_X - 60);
        for (const r of minusRect(b, hole)) {
          const c = clampToCut(cut, r);
          if (c) w.push(boxB(c.x0, c.x1, -0.3, 0.6, c.z0, c.z1));
        }
      }
    // the old bus terminal lot (before the dig): a slightly darker strip
    if (!pit) {
      const c = clampToCut(cut, { x0: PIT.x0 + 4, x1: PIT.x1, z0: PIT.z0 + 4, z1: PIT.z1 - 4 }, 0.6);
      if (c) l.push(boxB(c.x0, c.x1, 0.2, 0.9, c.z0, c.z1));
    }
    return { a: merge(a), w: merge(w), l: merge(l) };
  }, [cut?.face, cut?.at, pit]); // eslint-disable-line react-hooks/exhaustive-deps
  const water = useMemo(() => {
    const c = clampToCut(cut, { x0: BAY_X, x1: 20000, z0: -12000, z1: 12000 });
    return c ? boxB(c.x0, c.x1, -3, -1.5, c.z0, c.z1) : null;
  }, [cut?.face, cut?.at]); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <group>
      <mesh geometry={ground.a} material={asphalt} />
      <mesh geometry={ground.w} material={walk} />
      {pit ? null : <mesh geometry={ground.l} material={lot} />}
      {water ? <mesh geometry={water} material={bay} /> : null}
      {context ? <City opacity={contextOpacity} lit={lit} towers={towers} pit={pit} clear={clearRadius} /> : null}
    </group>
  );
};

const CITY_COLORS = ["#c4c0b8", "#a8aeb4", "#93a0ab", "#b5ab9a", "#9d9a96"];
const City: React.FC<{ opacity: number; lit?: number; towers: boolean; pit: boolean; clear: number }> = ({ opacity, lit, towers, clear }) => {
  const cut = useCut();
  const mood = useMood();
  const L = (lit ?? MOODS[mood].windows) * 0.5;
  const geos = useMemo(() => {
    const by: THREE.BufferGeometry[][] = CITY_COLORS.map(() => []);
    let s = 1;
    for (let i = -6; i <= 4; i++)
      for (let j = -8; j <= 8; j++) {
        const b = blockRect(i, j);
        if (b.x1 > BAY_X - 80) continue;
        const dist = Math.hypot((b.x0 + b.x1) / 2, (b.z0 + b.z1) / 2);
        // lots: split the block into 2×2 (some 3×2)
        const nx = rand(s++) < 0.5 ? 2 : 3, nz = 2;
        for (let a = 0; a < nx; a++)
          for (let c = 0; c < nz; c++) {
            s++;
            const lx0 = b.x0 + ((b.x1 - b.x0) * a) / nx + 6, lx1 = b.x0 + ((b.x1 - b.x0) * (a + 1)) / nx - 6;
            const lz0 = b.z0 + ((b.z1 - b.z0) * c) / nz + 6, lz1 = b.z0 + ((b.z1 - b.z0) * (c + 1)) / nz - 6;
            // the tower's own block: keep the west half (tower, mid-rise) and the transit site clear
            if (i === 0 && j === 0 && (lx0 < 170 || lz1 > PIT.z0 - 10)) continue;
            if (i === 1 && j === 0 && lz1 > PIT.z0 - 10) continue;
            if (!(lz1 < PIT.z0 || lz0 > PIT.z1 || lx1 < PIT.x0 || lx0 > PIT.x1)) continue;
            const cx = (lx0 + lx1) / 2, cz = (lz0 + lz1) / 2;
            if (!kept(cut, cx, cz) || !kept(cut, lx0, lz0) || !kept(cut, lx1, lz1)) continue;
            if (rand(s + 3) < 0.12) continue; // a gap: plaza or parking
            if (clear > 0 && Math.hypot(cx, cz) < clear) continue;
            const core = dist < 1600 ? 1 : dist < 3200 ? 0.6 : 0.35;
            const h = 35 + rand(s + 11) * 170 * core + (rand(s + 17) < 0.1 * core ? 140 : 0);
            const col = Math.floor(rand(s + 23) * CITY_COLORS.length);
            by[col].push(worldUV(boxB(lx0, lx1, 0, h, lz0, lz1), 96, 96));
            if (h > 180 && rand(s + 29) < 0.5) by[col].push(worldUV(boxB(lx0 + 10, lx1 - 10, h - 1, h + 30, lz0 + 10, lz1 - 10), 96, 96));
          }
      }
    return by.map((g) => merge(g));
  }, [cut?.face, cut?.at, clear]); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <group>
      {geos.map((g, i) => (
        <CityPart key={i} geo={g} color={CITY_COLORS[i]} lit={L} opacity={opacity} />
      ))}
      {towers
        ? [
            { x: -330, z: -340, h: 430, w: 95, d: 95, color: "#93a1ad" },
            { x: 1150, z: 400, h: 460, w: 110, d: 80, color: "#b4ab9b" },
            { x: 780, z: -340, h: 520, w: 100, d: 100, color: "#7f95a8" },
            { x: -360, z: 220, h: 450, w: 90, d: 110, color: "#a9a39a" },
          ]
            .filter((t) => kept(cut, t.x, t.z) && !(clear > 0 && Math.hypot(t.x, t.z) < clear))
            .map((t, i) => <NeighborTower key={i} {...t} opacity={opacity} lit={lit} />)
        : null}
    </group>
  );
};
const CityPart: React.FC<{ geo: THREE.BufferGeometry; color: string; lit: number; opacity: number }> = ({ geo, color, lit, opacity }) => {
  const m = useWindowMat(color, "facade", lit, opacity);
  return <mesh geometry={geo} material={m} />;
};

// ---------- Scene ----------

export type MillenniumProps = {
  camera: CameraSpec;
  mood?: Mood;
  /** Cutaway: remove the ground on the camera's side of a face (pair it with <GroundCutaway />). */
  cut?: Cut;
  /** Street level and the city (off by default: about 5x slower). */
  streets?: boolean;
  streetProps?: StreetsProps;
  /** The transit pit is dug. */
  pit?: boolean;
  /** Render at 2x and scale down: smooths thin edges that crawl as the camera moves (off by default: about 5x slower). */
  supersample?: boolean;
  children?: React.ReactNode;
};

export const MillenniumScene: React.FC<MillenniumProps> = ({ camera, mood = "dusk", cut, streets = true, streetProps, pit = false, supersample = false, children }) => {
  const M = MOODS[mood];
  return (
    <Scene3D camera={{ far: 30000, ...camera }} sky={M.sky} fog={M.fog} fogRange={M.fogRange} sun={M.sun} logDepth supersample={supersample}>
      <MoodCtx.Provider value={mood}>
        <CutCtx.Provider value={cut ?? null}>
          {streets ? <Streets pit={pit} {...streetProps} /> : null}
          {children}
        </CutCtx.Provider>
      </MoodCtx.Provider>
    </Scene3D>
  );
};

// ---------- Cameras (feet) ----------

/** Recommended starting cameras; animate between two with camAt(from, to, frames, frame). */
export const CAM = {
  /** Establishing: from the west just above the roofs, looking east at the tower (bay beyond); a slow push-in. */
  streetDusk: { position: [-1700, 230, -330], target: [0, 330, 0], fov: 34 } as CameraSpec,
  streetDuskEnd: { position: [-1450, 240, -290], target: [0, 340, 0], fov: 34 } as CameraSpec,
  /** Facade rise: start low on the west face, end at the crown. */
  riseStart: { position: [-300, 40, 150], target: [0, 120, 0], fov: 40 } as CameraSpec,
  riseEnd: { position: [-300, 560, 150], target: [0, 610, -10], fov: 40 } as CameraSpec,
  /** Whole tower from Mission Street (north side), for tilt shots (lean goes west = screen right). */
  tiltWide: { position: [-150, 260, -1500], target: [-20, 300, 0], fov: 34 } as CameraSpec,
  /** Full cutaway, side view from the south (cut: { face: "south", at: 0 }): tower top to bedrock. */
  cutawayFull: { position: [60, -20, 1650], target: [0, 170, 0], fov: 40 } as CameraSpec,
  /** Cutaway close on the soil column (ground surface to rock). */
  cutawaySoil: { position: [-40, -120, 560], target: [-20, -130, 0], fov: 40 } as CameraSpec,
  /** Under the slab, looking at the pile tips in the sand (cut south at 0). */
  pileTips: { position: [30, -108, 150], target: [0, -70, 20], fov: 44 } as CameraSpec,
  /** Top-down on the slab (north up on screen). Leave the Tower out; streetProps={{ context: false }} keeps streets and sidewalks. */
  topDown: { position: [0, 520, 0.1], target: [0, 0, 0], fov: 40 } as CameraSpec,
  /** The fix from the north, just below street level (cut: { face: "north", at: -74 } splits the Mission pile row): collar, jacks, piles to rock. */
  fixCorner: { position: [-330, -40, -620], target: [-40, -130, -74], fov: 44 } as CameraSpec,
  /** Transit dig from above, southeast, looking down into the pit with the tower behind. */
  digAerial: { position: [320, 900, 820], target: [160, -20, 120], fov: 40 } as CameraSpec,
};
