import { Outlines } from "@react-three/drei";
import React, { useLayoutEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import { rand, toonGradient } from "../../gimli/three/toon";
import { CameraSpec, Scene3D } from "../../gimli/three/World";
import { colors } from "../theme";

/*
 * Boston's North End waterfront, January 1919, in low-poly toon. Units are meters; ground at y = 0.
 * +x is east (the harbor), +z is south. Commercial Street runs north-south at x ≈ 0..14 under the
 * elevated railway; the tank stands east of it on the waterfront lot; brick tenements to the west.
 * Winter daylight only. The tank never bursts in 3D: the break and the wave are 2D diagrams.
 */

export type V3 = [number, number, number];
const OUT = "#1a1c22";

export const TANK = { x: 42, z: 0, r: 13.7, h: 15.2 }; // 90 ft across, 50 ft tall
export const STREET = { x0: 0, x1: 14 };
export const EL = { x: 7, y: 7.5, w: 9 }; // elevated railway deck over the street
export const FIREHOUSE: V3 = [24, 0, 34];
export const SHORE_X = 66;
/** Point on the tank's west face, near the base: the manhole. */
export const MANHOLE: V3 = [TANK.x - TANK.r, 1.1, TANK.z + 3];

const useToon = (color: string, extra: Partial<THREE.MeshToonMaterialParameters> = {}) => {
  const g = toonGradient();
  return useMemo(() => new THREE.MeshToonMaterial({ color, gradientMap: g, ...extra }), [color, g]); // eslint-disable-line react-hooks/exhaustive-deps
};

/** Instanced boxes from a list of positions (optionally per-instance size). */
const Boxes: React.FC<{ list: V3[]; size: V3; material: THREE.Material; sizes?: V3[] }> = ({ list, size, material, sizes }) => {
  const ref = useRef<THREE.InstancedMesh>(null);
  const geo = useMemo(() => new THREE.BoxGeometry(...size), [size[0], size[1], size[2]]); // eslint-disable-line react-hooks/exhaustive-deps
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    list.forEach((p, i) => {
      const s = sizes ? sizes[i] : ([1, 1, 1] as V3);
      m.makeScale(s[0], s[1], s[2]).setPosition(p[0], p[1], p[2]);
      ref.current?.setMatrixAt(i, m);
    });
    if (ref.current) ref.current.instanceMatrix.needsUpdate = true;
  }, [list, sizes]);
  if (!list.length) return null;
  return <instancedMesh key={list.length} ref={ref} args={[geo, material, list.length]} frustumCulled={false} />;
};

// ---------- Ground, street and harbor ----------

const Ground: React.FC = () => {
  const lot = useToon("#9a9a90");
  const snow = useToon(colors.snow);
  const street = useToon(colors.street);
  const sea = useToon(colors.harbor);
  const deep = useToon(colors.harborDeep);
  const wharf = useToon("#7a6248");
  return (
    <group>
      {/* land: dirty winter ground with snow patches */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-1500 + SHORE_X / 2, -0.05, 0]} material={lot}>
        <planeGeometry args={[3000 + SHORE_X, 4000]} />
      </mesh>
      {[
        [30, -30, 18, 10],
        [52, 20, 10, 14],
        [-30, 40, 22, 12],
        [25, 52, 14, 8],
        [54, -40, 12, 9],
      ].map(([x, z, w, d], i) => (
        <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[x, -0.03, z]} material={snow}>
          <planeGeometry args={[w, d]} />
        </mesh>
      ))}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[(STREET.x0 + STREET.x1) / 2, -0.02, 0]} material={street}>
        <planeGeometry args={[STREET.x1 - STREET.x0, 2000]} />
      </mesh>
      {/* the harbor */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[SHORE_X + 150, -1.2, 0]} material={sea}>
        <planeGeometry args={[300, 4000]} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[SHORE_X + 1800, -1.3, 0]} material={deep}>
        <planeGeometry args={[3000, 4000]} />
      </mesh>
      {/* quay edge and a wharf out into the harbor */}
      <mesh position={[SHORE_X, -0.6, 0]} material={wharf}>
        <boxGeometry args={[1.2, 1.2, 2000]} />
      </mesh>
      <mesh position={[SHORE_X + 30, -0.3, -26]} material={wharf}>
        <boxGeometry args={[60, 0.6, 9]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
    </group>
  );
};

// ---------- The tank ----------

export type TankProps = {
  /** 0..1: the tank rising into place (construction). */
  built?: number;
  /** 0..1: brown streaks down the seams. */
  streaks?: number;
  /** 0..1: painted brown, band by band from the top. */
  paint?: number;
  /** Highlight the bottom ring. */
  bottomRing?: number;
};

