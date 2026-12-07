import React, { useMemo } from "react";
import * as THREE from "three";
import { colors } from "../theme";
import { rand, toonGradient } from "./toon";

/*
 * The old air force base at Gimli, stylized, in meters. Two parallel runways
 * (6,800 ft ≈ 2,070 m) run along x; the left one (z < 0) is now a drag strip,
 * with a guardrail down its middle near the west end and a race-day crowd beside
 * it. The prairie stretches out flat; Lake Winnipeg lies far off toward +z.
 */

export const RWY_LEN = 2070;
export const RWY_W = 61;
/** Runway centerlines (z). Left = the drag strip runway. */
export const RWY_L_Z = -170;
export const RWY_R_Z = 170;
/** The drag strip: guardrail along the left runway's centerline between these x. */
export const DRAG_X0 = -760;
export const DRAG_X1 = -260;

const useToon = (color: string) => {
  const g = toonGradient();
  return useMemo(() => new THREE.MeshToonMaterial({ color, gradientMap: g }), [color, g]);
};

/**
 * Flat ground layers (fields, mown grass, lake) lie on top of each other. They are
 * drawn in a fixed order without writing depth, so overlapping layers never fight.
 */
const useFlat = (color: string) => {
  const g = toonGradient();
  return useMemo(() => new THREE.MeshToonMaterial({ color, gradientMap: g, depthWrite: false }), [color, g]);
};

const Runway: React.FC<{ z: number }> = ({ z }) => {
  const asphalt = useToon(colors.runway);
  const paint = useToon("#e9e6dc");
  const dashes = useMemo(() => Array.from({ length: Math.floor(RWY_LEN / 60) }, (_, i) => -RWY_LEN / 2 + 40 + i * 60), []);
  return (
    <group position={[0, 0, z]}>
      <mesh position={[0, 0.1, 0]} material={asphalt}>
        <boxGeometry args={[RWY_LEN, 0.2, RWY_W]} />
      </mesh>
      {dashes.map((x) => (
        <mesh key={x} position={[x, 0.22, 0]} rotation={[-Math.PI / 2, 0, 0]} material={paint}>
          <planeGeometry args={[30, 0.9]} />
        </mesh>
      ))}
      {/* threshold bars at both ends */}
      {[-1, 1].map((e) =>
        Array.from({ length: 8 }, (_, i) => (
          <mesh key={`${e}-${i}`} position={[e * (RWY_LEN / 2 - 30), 0.22, -24 + i * 6.8 + (i >= 4 ? 6 : 0) - 3]} rotation={[-Math.PI / 2, 0, 0]} material={paint}>
            <planeGeometry args={[40, 3]} />
          </mesh>
        )),
      )}
    </group>
  );
};

/** Concrete guardrail down the middle of the drag strip, with a start line. */
const DragStrip: React.FC = () => {
  const concrete = useToon("#ece8dc");
  const paint = useToon("#f4f1e8");
  const tree = useToon("#2b2f35");
  const len = DRAG_X1 - DRAG_X0;
  return (
    <group position={[0, 0, RWY_L_Z]}>
      <mesh position={[(DRAG_X0 + DRAG_X1) / 2, 0.6, 0]} material={concrete}>
        <boxGeometry args={[len, 1.2, 1.2]} />
      </mesh>
      <mesh position={[DRAG_X0 + 20, 0.23, 0]} rotation={[-Math.PI / 2, 0, 0]} material={paint}>
        <planeGeometry args={[1.2, RWY_W - 4]} />
      </mesh>
      {/* starting-light tree */}
      <mesh position={[DRAG_X0 + 12, 2.5, 0]} material={tree}>
        <boxGeometry args={[0.4, 5, 0.6]} />
      </mesh>
    </group>
  );
};

