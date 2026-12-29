import { Line } from "@react-three/drei";
import React, { useMemo } from "react";
import * as THREE from "three";
import { Earth, ll, R, SpaceCanvas, spinFor, Stars } from "../../solarstorm/three/Space";
import type { V3 } from "../../solarstorm/three/Space";
import { colors } from "../theme";

/*
 * Space scenes for the GPS video: the Earth with a navigation constellation on tilted rings (not to scale),
 * a close-up satellite (no logos, no names), the ground dish in Colorado and its upload beam.
 *
 * A satellite's state is a number: 0 = OK (white, blue signal), 1 = BAD (amber: broadcasting wrong data),
 * 2 = UNHEALTHY (gray with a small red flag: switched off on purpose). Fractions blend between them.
 */

export { Earth, ll, R, SpaceCanvas, spinFor, Stars };
export type { V3 };
const D2R = Math.PI / 180;

export type Layout = { planes: number; perPlane: number; inc: number; r: number; phase?: number };
/** GPS as drawn here: six rings of five. Real GPS flies about 4.2 Earth radii out; the rings are pulled in so both fit the frame. */
export const GPS: Layout = { planes: 6, perPlane: 5, inc: 55, r: R * 2.7 };
/** Russia's system as drawn: three rings of eight, steeper. */
export const GLONASS: Layout = { planes: 3, perPlane: 8, inc: 64.8, r: R * 2.45, phase: 0.4 };
/** Europe's system as drawn: three rings of eight. */
export const GALILEO: Layout = { planes: 3, perPlane: 8, inc: 56, r: R * 2.9, phase: 1.1 };

export const satCount = (L: Layout = GPS) => L.planes * L.perPlane;

/** Position of satellite i at motion time t (seconds; the rings turn slowly). `along` shifts it along its orbit (radians). */
export const satPos = (i: number, t: number, L: Layout = GPS, along = 0): V3 => {
  const plane = Math.floor(i / L.perPlane);
  const slot = i % L.perPlane;
  const raan = (plane / L.planes) * Math.PI * 2 + (L.phase ?? 0);
  const a = (slot / L.perPlane) * Math.PI * 2 + plane * 0.61 + t * 0.05 + along;
  const x = Math.cos(a);
  const y = Math.sin(a);
  const ci = Math.cos(L.inc * D2R);
  const si = Math.sin(L.inc * D2R);
  const cr = Math.cos(raan);
  const sr = Math.sin(raan);
  return [L.r * (cr * x - sr * ci * y), L.r * (si * y), L.r * (-sr * x - cr * ci * y)];
};

const ringPoints = (plane: number, L: Layout): V3[] => {
  const raan = (plane / L.planes) * Math.PI * 2 + (L.phase ?? 0);
  const ci = Math.cos(L.inc * D2R);
  const si = Math.sin(L.inc * D2R);
  const cr = Math.cos(raan);
  const sr = Math.sin(raan);
  return Array.from({ length: 97 }, (_, k) => {
    const a = (k / 96) * Math.PI * 2;
    const x = Math.cos(a);
    const y = Math.sin(a);
    return [L.r * (cr * x - sr * ci * y), L.r * (si * y), L.r * (-sr * x - cr * ci * y)] as V3;
  });
};

const C_OK = new THREE.Color("#f2f5fa");
const C_BAD = new THREE.Color(colors.warn);
const C_OFF = new THREE.Color("#5d6578");
const stateColor = (s: number) => (s <= 1 ? C_OK.clone().lerp(C_BAD, Math.max(0, s)) : C_BAD.clone().lerp(C_OFF, Math.min(1, s - 1)));
const E_OK = new THREE.Color(colors.sig);
const stateGlow = (s: number) => (s <= 1 ? E_OK.clone().lerp(C_BAD, Math.max(0, s)) : C_BAD.clone().lerp(new THREE.Color("#000000"), Math.min(1, s - 1)));

const Std: React.FC<{ color: THREE.ColorRepresentation; metal?: number; rough?: number; emissive?: THREE.ColorRepresentation; ei?: number }> = ({ color, metal = 0.3, rough = 0.5, emissive, ei = 0 }) => (
  <meshStandardMaterial color={color} metalness={metal} roughness={rough} flatShading emissive={emissive ?? "#000"} emissiveIntensity={ei} />
);

