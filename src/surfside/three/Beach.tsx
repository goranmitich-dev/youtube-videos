import { Outlines } from "@react-three/drei";
import React, { useLayoutEffect, useMemo, useRef } from "react";
import { useCurrentFrame } from "remotion";
import * as THREE from "three";
import { rand, toonGradient } from "../../gimli/three/toon";
import { CameraSpec, Scene3D } from "../../gimli/three/World";
import { colors } from "../theme";

/*
 * Surfside in low-poly toon. Units are meters; street level at y = 0.
 * +x is east (the Atlantic), +z is south. The tower is a long bar along x
 * (west, middle and east parts); the pool deck lies south of it over a
 * one-level garage (y = -3 to 0). Daylight and dawn only: the tower never falls in 3D.
 */

export type V3 = [number, number, number];
const OUT = "#1a1c22";

export type Mood = "dawn" | "day" | "sunrise";
const MOODS: Record<Mood, { sky: string; fog: string; sun: { position: V3; color: string; intensity: number } }> = {
  dawn: { sky: "linear-gradient(180deg, #3d5a8a 0%, #8fa6c6 42%, #efc6a4 76%, #f6dcb8 100%)", fog: "#dcc8b8", sun: { position: [300, 60, 40], color: "#ffd2a0", intensity: 2.2 } },
  day: { sky: "linear-gradient(180deg, #4f97cf 0%, #8cc6ea 50%, #cfe8f4 100%)", fog: "#c6e0ee", sun: { position: [120, 260, 160], color: "#fff6e4", intensity: 2.5 } },
  sunrise: { sky: "linear-gradient(180deg, #2c3f6e 0%, #8a7fa8 38%, #f1a97a 70%, #fbd39c 100%)", fog: "#e8bea0", sun: { position: [400, 40, 0], color: "#ffc483", intensity: 2.3 } },
};

const useToon = (color: string, extra: Partial<THREE.MeshToonMaterialParameters> = {}) => {
  const g = toonGradient();
  return useMemo(() => new THREE.MeshToonMaterial({ color, gradientMap: g, ...extra }), [color, g]); // eslint-disable-line react-hooks/exhaustive-deps
};

// ---------- Tower dimensions ----------

export const FLOOR_H = 2.9;
export const FLOORS = 13; // 12 stories + penthouse
export const TOWER = { x0: -45, x1: 45, z0: -11, z1: 11 };
/** West, middle and east parts of the tower (x ranges). */
export const PARTS = { west: [-45, -12], middle: [-12, 16], east: [16, 45] } as const;
export const DECK = { x0: -45, x1: 38, z0: 11, z1: 46 };
const SEA_X = 105;

// ---------- Ground, beach and sea ----------

const LAND_X = 42; // the beach starts east of here

const Ground: React.FC<{ hole: boolean }> = ({ hole }) => {
  const groundGeo = useMemo(() => {
    const shape = new THREE.Shape();
    shape.moveTo(-430, -1000);
    shape.lineTo(LAND_X, -1000);
    shape.lineTo(LAND_X, 1000);
    shape.lineTo(-430, 1000);
    shape.closePath();
    // plane rotated -90° about x: shape y = -world z
    const path = new THREE.Path();
    path.moveTo(DECK.x0, -DECK.z0);
    path.lineTo(DECK.x0, -DECK.z1);
    path.lineTo(DECK.x1, -DECK.z1);
    path.lineTo(DECK.x1, -DECK.z0);
    path.closePath();
    if (hole) shape.holes.push(path);
    return new THREE.ShapeGeometry(shape);
  }, [hole]);
  const grass = useToon("#8fae6a");
  const sand = useToon(colors.sand);
  const sea = useToon(colors.sea);
  const deep = useToon(colors.seaDeep);
  const road = useToon("#5b5e63");
  const walk = useToon("#d9d2c2");
  return (
    <group>
      {/* grass with a hole over the garage, so the cutaway can see into it */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.05, 0]} material={grass} geometry={groundGeo} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[(LAND_X + SEA_X) / 2, -0.04, 0]} material={sand}>
        <planeGeometry args={[SEA_X - LAND_X, 2000]} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[SEA_X + 60, -0.2, 0]} material={sea}>
        <planeGeometry args={[120, 2000]} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[SEA_X + 2120, -0.3, 0]} material={deep}>
        <planeGeometry args={[3800, 4000]} />
      </mesh>
      {/* Collins Avenue to the west */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-75, 0.01, 0]} material={road}>
        <planeGeometry args={[16, 2000]} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-64, 0.02, 0]} material={walk}>
        <planeGeometry args={[4, 2000]} />
      </mesh>
    </group>
  );
};