const Car: React.FC<{ position: [number, number, number]; color: string; rot?: number }> = ({ position, color, rot = 0 }) => {
  const body = useToon(color);
  const glass = useToon("#2a3444");
  const tire = useToon("#16181b");
  return (
    <group position={position} rotation={[0, rot, 0]}>
      <mesh position={[0, 0.75, 0]} material={body}>
        <boxGeometry args={[4.6, 0.8, 1.8]} />
      </mesh>
      <mesh position={[-0.3, 1.4, 0]} material={glass}>
        <boxGeometry args={[2.3, 0.6, 1.6]} />
      </mesh>
      {[
        [1.5, 0.9],
        [1.5, -0.9],
        [-1.5, 0.9],
        [-1.5, -0.9],
      ].map(([x, z], i) => (
        <mesh key={i} position={[x, 0.38, z]} rotation={[Math.PI / 2, 0, 0]} material={tire}>
          <cylinderGeometry args={[0.38, 0.38, 0.3, 10]} />
        </mesh>
      ))}
    </group>
  );
};

const Camper: React.FC<{ position: [number, number, number]; rot?: number; stripe: string }> = ({ position, rot = 0, stripe }) => {
  const white = useToon("#efece3");
  const s = useToon(stripe);
  const win = useToon("#2a3444");
  return (
    <group position={position} rotation={[0, rot, 0]}>
      <mesh position={[0, 1.8, 0]} material={white}>
        <boxGeometry args={[8, 2.8, 2.5]} />
      </mesh>
      <mesh position={[0, 1.4, 0]} material={s}>
        <boxGeometry args={[8.05, 0.35, 2.55]} />
      </mesh>
      <mesh position={[3.3, 2.4, 0]} material={win}>
        <boxGeometry args={[1.4, 0.8, 2.56]} />
      </mesh>
    </group>
  );
};

/** A standing person; `bike` puts them on a bicycle. Height in meters. */
export const PersonFig: React.FC<{ position: [number, number, number]; shirt: string; h?: number; bike?: boolean; rot?: number; wheel?: number }> = ({
  position,
  shirt,
  h = 1.7,
  bike,
  rot = 0,
  wheel = 0,
}) => {
  const top = useToon(shirt);
  const legs = useToon("#2e3a52");
  const skin = useToon("#d9a982");
  const frame = useToon("#b8322c");
  const tire = useToon("#16181b");
  const k = h / 1.7;
  const lift = bike ? 0.55 * k : 0;
  return (
    <group position={position} rotation={[0, rot, 0]}>
      {bike ? (
        <group scale={k}>
          {[-0.5, 0.5].map((x) => (
            <mesh key={x} position={[x, 0.33, 0]} rotation={[0, 0, wheel]} material={tire}>
              <torusGeometry args={[0.31, 0.04, 6, 14]} />
            </mesh>
          ))}
          <mesh position={[0, 0.5, 0]} rotation={[0, 0, 0.2]} material={frame}>
            <boxGeometry args={[1.0, 0.06, 0.06]} />
          </mesh>
          <mesh position={[0.05, 0.65, 0]} rotation={[0, 0, -0.4]} material={frame}>
            <boxGeometry args={[0.06, 0.55, 0.06]} />
          </mesh>
        </group>
      ) : null}
      <group position={[0, lift, 0]} scale={k}>
        <mesh position={[0, bike ? 0.35 : 0.45, 0]} material={legs}>
          <boxGeometry args={[0.28, bike ? 0.4 : 0.9, 0.34]} />
        </mesh>
        <mesh position={[0, 1.15, 0]} material={top}>
          <capsuleGeometry args={[0.2, 0.4, 3, 8]} />
        </mesh>
        <mesh position={[0, 1.58, 0]} material={skin}>
          <sphereGeometry args={[0.13, 10, 8]} />
        </mesh>
      </group>
    </group>
  );
};