/** A small satellite for the wide shots: a box with two wings, colored by state, with a red flag when unhealthy. */
const MiniSat: React.FC<{ position: V3; state: number; scale: number; hi?: number; old?: boolean; o?: number }> = ({ position, state, scale, hi = 0, old, o = 1 }) => {
  const body = stateColor(state);
  const glow = stateGlow(state);
  const flag = Math.max(0, Math.min(1, state - 1));
  const look = useMemo(() => {
    const m = new THREE.Matrix4().lookAt(new THREE.Vector3(...position), new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, 1, 0));
    return new THREE.Euler().setFromRotationMatrix(m);
  }, [position[0], position[1], position[2]]); // eslint-disable-line react-hooks/exhaustive-deps
  if (o < 0.01) return null;
  return (
    <group position={position} rotation={look} scale={scale * (1 + 0.5 * hi)}>
      <mesh>
        <boxGeometry args={[0.7, 0.7, 0.9]} />
        <meshStandardMaterial color={old ? body.clone().multiplyScalar(0.8) : body} flatShading metalness={0.2} roughness={0.55} emissive={glow} emissiveIntensity={0.55 + 0.9 * hi} transparent={o < 1} opacity={o} />
      </mesh>
      {[-1, 1].map((k) => (
        <mesh key={k} position={[k * 1.25, 0, 0]}>
          <boxGeometry args={[1.6, 0.06, 0.7]} />
          <meshStandardMaterial color={state > 1.5 ? "#39415a" : "#2f6fd6"} flatShading metalness={0.3} roughness={0.4} emissive="#2f6fd6" emissiveIntensity={state > 1.5 ? 0 : 0.25} transparent={o < 1} opacity={o} />
        </mesh>
      ))}
      {flag > 0.02 ? (
        <group position={[0, 0.35, 0]} scale={flag}>
          <mesh position={[0, 0.55, 0]}>
            <cylinderGeometry args={[0.04, 0.04, 1.1, 6]} />
            <meshBasicMaterial color="#e9f1fb" />
          </mesh>
          <mesh position={[0.36, 0.85, 0]}>
            <boxGeometry args={[0.7, 0.44, 0.05]} />
            <meshBasicMaterial color={colors.flag} />
          </mesh>
        </group>
      ) : null}
    </group>
  );
};

/**
 * The constellation: rings plus satellites. `state(i)` gives each satellite's state (0 OK, 1 BAD, 2 UNHEALTHY).
 * `hi(i)` 0..1 highlights one (bigger, brighter). `ghost` 0..1 draws an amber ghost copy of every satellite shifted
 * along its orbit by `ghostBy` radians with a dashed line between (the position it announces vs where it is).
 * `sheets` 0..1 hangs a small white sheet under each satellite (the script it reads from).
 */
export const Constellation: React.FC<{
  t: number;
  layout?: Layout;
  state?: (i: number) => number;
  hi?: (i: number) => number;
  size?: number;
  rings?: number;
  ringColor?: string;
  ghost?: number;
  ghostBy?: number;
  sheets?: number;
  old?: number;
  show?: (i: number) => number;
}> = ({ t, layout = GPS, state = () => 0, hi = () => 0, size = 1.7, rings = 0.4, ringColor = "#63c3ff", ghost = 0, ghostBy = 0.22, sheets = 0, old = -1, show = () => 1 }) => {
  const ringPts = useMemo(() => Array.from({ length: layout.planes }, (_, p) => ringPoints(p, layout)), [layout]);
  const n = satCount(layout);
  return (
    <group>
      {rings > 0.01 ? ringPts.map((pts, p) => <Line key={p} points={pts} color={ringColor} lineWidth={1.4} transparent opacity={rings} />) : null}
      {Array.from({ length: n }, (_, i) => {
        const pos = satPos(i, t, layout);
        return (
          <React.Fragment key={i}>
            <MiniSat position={pos} state={state(i)} scale={size} hi={hi(i)} old={i === old} o={show(i)} />
            {ghost > 0.01 ? (
              <>
                <group position={satPos(i, t, layout, ghostBy * ghost)}>
                  <mesh scale={size}>
                    <boxGeometry args={[0.7, 0.7, 0.9]} />
                    <meshBasicMaterial color={colors.warn} transparent opacity={0.45 * ghost} wireframe />
                  </mesh>
                </group>
                <Line points={[pos, satPos(i, t, layout, ghostBy * ghost)]} color={colors.warn} lineWidth={1.6} dashed dashSize={0.5} gapSize={0.35} transparent opacity={0.8 * ghost} />
              </>
            ) : null}
            {sheets > 0.01 ? (
              <mesh position={[pos[0] * 0.93, pos[1] * 0.93 - 0.2, pos[2] * 0.93]} scale={sheets}>
                <boxGeometry args={[1.0, 1.3, 0.04]} />
                <meshBasicMaterial color="#f4efe2" />
              </mesh>
            ) : null}
          </React.Fragment>
        );
      })}
    </group>
  );
};

