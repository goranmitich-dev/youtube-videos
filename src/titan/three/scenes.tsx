import React, { useMemo } from "react";
import * as THREE from "three";
import { CameraSpec, Scene3D } from "../../gimli/three/World";
import { rand } from "../../gimli/three/toon";
import { camAt, orbit } from "../../molasses-alt/three/Waterfront";
import { Ol, useToon } from "../../soyuz11/three/Craft";
import { Sub, SUB_FOOT } from "./Sub";

export { camAt, orbit };
export type { CameraSpec };
export type V3 = [number, number, number];

/*
 * Titan scenes: the North Atlantic (calm morning, gray, choppy for the tow, dusk for the end card),
 * calm tropical water for the first hull, a dark studio for the hull models, just under the surface,
 * and a parking lot in winter. The support ship is generic and always far away: no name, no people.
 * Flat layers sit at least 0.2 m apart (no shared planes).
 */

export type Mood = "morning" | "gray" | "chop" | "dusk" | "tropic" | "studio" | "under" | "lot";

const SKIES: Record<Mood, { sky: string; fog: string; fogRange: [number, number]; sun: { position: V3; color: string; intensity: number }; sea: string; band: string }> = {
  morning: { sky: "linear-gradient(180deg, #55708f 0%, #8ba3b8 40%, #c9d3d6 66%, #e3ddcc 100%)", fog: "#cdd3d2", fogRange: [200, 1700], sun: { position: [60, 30, -40], color: "#fff0d8", intensity: 2.2 }, sea: "#55718c", band: "#7f97ab" },
  gray: { sky: "linear-gradient(180deg, #4d5c6e 0%, #7f8c99 45%, #b4bcc0 75%, #c6cac8 100%)", fog: "#b9c0c2", fogRange: [150, 1300], sun: { position: [40, 40, 30], color: "#eef2f5", intensity: 1.9 }, sea: "#4b6076", band: "#71859a" },
  chop: { sky: "linear-gradient(180deg, #3f4c5c 0%, #6d7a87 45%, #a3acb1 78%, #b4b9b8 100%)", fog: "#a9b1b4", fogRange: [120, 1000], sun: { position: [30, 40, 40], color: "#e6ecf2", intensity: 1.8 }, sea: "#3f5368", band: "#8497a8" },
  dusk: { sky: "linear-gradient(180deg, #141d3c 0%, #2f3a66 34%, #86607c 60%, #d98c62 78%, #f0c088 100%)", fog: "#c98f72", fogRange: [150, 1500], sun: { position: [-60, 12, -80], color: "#ffbf8a", intensity: 2.0 }, sea: "#3c4f72", band: "#7a7f9c" },
  tropic: { sky: "linear-gradient(180deg, #3f8fd0 0%, #8cc4e6 50%, #d9eef2 100%)", fog: "#cfe6ee", fogRange: [200, 1800], sun: { position: [40, 60, 30], color: "#fff6e0", intensity: 2.5 }, sea: "#2f9aa8", band: "#7fd0cf" },
  studio: { sky: "radial-gradient(ellipse at 50% 42%, #1c2b55 0%, #070b18 80%)", fog: "#0b1329", fogRange: [40, 200], sun: { position: [6, 10, 12], color: "#fff4e0", intensity: 2.6 }, sea: "#000", band: "#000" },
  under: { sky: "linear-gradient(180deg, #5fb0cf 0%, #2f7da6 16%, #12466e 46%, #071d38 78%, #040f1f 100%)", fog: "#12466e", fogRange: [14, 80], sun: { position: [4, 30, 6], color: "#d8f2ff", intensity: 2.4 }, sea: "#000", band: "#000" },
  lot: { sky: "linear-gradient(180deg, #6d7986 0%, #9aa3ab 50%, #c3c8ca 100%)", fog: "#b7bdc0", fogRange: [60, 420], sun: { position: [30, 40, 30], color: "#f2f4f6", intensity: 1.9 }, sea: "#000", band: "#000" },
};

/** Sea height (a slow swell) so floating things can bob with it. */
export const swell = (frame: number, x = 0, amp = 0.25) => Math.sin(frame / 38 + x * 0.05) * amp;

