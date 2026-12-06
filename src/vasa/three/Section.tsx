import React, { useMemo } from "react";
import * as THREE from "three";
import { colors } from "../theme";
import { hullHalfWidth, keelAt, railAt } from "./Ship";
import { rand, toonGradient } from "./toon";

/*
 * Midship cross-section of the hull, for cutaway diagrams. The section lies in the
 * x/y plane (x = across the ship, y = up, waterline at y = 0) and is extruded a short
 * way along z, so the camera looks along the ship's length.
 */

const MID = -1.2; // station of greatest beam
const KEEL = keelAt(MID);
const RAIL = railAt(MID);
export const SECTION = { keel: KEEL, rail: RAIL, half: (y: number) => hullHalfWidth(MID, y) };
export const DECKS = { hold: -0.75, lower: 0.3, upper: 1.0, weather: RAIL - 0.12 };

const DEPTH = 1.4;

const sectionShape = (thickPort: number, thickStarboard: number, bulge: number) => {
  const n = 28;
  const outer: THREE.Vector2[] = [];
  const inner: THREE.Vector2[] = [];
  for (let i = 0; i <= n; i++) {
    const y = KEEL + ((RAIL - KEEL) * i) / n;
    outer.push(new THREE.Vector2(hullHalfWidth(MID, y) * bulge, y));
    inner.push(new THREE.Vector2(Math.max(0.02, hullHalfWidth(MID, y) - thickStarboard), Math.max(y, KEEL + thickStarboard)));
  }
  const s = new THREE.Shape();
  // Starboard (+x) outer up, across the rail, then inner down; mirror for port (−x).
  s.moveTo(0, KEEL);
  outer.forEach((p) => s.lineTo(p.x, p.y));
  [...inner].reverse().forEach((p) => s.lineTo(p.x, p.y));
  const innerPort = outer.map((p) => new THREE.Vector2(-Math.max(0.02, p.x / bulge - thickPort), Math.max(p.y, KEEL + thickPort)));
  innerPort.forEach((p) => s.lineTo(p.x, p.y));
  [...outer].reverse().forEach((p) => s.lineTo(-p.x / bulge, p.y));
  s.lineTo(0, KEEL);
  return s;
};

type DeckProps = { y: number; glow?: number; visible?: boolean; drop?: number };

const Deck: React.FC<DeckProps & { guns?: boolean; gunsGlow?: number }> = ({ y, glow = 0, drop = 0, guns = true, gunsGlow = 0 }) => {
  const toon = toonGradient();
  const w = SECTION.half(y) - 0.12;
  const off = drop * 3; // falls into place from above
  return (
    <group position={[0, off, 0]}>
      <mesh position={[0, y, 0]}>
        <boxGeometry args={[w * 2, 0.07, DEPTH - 0.04]} />
        <meshToonMaterial color="#9b7a50" emissive={colors.orange} emissiveIntensity={glow * 0.9} gradientMap={toon} />
      </mesh>
      {guns
        ? [1, -1].map((side) => (
            <group key={side} position={[side * (w - 0.55), y + 0.2, 0]}>
              {/* Carriage */}
              <mesh position={[0, -0.08, 0]}>
                <boxGeometry args={[0.55, 0.16, 0.32]} />
                <meshToonMaterial color="#5a3b25" gradientMap={toon} />
              </mesh>
              {/* Bronze barrel pointing out through the side */}
              <mesh position={[side * 0.35, 0.04, 0]} rotation={[0, 0, Math.PI / 2]}>
                <cylinderGeometry args={[0.07, 0.1, 1.0, 10]} />
                <meshToonMaterial color="#b0803a" emissive={colors.orange} emissiveIntensity={gunsGlow} gradientMap={toon} />
              </mesh>
            </group>
          ))
        : null}
    </group>
  );
};

export type HullSectionProps = {
  /** Number of gun decks shown (1 or 2); `upperDrop` animates the second one into place (1 → 0). */
  gunDecks?: 1 | 2;
  upperDrop?: number;
  lowerGlow?: number;
  upperGlow?: number;
  gunsGlow?: number;
  ballast?: boolean;
  /** 0..1: exaggerated asymmetry (port side thicker and fuller). */
  asym?: number;
  water?: boolean;
  /** Heel angle in radians (positive: port side, −x, goes down). The water stays level. */
  heel?: number;
  /** How far the hull has sunk below its normal waterline. */
  sink?: number;
  /** 0..1: weight blocks stacked on the weather deck (six blocks). */
  topWeight?: number;
  /** 0..1: how much of the normal ballast has dropped into the hold. */
  ballastFill?: number;
  /** 0..1: extra ballast stones dropping in on top. */
  moreBallast?: number;
  /** 0..1: Vasa's tall carved stern rising behind the section. */
  stern?: number;
  /** World height of flood water inside the hull (undefined: dry). */
  flood?: number;
  /** 0..1: sea pouring in through the low-side lower gunport. */
  jet?: number;
  /** Frame-based time, to animate the jet. */
  t?: number;
};