const SEAMS = 7; // horizontal plate courses
const Tank: React.FC<TankProps> = ({ built = 1, streaks = 0, paint = 0, bottomRing = 0 }) => {
  const steel = useToon(colors.steel);
  const brown = useToon(colors.paintBrown);
  const seamM = useToon("#4b5157");
  const streakM = useToon(colors.molasses);
  const roofM = useToon("#6f767c");
  const glow = useToon(colors.redBright, { emissive: colors.redBright, emissiveIntensity: 0.4 });
  const h = TANK.h * Math.max(0.001, built);
  const course = TANK.h / SEAMS;
  // paint goes on top-down: course i (0 = bottom) is painted once paint passes its share
  const painted = (i: number) => paint * SEAMS >= SEAMS - i - 0.02;
  return (
    <group position={[TANK.x, 0, TANK.z]}>
      {Array.from({ length: SEAMS }, (_, i) => {
        const y0 = i * course;
        if (y0 >= h) return null;
        const ch = Math.min(course, h - y0);
        return (
          <mesh key={i} position={[0, y0 + ch / 2, 0]} material={painted(i) ? brown : steel}>
            <cylinderGeometry args={[TANK.r - i * 0.02, TANK.r - i * 0.02, ch, 48, 1, true]} />
          </mesh>
        );
      })}
      {/* seam rings (rivet lines) */}
      {Array.from({ length: SEAMS + 1 }, (_, i) =>
        i * course <= h + 0.01 ? (
          <mesh key={`s${i}`} position={[0, Math.min(i * course, h), 0]} rotation={[Math.PI / 2, 0, 0]} material={i === 1 && bottomRing > 0.5 ? glow : seamM}>
            <torusGeometry args={[TANK.r + 0.03, i === 1 && bottomRing > 0.5 ? 0.18 : 0.07, 4, 48]} />
          </mesh>
        ) : null,
      )}
      {/* vertical seams */}
      {Array.from({ length: 16 }, (_, k) => {
        const a = (k / 16) * Math.PI * 2;
        return (
          <mesh key={`v${k}`} position={[Math.cos(a) * (TANK.r + 0.03), h / 2, Math.sin(a) * (TANK.r + 0.03)]} rotation={[0, -a, 0]} material={seamM}>
            <boxGeometry args={[0.05, h, 0.12]} />
          </mesh>
        );
      })}
      {/* streaks: dark runs down from seams on the street side */}
      {streaks > 0.01
        ? Array.from({ length: 40 }, (_, k) => {
            const a = Math.PI * (0.5 + 1.0 * rand(k + 3));
            const top = Math.ceil((h / course) * (0.3 + 0.65 * rand(k + 40))) * course - 0.1;
            const len = top * (0.4 + 0.5 * rand(k + 70)) * streaks;
            return (
              <mesh key={`k${k}`} visible={!painted(Math.floor((top - len / 2) / course))} position={[Math.cos(a) * (TANK.r + 0.06), top - len / 2, Math.sin(a) * (TANK.r + 0.06)]} rotation={[0, -a, 0]} material={streakM}>
                <boxGeometry args={[0.06, len, 0.12 + 0.25 * rand(k)]} />
              </mesh>
            );
          })
        : null}
      {/* manhole on the west (street) side, near the base */}
      {built > 0.15 ? (
        <mesh position={[-TANK.r - 0.05, 1.1, 3]} rotation={[0, 0, Math.PI / 2]} material={seamM}>
          <cylinderGeometry args={[0.32, 0.32, 0.2, 20]} />
        </mesh>
      ) : null}
      {/* shallow roof */}
      {built > 0.98 ? (
        <mesh position={[0, h + 0.8, 0]} material={painted(SEAMS - 1) ? brown : roofM}>
          <coneGeometry args={[TANK.r + 0.15, 1.6, 48]} />
          <Outlines thickness={1} color={OUT} />
        </mesh>
      ) : null}
      {/* outline shell */}
      <mesh position={[0, h / 2, 0]}>
        <cylinderGeometry args={[TANK.r, TANK.r, h, 48]} />
        <meshBasicMaterial transparent opacity={0} depthWrite={false} />
        <Outlines thickness={1.2} color={OUT} />
      </mesh>
    </group>
  );
};

// ---------- Elevated railway ----------