/** White surf lines rolling toward the beach. */
const Surf: React.FC = () => {
  const f = useCurrentFrame();
  const foam = useToon("#f4f6f2");
  return (
    <group>
      {[0, 1, 2, 3].map((i) => {
        const ph = ((f / 30) * 0.09 + i / 4) % 1;
        const x = SEA_X + 70 - ph * 72;
        const op = Math.sin(ph * Math.PI);
        return (
          <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[x, -0.1, 0]}>
            <planeGeometry args={[1.6 + ph * 2.4, 2000]} />
            <meshBasicMaterial color="#f4f6f2" transparent opacity={0.75 * op} />
          </mesh>
        );
      })}
      {/* wet edge */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[SEA_X - 1.5, -0.03, 0]} material={foam}>
        <planeGeometry args={[2, 2000]} />
      </mesh>
    </group>
  );
};

// ---------- Palms ----------

const Palm: React.FC<{ p: V3; h?: number; seed?: number }> = ({ p, h = 8, seed = 1 }) => {
  const trunk = useToon("#8a6a48");
  const leaf = useToon(colors.palm);
  const lean = (rand(seed) - 0.5) * 0.25;
  return (
    <group position={p} rotation={[0, rand(seed + 3) * 6, lean]}>
      <mesh position={[0, h / 2, 0]} material={trunk}>
        <cylinderGeometry args={[0.18, 0.3, h, 6]} />
      </mesh>
      {Array.from({ length: 7 }, (_, i) => (
        <mesh key={i} position={[0, h, 0]} rotation={[0, (i / 7) * Math.PI * 2, 0]}>
          <group rotation={[0, 0, -0.55]}>
            <mesh position={[1.6, 0, 0]} material={leaf}>
              <boxGeometry args={[3.4, 0.12, 0.8]} />
            </mesh>
          </group>
        </mesh>
      ))}
    </group>
  );
};

// ---------- Neighbors ----------