/**
 * Flood water inside the hull: the inner hull profile, heeled and sunk into world space,
 * clipped to below the water level (Sutherland–Hodgman against y ≤ level).
 */
const floodShape = (heel: number, sink: number, level: number) => {
  const n = 24;
  const inset = 0.15;
  const right: [number, number][] = [];
  const left: [number, number][] = [];
  for (let i = 0; i <= n; i++) {
    const y = KEEL + inset + ((RAIL - 0.2 - KEEL - inset) * i) / n;
    const w = Math.max(0.02, hullHalfWidth(MID, y) - inset);
    right.push([w, y]);
    left.push([-w, y]);
  }
  const local = [...right, ...left.reverse()];
  const c = Math.cos(heel);
  const sn = Math.sin(heel);
  const world = local.map(([x, y]) => [x * c - y * sn, x * sn + y * c - sink] as [number, number]);
  const out: [number, number][] = [];
  for (let i = 0; i < world.length; i++) {
    const a = world[i];
    const b = world[(i + 1) % world.length];
    const ain = a[1] <= level;
    const bin = b[1] <= level;
    if (ain) out.push(a);
    if (ain !== bin) {
      const k = (level - a[1]) / (b[1] - a[1]);
      out.push([a[0] + (b[0] - a[0]) * k, level]);
    }
  }
  return out;
};

const FloodWater: React.FC<{ heel: number; sink: number; level: number }> = ({ heel, sink, level }) => {
  const geom = useMemo(() => {
    const pts = floodShape(heel, sink, level);
    if (pts.length < 3) return null;
    const shape = new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y)));
    const g = new THREE.ExtrudeGeometry(shape, { depth: DEPTH - 0.12, bevelEnabled: false });
    g.translate(0, 0, -(DEPTH - 0.12) / 2);
    return g;
  }, [heel, sink, level]);
  if (!geom) return null;
  return (
    <mesh geometry={geom} renderOrder={2}>
      <meshStandardMaterial color="#2f7d96" transparent opacity={0.72} depthWrite={false} roughness={0.4} />
    </mesh>
  );
};

/** A sheet of sea water pouring in through the low-side (−x) lower gunport, in hull coordinates. */
const Jet: React.FC<{ amount: number; t: number }> = ({ amount, t }) => {
  if (amount <= 0.01) return null;
  const y = DECKS.lower + 0.24;
  const x = -SECTION.half(y);
  const wob = 1 + 0.08 * Math.sin(t * 9);
  return (
    <group position={[x + 0.05, y, 0]} rotation={[0, 0, -0.9]}>
      <mesh position={[0.45 * amount, 0, 0]} rotation={[0, 0, Math.PI / 2]} scale={[wob, amount, wob]}>
        <cylinderGeometry args={[0.16, 0.1, 0.9, 10, 1, true]} />
        <meshStandardMaterial color="#cfe8ef" transparent opacity={0.75} side={THREE.DoubleSide} depthWrite={false} />
      </mesh>
    </group>
  );
};

/** One element of a drop-in sequence: 0 = still above, 1 = landed. */
const dropIn = (fill: number, i: number, n: number) => Math.min(1, Math.max(0, fill * n - i));

const STONES = Array.from({ length: 26 }, (_, i) => ({
  x: (rand(i) - 0.5) * 1.6,
  y: DECKS.hold - 0.32 + rand(i + 40) * 0.2,
  z: (rand(i + 80) - 0.5) * 1.1,
  r: 0.11 + rand(i + 120) * 0.08,
}));
const EXTRA_STONES = Array.from({ length: 18 }, (_, i) => ({
  x: (rand(i + 300) - 0.5) * 1.5,
  y: DECKS.hold - 0.05 + rand(i + 340) * 0.16,
  z: (rand(i + 380) - 0.5) * 1.0,
  r: 0.1 + rand(i + 420) * 0.07,
}));
/** Weight blocks on the weather deck: [x, level]. */
const BLOCKS: [number, number][] = [
  [-0.56, 0],
  [0, 0],
  [0.56, 0],
  [-0.28, 1],
  [0.28, 1],
  [0, 2],
];
export const BLOCK_H = 0.34;

/** Vasa's tall stern castle, seen over the section's rail. */
const Stern: React.FC<{ rise: number }> = ({ rise }) => {
  const toon = toonGradient();
  const w = SECTION.half(RAIL) * 1.5;
  const h = 2.6;
  const zc = -2.3;
  return (
    <group position={[0, RAIL - 0.5 - (1 - rise) * (h + 0.6), zc]} visible={rise > 0.01}>
      <mesh position={[0, h / 2, 0]}>
        <boxGeometry args={[w, h, 2.4]} />
        <meshToonMaterial color={colors.oak} gradientMap={toon} />
      </mesh>
      {/* Gold carved bands and stern windows on the face toward the camera */}
      {[0.55, 1.35, 2.15].map((y) => (
        <mesh key={y} position={[0, y, 1.23]}>
          <boxGeometry args={[w * 0.96, 0.12, 0.06]} />
          <meshToonMaterial color={colors.gold} emissive={colors.gold} emissiveIntensity={0.15} gradientMap={toon} />
        </mesh>
      ))}
      {[-0.5, 0, 0.5].map((x) => (
        <mesh key={x} position={[x * w * 0.6, 1.75, 1.23]}>
          <boxGeometry args={[0.32, 0.4, 0.05]} />
          <meshToonMaterial color="#1c1410" gradientMap={toon} />
        </mesh>
      ))}
      <mesh position={[0, h + 0.15, 0]}>
        <boxGeometry args={[w * 1.06, 0.3, 2.5]} />
        <meshToonMaterial color={colors.hullRed} gradientMap={toon} />
      </mesh>
    </group>
  );
};

