import { Outlines } from "@react-three/drei";
import React, { useMemo } from "react";
import * as THREE from "three";
import { toonGradient } from "./toon";

/*
 * A small white sailplane, in meters: slim fuselage ~7 m, long thin wings
 * ~18 m span, T-tail. Same axes as the 767: nose +x, up +y, right wing +z.
 */
export const Sailplane: React.FC = () => {
  const g = toonGradient();
  const white = useMemo(() => new THREE.MeshToonMaterial({ color: "#f3f4f2", gradientMap: g }), [g]);
  const canopy = useMemo(() => new THREE.MeshToonMaterial({ color: "#3b5878", gradientMap: g }), [g]);
  const red = useMemo(() => new THREE.MeshToonMaterial({ color: "#c8202c", gradientMap: g }), [g]);
  const OUT = "#0d1117";
  return (
    <group>
      {/* fuselage: a pod tapering to a thin boom */}
      <mesh position={[1.2, 0, 0]} rotation={[0, 0, -Math.PI / 2]} material={white}>
        <capsuleGeometry args={[0.42, 2.4, 6, 14]} />
        <Outlines thickness={2} color={OUT} />
      </mesh>
      <mesh position={[-1.9, 0.1, 0]} rotation={[0, 0, Math.PI / 2 - 0.03]} material={white}>
        <cylinderGeometry args={[0.32, 0.12, 4.2, 10]} />
        <Outlines thickness={2} color={OUT} />
      </mesh>
      <mesh position={[1.9, 0.33, 0]} scale={[1.3, 0.45, 0.42]} material={canopy}>
        <sphereGeometry args={[0.8, 14, 10]} />
      </mesh>
      {/* wings, slight dihedral */}
      {[-1, 1].map((s) => (
        <mesh key={s} position={[0.9, 0.25 + 0.12, s * 4.6]} rotation={[s * -0.05, 0, 0]} material={white}>
          <boxGeometry args={[0.95, 0.12, 9]} />
          <Outlines thickness={2} color={OUT} />
        </mesh>
      ))}
      {/* T-tail */}
      <mesh position={[-3.7, 0.85, 0]} rotation={[0, 0, -0.25]} material={red}>
        <boxGeometry args={[1.0, 1.5, 0.1]} />
        <Outlines thickness={2} color={OUT} />
      </mesh>
      <mesh position={[-3.9, 1.6, 0]} material={white}>
        <boxGeometry args={[0.7, 0.08, 3.0]} />
        <Outlines thickness={2} color={OUT} />
      </mesh>
    </group>
  );
};