const Neighbor: React.FC<{ p: V3; w: number; d: number; h: number; tint?: string }> = ({ p, w, d, h, tint = "#e9e2d2" }) => {
  const body = useToon(tint);
  const band = useToon("#7da9b0");
  const floors = Math.floor(h / 3);
  return (
    <group position={p}>
      <mesh position={[0, h / 2, 0]} material={body}>
        <boxGeometry args={[w, h, d]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      {Array.from({ length: floors - 1 }, (_, i) => (
        <mesh key={i} position={[0, 2 + i * 3, d / 2 + 0.05]} material={band}>
          <boxGeometry args={[w * 0.9, 1.1, 0.1]} />
        </mesh>
      ))}
      {Array.from({ length: floors - 1 }, (_, i) => (
        <mesh key={`e${i}`} position={[w / 2 + 0.05, 2 + i * 3, 0]} material={band}>
          <boxGeometry args={[0.1, 1.1, d * 0.85]} />
        </mesh>
      ))}
    </group>
  );
};

/** Other condo towers along the beach, north and south. */
const Neighbors: React.FC = () => (
  <group>
    <Neighbor p={[0, 0, -95]} w={70} d={24} h={40} />
    <Neighbor p={[-5, 0, 130]} w={60} d={22} h={46} tint="#efe6d6" />
    <Neighbor p={[5, 0, -190]} w={50} d={26} h={58} tint="#e3dccb" />
    <Neighbor p={[-10, 0, 230]} w={66} d={24} h={36} tint="#ece2cf" />
    <Neighbor p={[0, 0, -290]} w={55} d={24} h={50} />
    <Neighbor p={[0, 0, 330]} w={62} d={24} h={44} tint="#e3dccb" />
    <Neighbor p={[-130, 0, -40]} w={26} d={30} h={12} tint="#d9cbb0" />
    <Neighbor p={[-130, 0, 60]} w={30} d={26} h={9} tint="#e2d3b6" />
  </group>
);

// ---------- The tower ----------

const COL_X = Array.from({ length: 13 }, (_, i) => TOWER.x0 + 3 + i * 7);
const COL_Z = [-8.5, 0, 8.5];

/** Instanced boxes from a list of positions. */
const Boxes: React.FC<{ list: V3[]; size: V3; material: THREE.Material; scaleY?: number[] }> = ({ list, size, material, scaleY }) => {
  const ref = useRef<THREE.InstancedMesh>(null);
  const geo = useMemo(() => new THREE.BoxGeometry(...size), [size[0], size[1], size[2]]); // eslint-disable-line react-hooks/exhaustive-deps
  const sKey = scaleY ? scaleY.join(",") : "";
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    list.forEach((p, i) => {
      const sy = scaleY ? Math.max(0.0001, scaleY[i]) : 1;
      // scaled boxes grow up from their base (p[1] - size/2)
      m.makeScale(1, sy, 1).setPosition(p[0], p[1] - (size[1] * (1 - sy)) / 2, p[2]);
      ref.current?.setMatrixAt(i, m);
    });
    if (ref.current) ref.current.instanceMatrix.needsUpdate = true;
  }, [list, sKey]); // eslint-disable-line react-hooks/exhaustive-deps
  if (!list.length) return null;
  return <instancedMesh key={list.length} ref={ref} args={[geo, material, list.length]} frustumCulled={false} />;
};

export type TowerProps = {
  /** Floors built so far (0..13, fractional = the next floor rising). */
  built?: number;
  /** 1 = full facade; 0 = see-through (x-ray): slabs and columns only. */
  facade?: number;
  /** Highlight one floor slab (index) in gold. */
  floorHighlight?: number;
  /** Show only one floor's slab and columns (the isolated floor). */
  onlyFloor?: number;
};

