import React, { useMemo } from "react";
import * as THREE from "three";
import { colors } from "../theme";
import { toonGradient } from "./toon";

/*
 * Small stand-alone 3D props for chapter 3: a gunport close to the water,
 * and the "wardrobe on a skateboard" gag.
 */

/** A section of hull side (facing +z) with one open lower gunport; the sill is at y = SILL. */
export const SILL = 0.32;
const PORT = 0.7;

export const GunportWall: React.FC<{ lidOpen?: number }> = ({ lidOpen = 1 }) => {
  const toon = toonGradient();
  const wall = <meshToonMaterial color={colors.oak} gradientMap={toon} />;
  const W = 16;
  const top = SILL + PORT;
  return (
    <group>
      {/* Wall around the opening: below, above, left, right */}
      <mesh position={[0, (SILL - 1.5) / 2, 0]}>
        <boxGeometry args={[W, SILL + 1.5, 0.3]} />
        {wall}
      </mesh>
      <mesh position={[0, (top + 3) / 2, 0]}>
        <boxGeometry args={[W, 3 - top, 0.3]} />
        {wall}
      </mesh>
      {[-1, 1].map((side) => (
        <mesh key={side} position={[side * (PORT / 2 + (W / 2 - PORT / 2) / 2), SILL + PORT / 2, 0]}>
          <boxGeometry args={[W / 2 - PORT / 2, PORT, 0.3]} />
          {wall}
        </mesh>
      ))}
      {/* Plank seams: thin dark strips standing proud of the wall */}
      {[-1.1, -0.55, 1.65, 2.2].map((y) => (
        <mesh key={y} position={[0, y, 0.16]}>
          <boxGeometry args={[W, 0.03, 0.03]} />
          <meshToonMaterial color="#2e1d12" gradientMap={toon} />
        </mesh>
      ))}
      {/* Dark gun deck behind the port */}
      <mesh position={[0, SILL + PORT / 2, -0.9]}>
        <boxGeometry args={[PORT + 0.6, PORT + 0.6, 1.2]} />
        <meshToonMaterial color="#120c08" gradientMap={toon} />
      </mesh>
      {/* Bronze barrel poking out */}
      <mesh position={[0, SILL + 0.3, 0.25]} rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[0.09, 0.12, 1.1, 12]} />
        <meshToonMaterial color="#b0803a" gradientMap={toon} />
      </mesh>
      {/* Lid hinged at the top edge, red inside */}
      <group position={[0, top, 0.16]} rotation={[-lidOpen * 1.25, 0, 0]}>
        <mesh position={[0, -PORT / 2 - 0.03, 0.04]}>
          <boxGeometry args={[PORT + 0.08, PORT + 0.06, 0.08]} />
          <meshToonMaterial color={colors.oak} gradientMap={toon} />
        </mesh>
        <mesh position={[0, -PORT / 2 - 0.03, -0.01]}>
          <boxGeometry args={[PORT - 0.04, PORT - 0.06, 0.02]} />
          <meshToonMaterial color={colors.redBright} gradientMap={toon} />
        </mesh>
      </group>
    </group>
  );
};

/** A tall wardrobe standing on a skateboard. `tilt` rocks the wardrobe (radians); `roll` spins the wheels. */
export const WardrobeOnSkateboard: React.FC<{ tilt: number; roll: number; boardTilt?: number }> = ({ tilt, roll, boardTilt = 0 }) => {
  const toon = toonGradient();
  const W = 1.25;
  const H = 3.1;
  const D = 0.7;
  const deckY = 0.3;
  // Rock about whichever bottom edge it is tipping onto
  const pivot = (tilt >= 0 ? -1 : 1) * (W / 2);
  return (
    <group rotation={[0, 0, boardTilt]}>
      {/* Board */}
      <mesh position={[0, deckY, 0]}>
        <boxGeometry args={[1.7, 0.06, 0.5]} />
        <meshToonMaterial color={colors.hullRed} gradientMap={toon} />
      </mesh>
      {[-0.55, 0.55].map((x) =>
        [-0.2, 0.2].map((z) => (
          <group key={`${x}${z}`} position={[x, 0.11, z]}>
            <mesh rotation={[Math.PI / 2, roll, 0]}>
              <cylinderGeometry args={[0.1, 0.1, 0.08, 10]} />
              <meshToonMaterial color={colors.white} gradientMap={toon} />
            </mesh>
            <mesh position={[0, 0.09, -z * 0.5]}>
              <boxGeometry args={[0.08, 0.12, 0.25]} />
              <meshToonMaterial color="#888" gradientMap={toon} />
            </mesh>
          </group>
        )),
      )}
      {/* Wardrobe, rocking about one bottom edge */}
      <group position={[pivot, deckY + 0.03, 0]} rotation={[0, 0, tilt]}>
        <group position={[-pivot, 0, 0]}>
          <mesh position={[0, H / 2, 0]}>
            <boxGeometry args={[W, H, D]} />
            <meshToonMaterial color={colors.oakLight} gradientMap={toon} />
          </mesh>
          <mesh position={[0, H + 0.08, 0]}>
            <boxGeometry args={[W + 0.18, 0.16, D + 0.12]} />
            <meshToonMaterial color={colors.oak} gradientMap={toon} />
          </mesh>
          {/* Two doors standing proud of the front, with gold knobs */}
          {[-1, 1].map((side) => (
            <group key={side}>
              <mesh position={[side * (W / 4), H * 0.55, D / 2 + 0.03]}>
                <boxGeometry args={[W / 2 - 0.08, H * 0.75, 0.04]} />
                <meshToonMaterial color="#8d6440" gradientMap={toon} />
              </mesh>
              <mesh position={[side * 0.1, H * 0.55, D / 2 + 0.08]}>
                <sphereGeometry args={[0.045, 8, 6]} />
                <meshToonMaterial color={colors.gold} gradientMap={toon} />
              </mesh>
            </group>
          ))}
          <mesh position={[0, H * 0.08, D / 2 + 0.03]}>
            <boxGeometry args={[W - 0.08, H * 0.1, 0.04]} />
            <meshToonMaterial color="#8d6440" gradientMap={toon} />
          </mesh>
        </group>
      </group>
    </group>
  );
};

/** Fine choppy water in front of the gunport wall (the wall face is at z = 0.15). */
export const ChoppyWater: React.FC<{ t: number; level?: number; surge?: number }> = ({ t, level = 0.04, surge = 0 }) => {
  const geom = useMemo(() => {
    const g = new THREE.PlaneGeometry(24, 14, 120, 70);
    g.rotateX(-Math.PI / 2);
    g.translate(0, 0, 7.16);
    return g;
  }, []);
  const base = useMemo(() => Float32Array.from(geom.attributes.position.array as Float32Array), [geom]);
  const p = geom.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) {
    const x = base[i * 3];
    const z = base[i * 3 + 2];
    // Waves run in toward the hull and slap against it
    const y =
      0.09 * Math.sin(z * 2.2 + t * 3.1 + x * 0.3) +
      0.05 * Math.sin(x * 1.7 - t * 2.3) +
      0.03 * Math.sin((x - z) * 3.1 + t * 4.2) +
      // A swell that piles up against the hull, centered on the gunport
      0.24 * surge * Math.exp(-(z - 0.15) * 0.9) * Math.exp(-(x * x) / 6);
    p.setY(i, level + y);
  }
  p.needsUpdate = true;
  geom.computeVertexNormals();
  return (
    <mesh geometry={geom}>
      <meshStandardMaterial color="#4f8090" roughness={0.35} metalness={0.2} flatShading />
    </mesh>
  );
};
