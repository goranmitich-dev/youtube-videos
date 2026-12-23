import React, { useMemo } from "react";
import * as THREE from "three";
import { Ol, useToon } from "../../soyuz11/three/Craft";
import { colors } from "../theme";

export type V3 = [number, number, number];

/*
 * Titan models, low-poly toon. 1 unit = 1 m. Everything is built along +X (nose at +X).
 * - Hull: the pressure vessel alone (carbon fiber cylinder, titanium rings and domes, 18 bolts, one window).
 * - LayeredCylinder: the five 1-inch layers as nested sleeves.
 * - Sub: the whole submersible in its white fairing. The window is dark glass: nobody is ever visible inside.
 * - Sphere: a plain metal sphere hull, for the "usual answer" shots.
 * No logos or lettering anywhere.
 */

const AX: [number, number, number] = [0, 0, -Math.PI / 2]; // cylinder axis Y -> X
export const HULL = { L: 2.5, rOut: 0.84, rIn: 0.71, ringL: 0.24, ringR: 0.9, domeR: 0.78 };
const half = HULL.L / 2;
/** x of the front ring's outer face (where the dome flange seats). */
export const SEAT = half + HULL.ringL - 0.06;
export const N_BOLTS = 18;

const useGlow = (color: string, glow: number) => useToon(color, glow > 0.001 ? { emissive: "#ffb648", emissiveIntensity: glow } : {});

/** A hollow tube along X: outer skin, inner skin, two end faces. */
const Tube: React.FC<{ rIn: number; rOut: number; len: number; mat: THREE.Material; inner: THREE.Material; end?: THREE.Material; outline?: boolean; seg?: number }> = ({ rIn, rOut, len, mat, inner, end, outline = true, seg = 40 }) => (
  <group>
    <mesh rotation={AX} material={mat}>
      <cylinderGeometry args={[rOut, rOut, len, seg, 1, true]} />
      {outline ? <Ol /> : null}
    </mesh>
    <mesh rotation={AX} material={inner}>
      <cylinderGeometry args={[rIn, rIn, len, seg, 1, true]} />
    </mesh>
    {[-1, 1].map((s) => (
      <mesh key={s} position={[(s * len) / 2, 0, 0]} rotation={[0, (s * Math.PI) / 2, 0]} material={end ?? mat}>
        <ringGeometry args={[rIn, rOut, seg]} />
      </mesh>
    ))}
  </group>
);

/** One titanium end dome with its flange, bolts and (front only) the window. Built with the flange at x = 0, dome toward +X. */
const Dome: React.FC<{ front?: boolean; bolts?: number; ghosts?: boolean; boltGlow?: number }> = ({ front, bolts = N_BOLTS, ghosts, boltGlow = 0 }) => {
  const ti = useToon(colors.titanium);
  const tiDark = useToon("#7d8792");
  const glass = useToon("#0a0d12");
  const bolt = useGlow(colors.gold, 0.25 + boltGlow);
  const hole = useToon("#2a2f38");
  const R = HULL.domeR;
  return (
    <group>
      <mesh position={[0.05, 0, 0]} rotation={AX} material={tiDark}>
        <cylinderGeometry args={[HULL.ringR, HULL.ringR, 0.1, 40]} />
        <Ol />
      </mesh>
      <mesh position={[0.1, 0, 0]} rotation={AX} material={ti}>
        <sphereGeometry args={[R, 32, 14, 0, Math.PI * 2, 0, Math.PI / 2]} />
        <Ol />
      </mesh>
      {Array.from({ length: N_BOLTS }, (_, i) => {
        const a = (i / N_BOLTS) * Math.PI * 2 + Math.PI / 2;
        const shown = bolts === 4 ? [0, 5, 9, 14].includes(i) : i < bolts;
        if (!shown && !ghosts) return null;
        return (
          <mesh key={i} position={[0.13, Math.sin(a) * 0.84, Math.cos(a) * 0.84]} rotation={AX} material={shown ? bolt : hole}>
            <cylinderGeometry args={shown ? [0.04, 0.04, 0.08, 8] : [0.03, 0.03, 0.02, 8]} />
          </mesh>
        );
      })}
      {front ? (
        <group position={[0.1 + R, 0, 0]}>
          <mesh position={[-0.05, 0, 0]} rotation={AX} material={tiDark}>
            <cylinderGeometry args={[0.3, 0.36, 0.16, 24]} />
            <Ol />
          </mesh>
          <mesh position={[0.04, 0, 0]} rotation={AX} material={glass}>
            <cylinderGeometry args={[0.22, 0.22, 0.04, 24]} />
          </mesh>
        </group>
      ) : null}
    </group>
  );
};