/** The control station's longitude/latitude (Colorado) and the backup's (California). */
export const COLORADO: [number, number] = [-104.5, 38.8];
export const CALIFORNIA: [number, number] = [-120.5, 34.7];

/** A ground dish on the Earth's surface. Put it inside <Earth> (the planet's rotating frame). */
export const Dish: React.FC<{ at?: [number, number]; scale?: number; on?: number }> = ({ at = COLORADO, scale = 1, on = 0 }) => {
  const p = ll(at[0], at[1], R * 1.005);
  const q = useMemo(() => new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(...p).normalize()), [p[0], p[1], p[2]]); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <group position={p} quaternion={q} scale={scale}>
      <mesh position={[0, 0.25, 0]}>
        <cylinderGeometry args={[0.08, 0.14, 0.5, 8]} />
        <Std color="#cfd4da" />
      </mesh>
      <mesh position={[0, 0.62, 0]}>
        <coneGeometry args={[0.5, 0.3, 18, 1, true]} />
        <meshStandardMaterial color="#eceff2" side={THREE.DoubleSide} flatShading emissive={colors.sig} emissiveIntensity={0.9 * on} />
      </mesh>
      <mesh position={[0, 0.02, 0]}>
        <cylinderGeometry args={[0.75, 0.75, 0.04, 20]} />
        <meshBasicMaterial color={on > 0.3 ? colors.sig : "#e9f1fb"} transparent opacity={0.55 + 0.45 * on} />
      </mesh>
    </group>
  );
};

/** World position of a longitude/latitude for a planet turned by `spin` (to aim a beam from outside <Earth>). */
export const surface = (at: [number, number], spin: number, r = R * 1.06): V3 => {
  const v = ll(at[0], at[1], r);
  return [v[0] * Math.cos(spin) + v[2] * Math.sin(spin), v[1], -v[0] * Math.sin(spin) + v[2] * Math.cos(spin)];
};

/**
 * The upload beam: a thin line from `from` to `to`, drawn up to `p` (0..1), with small packets riding up it.
 * `bad` 0..1 turns the packets amber.
 */
export const Beam: React.FC<{ from: V3; to: V3; p?: number; t?: number; bad?: number; o?: number; packets?: number; width?: number }> = ({ from, to, p = 1, t = 0, bad = 0, o = 1, packets = 5, width = 2.2 }) => {
  if (p < 0.01 || o < 0.01) return null;
  const tip: V3 = [from[0] + (to[0] - from[0]) * p, from[1] + (to[1] - from[1]) * p, from[2] + (to[2] - from[2]) * p];
  const col = new THREE.Color(colors.sig).lerp(new THREE.Color(colors.warn), bad);
  return (
    <group>
      <Line points={[from, tip]} color={col} lineWidth={width} transparent opacity={0.75 * o} />
      {Array.from({ length: packets }, (_, k) => {
        const u = (((t * 0.55 + k / packets) % 1) + 1) % 1;
        if (u > p) return null;
        return (
          <mesh key={k} position={[from[0] + (to[0] - from[0]) * u, from[1] + (to[1] - from[1]) * u, from[2] + (to[2] - from[2]) * u]}>
            <boxGeometry args={[0.45, 0.45, 0.45]} />
            <meshBasicMaterial color={col} transparent opacity={o} />
          </mesh>
        );
      })}
    </group>
  );
};

