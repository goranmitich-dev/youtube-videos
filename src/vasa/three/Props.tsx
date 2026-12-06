import React from "react";
import { colors } from "../theme";
import { rand, toonGradient } from "./toon";

/** Height of the shipyard ground; the ship sits on its slipway with the keel just above. */
export const YARD_GROUND = 0.15;
export const YARD_SHIP_Y = 1.45;

/** Royal crown on a cushion and stand (no portrait: we never show the king's face). */
export const Crown3D: React.FC<{ spin: number }> = ({ spin }) => {
  const toon = toonGradient();
  const gold = <meshToonMaterial color={colors.gold} gradientMap={toon} />;
  const points = 8;
  return (
    <group>
      {/* Stand */}
      <mesh position={[0, -2.2, 0]}>
        <cylinderGeometry args={[0.5, 0.8, 3, 8]} />
        <meshToonMaterial color={colors.oak} gradientMap={toon} />
      </mesh>
      <mesh position={[0, -0.6, 0]}>
        <boxGeometry args={[2.4, 0.3, 2.4]} />
        <meshToonMaterial color={colors.oakLight} gradientMap={toon} />
      </mesh>
      {/* Cushion */}
      <mesh position={[0, -0.25, 0]} scale={[1, 0.35, 1]}>
        <sphereGeometry args={[1.15, 8, 6]} />
        <meshToonMaterial color={colors.hullRed} gradientMap={toon} />
      </mesh>
      {/* Tassels */}
      {[
        [1, 1],
        [1, -1],
        [-1, 1],
        [-1, -1],
      ].map(([x, z]) => (
        <mesh key={`${x}${z}`} position={[x * 0.85, -0.45, z * 0.85]}>
          <coneGeometry args={[0.1, 0.3, 5]} />
          {gold}
        </mesh>
      ))}
      <group rotation={[0, spin, 0]} position={[0, 0.15, 0]}>
        {/* Band */}
        <mesh position={[0, 0.3, 0]}>
          <cylinderGeometry args={[0.72, 0.68, 0.45, 16, 1, true]} />
          <meshToonMaterial color={colors.gold} gradientMap={toon} side={2} />
        </mesh>
        {/* Points with pearls, jewels on the band */}
        {Array.from({ length: points }, (_, i) => {
          const a = (i / points) * Math.PI * 2;
          return (
            <group key={i} rotation={[0, a, 0]}>
              <mesh position={[0.7, 0.75, 0]}>
                <coneGeometry args={[0.16, 0.5, 4]} />
                {gold}
              </mesh>
              <mesh position={[0.7, 1.05, 0]}>
                <sphereGeometry args={[0.07, 6, 4]} />
                <meshToonMaterial color={colors.white} gradientMap={toon} />
              </mesh>
              <mesh position={[0.71, 0.3, 0]}>
                <octahedronGeometry args={[0.09, 0]} />
                <meshToonMaterial color={i % 2 ? colors.redBright : colors.swedenBlue} gradientMap={toon} />
              </mesh>
            </group>
          );
        })}
        {/* Arches, orb and cross */}
        {[0, Math.PI / 2].map((r) => (
          <mesh key={r} rotation={[0, r, 0]} position={[0, 0.55, 0]}>
            <torusGeometry args={[0.68, 0.045, 5, 16, Math.PI]} />
            {gold}
          </mesh>
        ))}
        <mesh position={[0, 1.3, 0]}>
          <sphereGeometry args={[0.15, 8, 6]} />
          {gold}
        </mesh>
        <mesh position={[0, 1.55, 0]}>
          <boxGeometry args={[0.06, 0.3, 0.06]} />
          {gold}
        </mesh>
        <mesh position={[0, 1.58, 0]}>
          <boxGeometry args={[0.2, 0.06, 0.06]} />
          {gold}
        </mesh>
      </group>
    </group>
  );
};

/** Faceless low-poly figure in 1620s dress (long coat, wide hat). */
export const Person: React.FC<{ position: [number, number, number]; coat: string; rotY?: number; hat?: boolean }> = ({
  position,
  coat,
  rotY = 0,
  hat = true,
}) => {
  const toon = toonGradient();
  return (
    <group position={position} rotation={[0, rotY, 0]}>
      <mesh position={[0, 0.45, 0]}>
        <cylinderGeometry args={[0.2, 0.32, 0.9, 6]} />
        <meshToonMaterial color={coat} gradientMap={toon} />
      </mesh>
      <mesh position={[0, 1.05, 0]}>
        <cylinderGeometry args={[0.24, 0.2, 0.4, 6]} />
        <meshToonMaterial color={coat} gradientMap={toon} />
      </mesh>
      {/* White ruff collar */}
      <mesh position={[0, 1.28, 0]}>
        <cylinderGeometry args={[0.2, 0.2, 0.08, 8]} />
        <meshToonMaterial color={colors.white} gradientMap={toon} />
      </mesh>
      <mesh position={[0, 1.45, 0]}>
        <sphereGeometry args={[0.15, 8, 6]} />
        <meshToonMaterial color="#d9b08c" gradientMap={toon} />
      </mesh>
      {hat ? (
        <group position={[0, 1.6, 0]}>
          <mesh>
            <cylinderGeometry args={[0.3, 0.3, 0.03, 10]} />
            <meshToonMaterial color="#1c1714" gradientMap={toon} />
          </mesh>
          <mesh position={[0, 0.1, 0]}>
            <cylinderGeometry args={[0.13, 0.15, 0.2, 8]} />
            <meshToonMaterial color="#1c1714" gradientMap={toon} />
          </mesh>
        </group>
      ) : null}
    </group>
  );
};

