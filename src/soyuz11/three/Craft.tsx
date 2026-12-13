import { Line, Outlines } from "@react-three/drei";
import React, { useLayoutEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import { toonGradient } from "../../vasa/three/toon";
import { rng } from "../../orbit/three/Space";
import { colors } from "../theme";

export type V3 = [number, number, number];
const OUT = "#14161c";

export const useToon = (color: string, extra: Partial<THREE.MeshToonMaterialParameters> = {}) => {
  const g = toonGradient();
  return useMemo(() => new THREE.MeshToonMaterial({ color, gradientMap: g, ...extra }), [color, g, extra.emissive, extra.emissiveIntensity, extra.transparent, extra.opacity]); // eslint-disable-line react-hooks/exhaustive-deps
};

/** Gold glow mixed in when a part is highlighted (0..1). */
const useHi = (color: string, hi: number) =>
  useToon(color, hi > 0 ? { emissive: colors.gold, emissiveIntensity: 0.55 * hi } : {});

// ---------- Soyuz 7K-OKS (built nose-up along +Y; 1 unit = 1 m) ----------

export type SoyuzProps = {
  /** 0..1: modules pull apart along the axis (exploded view). */
  explode?: number;
  /** Separation after deorbit: orbital module (front) and service module (back) drift off, metres. */
  sepFront?: number;
  sepBack?: number;
  /** Highlight a module (0..1 each). */
  hiOrbital?: number;
  hiDescent?: number;
  hiService?: number;
  /** Show only the descent module. */
  descentOnly?: boolean;
  /** Heat-shield char (0..1) and entry glow (0..1). */
  char?: number;
  glow?: number;
  /** Engine burn glow at the back (0..1). */
  burn?: number;
};

export const SM_LEN = 2.3;
export const DM_LEN = 2.1;
export const OM_R = 1.1;

const Panel: React.FC<{ side: 1 | -1 }> = ({ side }) => {
  const cell = useToon(colors.panel);
  const frame = useToon("#c9ccd2");
  return (
    <group position={[side * (1.15 + 1.85), -1.25, 0]}>
      <mesh material={cell}>
        <boxGeometry args={[3.5, 1.55, 0.05]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      {[-0.9, 0, 0.9].map((x) => (
        <mesh key={x} position={[x, 0, 0.04]} material={frame}>
          <boxGeometry args={[0.04, 1.55, 0.02]} />
        </mesh>
      ))}
      <mesh position={[-side * 1.8, 0, 0]} material={frame}>
        <boxGeometry args={[0.3, 0.12, 0.12]} />
      </mesh>
    </group>
  );
};

export const Soyuz: React.FC<SoyuzProps> = ({ explode = 0, sepFront = 0, sepBack = 0, hiOrbital = 0, hiDescent = 0, hiService = 0, descentOnly = false, char = 0.35, glow = 0, burn = 0 }) => {
  const hull = useHi(colors.hull, hiService);
  const skirt = useHi(colors.hullDark, hiService);
  const dm = useHi("#b8b39e", hiDescent);
  const om = useHi(colors.hull, hiOrbital);
  const probe = useToon("#d9d6cc");
  const shield = useToon(new THREE.Color(colors.shield).lerp(new THREE.Color("#1d1712"), char).getStyle());
  const win = useToon("#1b2333");
  const glowM = useMemo(() => new THREE.MeshBasicMaterial({ color: "#ffb15c", transparent: true, opacity: 0.55 * glow, depthWrite: false, side: THREE.BackSide }), [glow]);
  const burnM = useMemo(() => new THREE.MeshBasicMaterial({ color: "#ffd18a", transparent: true, opacity: 0.8 * burn, depthWrite: false }), [burn]);
  const e = explode * 1.6;
  return (
    <group>
      {/* service module */}
      {!descentOnly ? (
        <group position={[0, -e - sepBack, 0]}>
          <mesh position={[0, -SM_LEN / 2, 0]} material={hull}>
            <cylinderGeometry args={[1.12, 1.12, SM_LEN - 0.6, 24]} />
            <Outlines thickness={1} color={OUT} />
          </mesh>
          <mesh position={[0, -SM_LEN + 0.3, 0]} material={skirt}>
            <cylinderGeometry args={[1.12, 1.36, 0.6, 24]} />
            <Outlines thickness={1} color={OUT} />
          </mesh>
          <mesh position={[0, -0.12, 0]} material={skirt}>
            <cylinderGeometry args={[1.0, 1.12, 0.24, 24]} />
          </mesh>
          <Panel side={1} />
          <Panel side={-1} />
          {burn > 0 ? (
            <mesh position={[0, -SM_LEN - 1.1, 0]} rotation={[Math.PI, 0, 0]} material={burnM}>
              <coneGeometry args={[0.5, 2.2, 16, 1, true]} />
            </mesh>
          ) : null}
        </group>
      ) : null}
      {/* descent module: heat shield down, bell narrowing up */}
      <group>
        <mesh position={[0, -0.07, 0]} material={shield}>
          <cylinderGeometry args={[1.08, 1.02, 0.12, 24]} />
          <Outlines thickness={1} color={OUT} />
        </mesh>
        <mesh position={[0, DM_LEN * 0.42, 0]} material={dm}>
          <cylinderGeometry args={[0.82, 1.08, DM_LEN * 0.84, 24]} />
          <Outlines thickness={1} color={OUT} />
        </mesh>
        <mesh position={[0, DM_LEN * 0.84, 0]} material={dm}>
          <sphereGeometry args={[0.82, 24, 10, 0, Math.PI * 2, 0, Math.PI / 2]} />
          <Outlines thickness={1} color={OUT} />
        </mesh>
        <mesh position={[0.62, DM_LEN * 0.55, 0.6]} rotation={[0, Math.PI / 4, 0]} material={win}>
          <boxGeometry args={[0.04, 0.22, 0.22]} />
        </mesh>
        {glow > 0 ? (
          <mesh position={[0, 0.6, 0]} scale={[1.45, 1.25 + glow * 0.4, 1.45]} material={glowM}>
            <sphereGeometry args={[1.15, 20, 14]} />
          </mesh>
        ) : null}
      </group>
      {/* orbital module */}
      {!descentOnly ? (
        <group position={[0, e + sepFront, 0]}>
          <mesh position={[0, DM_LEN + OM_R * 0.92, 0]} material={om}>
            <sphereGeometry args={[OM_R, 24, 16]} />
            <Outlines thickness={1} color={OUT} />
          </mesh>
          <mesh position={[0, DM_LEN + OM_R * 1.92 + 0.3, 0]} material={probe}>
            <cylinderGeometry args={[0.08, 0.3, 0.6, 12]} />
            <Outlines thickness={1} color={OUT} />
          </mesh>
          {[-1, 1].map((s) => (
            <mesh key={s} position={[s * 0.9, DM_LEN + OM_R * 1.5, 0.3]} rotation={[0, 0, s * 0.9]} material={probe}>
              <cylinderGeometry args={[0.02, 0.02, 1.2, 6]} />
            </mesh>
          ))}
        </group>
      ) : null}
    </group>
  );
};

// ---------- Salyut 1 (along +Y, docking port up) ----------

export const SALYUT_PORT_Y = 3.6;

export const Salyut: React.FC<{ lights?: number; shake?: number; fire?: number }> = ({ lights = 0, shake = 0, fire = 0 }) => {
  const white = useToon("#dcdccf");
  const green = useToon("#9aa58f");
  const dark = useToon("#5a6158");
  const cell = useToon(colors.panel);
  const lit = useToon("#ffe39a", { emissive: "#ffd36a", emissiveIntensity: lights });
  const fireM = useToon(colors.redBright, { emissive: colors.redBright, emissiveIntensity: 0.9 * fire });
  const seg = (r0: number, r1: number, y0: number, y1: number, m: THREE.Material, key: string) => (
    <mesh key={key} position={[0, (y0 + y1) / 2, 0]} material={m}>
      <cylinderGeometry args={[r1, r0, y1 - y0, 24]} />
      <Outlines thickness={1} color={OUT} />
    </mesh>
  );
  const panels = (y: number, w: number, key: string) =>
    [-1, 1].map((s) => (
      <group key={key + s} position={[s * (1.2 + w / 2), y, 0]}>
        <mesh material={cell}>
          <boxGeometry args={[w, 1.7, 0.05]} />
          <Outlines thickness={1} color={OUT} />
        </mesh>
      </group>
    ));
  return (
    <group position={[Math.sin(shake * 40) * 0.03 * shake, 0, 0]}>
      {/* docking cone (drogue) */}
      {seg(0.95, 0.5, 2.9, 3.6, dark, "cone")}
      {seg(1.0, 1.0, 0, 2.9, white, "tc")}
      {panels(1.6, 3.6, "fp")}
      {seg(1.0, 1.45, -0.6, 0, green, "t1")}
      {seg(1.45, 1.45, -4.1, -0.6, white, "ms")}
      {seg(1.45, 2.1, -5.1, -4.1, green, "t2")}
      {seg(2.1, 2.1, -9.6, -5.1, white, "ml")}
      {seg(2.1, 1.1, -10.1, -9.6, dark, "t3")}
      {seg(1.1, 1.1, -12.0, -10.1, green, "pm")}
      {panels(-11.0, 3.4, "rp")}
      {/* portholes */}
      {[-1.6, -2.8].map((y) => (
        <mesh key={y} position={[0, y, 1.44]} material={lit}>
          <boxGeometry args={[0.28, 0.28, 0.04]} />
        </mesh>
      ))}
      {[-6.2, -7.6].map((y) => (
        <mesh key={y} position={[0, y, 2.09]} material={lit}>
          <boxGeometry args={[0.32, 0.32, 0.04]} />
        </mesh>
      ))}
      {fire > 0 ? (
        <mesh position={[1.46, -2.2, 0]} material={fireM}>
          <sphereGeometry args={[0.18, 10, 8]} />
        </mesh>
      ) : null}
    </group>
  );
};

// ---------- Soyuz launcher (R-7 family), nose up from y = 0 ----------

export const Rocket: React.FC<{ flame?: number; f?: number }> = ({ flame = 0, f = 0 }) => {
  const body = useToon("#c9cbc4");
  const dark = useToon("#5b5f5a");
  const fl = useMemo(() => new THREE.MeshBasicMaterial({ color: "#ffcf7a", transparent: true, opacity: 0.9 * flame, depthWrite: false }), [flame]);
  const fl2 = useMemo(() => new THREE.MeshBasicMaterial({ color: "#ff8a3a", transparent: true, opacity: 0.55 * flame, depthWrite: false }), [flame]);
  const flick = 1 + 0.08 * Math.sin(f * 1.7) + 0.05 * Math.sin(f * 3.1);
  return (
    <group>
      <mesh position={[0, 14, 0]} material={body}>
        <cylinderGeometry args={[1.35, 1.35, 26, 20]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      <mesh position={[0, 29.5, 0]} material={body}>
        <cylinderGeometry args={[1.3, 1.3, 5, 20]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      <mesh position={[0, 34.5, 0]} material={body}>
        <cylinderGeometry args={[0.5, 1.4, 5, 20]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      <mesh position={[0, 38.5, 0]} material={dark}>
        <cylinderGeometry args={[0.08, 0.2, 3, 8]} />
      </mesh>
      {[0, 1, 2, 3].map((i) => {
        const a = (i * Math.PI) / 2 + Math.PI / 4;
        return (
          <group key={i} position={[Math.cos(a) * 2.3, 0, Math.sin(a) * 2.3]} rotation={[Math.sin(a) * 0.07, 0, -Math.cos(a) * 0.07]}>
            <mesh position={[0, 9.5, 0]} material={body}>
              <cylinderGeometry args={[0.25, 1.3, 19, 16]} />
              <Outlines thickness={1} color={OUT} />
            </mesh>
            {flame > 0 ? (
              <>
                <mesh position={[0, -4 * flick, 0]} rotation={[Math.PI, 0, 0]} material={fl}>
                  <coneGeometry args={[0.9, 8 * flick, 12, 1, true]} />
                </mesh>
                <mesh position={[0, -6 * flick, 0]} rotation={[Math.PI, 0, 0]} material={fl2}>
                  <coneGeometry args={[1.5, 12 * flick, 12, 1, true]} />
                </mesh>
              </>
            ) : null}
          </group>
        );
      })}
      {flame > 0 ? (
        <mesh position={[0, -5 * flick, 0]} rotation={[Math.PI, 0, 0]} material={fl}>
          <coneGeometry args={[1.0, 10 * flick, 12, 1, true]} />
        </mesh>
      ) : null}
    </group>
  );
};

// ---------- Moon ----------

export const Moon: React.FC<{ r?: number }> = ({ r = 10 }) => {
  const geo = useMemo(() => {
    const g = new THREE.IcosahedronGeometry(r, 18);
    const pos = g.attributes.position as THREE.BufferAttribute;
    const rand = rng(7);
    const craters = Array.from({ length: 40 }, () => {
      const u = rand() * 2 - 1;
      const t = rand() * Math.PI * 2;
      const s = Math.sqrt(1 - u * u);
      return { c: new THREE.Vector3(s * Math.cos(t), u, s * Math.sin(t)), size: 0.05 + rand() * 0.18 };
    });
    const v = new THREE.Vector3();
    const col: number[] = [];
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i).normalize();
      let h = 0;
      let mare = 0;
      for (const k of craters) {
        const d = v.distanceTo(k.c) / k.size;
        if (d < 1.3) h += d < 1 ? -0.035 * (1 - d * d) : 0.02 * (1.3 - d);
        if (k.size > 0.17 && d < 1.6) mare = 1;
      }
      v.multiplyScalar(r * (1 + h));
      pos.setXYZ(i, v.x, v.y, v.z);
      const b = mare ? 0.42 : 0.62 + h * 2;
      col.push(b, b, b * 0.98);
    }
    g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
    g.computeVertexNormals();
    return g;
  }, [r]);
  return (
    <mesh geometry={geo}>
      <meshStandardMaterial vertexColors flatShading roughness={1} />
    </mesh>
  );
};

// ---------- Recovery helicopter (generic, far away only) ----------

export const Helicopter: React.FC<{ rotor?: number }> = ({ rotor = 0 }) => {
  const body = useToon("#6f7a5a");
  const dark = useToon("#2c3026");
  return (
    <group>
      <mesh position={[0, 1.5, 0]} rotation={[0, 0, Math.PI / 2]} material={body}>
        <capsuleGeometry args={[1.2, 6, 6, 12]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      <mesh position={[-6.5, 2.0, 0]} rotation={[0, 0, Math.PI / 2 - 0.08]} material={body}>
        <cylinderGeometry args={[0.25, 0.5, 6, 8]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      <mesh position={[0, 3.0, 0]} rotation={[0, rotor, 0]} material={dark}>
        <boxGeometry args={[16, 0.06, 0.35]} />
      </mesh>
      <mesh position={[0, 3.0, 0]} rotation={[0, rotor + Math.PI / 2, 0]} material={dark}>
        <boxGeometry args={[16, 0.06, 0.35]} />
      </mesh>
    </group>
  );
};

// ---------- Parachute ----------

/** Canopy above a point with shroud lines down to it. open 0..1. */
export const Parachute: React.FC<{ open?: number; height?: number; collapse?: number }> = ({ open = 1, height = 9, collapse = 0 }) => {
  const orange = useToon(colors.chute, { side: THREE.DoubleSide } as Partial<THREE.MeshToonMaterialParameters>);
  const white = useToon(colors.chuteWhite, { side: THREE.DoubleSide } as Partial<THREE.MeshToonMaterialParameters>);
  const R = 0.6 + 5.4 * open;
  const gores = 12;
  const lines = Array.from({ length: 12 }, (_, i) => {
    const a = (i / 12) * Math.PI * 2;
    return [[Math.cos(a) * R * 0.98, height - collapse * height * 0.9, Math.sin(a) * R * 0.98] as V3, [0, 2.2, 0] as V3];
  });
  return (
    <group>
      <group position={[collapse * 4, (height - collapse * height) + collapse * 0.4, 0]} rotation={[0, 0, -collapse * 0.25]} scale={[1, (0.75 + 0.25 * open) * (1 - collapse * 0.85), 1]}>
        {Array.from({ length: gores }, (_, i) => (
          <mesh key={i} material={i % 2 ? orange : white} position={[0, -R * 0.15, 0]}>
            <sphereGeometry args={[R, 4, 8, (i / gores) * Math.PI * 2, (Math.PI * 2) / gores, 0, Math.PI / 2.3]} />
          </mesh>
        ))}
      </group>
      {collapse < 0.5
        ? lines.map((l, i) => <Line key={i} points={l} color="#3a3a3a" lineWidth={1} transparent opacity={1 - collapse * 2} />)
        : null}
    </group>
  );
};

// ---------- Steppe ground ----------

const Tufts: React.FC<{ seed?: number; n?: number; spread?: number }> = ({ seed = 3, n = 900, spread = 260 }) => {
  const ref = useRef<THREE.InstancedMesh>(null);
  // Flat (unlit) color: toon bands on tiny cones flip from frame to frame under a moving camera.
  const mat = useMemo(() => new THREE.MeshBasicMaterial({ color: "#665a2c" }), []);
  const geo = useMemo(() => new THREE.ConeGeometry(0.22, 0.45, 5), []);
  useLayoutEffect(() => {
    const r = rng(seed);
    const m = new THREE.Matrix4();
    for (let i = 0; i < n; i++) {
      const x = (r() - 0.5) * spread;
      const z = (r() - 0.5) * spread;
      const s = 0.5 + r() * 0.9;
      m.makeScale(s, s * (0.6 + r() * 0.8), s).setPosition(x, 0.2, z);
      ref.current?.setMatrixAt(i, m);
    }
    if (ref.current) ref.current.instanceMatrix.needsUpdate = true;
  }, [seed, n, spread]);
  return <instancedMesh ref={ref} args={[geo, mat, n]} frustumCulled={false} />;
};

export const Steppe: React.FC = () => {
  const ground = useToon(colors.steppe);
  const far = useToon(colors.steppeDark);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.3, 0]} material={ground}>
        <planeGeometry args={[3000, 3000]} />
      </mesh>
      {/* low far ridges */}
      {[
        [-400, -900, 220, 18],
        [300, -1000, 300, 26],
        [900, -700, 260, 14],
      ].map(([x, z, w, h], i) => (
        <mesh key={i} position={[x, -0.3, z]} scale={[w, h, w * 0.5]} material={far}>
          <sphereGeometry args={[1, 12, 6, 0, Math.PI * 2, 0, Math.PI / 2]} />
        </mesh>
      ))}
      <Tufts />
    </group>
  );
};

/** Tiny faceless figure (only ever seen far away). */
export const Figure: React.FC<{ position: V3 }> = ({ position }) => {
  const m = useToon("#2b2f2a");
  return (
    <group position={position}>
      <mesh position={[0, 0.85, 0]} material={m}>
        <capsuleGeometry args={[0.22, 0.9, 4, 8]} />
      </mesh>
      <mesh position={[0, 1.65, 0]} material={m}>
        <sphereGeometry args={[0.17, 8, 6]} />
      </mesh>
    </group>
  );
};