const Wing: React.FC<{ side: 1 | -1; worn?: number; dead?: number }> = ({ side, worn = 0, dead = 0 }) => (
  <group position={[side * 3.3, 0, 0]}>
    <mesh position={[-side * 1.85, 0, 0]}>
      <boxGeometry args={[0.9, 0.12, 0.12]} />
      <Std color="#8a919a" />
    </mesh>
    {[0, 1, 2].map((k) => (
      <group key={k} position={[side * (k * 1.45 - 0.75), 0, 0]}>
        <mesh>
          <boxGeometry args={[1.36, 0.07, 2.3]} />
          <Std color={dead > 0.5 ? "#39415a" : worn > 0.5 ? "#2a4f96" : "#2f6fd6"} metal={0.3} rough={0.35} emissive="#2f6fd6" ei={0.16 * (1 - worn) * (1 - dead)} />
        </mesh>
        {[-0.58, 0, 0.58].map((z) => (
          <mesh key={z} position={[0, 0.045, z]}>
            <boxGeometry args={[1.36, 0.02, 0.03]} />
            <meshBasicMaterial color="#0d1833" />
          </mesh>
        ))}
      </group>
    ))}
  </group>
);

/**
 * A navigation satellite, close up. Its antenna face points along -Y (toward the Earth below): a round plate
 * with a cluster of small cones. `state` as above; `flag` 0..1 raises the red "do not use" flag; `worn` 0..1
 * weathers it (the 25-year-old one); `clock` 0..1 opens a cutaway window with a glowing clock inside.
 */
export const GpsSat: React.FC<{ position?: V3; rotation?: V3; scale?: number; state?: number; flag?: number; worn?: number; clock?: number; t?: number }> = ({ position = [0, 0, 0], rotation = [0, 0, 0], scale = 1, state = 0, flag = 0, worn = 0, clock = 0, t = 0 }) => {
  const dead = Math.max(0, Math.min(1, state - 1));
  const glow = stateGlow(state);
  const bodyCol = new THREE.Color(worn > 0.5 ? "#b9a98a" : "#d9c27a").lerp(new THREE.Color("#7c8393"), dead * 0.7);
  return (
    <group position={position} rotation={rotation} scale={scale}>
      {/* body */}
      <mesh>
        <boxGeometry args={[2.3, 2.5, 2.3]} />
        <Std color={bodyCol} metal={0.35} rough={0.5} />
      </mesh>
      <mesh position={[0, 0, 1.16]}>
        <boxGeometry args={[1.7, 1.9, 0.04]} />
        <Std color={worn > 0.5 ? "#8f8672" : "#b8bcc4"} metal={0.5} rough={0.4} />
      </mesh>
      {/* the clock window */}
      {clock > 0.02 ? (
        <group position={[0, 0, 1.2]} scale={clock}>
          <mesh rotation={[Math.PI / 2, 0, 0]}>
            <cylinderGeometry args={[0.72, 0.72, 0.06, 28]} />
            <meshBasicMaterial color="#06101f" />
          </mesh>
          <mesh position={[0, 0, 0.04]}>
            <torusGeometry args={[0.6, 0.06, 8, 36]} />
            <meshBasicMaterial color={colors.gold} />
          </mesh>
          <mesh position={[0, 0, 0.05]} rotation={[0, 0, -t * 1.6]}>
            <boxGeometry args={[0.05, 0.5, 0.02]} />
            <meshBasicMaterial color={colors.gold} />
          </mesh>
          <mesh position={[0, 0, 0.05]} rotation={[0, 0, -t * 0.13]}>
            <boxGeometry args={[0.07, 0.34, 0.02]} />
            <meshBasicMaterial color="#fff3cf" />
          </mesh>
        </group>
      ) : null}
      {/* antenna face (toward the Earth) */}
      <mesh position={[0, -1.32, 0]}>
        <cylinderGeometry args={[1.25, 1.25, 0.14, 24]} />
        <Std color="#eceff2" emissive={glow} ei={0.35} />
      </mesh>
      {Array.from({ length: 8 }, (_, k) => {
        const a = (k / 8) * Math.PI * 2;
        return (
          <mesh key={k} position={[Math.cos(a) * 0.85, -1.62, Math.sin(a) * 0.85]} rotation={[Math.PI, 0, 0]}>
            <coneGeometry args={[0.12, 0.5, 10]} />
            <Std color="#f2f5fa" emissive={glow} ei={0.9 * (1 - dead)} />
          </mesh>
        );
      })}
      {[0, 1, 2, 3].map((k) => {
        const a = (k / 4) * Math.PI * 2 + 0.4;
        return (
          <mesh key={k} position={[Math.cos(a) * 0.36, -1.72, Math.sin(a) * 0.36]} rotation={[Math.PI, 0, 0]}>
            <coneGeometry args={[0.13, 0.7, 10]} />
            <Std color="#f2f5fa" emissive={glow} ei={0.9 * (1 - dead)} />
          </mesh>
        );
      })}
      {/* a small dish and a mast on top */}
      <mesh position={[0.7, 1.45, 0.5]}>
        <coneGeometry args={[0.42, 0.26, 16, 1, true]} />
        <meshStandardMaterial color="#eceff2" side={THREE.DoubleSide} flatShading />
      </mesh>
      <mesh position={[-0.7, 1.75, -0.5]}>
        <cylinderGeometry args={[0.04, 0.04, 1.0, 6]} />
        <Std color="#8a919a" />
      </mesh>
      <Wing side={1} worn={worn} dead={dead} />
      <Wing side={-1} worn={worn} dead={dead} />
      {/* the flag */}
      {flag > 0.02 ? (
        <group position={[-0.7, 2.25, -0.5]} scale={[1, flag, 1]}>
          <mesh position={[0.62, 0.45, 0]}>
            <boxGeometry args={[1.2, 0.8, 0.06]} />
            <meshBasicMaterial color={colors.flag} />
          </mesh>
          <mesh position={[0, 0.3, 0]}>
            <cylinderGeometry args={[0.045, 0.045, 1.4, 6]} />
            <meshBasicMaterial color="#e9f1fb" />
          </mesh>
        </group>
      ) : null}
    </group>
  );
};

