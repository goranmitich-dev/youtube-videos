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
  const stones = useMemo(
    () =>
      Array.from({ length: 26 }, (_, i) => ({
        x: (rand(i) - 0.5) * 1.6,
        y: DECKS.hold - 0.32 + rand(i + 40) * 0.2,
        z: (rand(i + 80) - 0.5) * 1.1,
        r: 0.11 + rand(i + 120) * 0.08,
      })),
    [],
  );
  return (
    <group>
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
          {stones.map((s, i) => (
            <mesh key={i} position={[s.x, s.y + 0.4, s.z]}>
              <dodecahedronGeometry args={[s.r, 0]} />
              <meshToonMaterial color={i % 3 ? "#7d7a72" : "#9a968c"} gradientMap={toon} />
            </mesh>
          ))}
        </group>
      ) : null}
      <Deck y={DECKS.lower} glow={lowerGlow} gunsGlow={gunsGlow} />
      {gunDecks === 2 ? <Deck y={DECKS.upper} glow={upperGlow} drop={upperDrop} gunsGlow={gunsGlow} /> : null}
      <Deck y={DECKS.weather} guns={false} />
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