export type HullProps = {
  /** Show the carbon fiber cylinder. */
  cyl?: boolean;
  /** Rings: distance (m) each ring sits out from its seat along the axis; undefined hides them. */
  ringOff?: number;
  /** Domes: distance (m) each dome sits out from its ring; undefined hides them. */
  domeOff?: number;
  /** How many of the front dome's 18 bolts are in (4 = four evenly spaced). */
  bolts?: number;
  /** Show empty bolt holes for the missing ones. */
  ghosts?: boolean;
  boltGlow?: number;
  /** Glue line glow at each ring joint (0..1). */
  glue?: number;
  /** Sensor dots along the cylinder (0..1 = how many are lit). */
  sensors?: number;
  /** Rear dome too (default true). */
  rear?: boolean;
};

/** Sensor positions on the cylinder: 8 acoustic (gold) and 16 strain gauges (blue), on the camera side. */
export const SENSORS: { p: V3; kind: "ac" | "st" }[] = (() => {
  const out: { p: V3; kind: "ac" | "st" }[] = [];
  const r = HULL.rOut + 0.015;
  for (let i = 0; i < 8; i++) {
    const a = 0.25 + (i % 4) * 0.42;
    const x = i < 4 ? -0.55 : 0.55;
    out.push({ p: [x, Math.sin(a) * r, Math.cos(a) * r], kind: "ac" });
  }
  for (let i = 0; i < 16; i++) {
    const a = 0.1 + (i % 4) * 0.44;
    const x = -0.95 + Math.floor(i / 4) * 0.62;
    out.push({ p: [x + 0.12, Math.sin(a + 0.2) * r, Math.cos(a + 0.2) * r], kind: "st" });
  }
  return out;
})();

export const Hull: React.FC<HullProps> = ({ cyl = true, ringOff, domeOff, bolts = N_BOLTS, ghosts, boltGlow = 0, glue = 0, sensors = 0, rear = true }) => {
  const carbon = useToon(colors.carbon);
  const band = useToon(colors.carbonHi);
  const inner = useToon("#15181d", { side: THREE.BackSide });
  const endFace = useToon("#3b414c", { side: THREE.DoubleSide });
  const ti = useToon(colors.titanium);
  const tiIn = useToon("#6b7480", { side: THREE.BackSide });
  const tiEnd = useToon("#8a939e", { side: THREE.DoubleSide });
  const glueM = useGlow(colors.glue, 0.2 + glue * 1.4);
  const ac = useMemo(() => new THREE.MeshBasicMaterial({ color: "#ffc94a" }), []);
  const st = useMemo(() => new THREE.MeshBasicMaterial({ color: "#63c3ff" }), []);
  const off = useMemo(() => new THREE.MeshBasicMaterial({ color: "#4a5570" }), []);
  return (
    <group>
      {cyl ? (
        <group>
          <Tube rIn={HULL.rIn} rOut={HULL.rOut} len={HULL.L} mat={carbon} inner={inner} end={endFace} />
          {[-0.9, -0.45, 0, 0.45, 0.9].map((x) => (
            <mesh key={x} position={[x, 0, 0]} rotation={AX} material={band}>
              <cylinderGeometry args={[HULL.rOut + 0.006, HULL.rOut + 0.006, 0.05, 40, 1, true]} />
            </mesh>
          ))}
        </group>
      ) : null}
      {sensors > 0
        ? SENSORS.map((s, i) => (
            <mesh key={i} position={s.p} material={i / SENSORS.length < sensors ? (s.kind === "ac" ? ac : st) : off}>
              <sphereGeometry args={[s.kind === "ac" ? 0.05 : 0.035, 10, 8]} />
            </mesh>
          ))
        : null}
      {ringOff !== undefined
        ? [-1, 1].map((s) => (
            <group key={s} position={[s * (half + HULL.ringL / 2 - 0.06 + ringOff), 0, 0]}>
              <Tube rIn={HULL.rIn - 0.02} rOut={HULL.ringR} len={HULL.ringL} mat={ti} inner={tiIn} end={tiEnd} />
              {ringOff < 0.02 ? (
                <mesh position={[-s * (HULL.ringL / 2 + 0.012), 0, 0]} rotation={AX} material={glueM}>
                  <cylinderGeometry args={[HULL.rOut + 0.03, HULL.rOut + 0.03, 0.03, 40, 1, true]} />
                </mesh>
              ) : null}
            </group>
          ))
        : null}
      {domeOff !== undefined ? (
        <>
          <group position={[SEAT + domeOff, 0, 0]}>
            <Dome front bolts={bolts} ghosts={ghosts} boltGlow={boltGlow} />
          </group>
          {rear ? (
            <group position={[-SEAT - domeOff, 0, 0]} rotation={[0, Math.PI, 0]}>
              <Dome />
            </group>
          ) : null}
        </>
      ) : null}
    </group>
  );
};