/** Barbecue with a smoke column that drifts up with the frame. */
const Barbecue: React.FC<{ position: [number, number, number]; frame: number }> = ({ position, frame }) => {
  const black = useToon("#1d2024");
  const smoke = useMemo(() => new THREE.MeshToonMaterial({ color: "#d8d4cc", gradientMap: toonGradient(), transparent: true, opacity: 0.55 }), []);
  return (
    <group position={position}>
      <mesh position={[0, 0.95, 0]} material={black}>
        <sphereGeometry args={[0.45, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2]} />
      </mesh>
      <mesh position={[0, 0.5, 0]} material={black}>
        <cylinderGeometry args={[0.05, 0.05, 1, 6]} />
      </mesh>
      {Array.from({ length: 9 }, (_, i) => {
        const t = ((frame / 70 + i / 9) % 1 + 1) % 1;
        const s = 0.3 + t * 1.4;
        return (
          <mesh key={i} position={[t * 2.5, 1.2 + t * 7, Math.sin(i * 2.1) * t * 0.8]} scale={[s, s, s]} material={smoke}>
            <icosahedronGeometry args={[1, 0]} />
          </mesh>
        );
      })}
    </group>
  );
};

const PALETTE = ["#c0392b", "#2a6fb0", "#e0b43a", "#3f8f5a", "#7d3c98", "#e07b1a", "#ecf0f1", "#34495e"];

/** Race-day crowd beside the drag strip: cars, campers, people, bikes, a barbecue, a banner. */
export const RaceDay: React.FC<{ frame: number }> = ({ frame }) => {
  const banner = useToon("#e8c547");
  const pole = useToon("#4a4e55");
  const layout = useMemo(() => {
    const zEdge = RWY_L_Z - RWY_W / 2; // south edge of the drag strip runway
    const cars = Array.from({ length: 34 }, (_, i) => ({
      x: DRAG_X0 + 20 + (i % 17) * 14 + rand(i) * 3,
      z: zEdge - 18 - Math.floor(i / 17) * 9,
      c: PALETTE[Math.floor(rand(i + 50) * PALETTE.length)],
      r: Math.PI / 2 + (rand(i + 70) - 0.5) * 0.2,
    }));
    const campers = Array.from({ length: 7 }, (_, i) => ({
      x: DRAG_X0 + 40 + i * 34,
      z: zEdge - 48 - rand(i + 90) * 6,
      stripe: PALETTE[i % 6],
      r: (rand(i + 95) - 0.5) * 0.3,
    }));
    const people = Array.from({ length: 70 }, (_, i) => ({
      x: DRAG_X0 + 10 + rand(i + 200) * 280,
      z: zEdge - 4 - rand(i + 300) * 34,
      c: PALETTE[Math.floor(rand(i + 400) * PALETTE.length)],
      h: rand(i + 500) > 0.75 ? 1.15 : 1.7,
      r: rand(i + 600) * Math.PI * 2,
    }));
    return { cars, campers, people, zEdge };
  }, []);
  const { zEdge } = layout;
  return (
    <group>
      {/* race cars at the start line, one each side of the guardrail */}
      <Car position={[DRAG_X0 + 14, 0.2, RWY_L_Z - 6]} color="#c0392b" />
      <Car position={[DRAG_X0 + 14, 0.2, RWY_L_Z + 6]} color="#2a6fb0" />
      {layout.cars.map((c, i) => (
        <Car key={i} position={[c.x, 0, c.z]} color={c.c} rot={c.r} />
      ))}
      {layout.campers.map((c, i) => (
        <Camper key={i} position={[c.x, 0, c.z]} stripe={c.stripe} rot={c.r} />
      ))}
      {layout.people.map((p, i) => (
        <PersonFig key={i} position={[p.x, 0, p.z]} shirt={p.c} h={p.h} rot={p.r} />
      ))}
      {/* kids on bikes, riding along the grass */}
      {[0, 1, 2].map((i) => (
        <PersonFig
          key={`b${i}`}
          position={[DRAG_X0 + 120 + i * 5 + ((frame * 0.12) % 60), 0, zEdge - 2.5 - i * 1.6]}
          shirt={PALETTE[i + 2]}
          h={1.2}
          bike
          wheel={-frame * 0.3}
        />
      ))}
      <Barbecue position={[DRAG_X0 + 150, 0, zEdge - 30]} frame={frame} />
      {/* FAMILY DAY banner across two poles */}
      <group position={[DRAG_X0 + 60, 0, zEdge - 6]}>
        {[-7, 7].map((x) => (
          <mesh key={x} position={[x, 3, 0]} material={pole}>
            <cylinderGeometry args={[0.12, 0.12, 6, 6]} />
          </mesh>
        ))}
        <mesh position={[0, 5, 0]} material={banner}>
          <boxGeometry args={[14, 1.6, 0.1]} />
        </mesh>
      </group>
    </group>
  );
};