export const Tower: React.FC<TowerProps> = ({ built = FLOORS, facade = 1, floorHighlight, onlyFloor }) => {
  const slabM = useToon(colors.facade);
  const slabX = useToon(colors.concrete);
  const gold = useToon(colors.gold);
  const glass = useMemo(() => new THREE.MeshToonMaterial({ color: colors.glass, gradientMap: toonGradient(), transparent: true, opacity: facade }), [facade]);
  const pier = useMemo(() => new THREE.MeshToonMaterial({ color: colors.facade, gradientMap: toonGradient(), transparent: true, opacity: facade }), [facade]);
  const colM = useToon(colors.concreteShade);
  const roof = useToon("#d8d0bf");
  const w = TOWER.x1 - TOWER.x0;
  const d = TOWER.z1 - TOWER.z0;
  const full = Math.floor(built);
  const frac = built - full;
  const floors = Array.from({ length: FLOORS }, (_, i) => i).filter((i) => (onlyFloor === undefined ? i < full || (i === full && frac > 0) : i === onlyFloor));
  const lift = (i: number) => (i === full && frac > 0 ? (1 - frac) * 4 : 0);
  const columns = useMemo(() => {
    const list: V3[] = [];
    for (const i of floors) for (const x of COL_X) for (const z of COL_Z) list.push([x, i * FLOOR_H + FLOOR_H / 2 + lift(i), z]);
    return list;
  }, [built, onlyFloor]); // eslint-disable-line react-hooks/exhaustive-deps
  const slab = facade > 0.5 ? slabM : slabX;
  return (
    <group>
      {/* columns (seen when the facade is see-through) */}
      {facade < 0.99 ? <Boxes list={columns} size={[0.7, FLOOR_H, 0.7]} material={colM} /> : null}
      {floors.map((i) => {
        const y = i * FLOOR_H + lift(i);
        const ph = i === FLOORS - 1; // penthouse level, set back
        const sw = ph ? w - 16 : w;
        return (
          <group key={i} position={[0, y, 0]}>
            {/* the floor slab, with balconies on the south and east faces */}
            <mesh position={[0, FLOOR_H - 0.15, 0.9]} material={floorHighlight === i ? gold : slab}>
              <boxGeometry args={[sw + 1.2, 0.3, d + 1.8]} />
              {facade > 0.5 ? <Outlines thickness={1} color={OUT} /> : null}
            </mesh>
            {facade > 0.01 ? (
              <>
                <mesh position={[0, FLOOR_H / 2, 0]} material={glass}>
                  <boxGeometry args={[sw - 0.6, FLOOR_H - 0.3, d - 0.6]} />
                </mesh>
                {/* piers between the windows */}
                {Array.from({ length: Math.round(sw / 7) + 1 }, (_, k) => (
                  <mesh key={k} position={[-sw / 2 + k * (sw / Math.round(sw / 7)), FLOOR_H / 2, 0]} material={pier}>
                    <boxGeometry args={[0.9, FLOOR_H - 0.3, d - 0.2]} />
                  </mesh>
                ))}
              </>
            ) : null}
          </group>
        );
      })}
      {/* the ground-floor slab (the deck-level floor) and roof */}
      {onlyFloor === undefined && built >= FLOORS ? (
        <mesh position={[0, FLOORS * FLOOR_H + 0.9, 0]} material={roof}>
          <boxGeometry args={[w - 30, 1.8, d - 6]} />
          <Outlines thickness={1} color={OUT} />
        </mesh>
      ) : null}
    </group>
  );
};

// ---------- Pool deck and garage ----------

const DECK_COLS: V3[] = (() => {
  const list: V3[] = [];
  for (let x = DECK.x0 + 4; x <= DECK.x1 - 2; x += 8) for (let z = DECK.z0 + 4; z <= DECK.z1 - 2; z += 8) list.push([x, -1.7, z]);
  return list;
})();
/** The column under the deck that NIST found failed first (most likely), as a deck-column position. */
export const FIRST_COLUMN: V3 = [DECK_COLS[Math.floor(DECK_COLS.length / 2)][0], 0, DECK_COLS[Math.floor(DECK_COLS.length / 2)][2]];

const CAR_COLORS = ["#c44d3f", "#3f6fa8", "#e8e4da", "#4b4f57", "#d9a441", "#7c8a92", "#2f5d50"];
const CARS: { p: V3; c: string }[] = (() => {
  const out: { p: V3; c: string }[] = [];
  let i = 0;
  for (let x = DECK.x0 + 8; x <= DECK.x1 - 6; x += 8)
    for (const z of [DECK.z0 + 7.8, DECK.z1 - 7.8]) {
      i++;
      if ((i * 7) % 5 === 0) continue; // a few empty bays
      out.push({ p: [x, -3, z], c: CAR_COLORS[(i * 3) % CAR_COLORS.length] });
    }
  return out;
})();