/** The front dome's window position (world, hull at the origin) for labels. */
export const WINDOW: V3 = [SEAT + 0.1 + HULL.domeR, 0, 0];

/**
 * The cylinder wall as five nested sleeves. `layers[i]` is layer i+1 counted from the inside:
 * slide = how far (m) it still sits off along +X, glow = cure glow 0..1; undefined = not there yet.
 * `glue[i]` (0..1) is the glue line on top of layer i+1.
 */
export const LayeredCylinder: React.FC<{ layers: ({ slide: number; glow: number } | undefined)[]; glue?: number[] }> = ({ layers, glue = [] }) => {
  const t = (HULL.rOut - HULL.rIn) / 5;
  return (
    <group>
      {layers.map((l, i) => (l ? <Sleeve key={i} rIn={HULL.rIn + i * t} rOut={HULL.rIn + (i + 1) * t - 0.004} slide={l.slide} glow={l.glow} shade={i} /> : null))}
      {glue.map((g, i) => (g > 0.01 ? <GlueLine key={i} r={HULL.rIn + (i + 1) * t - 0.002} p={g} /> : null))}
    </group>
  );
};
const Sleeve: React.FC<{ rIn: number; rOut: number; slide: number; glow: number; shade: number }> = ({ rIn, rOut, slide, glow, shade }) => {
  const c = ["#2b3038", "#262a31", "#2f343d", "#23272e", "#2a2e36"][shade % 5];
  const mat = useToon(c, glow > 0.001 ? { emissive: "#ff8a2a", emissiveIntensity: glow * 0.9 } : {});
  const inner = useToon("#15181d", { side: THREE.BackSide });
  const end = useToon(["#474e5a", "#3b414c", "#4d5562", "#394049", "#454c58"][shade % 5], glow > 0.001 ? { emissive: "#ff8a2a", emissiveIntensity: glow * 0.9, side: THREE.DoubleSide } : { side: THREE.DoubleSide });
  return (
    <group position={[slide, 0, 0]}>
      <Tube rIn={rIn} rOut={rOut} len={HULL.L} mat={mat} inner={inner} end={end} />
    </group>
  );
};
const GlueLine: React.FC<{ r: number; p: number }> = ({ r, p }) => {
  const m = useMemo(() => new THREE.MeshBasicMaterial({ color: "#f2c230", side: THREE.DoubleSide }), []);
  return (
    <group>
      {[-1, 1].map((s) => (
        <mesh key={s} position={[s * (HULL.L / 2 + 0.004), 0, 0]} rotation={[0, (s * Math.PI) / 2, 0]} material={m}>
          <ringGeometry args={[r - 0.004, r + 0.006, 48, 1, 0, Math.PI * 2 * p]} />
        </mesh>
      ))}
    </group>
  );
};

/** A plain metal sphere hull with a small window, on a simple cradle. */
export const Sphere: React.FC<{ r?: number }> = ({ r = 1.05 }) => {
  const ti = useToon(colors.titanium);
  const tiDark = useToon("#7d8792");
  const glass = useToon("#0a0d12");
  const frame = useToon("#5a6472");
  return (
    <group>
      <mesh material={ti}>
        <sphereGeometry args={[r, 28, 18]} />
        <Ol />
      </mesh>
      <mesh rotation={[Math.PI / 2, 0, 0]} material={tiDark}>
        <cylinderGeometry args={[r + 0.03, r + 0.03, 0.12, 36, 1, true]} />
      </mesh>
      <group position={[r - 0.02, 0, 0]}>
        <mesh rotation={AX} material={tiDark}>
          <cylinderGeometry args={[0.26, 0.32, 0.14, 24]} />
          <Ol />
        </mesh>
        <mesh position={[0.08, 0, 0]} rotation={AX} material={glass}>
          <cylinderGeometry args={[0.19, 0.19, 0.03, 24]} />
        </mesh>
      </group>
      <mesh position={[0, -r - 0.12, 0]} material={frame}>
        <cylinderGeometry args={[0.55, 0.75, 0.3, 20]} />
        <Ol />
      </mesh>
    </group>
  );
};