/** Flat toon sea with swell bands; `chop` adds short whitecaps. */
const Sea: React.FC<{ frame: number; color: string; band: string; chop?: boolean }> = ({ frame, color, band, chop }) => {
  const water = useToon(color);
  const bandM = useToon(band);
  const cap = useToon("#dfe6ea");
  const bands = useMemo(() => Array.from({ length: chop ? 150 : 80 }, (_, i) => ({ x: (rand(i) - 0.5) * 2400, z: (rand(i + 50) - 0.5) * 2400, l: 20 + rand(i + 9) * 70 })), [chop]);
  const caps = useMemo(() => Array.from({ length: 110 }, (_, i) => ({ x: (rand(i + 300) - 0.5) * 900, z: (rand(i + 350) - 0.5) * 900, l: 3 + rand(i + 39) * 6, ph: rand(i + 77) * 6.28 })), []);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} material={water}>
        <planeGeometry args={[8000, 8000]} />
      </mesh>
      {bands.map((b, i) => (
        <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[b.x + Math.sin(frame / (chop ? 40 : 90) + i) * (chop ? 6 : 3), 0.3, b.z]} material={bandM}>
          <planeGeometry args={[b.l, chop ? 1.1 : 1.5]} />
        </mesh>
      ))}
      {chop
        ? caps.map((c, i) => {
            const k = Math.max(0, Math.sin(frame / 22 + c.ph));
            return k > 0.05 ? (
              <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[c.x + frame * 0.04, 0.6, c.z]} scale={[k, 1, 1]} material={cap}>
                <planeGeometry args={[c.l, 0.7]} />
              </mesh>
            ) : null;
          })
        : null}
    </group>
  );
};

export const Ocean: React.FC<{ mood: Mood; camera: CameraSpec; frame: number; children?: React.ReactNode }> = ({ mood, camera, frame, children }) => {
  const s = SKIES[mood];
  const sea = mood !== "studio" && mood !== "under" && mood !== "lot";
  return (
    <Scene3D camera={{ ...camera, far: camera.far ?? 4000 }} sky={s.sky} fog={s.fog} fogRange={s.fogRange} sun={s.sun}>
      {sea ? <Sea frame={frame} color={s.sea} band={s.band} chop={mood === "chop"} /> : null}
      {children}
    </Scene3D>
  );
};

/** Dark studio for the hull models. */
export const Studio: React.FC<{ camera: CameraSpec; children?: React.ReactNode; table?: boolean; tableY?: number }> = ({ camera, children, table, tableY = -1.3 }) => {
  const disc = useToon("#1a2648");
  const rim = useToon("#2a3a68");
  return (
    <Scene3D camera={camera} sky={SKIES.studio.sky} fog={SKIES.studio.fog} fogRange={SKIES.studio.fogRange} sun={SKIES.studio.sun} studio>
      {table ? (
        <group position={[0, tableY, 0]}>
          <mesh material={disc}>
            <cylinderGeometry args={[2.6, 2.6, 0.12, 48]} />
          </mesh>
          <mesh position={[0, -0.2, 0]} material={rim}>
            <cylinderGeometry args={[2.75, 2.75, 0.14, 48]} />
          </mesh>
        </group>
      ) : null}
      {children}
    </Scene3D>
  );
};

/** A generic support ship, about 70 m, bow toward +X: dark hull, white house forward, open aft deck, A-frame and a stern ramp. */
export const SupportShip: React.FC<{ position?: V3; heading?: number; frame?: number }> = ({ position = [0, 0, 0], heading = 0, frame = 0 }) => {
  const hull = useToon("#23405f");
  const boot = useToon("#7a2a22");
  const white = useToon("#e9ecea");
  const glass = useToon("#22344a");
  const deck = useToon("#6c7480");
  const steel = useToon("#c9a23a");
  const bob = swell(frame, position[0], 0.25);
  return (
    <group position={[position[0], position[1] + bob, position[2]]} rotation={[0, heading, Math.sin(frame / 50) * 0.01]}>
      <mesh position={[0, 2.2, 0]} material={hull}>
        <boxGeometry args={[60, 5.6, 13]} />
        <Ol />
      </mesh>
      <mesh position={[30, 2.2, 0]} rotation={[0, Math.PI / 4, 0]} material={hull}>
        <boxGeometry args={[9.19, 5.6, 9.19]} />
        <Ol />
      </mesh>
      <mesh position={[0, -0.9, 0]} material={boot}>
        <boxGeometry args={[59.6, 0.8, 12.6]} />
      </mesh>
      <mesh position={[-4, 5.2, 0]} material={deck}>
        <boxGeometry args={[51, 0.4, 12.4]} />
      </mesh>
      {/* house and bridge, forward */}
      <mesh position={[16, 8.4, 0]} material={white}>
        <boxGeometry args={[17, 6.4, 11.4]} />
        <Ol />
      </mesh>
      <mesh position={[18, 13, 0]} material={white}>
        <boxGeometry args={[9, 3, 10.4]} />
        <Ol />
      </mesh>
      <mesh position={[22.6, 13.2, 0]} material={glass}>
        <boxGeometry args={[0.3, 1.3, 9.4]} />
      </mesh>
      <mesh position={[14, 16.2, 0]} material={hull}>
        <cylinderGeometry args={[1.1, 1.4, 3.6, 12]} />
        <Ol />
      </mesh>
      <mesh position={[19, 17.5, 0]} material={deck}>
        <cylinderGeometry args={[0.15, 0.15, 6, 6]} />
      </mesh>
      {/* crane amidships */}
      <mesh position={[-2, 8, 4]} material={steel}>
        <cylinderGeometry args={[0.5, 0.6, 5.4, 8]} />
      </mesh>
      <mesh position={[-7.5, 11, 4]} rotation={[0, 0, -0.18]} material={steel}>
        <boxGeometry args={[12, 0.6, 0.6]} />
      </mesh>
      {/* A-frame at the stern */}
      {[-1, 1].map((s) => (
        <mesh key={s} position={[-28, 9.2, s * 4.6]} rotation={[0, 0, 0.12]} material={steel}>
          <boxGeometry args={[0.6, 8, 0.6]} />
        </mesh>
      ))}
      <mesh position={[-28.5, 13.2, 0]} material={steel}>
        <boxGeometry args={[0.6, 0.6, 9.8]} />
      </mesh>
      {/* stern ramp down to the water */}
      <mesh position={[-33.2, 2.4, 0]} rotation={[0, 0, 0.5]} material={deck}>
        <boxGeometry args={[11, 0.4, 7]} />
        <Ol />
      </mesh>
    </group>
  );
};

