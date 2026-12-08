import { Outlines } from "@react-three/drei";
import React, { useMemo } from "react";
import { useCurrentFrame } from "remotion";
import * as THREE from "three";
import { rand, toonGradient } from "../../gimli/three/toon";

/*
 * The Hyatt Regency atrium, stylized, in meters. The walkways run along z between
 * the guest-room tower (z < -WALK_HALF) and the function block (z > WALK_HALF).
 * The fourth-floor walkway hangs directly above the second (x = STACK_X); the
 * third-floor walkway runs off to one side (x = THIRD_X). Glass roof at ROOF_Y.
 */
export const WALK_HALF = 18;
export const STACK_X = -5;
export const THIRD_X = 9;
export const Y2 = 5;
export const Y3 = 8.2;
export const Y4 = 11.4;
export const ROOF_Y = 19;
const DECK_W = 3;
const OUT = "#141414";

export type Mood = "day" | "evening" | "after" | "night" | "rebuilt";

const MOODS: Record<Mood, { sky: string; fog: string; sun: { position: [number, number, number]; color: string; intensity: number }; floor: string; wall: string }> = {
  day: { sky: "#cfe2ee", fog: "#d9d2c0", sun: { position: [12, 30, 10], color: "#fff4dc", intensity: 2.2 }, floor: "#7a4a2c", wall: "#ece1c8" },
  evening: { sky: "#f0b67a", fog: "#cfa77a", sun: { position: [-25, 18, 14], color: "#ffc27a", intensity: 2.5 }, floor: "#5a3a26", wall: "#ead6b4" },
  after: { sky: "#3a4a63", fog: "#2b3648", sun: { position: [-10, 30, 10], color: "#9fb4d6", intensity: 0.9 }, floor: "#3d3029", wall: "#8f97a6" },
  night: { sky: "#141d33", fog: "#1d2438", sun: { position: [-10, 30, 10], color: "#ffd9a0", intensity: 1.1 }, floor: "#4d3020", wall: "#b9a587" },
  rebuilt: { sky: "#cfe2ee", fog: "#d9d2c0", sun: { position: [12, 30, 10], color: "#fff4dc", intensity: 2.2 }, floor: "#8a6a4c", wall: "#ece1c8" },
};
export const moodOf = (m: Mood) => MOODS[m];

const useToon = (color: string, extra: Partial<THREE.MeshToonMaterialParameters> = {}) => {
  const g = toonGradient();
  return useMemo(() => new THREE.MeshToonMaterial({ color, gradientMap: g, ...extra }), [color, g]); // eslint-disable-line react-hooks/exhaustive-deps
};

const Box: React.FC<{ p: [number, number, number]; s: [number, number, number]; m: THREE.Material; outline?: number; glow?: string }> = ({ p, s, m, outline = 1.4, glow }) => (
  <mesh position={p} material={m}>
    <boxGeometry args={s} />
    {outline ? <Outlines thickness={glow ? 7 : outline} color={glow ?? OUT} /> : null}
  </mesh>
);

/** A thin vertical steel rod from y0 to y1. */
const Rod: React.FC<{ x: number; z: number; y0: number; y1: number; m: THREE.Material }> = ({ x, z, y0, y1, m }) => (
  <mesh position={[x, (y0 + y1) / 2, z]} material={m}>
    <cylinderGeometry args={[0.07, 0.07, y1 - y0, 6]} />
  </mesh>
);

/** One walkway: deck, side beams, three cross box beams, glass railings. */
const Walkway: React.FC<{ x: number; y: number; glow?: string; deck: THREE.Material; side: THREE.Material; rail: THREE.Material; glass: THREE.Material }> = ({ x, y, glow, deck, side, rail, glass }) => (
  <group position={[x, y, 0]}>
    <Box p={[0, 0, 0]} s={[DECK_W, 0.35, WALK_HALF * 2]} m={deck} glow={glow} />
    {[-1, 1].map((e) => (
      <group key={e}>
        <Box p={[(e * DECK_W) / 2, -0.25, 0]} s={[0.25, 0.7, WALK_HALF * 2]} m={side} outline={1} />
        <Box p={[(e * DECK_W) / 2, 0.75, 0]} s={[0.08, 1.0, WALK_HALF * 2]} m={glass} outline={0} />
        <Box p={[(e * DECK_W) / 2, 1.28, 0]} s={[0.16, 0.1, WALK_HALF * 2]} m={rail} outline={0.8} />
      </group>
    ))}
    {[-WALK_HALF / 2, 0, WALK_HALF / 2].map((z) => (
      <Box key={z} p={[0, -0.45, z]} s={[DECK_W + 0.9, 0.45, 0.45]} m={side} outline={1} />
    ))}
  </group>
);