/** The whole submersible: white fairing, titanium nose dome with its dark window, tail cone, four thrusters, skid frame. */
export const Sub: React.FC<{ snow?: number; outline?: boolean }> = ({ snow = 0, outline = true }) => {
  const white = useToon("#eef0ee");
  const shade = useToon("#d5d9d8");
  const ti = useToon(colors.titanium);
  const tiDark = useToon("#7d8792");
  const glass = useToon("#0a0d12");
  const dark = useToon("#2c3138");
  const skid = useToon("#b9bec4");
  const snowM = useToon("#f7fafc");
  const O = outline ? <Ol /> : null;
  return (
    <group>
      {/* main fairing over the pressure hull */}
      <mesh position={[0.15, 0, 0]} rotation={AX} material={white}>
        <cylinderGeometry args={[1.02, 1.02, 3.1, 28]} />
        {O}
      </mesh>
      {/* top fairing */}
      <mesh position={[-0.2, 0.88, 0]} rotation={AX} scale={[1, 1, 1.5]} material={shade}>
        <capsuleGeometry args={[0.38, 2.5, 6, 14]} />
        {O}
      </mesh>
      {/* nose: titanium ring and dome, dark window */}
      <mesh position={[1.76, 0, 0]} rotation={AX} material={tiDark}>
        <cylinderGeometry args={[0.98, 1.02, 0.16, 28]} />
        {O}
      </mesh>
      <mesh position={[1.84, 0, 0]} rotation={AX} material={ti}>
        <sphereGeometry args={[0.86, 28, 12, 0, Math.PI * 2, 0, Math.PI / 2]} />
        {O}
      </mesh>
      <mesh position={[2.66, 0, 0]} rotation={AX} material={tiDark}>
        <cylinderGeometry args={[0.3, 0.38, 0.16, 20]} />
        {O}
      </mesh>
      <mesh position={[2.75, 0, 0]} rotation={AX} material={glass}>
        <cylinderGeometry args={[0.22, 0.22, 0.03, 20]} />
      </mesh>
      {/* tail cone */}
      <mesh position={[-2.7, 0, 0]} rotation={[0, 0, Math.PI / 2]} material={white}>
        <cylinderGeometry args={[0.3, 1.02, 2.6, 28]} />
        {O}
      </mesh>
      <mesh position={[-4.05, 0, 0]} rotation={AX} material={shade}>
        <cylinderGeometry args={[0.3, 0.2, 0.12, 16]} />
      </mesh>
      {/* four thrusters: two fore-and-aft at the tail, two vertical amidships */}
      {[-1, 1].map((s) => (
        <group key={s}>
          <mesh position={[-2.3, 0.1, s * 1.18]} rotation={AX} material={dark}>
            <cylinderGeometry args={[0.24, 0.24, 0.34, 14]} />
            {O}
          </mesh>
          <mesh position={[-2.3, 0.1, s * 0.92]} material={skid}>
            <boxGeometry args={[0.1, 0.1, 0.5]} />
          </mesh>
          <mesh position={[0.5, 0.15, s * 1.3]} material={dark}>
            <cylinderGeometry args={[0.24, 0.24, 0.34, 14]} />
            {O}
          </mesh>
          <mesh position={[0.5, 0.15, s * 1.08]} material={skid}>
            <boxGeometry args={[0.1, 0.1, 0.3]} />
          </mesh>
        </group>
      ))}
      {/* skid frame */}
      {[-1, 1].map((s) => (
        <group key={s}>
          <mesh position={[-0.3, -1.36, s * 0.85]} material={skid}>
            <boxGeometry args={[5.2, 0.12, 0.14]} />
            {O}
          </mesh>
          {[-2.2, -0.3, 1.5].map((x) => (
            <mesh key={x} position={[x, -1.1, s * 0.85]} material={skid}>
              <boxGeometry args={[0.1, 0.55, 0.1]} />
            </mesh>
          ))}
        </group>
      ))}
      {[-2.2, 1.5].map((x) => (
        <mesh key={x} position={[x, -1.36, 0]} material={skid}>
          <boxGeometry args={[0.1, 0.1, 1.7]} />
        </mesh>
      ))}
      {snow > 0.01 ? (
        <>
          <mesh position={[-0.2, 1.24 + 0.06 * snow, 0]} scale={[2.0, 0.16 * snow, 0.62]} material={snowM}>
            <sphereGeometry args={[1, 16, 8]} />
          </mesh>
          <mesh position={[1.9, 0.78 + 0.05 * snow, 0]} scale={[0.62, 0.12 * snow, 0.5]} material={snowM}>
            <sphereGeometry args={[1, 12, 8]} />
          </mesh>
          <mesh position={[-2.8, 0.62 + 0.05 * snow, 0]} scale={[0.9, 0.1 * snow, 0.36]} material={snowM}>
            <sphereGeometry args={[1, 12, 8]} />
          </mesh>
        </>
      ) : null}
    </group>
  );
};
/** Lowest point of the Sub (bottom of its skids), so it can be set on a surface. */
export const SUB_FOOT = 1.42;