const Elevated: React.FC<{ brokenSupport?: boolean }> = () => {
  const iron = useToon("#3f4a4e");
  const deck = useToon("#4d585c");
  const cols = useMemo(() => {
    const l: V3[] = [];
    for (let z = -400; z <= 400; z += 12) {
      l.push([EL.x - EL.w / 2 + 0.5, EL.y / 2, z]);
      l.push([EL.x + EL.w / 2 - 0.5, EL.y / 2, z]);
    }
    return l;
  }, []);
  const beams = useMemo(() => {
    const l: V3[] = [];
    for (let z = -400; z <= 400; z += 12) l.push([EL.x, EL.y - 0.5, z]);
    return l;
  }, []);
  return (
    <group>
      <Boxes list={cols} size={[0.5, EL.y, 0.5]} material={iron} />
      <Boxes list={beams} size={[EL.w, 0.6, 0.5]} material={iron} />
      <mesh position={[EL.x, EL.y, 0]} material={deck}>
        <boxGeometry args={[EL.w, 0.5, 800]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      {/* side girders */}
      {[-1, 1].map((s) => (
        <mesh key={s} position={[EL.x + (s * EL.w) / 2, EL.y + 0.6, 0]} material={iron}>
          <boxGeometry args={[0.3, 1.2, 800]} />
        </mesh>
      ))}
    </group>
  );
};

// ---------- Buildings ----------

const GableShed: React.FC<{ p: V3; w: number; d: number; h: number; color: string }> = ({ p, w, d, h, color }) => {
  const wall = useToon(color);
  const roof = useToon("#55524c");
  const roofGeo = useMemo(() => {
    const s = new THREE.Shape();
    s.moveTo(-w / 2 - 0.4, 0);
    s.lineTo(w / 2 + 0.4, 0);
    s.lineTo(0, w * 0.3);
    s.closePath();
    return new THREE.ExtrudeGeometry(s, { depth: d + 0.8, bevelEnabled: false });
  }, [w, d]);
  return (
    <group position={p}>
      <mesh position={[0, h / 2, 0]} material={wall}>
        <boxGeometry args={[w, h, d]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      <mesh position={[0, h, -d / 2 - 0.4]} material={roof} geometry={roofGeo}>
        <Outlines thickness={1} color={OUT} />
      </mesh>
    </group>
  );
};

/** Brick block with rows of windows (rows of small dark boxes on the street face). */
const Brick: React.FC<{ p: V3; w: number; d: number; floors: number; color: string; face?: 1 | -1; seed: number }> = ({ p, w, d, floors, color, face = 1, seed }) => {
  const wall = useToon(color);
  const win = useToon("#2a2f38");
  const trim = useToon("#d8ccb4");
  const h = floors * 3.2;
  const wins = useMemo(() => {
    const l: V3[] = [];
    const n = Math.max(2, Math.floor(w / 2.6));
    for (let f = 0; f < floors; f++)
      for (let i = 0; i < n; i++) {
        if (rand(seed * 31 + f * 7 + i) < 0.08) continue;
        l.push([(face * (d / 2 + 0.02)) as number, 1.6 + f * 3.2, -w / 2 + (i + 0.5) * (w / n)]);
      }
    return l;
  }, [w, d, floors, face, seed]);
  return (
    <group position={p}>
      <mesh position={[0, h / 2, 0]} material={wall}>
        <boxGeometry args={[d, h, w]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      <mesh position={[0, h + 0.2, 0]} material={trim}>
        <boxGeometry args={[d + 0.4, 0.4, w + 0.4]} />
      </mesh>
      <Boxes list={wins} size={[0.1, 1.5, 0.9]} material={win} />
    </group>
  );
};

const Firehouse: React.FC = () => {
  const brick = useToon(colors.brick);
  const door = useToon("#6b1f17");
  const trim = useToon("#e2d6bd");
  return (
    <group position={FIREHOUSE}>
      <mesh position={[0, 4.5, 0]} material={brick}>
        <boxGeometry args={[12, 9, 14]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      {/* hose tower */}
      <mesh position={[4, 8, -5]} material={brick}>
        <boxGeometry args={[3.2, 16, 3.2]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      <mesh position={[4, 16.4, -5]} material={trim}>
        <boxGeometry args={[3.8, 0.8, 3.8]} />
      </mesh>
      {/* two bay doors facing the street (west) */}
      {[-3, 3].map((z) => (
        <mesh key={z} position={[-6.05, 2.2, z]} material={door}>
          <boxGeometry args={[0.1, 4.2, 3.6]} />
        </mesh>
      ))}
      <mesh position={[-6.1, 9.2, 0]} material={trim}>
        <boxGeometry args={[0.2, 0.5, 14]} />
      </mesh>
    </group>
  );
};

const Tenements: React.FC = () => {
  const blocks = useMemo(() => {
    const out: { p: V3; w: number; d: number; floors: number; color: string; seed: number }[] = [];
    const palette = [colors.brick, colors.brickDark, "#8c5a44", "#a86a4e", "#7d4a3a"];
    let k = 0;
    for (let row = 0; row < 4; row++)
      for (let z = -120; z < 120; z += 0) {
        const w = 9 + rand(k * 3 + row) * 8;
        const floors = 3 + Math.floor(rand(k * 5 + 1) * 3);
        out.push({ p: [-12 - row * 22, 0, z + w / 2], w, d: 14, floors, color: palette[k % palette.length], seed: k });
        z += w + 0.4 + (rand(k + 11) < 0.15 ? 6 : 0);
        k++;
      }
    return out;
  }, []);
  return (
    <group>
      {blocks.map((b, i) => (
        <Brick key={i} {...b} face={1} />
      ))}
    </group>
  );
};

// ---------- Ship and pipeline ----------

const Ship: React.FC<{ pumping?: boolean }> = () => {
  const hull = useToon("#2e3238");
  const red = useToon("#7a2a22");
  const house = useToon("#e8e2d2");
  const funnel = useToon("#b0892f");
  return (
    <group position={[SHORE_X + 32, -1.2, -40]} rotation={[0, Math.PI / 2, 0]}>
      <mesh position={[0, 2.2, 0]} material={hull}>
        <boxGeometry args={[10, 4.4, 70]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      <mesh position={[0, 0.4, 0]} material={red}>
        <boxGeometry args={[10.1, 0.8, 70.1]} />
      </mesh>
      <mesh position={[0, 6, 12]} material={house}>
        <boxGeometry args={[8, 3.2, 10]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      <mesh position={[0, 9.5, 14]} material={funnel}>
        <cylinderGeometry args={[1.2, 1.2, 4, 16]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      {[-24, -8, 28].map((z) => (
        <mesh key={z} position={[0, 9, z]} material={hull}>
          <cylinderGeometry args={[0.2, 0.2, 10, 8]} />
        </mesh>
      ))}
    </group>
  );
};

const Pipe: React.FC = () => {
  const m = useToon("#3a3d40");
  const pts = useMemo(
    () => new THREE.CatmullRomCurve3([new THREE.Vector3(SHORE_X + 27, 2.5, -30), new THREE.Vector3(SHORE_X + 2, 1.2, -26), new THREE.Vector3(TANK.x + TANK.r * 0.7, 1.2, -10), new THREE.Vector3(TANK.x + TANK.r * 0.62, 14.5, -8)]),
    [],
  );
  return (
    <mesh material={m}>
      <tubeGeometry args={[pts, 40, 0.35, 8, false]} />
    </mesh>
  );
};

// ---------- The whole scene ----------

export type Mood = "winter" | "warm";
const MOODS: Record<Mood, { sky: string; fog: string; sun: { position: V3; color: string; intensity: number } }> = {
  winter: { sky: "linear-gradient(180deg, #7f9bb5 0%, #b3c3cf 50%, #dde2e2 100%)", fog: "#d2d8da", sun: { position: [80, 120, 160], color: "#fff4e0", intensity: 2.2 } },
  warm: { sky: "linear-gradient(180deg, #6f9cc4 0%, #a9c6da 50%, #e6e3d4 100%)", fog: "#d9dcd3", sun: { position: [60, 160, 140], color: "#fff1d4", intensity: 2.5 } },
};

export const WaterfrontScene: React.FC<{
  camera: CameraSpec;
  mood?: Mood;
  tank?: TankProps | false;
  ship?: boolean;
  children?: React.ReactNode;
}> = ({ camera, mood = "winter", tank = {}, ship = true, children }) => {
  const M = MOODS[mood];
  return (
    <Scene3D camera={{ far: 5000, ...camera }} sky={M.sky} fog={M.fog} fogRange={[220, 1400]} sun={M.sun}>
      <Ground />
      <Elevated />
      <Tenements />
      <Firehouse />
      <GableShed p={[52, 0, -52]} w={14} d={30} h={6} color="#8c7b62" />
      <GableShed p={[52, 0, 52]} w={14} d={26} h={6} color="#7f7464" />
      <GableShed p={[24, 0, -40]} w={10} d={18} h={5} color="#94826a" />
      {tank ? <Tank {...tank} /> : null}
      {tank && ship ? <Pipe /> : null}
      {ship ? <Ship /> : null}
      {children}
    </Scene3D>
  );
};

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