/**
 * Signal rings leaving a satellite downward (-Y): flat rings that grow and fade. Put it at the satellite's position
 * with the same rotation. `bad` 0..1 tints them amber and makes them wobble; `o` fades them all.
 */
export const SignalRings: React.FC<{ position?: V3; rotation?: V3; t: number; n?: number; reach?: number; bad?: number; o?: number; scale?: number }> = ({ position = [0, 0, 0], rotation = [0, 0, 0], t, n = 4, reach = 9, bad = 0, o = 1, scale = 1 }) => {
  if (o < 0.01) return null;
  const col = new THREE.Color(colors.sig).lerp(new THREE.Color(colors.warn), bad);
  return (
    <group position={position} rotation={rotation} scale={scale}>
      {Array.from({ length: n }, (_, k) => {
        const u = (((t * 0.35 + k / n) % 1) + 1) % 1;
        const wob = bad * 0.5 * Math.sin(t * 5 + k * 2.1);
        return (
          <mesh key={k} position={[wob, -1.9 - u * reach, 0]} rotation={[Math.PI / 2, 0, 0]}>
            <torusGeometry args={[0.6 + u * 3.4, 0.05 + 0.03 * u, 6, 48]} />
            <meshBasicMaterial color={col} transparent opacity={(1 - u) * 0.85 * o} />
          </mesh>
        );
      })}
    </group>
  );
};

/** Sun direction used in most shots (keeps Colorado in daylight when it faces the camera). */
export const DAY: V3 = [0.55, 0.3, 0.8];
/** Camera for the wide constellation view. `a` orbits it (radians), `d` is the distance. */
export const wideCam = (a = 0, d = 96, h = 26, fov = 38) => ({ position: [Math.sin(a) * d, h, Math.cos(a) * d] as V3, target: [0, 0, 0] as V3, fov });