/** Simple parked cars on the garage floor. */
const ParkedCars: React.FC = () => {
  const mats = useMemo(() => CAR_COLORS.map((c) => new THREE.MeshToonMaterial({ color: c, gradientMap: toonGradient() })), []);
  const glass = useToon("#2b3440");
  return (
    <group>
      {CARS.map(({ p, c }, i) => (
        <group key={i} position={p}>
          <mesh position={[0, 0.5, 0]} material={mats[CAR_COLORS.indexOf(c)]}>
            <boxGeometry args={[1.9, 0.7, 4.2]} />
          </mesh>
          <mesh position={[0, 1.1, -0.2]} material={glass}>
            <boxGeometry args={[1.6, 0.55, 2.2]} />
          </mesh>
        </group>
      ))}
    </group>
  );
};

export type DeckProps = {
  /** 1 = solid deck; lower = see-through, showing the garage below. */
  deck?: number;
  /** Glow on the deck slab and garage columns (0..1). */
  glow?: number;
  /** Planters and palm trees on the deck (0..1 = growing in). */
  planters?: number;
  /** A crack line on the big planter (0..1). */
  crack?: number;
  /** A sunbather on a lounger. */
  sunbather?: boolean;
  /** Garage columns rising from the floor, one after another (0..1). */
  cols?: number;
};