/** The flat launch platform (two floats and a deck), optionally with the sub sitting on it. Low in the water. */
export const Platform: React.FC<{ position?: V3; heading?: number; frame?: number; sub?: boolean; subDy?: number; sink?: number; amp?: number; children?: React.ReactNode }> = ({ position = [0, 0, 0], heading = 0, frame = 0, sub = true, subDy = 0, sink = 0, amp = 0.2 }) => {
  const float = useToon("#b9c0c6");
  const deck = useToon("#59616c");
  const bob = swell(frame, position[0], amp);
  return (
    <group position={[position[0], position[1] + bob - sink, position[2]]} rotation={[Math.sin(frame / 31) * amp * 0.08, heading, Math.sin(frame / 43 + 1) * amp * 0.12]}>
      {[-1, 1].map((s) => (
        <mesh key={s} position={[0, 0.25, s * 2.5]} rotation={[0, 0, Math.PI / 2]} material={float}>
          <cylinderGeometry args={[0.55, 0.55, 10.5, 12]} />
          <Ol />
        </mesh>
      ))}
      <mesh position={[0, 0.75, 0]} material={deck}>
        <boxGeometry args={[9.4, 0.16, 4.6]} />
        <Ol />
      </mesh>
      {sub ? (
        <group position={[0, 0.85 + SUB_FOOT + subDy, 0]}>
          <Sub />
        </group>
      ) : null}
    </group>
  );
};

/** A tow line between two points, sagging a little. */
export const TowLine: React.FC<{ a: V3; b: V3 }> = ({ a, b }) => {
  const m = useMemo(() => new THREE.MeshBasicMaterial({ color: "#20252c" }), []);
  const geo = useMemo(() => {
    const mid: V3 = [(a[0] + b[0]) / 2, Math.min(a[1], b[1]) - 1.2, (a[2] + b[2]) / 2];
    const curve = new THREE.QuadraticBezierCurve3(new THREE.Vector3(...a), new THREE.Vector3(...mid), new THREE.Vector3(...b));
    return new THREE.TubeGeometry(curve, 16, 0.12, 5, false);
  }, [a, b]);
  return <mesh geometry={geo} material={m} />;
};

const Car: React.FC<{ x: number; z: number; rot?: number; color: string; snow?: number }> = ({ x, z, rot = 0, color, snow = 0 }) => {
  const body = useToon(color);
  const glass = useToon("#27323f");
  const tire = useToon("#1c1f24");
  const snowM = useToon("#f7fafc");
  return (
    <group position={[x, 0, z]} rotation={[0, rot, 0]}>
      <mesh position={[0, 0.42, 0]} material={tire}>
        <boxGeometry args={[3.4, 0.5, 1.84]} />
      </mesh>
      <mesh position={[0, 0.85, 0]} material={body}>
        <boxGeometry args={[4.3, 0.7, 1.8]} />
        <Ol />
      </mesh>
      <mesh position={[-0.2, 1.48, 0]} material={glass}>
        <boxGeometry args={[2.3, 0.62, 1.6]} />
        <Ol />
      </mesh>
      {snow > 0.01 ? (
        <>
          <mesh position={[-0.2, 1.8 + 0.07 * snow, 0]} material={snowM}>
            <boxGeometry args={[2.36, 0.14 * snow, 1.66]} />
          </mesh>
          <mesh position={[1.55, 1.21 + 0.05 * snow, 0]} material={snowM}>
            <boxGeometry args={[1.1, 0.1 * snow, 1.7]} />
          </mesh>
        </>
      ) : null}
    </group>
  );
};