/** Faceless low-poly silhouette (capsule body, ball head). */
const Figure: React.FC<{ p: [number, number, number]; m: THREE.Material; h?: number; bob?: number; rotY?: number; suitcase?: THREE.Material }> = ({ p, m, h = 1.7, bob = 0, rotY = 0, suitcase }) => (
  <group position={[p[0], p[1] + bob, p[2]]} rotation={[0, rotY, 0]} scale={h / 1.7}>
    <mesh position={[0, 0.72, 0]} material={m}>
      <capsuleGeometry args={[0.2, 0.8, 3, 8]} />
    </mesh>
    <mesh position={[0, 1.48, 0]} material={m}>
      <sphereGeometry args={[0.15, 10, 8]} />
    </mesh>
    {suitcase ? (
      <mesh position={[0.32, 0.3, -0.25]} material={suitcase}>
        <boxGeometry args={[0.18, 0.5, 0.36]} />
      </mesh>
    ) : null}
  </group>
);

export type AtriumProps = {
  mood?: Mood;
  /** Silhouettes: dancers on the floor, people along the walkway rails, a band on its riser. */
  dancers?: number;
  onWalkways?: number;
  band?: boolean;
  /** People walking across the walkways (with luggage), 0 = none. */
  walkers?: number;
  /** Small figures running across the second-floor walkway. */
  runners?: number;
  /** 0..1 outline glow on a walkway. */
  glow4?: number;
  glow2?: number;
  glow3?: number;
  /** Hide the 3rd-floor walkway (for the stacked close-ups). */
  hideThird?: boolean;
  /** Rebuilt layout: one second-floor walkway standing on columns. */
  rebuilt?: boolean;
  /** Show the hanger rods brighter (design-idea shots). */
  rodsBright?: boolean;
};