export const PoolDeck: React.FC<DeckProps> = ({ deck = 1, glow = 0, planters = 1, crack = 0, sunbather = false, cols = 1 }) => {
  const pave = useMemo(() => new THREE.MeshToonMaterial({ color: "#e4d9c1", gradientMap: toonGradient(), transparent: deck < 1, opacity: deck }), [deck]);
  const glowM = useMemo(() => new THREE.MeshToonMaterial({ color: colors.gold, gradientMap: toonGradient(), transparent: true, opacity: Math.max(0.45, deck) * glow }), [deck, glow]);
  const water = useToon(colors.pool);
  const tile = useToon("#f2efe6");
  const col = useToon(colors.concreteShade);
  const colGlow = useToon("#f0c45a");
  const garageFloor = useToon("#6d6a64");
  const wall = useToon("#b9b2a2");
  const planter = useToon("#cbbfa6");
  const soil = useToon("#5a4632");
  const shrub = useToon("#4f8a4a");
  const dark = useToon("#2a2c33");
  const lounger = useToon("#f7f5ef");
  const gate = useToon("#f2f2ee");
  const w = DECK.x1 - DECK.x0;
  const d = DECK.z1 - DECK.z0;
  const cx = (DECK.x0 + DECK.x1) / 2;
  const cz = (DECK.z0 + DECK.z1) / 2;
  const plant = Math.min(1, planters);
  const colScale = cols >= 1 ? undefined : DECK_COLS.map((p) => {
    // rise from the street side (west) toward the beach
    const k = (p[0] - DECK.x0) / (DECK.x1 - DECK.x0);
    const t = Math.min(1, Math.max(0, (cols - k * 0.6) / 0.4));
    return 1 - Math.pow(1 - t, 3);
  });
  const PL: { p: V3; s: V3 }[] = [
    { p: [DECK.x0 + 6, 0, DECK.z1 - 3], s: [9, 1.4, 3] },
    { p: [DECK.x0 + 22, 0, DECK.z1 - 3], s: [9, 1.4, 3] },
    { p: [cx + 12, 0, DECK.z1 - 3], s: [9, 1.4, 3] },
    { p: [DECK.x1 - 4, 0, cz + 4], s: [3, 1.4, 10] },
    { p: [DECK.x0 + 3, 0, cz - 2], s: [3, 1.4, 9] },
  ];
  return (
    <group>
      {/* garage: floor, perimeter walls, columns */}
      <mesh position={[cx, -3.1, cz]} material={garageFloor}>
        <boxGeometry args={[w, 0.2, d]} />
      </mesh>
      <mesh position={[cx, -1.7, DECK.z1 - 0.2]} material={wall}>
        <boxGeometry args={[w, 2.6, 0.4]} />
      </mesh>
      <mesh position={[DECK.x0 + 0.2, -1.7, cz]} material={wall}>
        <boxGeometry args={[0.4, 2.6, d]} />
      </mesh>
      <mesh position={[DECK.x1 - 0.2, -1.7, cz]} material={wall}>
        <boxGeometry args={[0.4, 2.6, d]} />
      </mesh>
      <mesh position={[cx, -1.7, DECK.z0 + 0.2]} material={wall}>
        <boxGeometry args={[w, 2.6, 0.4]} />
      </mesh>
      {deck < 0.95 ? <ParkedCars /> : null}
      <Boxes list={DECK_COLS} size={[0.8, 2.6, 0.8]} material={glow > 0.05 ? colGlow : col} scaleY={colScale} />
      {/* the deck slab */}
      <mesh position={[cx, -0.2, cz]} material={pave}>
        <boxGeometry args={[w, 0.4, d]} />
        {deck > 0.9 ? <Outlines thickness={1} color={OUT} /> : null}
      </mesh>
      {deck < 0.9 ? (
        <lineSegments position={[cx, -0.2, cz]}>
          <edgesGeometry args={[new THREE.BoxGeometry(w, 0.4, d)]} />
          <lineBasicMaterial color="#3a3226" />
        </lineSegments>
      ) : null}
      {glow > 0.01 ? (
        <mesh position={[cx, 0.02, cz]} material={glowM}>
          <boxGeometry args={[w, 0.06, d]} />
        </mesh>
      ) : null}
      {deck > 0.5 ? (
        <>
          {/* pool and hot tub */}
          <mesh position={[cx - 6, 0.05, cz + 2]} material={tile}>
            <boxGeometry args={[24, 0.12, 11]} />
          </mesh>
          <mesh position={[cx - 6, 0.13, cz + 2]} material={water}>
            <boxGeometry args={[22.4, 0.06, 9.4]} />
          </mesh>
          <mesh position={[cx + 12, 0.08, cz + 1]} material={tile}>
            <cylinderGeometry args={[2.4, 2.4, 0.16, 20]} />
          </mesh>
          <mesh position={[cx + 12, 0.18, cz + 1]} material={water}>
            <cylinderGeometry args={[1.9, 1.9, 0.04, 20]} />
          </mesh>
          {/* loungers */}
          {[-14, -10, -6, -2, 2].map((x, i) => (
            <mesh key={i} position={[cx + x, 0.3, cz - 6.5]} material={lounger}>
              <boxGeometry args={[0.8, 0.25, 2]} />
            </mesh>
          ))}
          {sunbather ? (
            <mesh position={[cx - 6, 0.55, cz - 6.5]} rotation={[Math.PI / 2, 0, 0]} material={dark}>
              <capsuleGeometry args={[0.22, 1.2, 4, 8]} />
            </mesh>
          ) : null}
          {/* the gate between the deck and the parking area (west end) */}
          <group position={[DECK.x0 + 0.5, 0, DECK.z0 + 6]}>
            {[-1.6, 1.6].map((z) => (
              <mesh key={z} position={[0, 1, z]} material={gate}>
                <boxGeometry args={[0.2, 2, 0.2]} />
                <Outlines thickness={1} color={OUT} />
              </mesh>
            ))}
            {[0.3, 1, 1.7].map((y) => (
              <mesh key={y} position={[0, y, 0]} material={gate}>
                <boxGeometry args={[0.08, 0.08, 3.2]} />
              </mesh>
            ))}
            {Array.from({ length: 9 }, (_, k) => (
              <mesh key={`b${k}`} position={[0, 1, -1.4 + k * 0.35]} material={gate}>
                <boxGeometry args={[0.05, 1.5, 0.05]} />
              </mesh>
            ))}
          </group>
          {/* planters and palms */}
          {plant > 0
            ? PL.map((q, i) => {
                const s = Math.min(1, Math.max(0, plant * 1.6 - i * 0.15));
                if (s <= 0) return null;
                return (
                  <group key={i} position={q.p} scale={[1, s, 1]}>
                    <mesh position={[0, q.s[1] / 2, 0]} material={planter}>
                      <boxGeometry args={q.s} />
                      <Outlines thickness={1} color={OUT} />
                    </mesh>
                    <mesh position={[0, q.s[1] + 0.02, 0]} material={soil}>
                      <boxGeometry args={[q.s[0] - 0.4, 0.05, q.s[2] - 0.4]} />
                    </mesh>
                    <mesh position={[q.s[0] * 0.25, q.s[1] + 0.4, 0]} material={shrub}>
                      <icosahedronGeometry args={[0.8, 0]} />
                    </mesh>
                    <Palm p={[-q.s[0] * 0.2, q.s[1], 0]} h={7} seed={i + 4} />
                    {i === 0 && crack > 0 ? (
                      <mesh position={[0, q.s[1] * 0.55, q.s[2] / 2 + 0.03]}>
                        <boxGeometry args={[q.s[0] * 0.95 * crack, 0.09, 0.02]} />
                        <meshBasicMaterial color="#1a1a1a" />
                      </mesh>
                    ) : null}
                  </group>
                );
              })
            : null}
        </>
      ) : null}
    </group>
  );
};

