import React, { useMemo } from "react";
import * as THREE from "three";
import { Scene3D } from "../../gimli/three/World";
import type { CameraSpec } from "../../gimli/three/World";
import { camAt, orbit } from "../../molasses-alt/three/Waterfront";
import { rng } from "../../orbit/three/Space";
import { Ol, useToon } from "../../soyuz11/three/Craft";
import { toonGradient } from "../../vasa/three/toon";

/*
 * The container terminal: a straight quay (the edge is the line z = 0, the sea is +Z, the land is -Z) with one
 * container ship alongside, four ship-to-shore cranes, a container yard behind them (stacks, yard gantries,
 * yard trucks, light masts) and, when asked, a line of ships waiting offshore. 1 unit = 1 m.
 * No people, no names, no text. Everything is a pure function of the props.
 */

export { camAt, orbit };
export type { CameraSpec };
export type V3 = [number, number, number];
export type CraneState = "ok" | "slow" | "stop";

const SIG = "#63c3ff";
const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const sm = (a: number, b: number, x: number) => {
  const t = clamp((x - a) / (b - a));
  return t * t * (3 - 2 * t);
};
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

// ---------- small helpers (same as the other scenes) ----------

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
const Glow: React.FC<{ p: V3; s: V3; c: string; o?: number; rot?: V3 }> = ({ p, s, c, o = 1, rot = [0, 0, 0] }) =>
  o > 0.01 ? (
    <mesh position={p} rotation={rot}>
      <boxGeometry args={s} />
      <meshBasicMaterial color={c} transparent={o < 1} opacity={o} />
    </mesh>
  ) : null;

/** A straight beam from a to b (w wide, d deep). */
const Beam: React.FC<{ a: V3; b: V3; w: number; c: string; d?: number; ol?: boolean }> = ({ a, b, w, c, d, ol = true }) => {
  const m = useToon(c);
  const [pos, quat, len] = useMemo(() => {
    const va = new THREE.Vector3(...a);
    const vb = new THREE.Vector3(...b);
    const dir = vb.clone().sub(va);
    const l = dir.length();
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
    return [va.add(vb).multiplyScalar(0.5), q, l] as const;
  }, [a[0], a[1], a[2], b[0], b[1], b[2]]); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <mesh position={pos} quaternion={quat} material={m}>
      <boxGeometry args={[w, len, d ?? w]} />
      {ol ? <Ol /> : null}
    </mesh>
  );
};

// ---------- containers (instanced) ----------

/** container length, height, width; tiers are stacked at TIER pitch so a dark seam shows between them */
const CL = 12.2;
const CH = 2.5;
const CW = 2.44;
const TIER = 2.6;
const PALETTE = ["#a34a35", "#3f6c94", "#4f7f5a", "#8c9096", "#c2953e", "#d9d6cc"];

type Cont = { p: V3; c: string; on?: boolean };

let ribTex: THREE.DataTexture | null = null;
/** faint vertical ribs (corrugated sides); mip-mapped, so it goes flat in the distance instead of shimmering */
const ribs = () => {
  if (!ribTex) {
    const row = [255, 255, 255, 255, 255, 228, 206, 228];
    const data = new Uint8Array(row.length * 4);
    row.forEach((v, i) => data.set([v, v, v, 255], i * 4));
    ribTex = new THREE.DataTexture(data, row.length, 1, THREE.RGBAFormat);
    ribTex.wrapS = THREE.RepeatWrapping;
    ribTex.wrapT = THREE.RepeatWrapping;
    ribTex.repeat.set(14, 1);
    ribTex.magFilter = THREE.LinearFilter;
    ribTex.minFilter = THREE.LinearMipmapLinearFilter;
    ribTex.generateMipmaps = true;
    ribTex.needsUpdate = true;
  }
  return ribTex;
};
let contGeo: THREE.BoxGeometry | null = null;
let contMat: THREE.MeshToonMaterial | null = null;
const contGeometry = () => (contGeo ??= new THREE.BoxGeometry(CL, CH, CW));
const contMaterial = () => (contMat ??= new THREE.MeshToonMaterial({ color: "#ffffff", gradientMap: toonGradient(), map: ribs() }));