export const Atrium: React.FC<AtriumProps> = ({
  mood = "evening",
  dancers = 0,
  onWalkways = 0,
  band = false,
  walkers = 0,
  runners = 0,
  glow4 = 0,
  glow2 = 0,
  glow3 = 0,
  hideThird = false,
  rebuilt = false,
  rodsBright = false,
}) => {
  const f = useCurrentFrame();
  const M = MOODS[mood];
  const dark = mood === "after" || mood === "night";
  const floor = useToon(M.floor);
  const wall = useToon(M.wall);
  const wallShade = useToon(dark ? "#5d6575" : "#cdbb98");
  const side = useToon(dark ? "#4a4f59" : "#8a96a3");
  const rail = useToon(dark ? "#5b616b" : "#9aa5b1");
  const glass = useToon("#bcd8e6", { transparent: true, opacity: 0.28, depthWrite: false });
  const roofGlass = useToon(dark ? "#2c3c56" : "#bfe0f0", { transparent: true, opacity: 0.45, depthWrite: false });
  const truss = useToon(dark ? "#3f4652" : "#f1ede4");
  const rod = useToon(rodsBright ? "#e8edf3" : dark ? "#6d7480" : "#5b6672");
  const person = useToon(dark ? "#22262e" : "#3a3f4a");
  const person2 = useToon(dark ? "#2a2730" : "#5a4a5e");
  const person3 = useToon(dark ? "#262d2a" : "#4a5a5a");
  const brass = useToon("#d9a441");
  const riser = useToon("#5b2f2a");
  const column = useToon(dark ? "#7d7f86" : "#e4ddd0");
  const window_ = useToon(dark ? "#f4b860" : "#9fc3d6");
  const people = [person, person2, person3];

  const glowColor = (_g: number): string | undefined => undefined;
  const deck2 = useToon("#ffffff");
  const deck3 = useToon("#ffffff");
  const deck4 = useToon("#ffffff");
  const base = new THREE.Color(dark ? "#7d7f86" : "#d9d3c6");
  const gold = new THREE.Color("#f2b630");
  deck2.color.copy(base).lerp(gold, glow2);
  deck3.color.copy(base).lerp(gold, glow3);
  deck4.color.copy(base).lerp(gold, glow4);

  const dancerSpots = useMemo(
    () =>
      Array.from({ length: dancers }, (_, i) => {
        const a = rand(i * 3 + 1) * Math.PI * 2;
        const r = 2 + Math.sqrt(rand(i * 3 + 2)) * 9;
        return { x: Math.cos(a) * r * 1.2 - 1, z: Math.sin(a) * r, ph: rand(i * 3 + 3) * 6.28, h: 1.55 + rand(i + 50) * 0.3, k: i % 3 };
      }),
    [dancers],
  );
  const railSpots = useMemo(() => {
    const out: { x: number; y: number; z: number; k: number }[] = [];
    for (let i = 0; i < onWalkways; i++) {
      const lvl = i % 5 < 3 ? Y2 : Y4; // more on the second floor
      const e = rand(i + 7) > 0.5 ? 1 : -1;
      out.push({ x: STACK_X + e * (DECK_W / 2 - 0.45), y: lvl + 0.18, z: -WALK_HALF + 2 + rand(i + 21) * (WALK_HALF * 2 - 4), k: i % 3 });
    }
    return out;
  }, [onWalkways]);

  const W = 26; // half width of the atrium (x)
  return (
    <group>
      {/* floor and dance floor */}
      <Box p={[0, -0.1, 0]} s={[W * 2, 0.2, 60]} m={wallShade} outline={0} />
      <Box p={[-1, 0.02, 0]} s={[22, 0.06, 26]} m={floor} outline={0} />
      {/* end buildings: tower (z-) and function block (z+) with window bands */}
      {[-1, 1].map((e) => (
        <group key={e} position={[0, 0, e * (WALK_HALF + 4)]}>
          <Box p={[0, ROOF_Y / 2, 0]} s={[W * 2, ROOF_Y + 2, 8]} m={wall} outline={1.2} />
          {[Y2, Y3, Y4, 14.6].map((y) =>
            Array.from({ length: 9 }, (_, i) => (
              <Box key={`${y}${i}`} p={[-W + 4 + i * 5.6, y + 1.4, -e * 4.02]} s={[3.2, 1.6, 0.05]} m={window_} outline={0} />
            )),
          )}
        </group>
      ))}
      {/* side walls */}
      {[-1, 1].map((e) => (
        <Box key={e} p={[e * W, ROOF_Y / 2, 0]} s={[0.6, ROOF_Y + 2, 60]} m={wallShade} outline={1} />
      ))}
      {/* glass roof with trusses */}
      <Box p={[0, ROOF_Y + 0.6, 0]} s={[W * 2, 0.1, 52]} m={roofGlass} outline={0} />
      {Array.from({ length: 9 }, (_, i) => (
        <Box key={i} p={[-W + 3 + i * 6.25, ROOF_Y, 0]} s={[0.35, 0.9, 52]} m={truss} outline={1} />
      ))}
      {Array.from({ length: 7 }, (_, i) => (
        <Box key={i} p={[0, ROOF_Y + 0.3, -21 + i * 7]} s={[W * 2, 0.3, 0.25]} m={truss} outline={0.8} />
      ))}
      {rebuilt ? (
        <group>
          <Walkway x={STACK_X} y={Y2} glow={glowColor(glow2)} deck={deck2} side={side} rail={rail} glass={glass} />
          {[-WALK_HALF / 2, 0, WALK_HALF / 2].map((z) =>
            [-1, 1].map((e) => (
              <mesh key={`${z}${e}`} position={[STACK_X + e * 1.2, Y2 / 2 - 0.4, z]} material={column}>
                <cylinderGeometry args={[0.45, 0.45, Y2 - 0.8, 12]} />
                <Outlines thickness={1.2} color={OUT} />
              </mesh>
            )),
          )}
        </group>
      ) : (
        <group>
          <Walkway x={STACK_X} y={Y4} glow={glowColor(glow4)} deck={deck4} side={side} rail={rail} glass={glass} />
          <Walkway x={STACK_X} y={Y2} glow={glowColor(glow2)} deck={deck2} side={side} rail={rail} glass={glass} />
          {!hideThird ? <Walkway x={THIRD_X} y={Y3} glow={glowColor(glow3)} deck={deck3} side={side} rail={rail} glass={glass} /> : null}
          {/* hanger rods: roof → 4th → 2nd for the stack, roof → 3rd for the offset walkway */}
          {[-WALK_HALF / 2, 0, WALK_HALF / 2].map((z) =>
            [-1, 1].map((e) => (
              <group key={`${z}${e}`}>
                <Rod x={STACK_X + e * (DECK_W / 2 + 0.3)} z={z} y0={Y2 - 0.6} y1={ROOF_Y} m={rod} />
                {!hideThird ? <Rod x={THIRD_X + e * (DECK_W / 2 + 0.3)} z={z} y0={Y3 - 0.6} y1={ROOF_Y} m={rod} /> : null}
              </group>
            )),
          )}
        </group>
      )}

      {/* band riser at the function-block end */}
      {band ? (
        <group position={[-1, 0, 11]}>
          <Box p={[0, 0.3, 0]} s={[9, 0.6, 3.5]} m={riser} />
          {Array.from({ length: 7 }, (_, i) => (
            <group key={i}>
              <Figure p={[-3.6 + i * 1.2, 0.6, 0.3 * (i % 2)]} m={people[i % 3]} bob={Math.sin(f / 7 + i) * 0.03} rotY={Math.PI} />
              {i % 2 === 0 ? (
                <mesh position={[-3.6 + i * 1.2 + 0.25, 1.75, -0.2]} rotation={[0.6, 0, 0.2]} material={brass}>
                  <coneGeometry args={[0.12, 0.6, 8]} />
                </mesh>
              ) : null}
            </group>
          ))}
        </group>
      ) : null}

      {dancerSpots.map((d, i) => (
        <Figure key={i} p={[d.x, 0.05, d.z]} h={d.h} m={people[d.k]} bob={Math.abs(Math.sin(f / 9 + d.ph)) * 0.08} rotY={Math.sin(f / 30 + d.ph) * 1.2 + d.ph} />
      ))}
      {railSpots.map((d, i) => (
        <Figure key={i} p={[d.x, d.y, d.z]} m={people[d.k]} rotY={d.x > STACK_X ? -Math.PI / 2 : Math.PI / 2} bob={Math.sin(f / 40 + i) * 0.01} />
      ))}
      {Array.from({ length: walkers }, (_, i) => {
        const speed = 0.045 + (i % 3) * 0.008;
        const dir = i % 2 === 0 ? 1 : -1;
        const z = ((((f * speed + i * 9) % 40) + 40) % 40) - 20;
        const y = i % 3 === 2 ? Y4 : i % 3 === 1 ? Y3 : Y2;
        const x = (y === Y3 ? THIRD_X : STACK_X) + (i % 2 ? 0.6 : -0.6);
        return <Figure key={i} p={[x, y + 0.18, dir * z]} m={people[i % 3]} rotY={dir > 0 ? 0 : Math.PI} bob={Math.abs(Math.sin(f / 5 + i)) * 0.05} suitcase={i % 2 === 0 ? side : undefined} />;
      })}
      {Array.from({ length: runners }, (_, i) => {
        const z = -WALK_HALF + ((f * 0.2 + i * 2.2) % (2 * WALK_HALF));
        return <Figure key={`r${i}`} p={[STACK_X + (i % 2 ? 0.5 : -0.4), Y2 + 0.18, z]} h={1.05} m={people[(i + 1) % 3]} bob={Math.abs(Math.sin(f / 2.5 + i)) * 0.12} />;
      })}
    </group>
  );
};