/** Position of the big planter that cracked (for camera targets). */
export const CRACK_PLANTER: V3 = [DECK.x0 + 6, 0.8, DECK.z1 - 3];
export const GATE: V3 = [DECK.x0 + 0.5, 1, DECK.z0 + 6];

// ---------- The whole scene ----------

export const BeachScene: React.FC<{
  camera: CameraSpec;
  mood?: Mood;
  tower?: TowerProps | false;
  deck?: DeckProps | false;
  neighbors?: boolean;
  children?: React.ReactNode;
}> = ({ camera, mood = "day", tower = {}, deck = {}, neighbors = true, children }) => {
  const M = MOODS[mood];
  return (
    <Scene3D camera={{ far: 5000, ...camera }} sky={M.sky} fog={M.fog} fogRange={[260, 1600]} sun={M.sun}>
      <Ground hole={deck !== false} />
      <Surf />
      {neighbors ? <Neighbors /> : null}
      {tower ? <Tower {...tower} /> : null}
      {deck ? <PoolDeck {...deck} /> : null}
      {/* palms on the beach side and along Collins Avenue */}
      {[-70, -40, -10, 20, 50, 80].map((z, i) => (
        <Palm key={`b${i}`} p={[60, 0, z]} h={8 + rand(i) * 2} seed={i} />
      ))}
      {[-80, -50, -20, 10, 40, 70].map((z, i) => (
        <Palm key={`c${i}`} p={[-60, 0, z]} h={7 + rand(i + 9) * 2} seed={i + 9} />
      ))}
      {children}
    </Scene3D>
  );
};

export const moodOf = (m: Mood) => MOODS[m];

const mix3 = (a: V3, b: V3, t: number): V3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];

/** Camera move from one spec to another over d frames (eased start, steady drift). */
export const camAt = (from: CameraSpec, to: CameraSpec, d: number, f: number): CameraSpec => {
  const t = Math.min(1, Math.max(0, f / d));
  const e = t * t * (3 - 2 * t) * 0.6 + t * 0.4;
  return { position: mix3(from.position, to.position, e), target: mix3(from.target, to.target, e), fov: (from.fov ?? 40) + ((to.fov ?? 40) - (from.fov ?? 40)) * e };
};

/** Camera on a slow orbit around a target: radius r, height h, angle from a0 to a1 (radians) over d frames. */
export const orbit = (target: V3, r: number, h: number, a0: number, a1: number, d: number, f: number, fov = 40): CameraSpec => {
  const a = a0 + (a1 - a0) * Math.min(1, Math.max(0, f / d));
  return { position: [target[0] + Math.cos(a) * r, h, target[2] + Math.sin(a) * r], target, fov };
};