/** A plain parking lot under a gray sky: a few parked cars, two shipping containers, the sub on its frame, uncovered. Snow settles with `snow` 0..1. */
export const ParkingLot: React.FC<{ camera: CameraSpec; snow?: number }> = ({ camera, snow = 0 }) => {
  const s = SKIES.lot;
  const ground = useToon("#6f7667");
  const asphalt = useToon("#4a4d54");
  const paint = useToon("#d9d7cc");
  const c1 = useToon("#8c3b2b");
  const c2 = useToon("#2f5d83");
  const shed = useToon("#9aa0a6");
  const roof = useToon("#5d646d");
  const pole = useToon("#3a3f47");
  const snowM = useToon("#f7fafc");
  const snowG = useToon("#eef2f5", { transparent: true, opacity: Math.min(0.92, snow * 0.92) });
  return (
    <Scene3D camera={{ ...camera, far: 2000 }} sky={s.sky} fog={s.fog} fogRange={s.fogRange} sun={s.sun}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.3, 0]} material={ground}>
        <planeGeometry args={[3000, 3000]} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} material={asphalt}>
        <planeGeometry args={[120, 70]} />
      </mesh>
      {Array.from({ length: 12 }, (_, i) => (
        <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[-33 + i * 3, 0.2, -22]} material={paint}>
          <planeGeometry args={[0.16, 5.5]} />
        </mesh>
      ))}
      {snow > 0.01 ? (
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.45, 0]} material={snowG}>
          <planeGeometry args={[3000, 3000]} />
        </mesh>
      ) : null}
      <Car x={-28.5} z={-22} rot={Math.PI / 2} color="#7d8791" snow={snow} />
      <Car x={-19.5} z={-22} rot={Math.PI / 2} color="#39506b" snow={snow} />
      <Car x={-10.5} z={-22.3} rot={-Math.PI / 2} color="#8a3a30" snow={snow} />
      <Car x={18} z={-21} rot={0.1} color="#d8d8d2" snow={snow} />
      {/* two shipping containers */}
      {[
        { x: 14, z: -6, r: 0.06, m: c1 },
        { x: 14.6, z: -10, r: 0, m: c2 },
      ].map((c, i) => (
        <group key={i} position={[c.x, 0, c.z]} rotation={[0, c.r, 0]}>
          <mesh position={[0, 1.3, 0]} material={c.m}>
            <boxGeometry args={[12.2, 2.6, 2.44]} />
            <Ol />
          </mesh>
          {snow > 0.01 ? (
            <mesh position={[0, 2.6 + 0.09 * snow, 0]} material={snowM}>
              <boxGeometry args={[12.3, 0.18 * snow, 2.54]} />
            </mesh>
          ) : null}
        </group>
      ))}
      {/* low sheds far behind */}
      <mesh position={[-20, 4, -52]} material={shed}>
        <boxGeometry args={[46, 8, 16]} />
        <Ol />
      </mesh>
      <mesh position={[-20, 8.4, -52]} material={roof}>
        <boxGeometry args={[47, 0.8, 17]} />
      </mesh>
      <mesh position={[38, 3, -56]} material={shed}>
        <boxGeometry args={[30, 6, 14]} />
        <Ol />
      </mesh>
      {[-30, 28].map((x) => (
        <group key={x} position={[x, 0, -30]}>
          <mesh position={[0, 4.5, 0]} material={pole}>
            <cylinderGeometry args={[0.12, 0.16, 9, 6]} />
          </mesh>
          <mesh position={[0.8, 9, 0]} material={pole}>
            <boxGeometry args={[2, 0.2, 0.4]} />
          </mesh>
        </group>
      ))}
      {/* the sub, uncovered, on timber blocks */}
      {[-2, 1.4].map((x) => (
        <mesh key={x} position={[x, 0.2, 0]} material={c1}>
          <boxGeometry args={[0.5, 0.4, 2.4]} />
        </mesh>
      ))}
      <group position={[0, 0.4 + SUB_FOOT, 0]}>
        <Sub snow={snow} />
      </group>
    </Scene3D>
  );
};