const Pole: React.FC<{ position: [number, number, number]; h: number; r?: number; horizontal?: boolean; len?: number }> = ({
  position,
  h,
  r = 0.06,
  horizontal,
  len,
}) => {
  const toon = toonGradient();
  return (
    <mesh position={position} rotation={horizontal ? [0, 0, Math.PI / 2] : [0, 0, 0]}>
      <cylinderGeometry args={[r, r, horizontal ? (len ?? h) : h, 5]} />
      <meshToonMaterial color="#8a6a45" gradientMap={toon} />
    </mesh>
  );
};

/** Stockholm naval yard: ground, slipway, scaffolding, timber piles. */
export const Shipyard: React.FC<{ scaffold?: number }> = ({ scaffold = 1 }) => {
  const toon = toonGradient();
  const xs = Array.from({ length: 9 }, (_, i) => -6 + i * 1.5);
  return (
    <group>
      <mesh position={[0, YARD_GROUND - 0.5, 8]}>
        <boxGeometry args={[90, 1, 44]} />
        <meshToonMaterial color="#7d6a4b" gradientMap={toon} />
      </mesh>
      {/* Slipway sleepers */}
      {Array.from({ length: 16 }, (_, i) => (
        <mesh key={i} position={[-7.5 + i, YARD_GROUND + 0.1, 0]}>
          <boxGeometry args={[0.35, 0.25, 2.6]} />
          <meshToonMaterial color="#5a3b25" gradientMap={toon} />
        </mesh>
      ))}
      {/* Scaffolding on both sides */}
      <group scale={[1, scaffold, 1]} visible={scaffold > 0.01}>
        {[2.9, -2.9].map((z) =>
          xs.map((x) => <Pole key={`${z}${x}`} position={[x, YARD_GROUND + 2.6, z]} h={5.2} />),
        )}
        {[2.9, -2.9].map((z) =>
          [1.6, 3.2, 4.8].map((y) => (
            <Pole key={`${z}${y}`} position={[0, YARD_GROUND + y, z]} h={0} horizontal len={12.4} r={0.045} />
          )),
        )}
      </group>
      {/* Timber piles */}
      {[
        [9, 6],
        [-11, 7],
        [12, -1],
      ].map(([x, z], k) => (
        <group key={k} position={[x, YARD_GROUND, z]} rotation={[0, rand(k) * 0.6, 0]}>
          {Array.from({ length: 10 }, (_, i) => {
            const row = i < 4 ? 0 : i < 7 ? 1 : i < 9 ? 2 : 3;
            const inRow = [0, 4, 7, 9][row];
            const col = i - inRow;
            return (
              <mesh key={i} position={[0, 0.22 + row * 0.38, (col - (3 - row) / 2) * 0.44]} rotation={[0, 0, Math.PI / 2]}>
                <cylinderGeometry args={[0.2, 0.2, 4, 7]} />
                <meshToonMaterial color={i % 2 ? "#a8865a" : "#94744b"} gradientMap={toon} />
              </mesh>
            );
          })}
        </group>
      ))}
      {/* Sheds */}
      {[
        [-16, -4],
        [16, 3],
      ].map(([x, z], i) => (
        <group key={i} position={[x, YARD_GROUND, z]}>
          <mesh position={[0, 1.4, 0]}>
            <boxGeometry args={[5, 2.8, 4]} />
            <meshToonMaterial color="#a0522d" gradientMap={toon} />
          </mesh>
          <mesh position={[0, 3.3, 0]} rotation={[0, Math.PI / 4, 0]} scale={[3.8, 1, 3]}>
            <coneGeometry args={[1, 1.2, 4]} />
            <meshToonMaterial color="#4a3a33" gradientMap={toon} />
          </mesh>
        </group>
      ))}
    </group>
  );
};

/** Stone quay along the ship's port side (−z), with bollards. */
export const Quay: React.FC = () => {
  const toon = toonGradient();
  return (
    <group>
      <mesh position={[0, 0.2, -6.5]}>
        <boxGeometry args={[40, 1.4, 5]} />
        <meshToonMaterial color="#8d8574" gradientMap={toon} />
      </mesh>
      {Array.from({ length: 8 }, (_, i) => (
        <mesh key={i} position={[-12 + i * 3.5, 1.1, -4.4]}>
          <cylinderGeometry args={[0.15, 0.18, 0.5, 6]} />
          <meshToonMaterial color="#2b2622" gradientMap={toon} />
        </mesh>
      ))}
    </group>
  );
};