/** Many containers in one draw call, all lying along X. Hidden ones (on = false) are scaled to nothing. */
const Containers: React.FC<{ items: Cont[] }> = ({ items }) => {
  const n = Math.max(1, items.length);
  const mesh = useMemo(() => {
    const m = new THREE.InstancedMesh(contGeometry(), contMaterial(), n);
    m.frustumCulled = false;
    return m;
  }, [n]);
  useMemo(() => {
    const mat = new THREE.Matrix4();
    const q = new THREE.Quaternion();
    const one = new THREE.Vector3(1, 1, 1);
    const zero = new THREE.Vector3(0, 0, 0);
    const col = new THREE.Color();
    const v = new THREE.Vector3();
    items.forEach((it, i) => {
      mat.compose(v.set(...it.p), q, it.on === false ? zero : one);
      mesh.setMatrixAt(i, mat);
      mesh.setColorAt(i, col.set(it.c));
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  }, [mesh, items]);
  return (
    <primitive object={mesh}>
      <Ol />
    </primitive>
  );
};

/** One container (the ones the cranes and trucks carry). */
const OneBox: React.FC<{ p: V3; c: string }> = ({ p, c }) => {
  const m = useToon(c, { map: ribs() } as Partial<THREE.MeshToonMaterialParameters>);
  useMemo(() => {
    m.map = ribs();
    m.needsUpdate = true;
  }, [m]);
  return (
    <mesh position={p} material={m} geometry={contGeometry()}>
      <Ol />
    </mesh>
  );
};

// ---------- layout ----------

/** X of the four ship-to-shore cranes (each stands over one bay of the ship) */
export const PORT_CRANE_X = [-65, -26, 13, 65] as const;
const RAIL_SEA = -4;
const RAIL_LAND = -28;
const CRANE_Z = (RAIL_SEA + RAIL_LAND) / 2;
const SHIP_Z = 17;
const DECK = 6;
const BAY0 = -78;
const BAY = 13;
const ROW = 2.6;

const BLOCK_X = [-84, 0, 84];
const BLOCK_Z = [-65, -95, -125, -155];
const YROW = 2.9;
const GROUND = 0.2; // top of the yard asphalt

type Stack = { x: number; z: number; h0: number; r: number; cols: string[] };
/** the stack the clipboard stands on (block 1, last row of blocks, the row nearest the yard camera) */
const CLIP_STACK = { x: 32.5, z: -155 - 2 * YROW };
const STACKS: Stack[] = (() => {
  const r = rng(1707);
  const out: Stack[] = [];
  for (const bz of BLOCK_Z)
    for (const bx of BLOCK_X)
      for (let k = 0; k < 6; k++)
        for (let j = 0; j < 5; j++) {
          const x = bx + (k - 2.5) * BAY;
          const z = bz + (j - 2) * YROW;
          const u = r();
          let h0 = u < 0.14 ? 0 : u < 0.3 ? 1 : u < 0.68 ? 2 : 3;
          if (Math.abs(x - CLIP_STACK.x) < 1 && Math.abs(z - CLIP_STACK.z) < 1) h0 = 3;
          out.push({ x, z, h0, r: r(), cols: Array.from({ length: 5 }, () => PALETTE[Math.floor(r() * PALETTE.length)]) });
        }
  return out;
})();

/** how many containers stand on a stack for a given `full` */
const stackHeight = (s: Stack, full: number) => {
  let h = s.h0;
  if (full > 0) for (let L = s.h0 + 1; L <= 5; L++) if (full > (L - s.h0 - 1 + s.r) / (5 - s.h0)) h = L;
  return h;
};

// ---------- the ship ----------

let hullGeo: THREE.ExtrudeGeometry | null = null;
const hullGeometry = () => {
  if (!hullGeo) {
    const s = new THREE.Shape();
    s.moveTo(92, -14);
    s.lineTo(96, -10);
    s.lineTo(96, 10);
    s.lineTo(92, 14);
    s.lineTo(-66, 14);
    s.quadraticCurveTo(-90, 12, -100, 0);
    s.quadraticCurveTo(-90, -12, -66, -14);
    s.closePath();
    hullGeo = new THREE.ExtrudeGeometry(s, { depth: 1, bevelEnabled: false, curveSegments: 8 });
    hullGeo.rotateX(-Math.PI / 2); // the outline lies flat, the extrusion goes up
  }
  return hullGeo;
};

type ShipSpec = { seed: number; work?: boolean; hull?: string };
const shipCargo = (seed: number, work: boolean): Cont[] => {
  const r = rng(seed);
  const out: Cont[] = [];
  const craneBays = PORT_CRANE_X.map((x) => Math.round((x - BAY0) / BAY));
  for (let k = 0; k < 13; k++) {
    if (k === 10) continue; // the bridge stands here
    const base = 2 + Math.floor(r() * 2.99);
    for (let j = 0; j < 9; j++) {
      let h = clamp(base + (r() < 0.3 ? -1 : 0), 1, 4);
      if (k === 0 && (j === 0 || j === 8)) h = Math.min(h, 2);
      if (work && craneBays.includes(k) && j >= 3 && j <= 5) h = 3;
      for (let L = 0; L < 4; L++) out.push({ p: [BAY0 + k * BAY, DECK + L * TIER + TIER / 2, (j - 4) * ROW], c: PALETTE[Math.floor(r() * PALETTE.length)], on: L < h });
    }
  }
  return out;
};

const Ship: React.FC<{ position: V3; rot?: number; spec: ShipSpec; lit?: boolean }> = ({ position, rot = 0, spec, lit = false }) => {
  const hull = useToon(spec.hull ?? "#27364a");
  const boot = useToon("#8a3b30");
  const cargo = useMemo(() => shipCargo(spec.seed, !!spec.work), [spec.seed, spec.work]);
  const bx = BAY0 + 10 * BAY;
  return (
    <group position={position} rotation={[0, rot, 0]}>
      <mesh geometry={hullGeometry()} material={hull} position={[0, -5, 0]} scale={[1, 11, 1]}>
        <Ol />
      </mesh>
      <mesh geometry={hullGeometry()} material={boot} position={[0, -5.2, 0]} scale={[1.006, 3.6, 1.03]} />
      {/* deck edge */}
      <Box p={[-3, DECK + 0.25, 0]} s={[178, 0.5, 26.5]} c="#59616c" ol={false} />
      {/* bridge block and funnel (no name, no logo) */}
      <Box p={[bx, DECK + 9, 0]} s={[8, 18, 25]} c="#e4e1d6" />
      <Box p={[bx, DECK + 20, 0]} s={[9, 4, 28]} c="#e4e1d6" />
      <Glow p={[bx - 4.55, DECK + 20.3, 0]} s={[0.12, 1.5, 26]} c={lit ? "#ffd98a" : "#22303f"} />
      <Glow p={[bx + 4.55, DECK + 20.3, 0]} s={[0.12, 1.5, 26]} c={lit ? "#ffd98a" : "#22303f"} />
      {[4, 8, 12].map((y) => (
        <Glow key={y} p={[bx - 4.05, DECK + y, 0]} s={[0.12, 0.9, 21]} c={lit ? "#e9c47a" : "#2b3a4b"} />
      ))}
      <Box p={[bx + 2, DECK + 25, 0]} s={[4, 6, 7]} c="#3a4658" />
      <Box p={[bx + 2, DECK + 28.6, 0]} s={[4.3, 1.2, 7.3]} c="#b4543c" />
      <Cyl p={[bx - 2.5, DECK + 26, 0]} r={0.25} h={8} c="#cfd3d8" seg={6} ol={false} />
      {/* bow deck */}
      <Box p={[-90, DECK + 0.8, 0]} s={[8, 1.6, 9]} c="#59616c" />
      <Containers items={cargo} />
    </group>
  );
};

// ---------- ship-to-shore crane ----------

const CRANE_C = "#d8602c";
const BEACON: Record<CraneState, string> = { ok: "#3fe070", slow: "#ffb020", stop: "#ff3b30" };
const CARRY_Y = 36;
const TROLLEY_Y = 46.2;
const CYCLE = 14; // seconds for one full out-and-back cycle at normal pace
const SHIP_REST: V3 = [0, DECK + 3 * TIER + TIER / 2, SHIP_Z];
const QUAY_REST: V3 = [0, CH / 2 + 0.05, CRANE_Z];

/**
 * One crane cycle, u 0..1: the crane lifts a container off the ship and sets it on the quay (first half),
 * then picks it up again and puts it back (second half), so the container never pops in or out.
 */
const craneCycle = (u: number) => {
  const w = ((u % 1) + 1) % 1;
  const first = w < 0.5;
  const h = (w % 0.5) * 2;
  const src = first ? SHIP_REST : QUAY_REST;
  const dst = first ? QUAY_REST : SHIP_REST;
  const grab = (r: V3) => r[1] + CH / 2 + 0.3;
  const y = CARRY_Y - (CARRY_Y - grab(src)) * (sm(0, 0.14, h) - sm(0.2, 0.38, h)) - (CARRY_Y - grab(dst)) * (sm(0.62, 0.8, h) - sm(0.86, 1, h));
  const z = lerp(src[2], dst[2], sm(0.36, 0.64, h));
  const loaded = h >= 0.17 && h < 0.83;
  const onShip = first ? h < 0.17 : h >= 0.83;
  const box: V3 = loaded ? [0, y - 0.3 - CH / 2, z] : onShip ? SHIP_REST : QUAY_REST;
  return { y, z, box };
};

const Crane: React.FC<{ x: number; u: number; state: CraneState; ring: number; boxColor: string; dusk: boolean }> = ({ x, u, state, ring, boxColor, dusk }) => {
  const c = CRANE_C;
  const dark = "#3b4250";
  const cyc = craneCycle(u);
  const legX = 9;
  const top = 44;
  const apex: V3 = [0, 68, RAIL_SEA - 2];
  return (
    <group position={[x, 0, 0]}>
      {/* legs, bogies */}
      {[-1, 1].map((sx) =>
        [RAIL_SEA, RAIL_LAND].map((z) => (
          <React.Fragment key={`${sx}${z}`}>
            <Box p={[sx * legX, top / 2 + 1, z]} s={[1.7, top - 2, 1.7]} c={c} />
            <Box p={[sx * legX, 1.1, z]} s={[5, 1.7, 2.2]} c={dark} />
          </React.Fragment>
        )),
      )}
      {/* sill beams and portal beams */}
      {[RAIL_SEA, RAIL_LAND].map((z) => (
        <React.Fragment key={z}>
          <Box p={[0, 3.2, z]} s={[2 * legX, 1.6, 1.5]} c={c} />
          <Box p={[0, top, z]} s={[2 * legX + 1.7, 2, 1.9]} c={c} />
        </React.Fragment>
      ))}
      {[-1, 1].map((sx) => (
        <React.Fragment key={sx}>
          <Box p={[sx * legX, 19, CRANE_Z]} s={[1.4, 1.5, RAIL_SEA - RAIL_LAND]} c={c} />
          <Box p={[sx * legX, top, CRANE_Z]} s={[1.5, 1.8, RAIL_SEA - RAIL_LAND]} c={c} />
          <Beam a={[sx * legX, 19.5, RAIL_LAND]} b={[sx * legX, top - 1, CRANE_Z]} w={0.9} c={c} />
          <Beam a={[sx * legX, 19.5, RAIL_SEA]} b={[sx * legX, top - 1, CRANE_Z]} w={0.9} c={c} />
          {/* boom girders: out over the ship (+Z) and back over the quay */}
          <Box p={[sx * 3.4, top + 3, -4]} s={[1.5, 2.6, 96]} c={c} />
          {/* A-frame */}
          <Beam a={[sx * legX, top + 1, RAIL_SEA]} b={[sx * 2.2, apex[1], apex[2]]} w={1.3} c={c} />
          <Beam a={[sx * 3.4, top + 4, RAIL_LAND + 2]} b={[sx * 2.2, apex[1], apex[2]]} w={1} c={c} />
          {/* stays */}
          <Beam a={[sx * 2.2, apex[1], apex[2]]} b={[sx * 3.4, top + 4.2, 40]} w={0.5} c={dark} ol={false} />
          <Beam a={[sx * 2.2, apex[1], apex[2]]} b={[sx * 3.4, top + 4.2, 17]} w={0.5} c={dark} ol={false} />
          <Beam a={[sx * 2.2, apex[1], apex[2]]} b={[sx * 3.4, top + 4.2, -48]} w={0.5} c={dark} ol={false} />
        </React.Fragment>
      ))}
      {[-50, -30, 12, 28, 43].map((z) => (
        <Box key={z} p={[0, top + 3, z]} s={[6.8, 1.2, 1.2]} c={c} />
      ))}
      <Box p={[0, apex[1], apex[2]]} s={[6.4, 1.6, 1.6]} c={c} />
      {/* machinery house */}
      <Box p={[0, top + 8, -40]} s={[10, 7, 15]} c="#e4e1d6" />
      <Box p={[0, top + 11.8, -40]} s={[10.6, 0.7, 15.6]} c="#59616c" />
      {/* trolley, operator cab, cables, spreader */}
      <group position={[0, 0, cyc.z]}>
        <Box p={[0, TROLLEY_Y, 0]} s={[8.4, 1.4, 6]} c={dark} />
        <Box p={[5.6, TROLLEY_Y - 2.6, 1.2]} s={[2.4, 2.8, 3]} c="#e4e1d6" />
        <Glow p={[5.6, TROLLEY_Y - 2.9, 2.74]} s={[2, 1.4, 0.1]} c={dusk ? "#ffd98a" : "#22303f"} />
        {[-1, 1].map((sx) =>
          [-1, 1].map((sz) => (
            <mesh key={`${sx}${sz}`} position={[sx * 4.6, (TROLLEY_Y + cyc.y) / 2, sz * 0.9]} scale={[0.16, TROLLEY_Y - cyc.y, 0.16]}>
              <boxGeometry args={[1, 1, 1]} />
              <meshBasicMaterial color="#1d222b" />
            </mesh>
          )),
        )}
        <Box p={[0, cyc.y, 0]} s={[CL + 0.3, 0.6, CW + 0.3]} c="#e8c23a" />
        <Box p={[0, cyc.y + 0.9, 0]} s={[4, 1.2, 1.8]} c={dark} />
      </group>
      <OneBox p={cyc.box} c={boxColor} />
      {/* beacon */}
      <Cyl p={[0, apex[1] + 1.8, apex[2]]} r={0.5} h={2.2} c={dark} seg={8} />
      <mesh position={[0, apex[1] + 4.4, apex[2]]}>
        <sphereGeometry args={[2.1, 16, 12]} />
        <meshBasicMaterial color={BEACON[state]} toneMapped={false} />
      </mesh>
      <mesh position={[0, apex[1] + 4.4, apex[2]]}>
        <sphereGeometry args={[state === "ok" ? 4.2 : 5.6, 16, 12]} />
        <meshBasicMaterial color={BEACON[state]} transparent opacity={state === "ok" ? 0.22 : 0.34} depthWrite={false} toneMapped={false} />
      </mesh>
      {/* position fix: a ring with four crosshair marks around the base */}
      {ring > 0.01 ? (
        <group position={[0, 0.7, CRANE_Z]}>
          <mesh rotation={[Math.PI / 2, 0, 0]}>
            <torusGeometry args={[17, 0.45, 8, 56]} />
            <meshBasicMaterial color={SIG} transparent={ring < 1} opacity={ring} toneMapped={false} />
          </mesh>
          {[0, 1, 2, 3].map((k) => (
            <mesh key={k} position={[Math.cos((k * Math.PI) / 2) * 17, 0, Math.sin((k * Math.PI) / 2) * 17]} rotation={[0, (-k * Math.PI) / 2, 0]}>
              <boxGeometry args={[4, 0.5, 0.9]} />
              <meshBasicMaterial color={SIG} transparent={ring < 1} opacity={ring} toneMapped={false} />
            </mesh>
          ))}
        </group>
      ) : null}
    </group>
  );
};

// ---------- yard gantry, truck, light mast, clipboard ----------

const RTG_C = "#e6b52e";
const YardGantry: React.FC<{ x: number; z: number; t: number; ph: number; boxColor: string }> = ({ x, z, t, ph, boxColor }) => {
  const dark = "#3b4250";
  const H = 21;
  const span = 10.6;
  const tz = Math.sin(t * 0.21 + ph * 2.3) * 5.8;
  const hy = 16.2 - 1.6 * (0.5 + 0.5 * Math.sin(t * 0.33 + ph));
  return (
    <group position={[x + 24 * Math.sin(t * 0.09 + ph), GROUND, z]}>
      {[-1, 1].map((sz) => (
        <React.Fragment key={sz}>
          {[-1, 1].map((sx) => (
            <Box key={sx} p={[sx * 5, H / 2 + 0.8, sz * span]} s={[1, H - 1.6, 1]} c={RTG_C} />
          ))}
          <Box p={[0, 1.6, sz * span]} s={[13, 1.2, 1.2]} c={RTG_C} />
          {[-5, 5].map((wx) => (
            <Box key={wx} p={[wx, 0.75, sz * span]} s={[3.2, 1.5, 1.6]} c="#22262e" />
          ))}
        </React.Fragment>
      ))}
      {[-1, 1].map((sx) => (
        <Box key={sx} p={[sx * 5, H, 0]} s={[1.3, 1.8, 2 * span + 1.4]} c={RTG_C} />
      ))}
      <group position={[0, 0, tz]}>
        <Box p={[0, H + 1.3, 0]} s={[11.4, 1.2, 4.4]} c={dark} />
        <Box p={[3.6, H - 1.4, 2.6]} s={[2, 2.2, 2]} c="#e4e1d6" />
        {[-1, 1].map((sx) => (
          <mesh key={sx} position={[sx * 4.6, (H + hy) / 2, 0]} scale={[0.16, H - hy, 0.16]}>
            <boxGeometry args={[1, 1, 1]} />
            <meshBasicMaterial color="#1d222b" />
          </mesh>
        ))}
        <Box p={[0, hy, 0]} s={[CL + 0.3, 0.5, CW + 0.3]} c="#e8c23a" />
        <OneBox p={[0, hy - 0.25 - CH / 2, 0]} c={boxColor} />
      </group>
    </group>
  );
};

const Truck: React.FC<{ p: V3; yaw: number; c: string | null }> = ({ p, yaw, c }) => (
  <group position={p} rotation={[0, yaw, 0]}>
    <Box p={[5.4, 2.05, 0]} s={[2.5, 2.9, 2.5]} c="#e4e1d6" />
    <Glow p={[6.68, 2.6, 0]} s={[0.08, 1.1, 2.1]} c="#22303f" />
    <Box p={[-1.2, 1.15, 0]} s={[14, 0.45, 2.3]} c="#3b4250" />
    {[5.2, -5.2, -6.8].map((wx) => (
      <Box key={wx} p={[wx, 0.6, 0]} s={[1.2, 1.2, 2.6]} c="#1d2027" />
    ))}
    {c ? <OneBox p={[-2, 1.4 + CH / 2, 0]} c={c} /> : null}
  </group>
);

/** point on a rectangular loop (clockwise seen from above), s in meters */
const loopPoint = (x0: number, x1: number, zA: number, zB: number, s: number): [number, number] => {
  const W = x1 - x0;
  const H = Math.abs(zB - zA);
  const P = 2 * (W + H);
  let d = ((s % P) + P) % P;
  if (d < W) return [x0 + d, zA];
  d -= W;
  if (d < H) return [x1, lerp(zA, zB, d / H)];
  d -= H;
  if (d < W) return [x1 - d, zB];
  d -= W;
  return [x0, lerp(zB, zA, d / H)];
};
const LOOPS: { zA: number; zB: number; n: number }[] = [
  { zA: -36, zB: -50, n: 3 },
  { zA: -80, zB: -110, n: 3 },
  { zA: -140, zB: -170, n: 2 },
];
const ROAD_X = 134;

const Mast: React.FC<{ p: V3; lit: boolean }> = ({ p, lit }) => (
  <group position={p}>
    <Cyl p={[0, 16, 0]} r={0.45} r2={0.28} h={32} c="#7d848e" seg={8} />
    <Box p={[0, 32.4, 0]} s={[5.6, 1, 2]} c="#4b525d" />
    {[-1.8, 0, 1.8].map((x) => (
      <Glow key={x} p={[x, 31.82, 0]} s={[1.2, 0.2, 1.4]} c={lit ? "#fff0c0" : "#c9ced6"} />
    ))}
    {lit ? (
      <mesh position={[0, 31.4, 0]}>
        <sphereGeometry args={[4.5, 14, 10]} />
        <meshBasicMaterial color="#ffd98a" transparent opacity={0.22} depthWrite={false} />
      </mesh>
    ) : null}
  </group>
);

/** A big clipboard with a ruled checklist (boxes, lines and check marks only: no writing). */
const Clipboard: React.FC<{ p: V3; k: number; yaw: number }> = ({ p, k, yaw }) => {
  if (k < 0.01) return null;
  const s = 0.2 + 0.8 * k;
  return (
    <group position={p} rotation={[0, yaw, 0]} scale={[s, k, s]}>
      <group rotation={[-0.1, 0, 0]}>
        <Box p={[0, 6.2, 0]} s={[9, 12, 0.5]} c="#9a6a36" />
        <Box p={[0, 5.9, 0.3]} s={[7.8, 10.2, 0.14]} c="#f3efe2" />
        <Box p={[0, 11.7, 0.4]} s={[3.4, 1.5, 0.6]} c="#9aa0a8" />
        <Box p={[0, 12.5, 0.4]} s={[1.3, 0.7, 0.4]} c="#7d848e" />
        {[0, 1, 2, 3, 4, 5].map((i) => {
          const y = 9.6 - i * 1.45;
          return (
            <React.Fragment key={i}>
              <Glow p={[-2.9, y, 0.42]} s={[0.9, 0.9, 0.1]} c="#59616c" />
              <Glow p={[-2.9, y, 0.46]} s={[0.62, 0.62, 0.1]} c="#f3efe2" />
              <Glow p={[0.75, y, 0.42]} s={[i % 3 === 1 ? 4 : 5.2, 0.34, 0.1]} c="#59616c" />
              {i < 4 ? (
                <>
                  <Glow p={[-3.05, y - 0.08, 0.52]} s={[0.2, 0.55, 0.08]} c="#2e9c55" rot={[0, 0, 0.75]} />
                  <Glow p={[-2.62, y + 0.14, 0.52]} s={[0.2, 1.05, 0.08]} c="#2e9c55" rot={[0, 0, -0.6]} />
                </>
              ) : null}
            </React.Fragment>
          );
        })}
      </group>
    </group>
  );
};

/** small bright markers above every stack */
const Ticks: React.FC<{ o: number; full: number }> = ({ o, full }) => {
  const mesh = useMemo(() => {
    const g = new THREE.OctahedronGeometry(1.15, 0);
    g.scale(1, 1.35, 1);
    const m = new THREE.InstancedMesh(g, new THREE.MeshBasicMaterial({ color: SIG, toneMapped: false }), STACKS.length);
    m.frustumCulled = false;
    return m;
  }, []);
  useMemo(() => {
    const mat = new THREE.Matrix4();
    const q = new THREE.Quaternion();
    const v = new THREE.Vector3();
    const sc = new THREE.Vector3();
    const k = o > 0.01 ? 0.55 + 0.45 * o : 0;
    STACKS.forEach((s, i) => {
      const h = stackHeight(s, full);
      mat.compose(v.set(s.x, GROUND + h * TIER + 2.3, s.z), q, sc.setScalar(h > 0 ? k : 0));
      mesh.setMatrixAt(i, mat);
    });
    mesh.instanceMatrix.needsUpdate = true;
    const m = mesh.material as THREE.MeshBasicMaterial;
    m.transparent = o < 1;
    m.opacity = o;
    m.needsUpdate = true;
  }, [mesh, o, full]);
  return o > 0.01 ? <primitive object={mesh} /> : null;
};

// ---------- the scene ----------

type Mood = "day" | "dusk";
const SKY: Record<Mood, string> = {
  day: "linear-gradient(180deg, #5b8fc4 0%, #9cc3e0 46%, #d5e4ea 70%, #cfdde3 100%)",
  dusk: "linear-gradient(180deg, #2f3f6b 0%, #7a6c94 40%, #e59a6c 68%, #efb27c 100%)",
};
const QUEUE: ShipSpec[] = [
  { seed: 21, hull: "#3a2f3a" },
  { seed: 22, hull: "#27364a" },
  { seed: 23, hull: "#2f4a45" },
  { seed: 24, hull: "#4a2f2c" },
  { seed: 25, hull: "#27364a" },
];
/** where waiting ship i lies (a line leading out to sea, along the wide camera's view) */
export const portQueueSpot = (i: number): V3 => [70 - 46 * i + (i % 2 ? 14 : -14), 0, 150 + 132 * i];

export const Port: React.FC<{
  camera: CameraSpec;
  /** motion time in seconds: cranes' trolleys, yard trucks and the gantry move as a function of t (caller slows t for half pace) */
  t: number;
  /** 0..1: small bright position ticks above every container stack and a crosshair ring on each crane (GPS positions known) */
  ticks?: number;
  /** state of the 4 ship-to-shore cranes: ok = normal; slow = amber beacon light, moves at half rate; stop = red beacon, frozen */
  cranes?: [CraneState, CraneState, CraneState, CraneState];
  /** 0..1: how full the yard is (0 = normal working stacks 2-3 high with gaps, 1 = stacks 5 high, every slot full) */
  full?: number;
  /** number of ships waiting offshore in a line (0..5) */
  queue?: number;
  /** 0..1: a big clipboard standing on one container stack near the camera (manual tracking) */
  clipboard?: number;
  mood?: "day" | "dusk";
  /**
   * Optional: each crane's own motion time in seconds (overrides t and the half rate / freeze of `cranes`).
   * Use it when a crane changes state inside a shot, so its trolley slows or stops where it is instead of jumping.
   */
  craneT?: [number, number, number, number];
  children?: React.ReactNode;
}> = ({ camera, t, ticks = 0, cranes = ["ok", "ok", "ok", "ok"], full = 0, queue = 0, clipboard = 0, mood = "day", craneT, children }) => {
  const dusk = mood === "dusk";
  const fq = Math.round(clamp(full) * 200) / 200;
  const yard = useMemo<Cont[]>(() => {
    const out: Cont[] = [];
    for (const s of STACKS) {
      const h = stackHeight(s, fq);
      for (let L = 0; L < 5; L++) out.push({ p: [s.x, GROUND + L * TIER + CH / 2 + 0.03, s.z], c: s.cols[L], on: L < h });
    }
    return out;
  }, [fq]);
  const clipH = stackHeight(STACKS.find((s) => Math.abs(s.x - CLIP_STACK.x) < 1 && Math.abs(s.z - CLIP_STACK.z) < 1)!, fq);
  const sea = dusk ? "#35587a" : "#3d7ea6";
  const q = clamp(queue, 0, 5);
  return (
    <Scene3D
      camera={{ far: 5000, ...camera }}
      sky={SKY[mood]}
      fog={dusk ? "#e3a57a" : "#cfdde3"}
      fogRange={[500, 2600]}
      sun={dusk ? { position: [-80, 26, 60], color: "#ffb070", intensity: 2.1 } : { position: [70, 90, 80], color: "#fff2d8", intensity: 2.5 }}
    >
      {/* sea */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -3, 0]}>
        <planeGeometry args={[9000, 9000]} />
        <meshToonMaterial color={sea} />
      </mesh>
      {/* land: the quay apron (concrete), the yard (asphalt) */}
      <Box p={[0, -5, -1500]} s={[6000, 10, 3000]} c="#aaa89e" ol={false} />
      <Box p={[0, -4.4, 0.4]} s={[6000, 9.6, 1]} c="#77766f" ol={false} />
      <Box p={[0, 0.2, -0.9]} s={[420, 0.5, 1.2]} c="#d4b445" ol={false} />
      <Box p={[0, GROUND - 0.6, -113]} s={[300, 1.2, 142]} c="#6a6e77" ol={false} />
      {[RAIL_SEA, RAIL_LAND].map((z) => (
        <Box key={z} p={[0, 0.1, z]} s={[330, 0.3, 0.7]} c="#4b4f57" ol={false} />
      ))}
      {/* lane edges (thin raised strips, not paint: nothing coplanar) */}
      {[-50, -80, -110, -140, -170].map((z) =>
        [-2.6, 2.6].map((d) => <Box key={`${z}${d}`} p={[0, GROUND + 0.1, z + d]} s={[2 * ROAD_X + 8, 0.3, 0.6]} c="#9a9da3" ol={false} />),
      )}
      {[-36].map((z) => [-2.6, 2.6].map((d) => <Box key={`${z}${d}`} p={[0, 0.1, z + d]} s={[2 * ROAD_X + 8, 0.3, 0.6]} c="#8a8a82" ol={false} />))}
      {/* bollards */}
      {Array.from({ length: 13 }, (_, i) => (
        <Cyl key={i} p={[-120 + i * 20, 0.9, -2.2]} r={0.55} r2={0.7} h={1.3} c="#2b2f38" seg={8} />
      ))}
      {/* sheds and far hills behind the yard */}
      {[-170, 215].map((x) => (
        <React.Fragment key={x}>
          <Box p={[x, 7, -250]} s={[90, 14, 44]} c="#b9bcc0" />
          <Box p={[x, 14.8, -250]} s={[93, 1.6, 47]} c="#6f7f8e" />
        </React.Fragment>
      ))}
      {[-1300, -700, -150, 420, 1000].map((x, i) => (
        <mesh key={x} position={[x, -20, -1250 - (i % 2) * 160]} scale={[1, 0.2, 0.5]}>
          <sphereGeometry args={[420 + (i % 3) * 90, 18, 10]} />
          <meshBasicMaterial color={dusk ? "#6d6680" : "#8fa79a"} />
        </mesh>
      ))}

      {/* the ship alongside, and the ones waiting */}
      <Ship position={[0, 0, SHIP_Z]} spec={{ seed: 7, work: true }} lit={dusk} />
      {QUEUE.map((spec, i) => {
        const k = clamp(q - i);
        if (k <= 0) return null;
        const p = portQueueSpot(i);
        // a ship that is still arriving (fractional queue) slides in from far out
        return <Ship key={i} position={[p[0] - (1 - k) * 220, 0, p[2] + (1 - k) * 650]} spec={spec} lit={dusk} />;
      })}

      {/* cranes */}
      {PORT_CRANE_X.map((x, i) => {
        const st = cranes[i];
        const tc = craneT ? craneT[i] : st === "slow" ? t * 0.5 : t;
        const u = !craneT && st === "stop" ? (i % 2 ? 0.76 : 0.27) : tc / CYCLE + i * 0.27;
        return <Crane key={x} x={x} u={u} state={st} ring={ticks} boxColor={PALETTE[(i * 2 + 1) % PALETTE.length]} dusk={dusk} />;
      })}

      {/* the yard */}
      <Containers items={yard} />
      <Ticks o={clamp(ticks)} full={fq} />
      <YardGantry x={BLOCK_X[0]} z={BLOCK_Z[0]} t={t} ph={0.4} boxColor={PALETTE[1]} />
      <YardGantry x={BLOCK_X[2]} z={BLOCK_Z[1]} t={t} ph={2.6} boxColor={PALETTE[0]} />
      <YardGantry x={BLOCK_X[1]} z={BLOCK_Z[3]} t={t} ph={4.4} boxColor={PALETTE[4]} />
      {LOOPS.flatMap((L, li) =>
        Array.from({ length: L.n }, (_, k) => {
          const P = 2 * (2 * ROAD_X + Math.abs(L.zB - L.zA));
          const s = t * 8 + (k / L.n) * P + li * 61;
          const [x, z] = loopPoint(-ROAD_X, ROAD_X, L.zA, L.zB, s);
          const [xa, za] = loopPoint(-ROAD_X, ROAD_X, L.zA, L.zB, s - 5);
          const [xb, zb] = loopPoint(-ROAD_X, ROAD_X, L.zA, L.zB, s + 5);
          const y = z < -42 ? GROUND : lerp(0, GROUND, clamp((-36 - z) / 6));
          return <Truck key={`${li}${k}`} p={[x, y, z]} yaw={Math.atan2(-(zb - za), xb - xa)} c={(li + k) % 3 === 2 ? null : PALETTE[(li * 3 + k * 2) % PALETTE.length]} />;
        }),
      )}
      {[-104, -45.5, -6.5, 39, 104].map((x) => (
        <Mast key={x} p={[x, 0, -43.2]} lit={dusk} />
      ))}
      {[-42, 42].flatMap((x) => [-65, -125].map((z) => <Mast key={`${x}${z}`} p={[x, GROUND, z]} lit={dusk} />))}
      <Clipboard p={[CLIP_STACK.x, GROUND + clipH * TIER, CLIP_STACK.z]} k={clamp(clipboard)} yaw={Math.PI - 0.22} />
      {children}
    </Scene3D>
  );
};

export const PORT_CAMS: { wide: CameraSpec; top: CameraSpec; quay: CameraSpec; yard: CameraSpec } = {
  /** high behind the yard, looking out to sea: yard in front, cranes and ship behind it, the waiting ships in a line to the horizon */
  wide: { position: [240, 142, -335], target: [0, 0, -10], fov: 38 },
  /** straight down on the ship, the cranes and the yard */
  top: { position: [0, 440, -36], target: [0, 0, -78], fov: 40 },
  /** low over the water off the stern, looking along the ship at the cranes */
  quay: { position: [168, 16, 62], target: [-10, 27, -8], fov: 44 },
  /** from behind the yard, over the stacks toward the cranes (the clipboard stands on the near stack) */
  yard: { position: [62, 34, -236], target: [8, 16, -70], fov: 38 },
};