/** The whole airfield on the prairie. */
export const Airfield: React.FC<{ frame: number; crowd?: boolean }> = ({ frame, crowd = true }) => {
  const ground = useFlat(colors.prairie);
  const lake = useFlat(colors.lake);
  const hangar = useToon("#8b9188");
  const roof = useToon("#6c726b");
  const grass = useFlat("#7d9150");
  const patchColors = [colors.prairieDark, "#a5a35b", "#93a35a", "#b3a76a", "#7a8a45"];
  const patchMats = patchColors.map((c) => useFlat(c)); // eslint-disable-line react-hooks/rules-of-hooks
  const patches = useMemo(
    () =>
      Array.from({ length: 70 }, (_, i) => {
        const x = (rand(i + 10) - 0.5) * 9000;
        const z = (rand(i + 20) - 0.5) * 9000;
        return { x, z, w: 400 + rand(i + 30) * 700, d: 300 + rand(i + 40) * 600, m: i % patchColors.length };
      }).filter((p) => Math.abs(p.z) > 520 || Math.abs(p.x) > RWY_LEN / 2 + 300),
    [patchColors.length],
  );
  const town = useMemo(
    () => Array.from({ length: 60 }, (_, i) => ({ x: 1200 + rand(i + 700) * 900, z: 1700 + rand(i + 800) * 600, h: 5 + rand(i + 900) * 6 })),
    [],
  );
  return (
    <group>
      <mesh position={[0, 0, 0]} rotation={[-Math.PI / 2, 0, 0]} material={ground} renderOrder={-1000}>
        <planeGeometry args={[30000, 30000]} />
      </mesh>
      {patches.map((p, i) => (
        <mesh key={i} position={[p.x, 0.04, p.z]} rotation={[-Math.PI / 2, 0, 0]} material={patchMats[p.m]} renderOrder={-900 + i}>
          <planeGeometry args={[p.w, p.d]} />
        </mesh>
      ))}
      {/* mown grass around the runways */}
      <mesh position={[0, 0.05, 0]} rotation={[-Math.PI / 2, 0, 0]} material={grass} renderOrder={-500}>
        <planeGeometry args={[RWY_LEN + 300, 900]} />
      </mesh>
      {/* Lake Winnipeg, off to the east */}
      <mesh position={[0, 0.06, 2600 + 7000]} rotation={[-Math.PI / 2, 0, 0]} material={lake} renderOrder={-400}>
        <planeGeometry args={[30000, 14000]} />
      </mesh>
      {/* the town of Gimli on the shore */}
      {town.map((b, i) => (
        <mesh key={i} position={[b.x, b.h / 2, b.z]} material={i % 3 ? hangar : roof}>
          <boxGeometry args={[14, b.h, 12]} />
        </mesh>
      ))}
      <Runway z={RWY_L_Z} />
      <Runway z={RWY_R_Z} />
      {/* connecting taxiway */}
      <mesh position={[300, 0.09, 0]} material={useToon(colors.runway)}>
        <boxGeometry args={[25, 0.18, RWY_R_Z - RWY_L_Z]} />
      </mesh>
      {/* the old base's hangars */}
      {[0, 1, 2, 3].map((i) => (
        <group key={i} position={[150 + i * 110, 0, -420]}>
          <mesh position={[0, 11, 0]} material={hangar}>
            <boxGeometry args={[80, 22, 60]} />
          </mesh>
          <mesh position={[0, 22, 0]} rotation={[0, 0, Math.PI / 2]} scale={[1, 1, 1]} material={roof}>
            <cylinderGeometry args={[30, 30, 80, 16, 1, false, 0, Math.PI]} />
          </mesh>
        </group>
      ))}
      <DragStrip />
      {crowd ? <RaceDay frame={frame} /> : null}
    </group>
  );
};