export const HullSection: React.FC<HullSectionProps> = ({
  gunDecks = 1,
  upperDrop = 0,
  lowerGlow = 0,
  upperGlow = 0,
  gunsGlow = 0,
  ballast = true,
  asym = 0,
  water = true,
  heel = 0,
  sink = 0,
  topWeight = 0,
  ballastFill = 1,
  moreBallast = 0,
  stern = 0,
  flood,
  jet = 0,
  t = 0,
}) => {
  const toon = toonGradient();
  const thickPort = 0.12 + 0.12 * asym;
  const geom = useMemo(() => {
    const g = new THREE.ExtrudeGeometry(sectionShape(thickPort, 0.12, 1 + 0.06 * asym), {
      depth: DEPTH,
      bevelEnabled: false,
    });
    g.translate(0, 0, -DEPTH / 2);
    return g;
  }, [thickPort, asym]);
  return (
    <group>
      <Stern rise={stern} />
      <group position={[0, -sink, 0]} rotation={[0, 0, heel]}>
      {/* Hull planking, cut open */}
      <mesh geometry={geom}>
        <meshToonMaterial color={colors.oak} gradientMap={toon} side={THREE.DoubleSide} />
      </mesh>
      {ballast ? (
        <group>
          <mesh position={[0, DECKS.hold, 0]}>
            <boxGeometry args={[SECTION.half(DECKS.hold) * 2 - 0.2, 0.06, DEPTH - 0.04]} />
            <meshToonMaterial color="#8a6a45" gradientMap={toon} />
          </mesh>
          {STONES.map((s, i) => {
            const d = dropIn(ballastFill, i, STONES.length);
            return (
              <mesh key={i} position={[s.x, s.y + 0.4 + (1 - d) * 2.2, s.z]} visible={d > 0}>
                <dodecahedronGeometry args={[s.r, 0]} />
                <meshToonMaterial color={i % 3 ? "#7d7a72" : "#9a968c"} gradientMap={toon} />
              </mesh>
            );
          })}
          {EXTRA_STONES.map((s, i) => {
            const d = dropIn(moreBallast, i, EXTRA_STONES.length);
            return (
              <mesh key={`x${i}`} position={[s.x, s.y + 0.4 + (1 - d) * 2.2, s.z]} visible={d > 0}>
                <dodecahedronGeometry args={[s.r, 0]} />
                <meshToonMaterial color={i % 2 ? "#8c887e" : "#a9a497"} gradientMap={toon} />
              </mesh>
            );
          })}
        </group>
      ) : null}
      <Deck y={DECKS.lower} glow={lowerGlow} gunsGlow={gunsGlow} />
      {gunDecks === 2 ? <Deck y={DECKS.upper} glow={upperGlow} drop={upperDrop} gunsGlow={gunsGlow} /> : null}
      <Deck y={DECKS.weather} guns={false} />
      {BLOCKS.map(([x, level], i) => {
        const d = dropIn(topWeight, i, BLOCKS.length);
        return (
          <mesh
            key={`b${i}`}
            position={[x, DECKS.weather + 0.045 + BLOCK_H / 2 + level * (BLOCK_H + 0.02) + (1 - d) * 2.5, 0]}
            visible={d > 0}
          >
            <boxGeometry args={[0.52, BLOCK_H, 0.9]} />
            <meshToonMaterial color="#4b525c" gradientMap={toon} />
          </mesh>
        );
      })}
      <Jet amount={jet} t={t} />
      </group>
      {flood !== undefined ? <FloodWater heel={heel} sink={sink} level={flood} /> : null}
      {water ? (
        <group>
          <mesh position={[0, -1.6, 0]}>
            <boxGeometry args={[9, 3.2, DEPTH + 0.6]} />
            <meshStandardMaterial color={colors.water} transparent opacity={0.45} depthWrite={false} />
          </mesh>
          <mesh position={[0, 0.001, 0]} rotation={[-Math.PI / 2, 0, 0]}>
            <planeGeometry args={[9, DEPTH + 0.6]} />
            <meshBasicMaterial color="#8fb3bb" transparent opacity={0.35} depthWrite={false} side={THREE.DoubleSide} />
          </mesh>
        </group>
      ) : null}
    </group>
  );
};
