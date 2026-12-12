import { Outlines } from "@react-three/drei";
import React, { useMemo } from "react";
import * as THREE from "three";
import { rand, toonGradient } from "../../gimli/three/toon";
import { CameraSpec, Scene3D } from "../../gimli/three/World";
import { colors } from "../theme";

/*
 * Boston's North End waterfront, 1919, in low-poly toon. Units are meters; ground at y = 0.
 * Commercial Street runs along x (z from -6 to 6). The elevated railway ("the El") runs
 * above the street. The tank stands on the harbor side (+z), the tenements on the other (-z).
 * The harbor starts at z = 52. People are faceless silhouettes, only before the flood.
 */

export type V3 = [number, number, number];
const OUT = "#1a1c22";

export type Mood = "winter" | "noon" | "gray" | "summer";
const MOODS: Record<Mood, { sky: string; fog: string; sun: { position: V3; color: string; intensity: number } }> = {
  winter: { sky: "linear-gradient(180deg, #6f8fb3 0%, #a9bccf 48%, #e2e4dc 100%)", fog: "#d6dbdc", sun: { position: [-60, 70, 120], color: "#fff2dc", intensity: 2.3 } },
  noon: { sky: "linear-gradient(180deg, #5d8fc4 0%, #9ec0dc 50%, #e8ecea 100%)", fog: "#dfe6ea", sun: { position: [-40, 140, 120], color: "#fff6e6", intensity: 2.5 } },
  gray: { sky: "linear-gradient(180deg, #5c6878 0%, #8e97a3 50%, #c2c5c6 100%)", fog: "#b8bcbf", sun: { position: [-60, 90, 100], color: "#e8ecf2", intensity: 1.9 } },
  summer: { sky: "linear-gradient(180deg, #3f8ed6 0%, #8cc4ec 50%, #d6eef8 100%)", fog: "#cfe5f0", sun: { position: [-50, 150, 110], color: "#fff4dc", intensity: 2.6 } },
};
export const moodOf = (m: Mood) => MOODS[m];

export const useToon = (color: string, extra: Partial<THREE.MeshToonMaterialParameters> = {}) => {
  const g = toonGradient();
  return useMemo(() => new THREE.MeshToonMaterial({ color, gradientMap: g, ...extra }), [color, g]); // eslint-disable-line react-hooks/exhaustive-deps
};

// ---------- Layout ----------

export const TANK = { x: 0, z: 26, r: 13.7, h: 15.2 };
export const TANK_TOP: V3 = [TANK.x, TANK.h, TANK.z];
export const TANK_MID: V3 = [TANK.x, TANK.h / 2, TANK.z];
export const MANHOLE: V3 = [TANK.x, 1.2, TANK.z - TANK.r];
export const EL = { y: 6.8, z: -1.5, w: 8, depth: 1.6 };
export const FIREHOUSE: V3 = [40, 0, 22];
export const STREET_Z = 0;
const HARBOR_Z = 52;

// ---------- Ground, street, harbor ----------

const Ground: React.FC<{ park: boolean; brown?: boolean }> = ({ park, brown = false }) => {
  const yard = useToon(park ? "#7fae5a" : "#8d877c");
  const street = useToon("#6b6a66");
  const walk = useToon("#a8a297");
  const sea = useToon(brown ? "#5e4a30" : colors.harbor);
  const wharf = useToon("#7a6a55");
  const infield = useToon("#c89a68");
  const line = useToon("#f4f1e6");
  return (
    <group>
      {/* the yard on the harbor side, up to the wharf edge */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.02, (6 + HARBOR_Z) / 2]} material={yard}>
        <planeGeometry args={[400, HARBOR_Z - 6]} />
      </mesh>
      {/* Commercial Street */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.01, 0]} material={street}>
        <planeGeometry args={[400, 12]} />
      </mesh>
      {/* sidewalk and the city side */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.015, -60]} material={walk}>
        <planeGeometry args={[400, 108]} />
      </mesh>
      {/* wharf edge */}
      <mesh position={[0, -0.4, HARBOR_Z]} material={wharf}>
        <boxGeometry args={[400, 0.8, 1.2]} />
      </mesh>
      {/* harbor */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.9, HARBOR_Z + 300]} material={sea}>
        <planeGeometry args={[2000, 600]} />
      </mesh>
      {park ? (
        <group position={[TANK.x - 4, 0.02, TANK.z]}>
          {/* ball field: infield dirt and base lines */}
          <mesh rotation={[-Math.PI / 2, 0, Math.PI / 4]} material={infield}>
            <planeGeometry args={[20, 20]} />
          </mesh>
          {[0, 1].map((k) => (
            <mesh key={k} position={[0, 0.03, 0]} rotation={[-Math.PI / 2, 0, Math.PI / 4 + (k * Math.PI) / 2]} material={line}>
              <planeGeometry args={[0.25, 28.3]} />
            </mesh>
          ))}
        </group>
      ) : null}
    </group>
  );
};

// ---------- The elevated railway ----------

const ElevatedRailway: React.FC<{ buckle?: number; train?: number }> = ({ buckle = 0, train }) => {
  const steel = useToon("#4b4f55");
  const dark = useToon("#2c2f34");
  const car = useToon("#7a2f24");
  const win = useToon("#d9c98f");
  const cols = Array.from({ length: 21 }, (_, i) => -150 + i * 15);
  return (
    <group>
      {cols.map((x) => {
        // columns nearest the tank bend toward the street when buckled
        const near = Math.max(0, 1 - Math.abs(x - TANK.x) / 22) * buckle;
        return (
          <group key={x}>
            {[EL.z - 3.4, EL.z + 3.4].map((z, k) => (
              <mesh key={k} position={[x, EL.y / 2, z]} rotation={[k === 1 ? -0.35 * near : 0, 0, 0]} material={steel}>
                <boxGeometry args={[0.6, EL.y, 0.6]} />
                <Outlines thickness={1} color={OUT} />
              </mesh>
            ))}
            {/* cross beam */}
            <mesh position={[x, EL.y - 0.4 - near * 0.8, EL.z]} material={dark}>
              <boxGeometry args={[0.7, 0.8, EL.w]} />
            </mesh>
          </group>
        );
      })}
      {/* deck girders: two long lattice girders as solid bands, slightly sagging at the tank when buckled */}
      {[-1, 1].map((s) => (
        <group key={s}>
          {[-150, -30, 30].map((x0, k) => {
            const len = k === 0 ? 120 : k === 1 ? 60 : 120;
            const mid = x0 + len / 2;
            const sag = k === 1 ? buckle * 1.1 : 0;
            return (
              <mesh key={k} position={[mid, EL.y + 0.5 - sag, EL.z + s * 3.1]} rotation={[0, 0, 0]} material={steel}>
                <boxGeometry args={[len, 1.4, 0.4]} />
                <Outlines thickness={1} color={OUT} />
              </mesh>
            );
          })}
        </group>
      ))}
      {/* track bed */}
      <mesh position={[0, EL.y + 1.25, EL.z]} material={dark}>
        <boxGeometry args={[300, 0.2, 6]} />
      </mesh>
      {train !== undefined ? (
        <group position={[train, EL.y + 2.9, EL.z]}>
          {[0, 1].map((k) => (
            <group key={k} position={[k * -15.5, 0, 0]}>
              <mesh material={car}>
                <boxGeometry args={[15, 3.2, 2.9]} />
                <Outlines thickness={1} color={OUT} />
              </mesh>
              <mesh position={[0, 1.75, 0]} material={dark}>
                <boxGeometry args={[14.6, 0.3, 2.6]} />
              </mesh>
              {[-1, 1].map((sd) => (
                <mesh key={sd} position={[0, 0.5, sd * 1.46]} material={win}>
                  <boxGeometry args={[13, 0.9, 0.05]} />
                </mesh>
              ))}
            </group>
          ))}
        </group>
      ) : null}
    </group>
  );
};

// ---------- Buildings ----------

const BRICKS = ["#8e4a36", "#9b5a3e", "#7d4433", "#a36a4a", "#86503c", "#b07a58"];

/** A brick tenement block: body, a cornice, and dark window bands per floor. */
const Tenement: React.FC<{ p: V3; w: number; d: number; floors: number; seed: number; faceZ: 1 | -1 }> = ({ p, w, d, floors, seed, faceZ }) => {
  const body = useToon(BRICKS[seed % BRICKS.length]);
  const trim = useToon("#5b524a");
  const win = useToon("#2a2d36");
  const h = floors * 3.2 + 0.8;
  const cols = Math.max(2, Math.floor(w / 2.6));
  return (
    <group position={p}>
      <mesh position={[0, h / 2, 0]} material={body}>
        <boxGeometry args={[w, h, d]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      <mesh position={[0, h + 0.25, 0]} material={trim}>
        <boxGeometry args={[w + 0.5, 0.5, d + 0.5]} />
      </mesh>
      {Array.from({ length: floors }, (_, fl) =>
        Array.from({ length: cols }, (_, c) => (
          <mesh key={`${fl}-${c}`} position={[-w / 2 + (w / cols) * (c + 0.5), 2 + fl * 3.2, (faceZ * d) / 2 + faceZ * 0.03]} material={win}>
            <boxGeometry args={[1.1, 1.7, 0.04]} />
          </mesh>
        )),
      )}
    </group>
  );
};

const CitySide: React.FC = () => {
  const blocks = useMemo(() => {
    const out: { p: V3; w: number; d: number; floors: number; seed: number }[] = [];
    let x = -150;
    let i = 0;
    while (x < 150) {
      const w = 9 + rand(i * 3 + 1) * 8;
      out.push({ p: [x + w / 2, 0, -14 - 6], w, d: 12, floors: 4 + Math.floor(rand(i * 7 + 2) * 2), seed: i });
      x += w + 0.4;
      i++;
    }
    // a second row behind
    x = -150;
    while (x < 150) {
      const w = 10 + rand(i * 3 + 5) * 9;
      out.push({ p: [x + w / 2, 0, -36], w, d: 14, floors: 5 + Math.floor(rand(i * 5 + 3) * 2), seed: i });
      x += w + 0.4;
      i++;
    }
    return out;
  }, []);
  return (
    <group>
      {blocks.map((b, k) => (
        <Tenement key={k} {...b} faceZ={1} />
      ))}
    </group>
  );
};

/** Firehouse (Engine 31) on the waterfront: a two-story brick house with a hose tower and red doors. */
export const Firehouse: React.FC<{ crush?: number }> = ({ crush = 0 }) => {
  const brick = useToon("#9a4c38");
  const door = useToon("#b3261e");
  const trim = useToon("#e2d8c2");
  const roof = useToon("#4d4a46");
  const lean = crush * 0.22;
  return (
    <group position={FIREHOUSE}>
      <group rotation={[lean, 0, 0]} position={[0, 0, crush * 1.6]}>
        <mesh position={[0, 4.2, 0]} material={brick}>
          <boxGeometry args={[14, 8.4, 11]} />
          <Outlines thickness={1} color={OUT} />
        </mesh>
        <mesh position={[0, 8.9, 0]} rotation={[0, 0, 0]} material={roof}>
          <boxGeometry args={[14.6, 1, 11.6]} />
        </mesh>
        <mesh position={[5, 7.5, -3.6]} material={brick}>
          <boxGeometry args={[3.2, 15, 3.2]} />
          <Outlines thickness={1} color={OUT} />
        </mesh>
        {[-3.4, 1.4].map((x) => (
          <mesh key={x} position={[x, 2.1, -5.53]} material={door}>
            <boxGeometry args={[3.6, 4.2, 0.08]} />
          </mesh>
        ))}
        <mesh position={[0, 6.2, -5.55]} material={trim}>
          <boxGeometry args={[12, 0.6, 0.06]} />
        </mesh>
      </group>
    </group>
  );
};

/** Purity's small office building and the freight sheds of the rail yard. */
const YardBuildings: React.FC<{ flatten?: number }> = ({ flatten = 0 }) => {
  const wood = useToon("#a08a6a");
  const roof = useToon("#55504a");
  const shed = useToon("#8f7b5e");
  const s = 1 - flatten * 0.85;
  return (
    <group>
      {/* Purity office: west of the tank */}
      <group position={[-24, 0, 14]} scale={[1, s, 1]} rotation={[0, 0, flatten * 0.15]}>
        <mesh position={[0, 3, 0]} material={wood}>
          <boxGeometry args={[10, 6, 8]} />
          <Outlines thickness={1} color={OUT} />
        </mesh>
        <mesh position={[0, 6.4, 0]} material={roof}>
          <boxGeometry args={[10.6, 0.8, 8.6]} />
        </mesh>
      </group>
      {/* freight sheds, long and low */}
      {[
        [-70, 30, 40],
        [-70, 44, 40],
        [70, 40, 30],
      ].map(([x, z, len], k) => (
        <group key={k} position={[x, 0, z]}>
          <mesh position={[0, 2.6, 0]} material={shed}>
            <boxGeometry args={[len, 5.2, 9]} />
            <Outlines thickness={1} color={OUT} />
          </mesh>
          <mesh position={[0, 5.6, 0]} rotation={[0, 0, 0]} material={roof}>
            <boxGeometry args={[len + 0.6, 0.8, 9.8]} />
          </mesh>
        </group>
      ))}
      {/* a few boxcars on a siding */}
      {[-40, -26].map((x, k) => (
        <mesh key={k} position={[x, 1.9, 40]} material={boxcarMat(k)}>
          <boxGeometry args={[12, 3.2, 3]} />
          <Outlines thickness={1} color={OUT} />
        </mesh>
      ))}
    </group>
  );
};
const boxcarMats: THREE.Material[] = [];
const boxcarMat = (k: number) => {
  if (!boxcarMats[k]) boxcarMats[k] = new THREE.MeshToonMaterial({ color: k ? "#6e3b2a" : "#7b4630", gradientMap: toonGradient() });
  return boxcarMats[k];
};

/** A steamer at the pier, waiting to unload. */
export const Steamer: React.FC<{ p?: V3; rotY?: number }> = ({ p = [70, 0, 80], rotY = 0 }) => {
  const hull = useToon("#2e2f33");
  const deck = useToon("#c9b994");
  const cabin = useToon("#ece4d0");
  const funnel = useToon("#b8442c");
  return (
    <group position={p} rotation={[0, rotY, 0]}>
      <mesh position={[0, 1.2, 0]} material={hull}>
        <boxGeometry args={[48, 5, 9]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      <mesh position={[0, 3.8, 0]} material={deck}>
        <boxGeometry args={[46, 0.3, 8.6]} />
      </mesh>
      <mesh position={[4, 5.4, 0]} material={cabin}>
        <boxGeometry args={[12, 3, 6]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      <mesh position={[4, 9, 0]} material={funnel}>
        <cylinderGeometry args={[1.2, 1.3, 5, 12]} />
        <Outlines thickness={1} color={OUT} />
      </mesh>
      {[-16, 18].map((x) => (
        <mesh key={x} position={[x, 9, 0]} material={hull}>
          <cylinderGeometry args={[0.18, 0.18, 11, 6]} />
        </mesh>
      ))}
    </group>
  );
};

// ---------- The tank ----------

export type TankProps = {
  /** 0 = gray steel (1915), 1 = painted brown. */
  paint?: number;
  /** 0..1: brown streaks down the seams. */
  leaks?: number;
  /** 0..1: the tank splits; panels swing outward and fly. */
  burst?: number;
  /** Small shake amplitude (meters), e.g. while it groans. */
  shake?: number;
  /** Frame (for the shake). */
  frame?: number;
  /** Highlight the bottom ring (hoop band), 0..1. */
  hoop?: number;
  /** Show the tank as see-through with the fill level, 0..1 (cutaway). */
  cutaway?: number;
  /** Fill level for the cutaway, 0..1. */
  fill?: number;
  /** Construction progress 0..1 (courses go up one by one; roof and railing at 1). */
  built?: number;
};

const PANELS = 14;
const COURSES = 7;

export const Tank: React.FC<TankProps> = ({ built = 1, ...rest }) => {
  if (built >= 1) return <TankBody {...rest} />;
  const k = Math.max(0.02, Math.ceil(built * COURSES - 0.001) / COURSES);
  const sub = built * COURSES - Math.floor(built * COURSES);
  const ky = Math.max(0.02, (Math.floor(built * COURSES) + Math.min(1, sub * 1.3)) / COURSES);
  void k;
  return (
    // rises out of the ground (the yard hides the rest) instead of squashing, so the seams never bunch up and shimmer
    <group position={[0, -(1 - ky) * TANK.h, 0]}>
      <TankBody {...rest} noTop />
    </group>
  );
};

const TankBody: React.FC<TankProps & { noTop?: boolean }> = ({ paint = 1, leaks = 0, burst = 0, shake = 0, frame = 0, hoop = 0, cutaway = 0, fill = 0.95, noTop = false }) => {
  const g = toonGradient();
  const color = useMemo(() => new THREE.Color("#8d9397").lerp(new THREE.Color(colors.tankBrown), paint), [paint]);
  const shell = useMemo(() => new THREE.MeshToonMaterial({ color, gradientMap: g, side: THREE.DoubleSide, transparent: cutaway > 0, opacity: 1 - cutaway * 0.7 }), [color, g, cutaway]);
  const seam = useToon("#3a3330");
  const rail = useToon("#2a2a2a");
  const leak = useToon(colors.molasses);
  const band = useToon(colors.gold, { emissive: new THREE.Color(colors.gold), emissiveIntensity: 0.35 });
  const goo = useToon(colors.molasses, { transparent: true, opacity: 0.92 });
  const roof = useToon("#5f5650");
  const sx = shake ? Math.sin(frame * 2.7) * shake : 0;
  const sz = shake ? Math.cos(frame * 3.3) * shake : 0;
  const th = (2 * Math.PI) / PANELS;
  return (
    <group position={[TANK.x + sx, 0, TANK.z + sz]}>
      {burst <= 0 ? (
        <>
          <mesh position={[0, TANK.h / 2, 0]} material={shell}>
            <cylinderGeometry args={[TANK.r, TANK.r, TANK.h, 48, 1, true]} />
            {cutaway < 0.5 ? <Outlines thickness={1.2} color={OUT} /> : null}
          </mesh>
          {/* shallow conical roof */}
          {cutaway < 0.5 && !noTop ? (
            <mesh position={[0, TANK.h + 0.6, 0]} material={roof}>
              <coneGeometry args={[TANK.r + 0.1, 1.2, 48, 1, false]} />
            </mesh>
          ) : null}
          {/* ring seams between the steel courses */}
          {Array.from({ length: COURSES - 1 }, (_, k) => (
            <mesh key={k} position={[0, ((k + 1) * TANK.h) / COURSES, 0]} rotation={[Math.PI / 2, 0, 0]} material={seam}>
              <torusGeometry args={[TANK.r + 0.03, 0.06, 4, 64]} />
            </mesh>
          ))}
          {/* vertical seams */}
          {Array.from({ length: PANELS }, (_, k) => (
            <mesh key={k} position={[Math.cos(k * th) * (TANK.r + 0.04), TANK.h / 2, Math.sin(k * th) * (TANK.r + 0.04)]} rotation={[0, -k * th, 0]} material={seam}>
              <boxGeometry args={[0.04, TANK.h, 0.1]} />
            </mesh>
          ))}
          {/* railing around the top */}
          {cutaway < 0.5 && !noTop ? (
            <mesh position={[0, TANK.h + 0.55, 0]} rotation={[Math.PI / 2, 0, 0]} material={rail}>
              <torusGeometry args={[TANK.r - 0.1, 0.05, 4, 64]} />
            </mesh>
          ) : null}
          {/* manhole near the base, facing the street */}
          <mesh position={[0, 1.2, -TANK.r - 0.05]} rotation={[Math.PI / 2, 0, 0]} material={seam}>
            <cylinderGeometry args={[0.6, 0.6, 0.12, 20]} />
          </mesh>
          {/* hoop band highlight: the bottom course */}
          {hoop > 0.01 ? (
            <mesh position={[0, TANK.h / COURSES / 2, 0]} material={band} scale={[1, hoop, 1]}>
              <cylinderGeometry args={[TANK.r + 0.12, TANK.r + 0.12, TANK.h / COURSES, 48, 1, true]} />
            </mesh>
          ) : null}
          {/* leaks: streaks down the seams, longer with `leaks` */}
          {leaks > 0
            ? Array.from({ length: 10 }, (_, k) => {
                const a = (k / 10) * Math.PI * 2 + 0.2 + rand(k) * 0.3;
                const top = TANK.h * (0.25 + rand(k + 20) * 0.5);
                const len = top * Math.min(1, leaks * (0.7 + rand(k + 7) * 0.6));
                return (
                  <mesh key={k} position={[Math.cos(a) * (TANK.r + 0.08), top - len / 2, Math.sin(a) * (TANK.r + 0.08)]} rotation={[0, -a, 0]} material={leak}>
                    <boxGeometry args={[0.04, len, 0.35 + rand(k + 3) * 0.3]} />
                  </mesh>
                );
              })
            : null}
          {/* cutaway: molasses inside */}
          {cutaway > 0.01 ? (
            <mesh position={[0, (TANK.h * fill) / 2, 0]} material={goo}>
              <cylinderGeometry args={[TANK.r - 0.15, TANK.r - 0.15, TANK.h * fill, 48]} />
            </mesh>
          ) : null}
        </>
      ) : (
        <>
          {/* torn panels swing outward about their base and slide away */}
          {Array.from({ length: PANELS }, (_, k) => {
            const a = (k + 0.5) * th;
            const jit = rand(k * 13 + 1);
            const t = Math.min(1, burst * (1.1 + jit * 0.5));
            const tip = Math.min(1.45, t * (1.2 + jit * 0.5));
            const out = t * t * (10 + jit * 18) * (k === 10 ? 1.6 : 1);
            return (
              <group key={k} rotation={[0, -a + Math.PI / 2, 0]}>
                <group position={[0, 0, TANK.r + out]} rotation={[tip, 0, 0]}>
                  <mesh position={[0, TANK.h / 2, -TANK.r]} material={shell}>
                    <cylinderGeometry args={[TANK.r, TANK.r, TANK.h, 4, 1, true, -th / 2, th]} />
                    <Outlines thickness={1} color={OUT} />
                  </mesh>
                </group>
              </group>
            );
          })}
          {/* the roof drops */}
          <mesh position={[0, Math.max(0.6, (TANK.h + 0.6) * (1 - burst * 1.4)), 0]} rotation={[burst * 0.3, 0, burst * 0.2]} material={roof}>
            <coneGeometry args={[TANK.r + 0.1, 1.2, 48, 1, false]} />
          </mesh>
        </>
      )}
    </group>
  );
};

// ---------- The wave ----------

/**
 * The molasses wave: a revolved profile around the tank. `R` is the front's radius,
 * `H` the front's height, `base` the depth left behind.
 */
export const Wave: React.FC<{ R: number; H: number; base?: number; center?: V3; opacity?: number }> = ({ R, H, base = 0.8, center = [TANK.x, 0, TANK.z], opacity = 1 }) => {
  const mat = useToon(colors.molasses, { transparent: opacity < 1, opacity });
  const geo = useMemo(() => {
    // a mound that is highest at the front: height rises from the center to a rounded crest at R
    const pts: THREE.Vector2[] = [];
    const n = 28;
    const crest = Math.min(R * 0.3, 8);
    for (let i = 0; i <= n; i++) {
      const u = i / n;
      const r = (R - crest) * u;
      pts.push(new THREE.Vector2(Math.max(0.01, r), base + (H - base) * (0.55 + 0.4 * u * u)));
    }
    for (let i = 1; i <= 12; i++) {
      const u = i / 12;
      const r = R - crest + crest * Math.sin((u * Math.PI) / 2);
      const h = base + (H - base) * 0.95 * Math.cos((u * Math.PI) / 2);
      pts.push(new THREE.Vector2(r, Math.max(0.02, h)));
    }
    pts.push(new THREE.Vector2(R + 0.4, 0.02));
    pts.reverse();
    return new THREE.LatheGeometry(pts, 64);
  }, [R, H, base]);
  if (R <= 0.1) return null;
  return <mesh position={center} geometry={geo} material={mat} />;
};

/** A flat sheet of molasses covering the ground (after the wave): radius and depth. */
export const Spread: React.FC<{ r: number; depth?: number; center?: V3; color?: string }> = ({ r, depth = 0.7, center = [TANK.x, 0, TANK.z - 10], color }) => {
  const mat = useToon(color ?? colors.molasses);
  if (r <= 0.1) return null;
  return (
    <mesh position={[center[0], depth / 2, center[2]]} material={mat} scale={[1.4, 1, 1]}>
      <cylinderGeometry args={[r, r, depth, 64]} />
    </mesh>
  );
};

// ---------- People (faceless silhouettes, only before the flood) ----------

export const Figure: React.FC<{ p: V3; h?: number; color?: string }> = ({ p, h = 1.75, color = "#232838" }) => {
  const mat = useToon(color);
  const s = h / 1.75;
  return (
    <group position={p} scale={[s, s, s]}>
      <mesh position={[0, 0.75, 0]} material={mat}>
        <capsuleGeometry args={[0.24, 0.9, 4, 8]} />
      </mesh>
      <mesh position={[0, 1.55, 0]} material={mat}>
        <sphereGeometry args={[0.17, 10, 8]} />
      </mesh>
    </group>
  );
};

/** Street life before the flood: a few walkers, a wagon, kids by the tank. */
export const StreetLife: React.FC<{ frame: number; kids?: boolean }> = ({ frame, kids = true }) => {
  const wagon = useToon("#6a4a2e");
  const horse = useToon("#3a2a20");
  const walkers = [
    { x: -40, z: -8, v: 0.03 },
    { x: -10, z: -8.5, v: -0.025 },
    { x: 25, z: -7.8, v: 0.02 },
    { x: 60, z: 7.6, v: -0.03 },
    { x: -70, z: 7.8, v: 0.025 },
  ];
  return (
    <group>
      {walkers.map((w, i) => (
        <Figure key={i} p={[w.x + w.v * frame, 0, w.z]} />
      ))}
      {/* a horse-drawn wagon */}
      <group position={[-30 + frame * 0.04, 0, 2.5]}>
        <mesh position={[0, 1.3, 0]} material={wagon}>
          <boxGeometry args={[4.5, 1.2, 2]} />
          <Outlines thickness={1} color={OUT} />
        </mesh>
        <mesh position={[3.6, 1.3, 0]} material={horse}>
          <boxGeometry args={[2.2, 1, 0.7]} />
        </mesh>
        <mesh position={[4.6, 1.9, 0]} material={horse}>
          <boxGeometry args={[0.7, 0.9, 0.5]} />
        </mesh>
      </group>
      {kids
        ? [
            [-9, 0, 9],
            [-7.5, 0, 9.6],
            [-11, 0, 10.2],
          ].map((q, i) => <Figure key={`k${i}`} p={[q[0] + Math.sin(frame / 20 + i) * 0.4, 0, q[2]] as V3} h={1.2} color="#2b3145" />)
        : null}
    </group>
  );
};

// ---------- The whole scene ----------

export type SceneProps = {
  camera: CameraSpec;
  mood?: Mood;
  tank?: TankProps | false;
  el?: { buckle?: number; train?: number } | false;
  firehouse?: { crush?: number };
  yard?: { flatten?: number };
  park?: boolean;
  /** The harbor tinted brown (after the flood). */
  brownHarbor?: boolean;
  steamer?: boolean;
  children?: React.ReactNode;
};

export const Waterfront: React.FC<SceneProps> = ({ camera, mood = "winter", tank = {}, el = {}, firehouse = {}, yard = {}, park = false, brownHarbor = false, steamer = true, children }) => {
  const M = MOODS[mood];
  return (
    <Scene3D camera={{ far: 3000, ...camera }} sky={M.sky} fog={M.fog} fogRange={[180, 900]} sun={M.sun}>
      <Ground park={park} brown={brownHarbor} />
      <CitySide />
      {el ? <ElevatedRailway {...el} /> : null}
      {park ? null : <YardBuildings {...yard} />}
      <Firehouse {...firehouse} />
      {steamer ? <Steamer /> : null}
      {tank ? <Tank {...tank} /> : null}
      {children}
    </Scene3D>
  );
};

const mix3 = (a: V3, b: V3, t: number): V3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];

/** Camera move from one spec to another over d frames (eased start, steady drift). */
export const camAt = (from: CameraSpec, to: CameraSpec, d: number, f: number): CameraSpec => {
  const t = Math.min(1, Math.max(0, f / d));
  const e = t * t * (3 - 2 * t) * 0.6 + t * 0.4;
  return { position: mix3(from.position, to.position, e), target: mix3(from.target, to.target, e), fov: (from.fov ?? 40) + ((to.fov ?? 40) - (from.fov ?? 40)) * e };
};

/** Camera on a slow orbit around a target: radius r, height h, angle from a0 to a1 (radians) over d frames. */
export const orbit = (target: V3, r: number, h: number, a0: number, a1: number, d: number, f: number, fov = 40): CameraSpec => {
  const a = a0 + (a1 - a0) * Math.min(1, Math.max(0, f / d));
  return { position: [target[0] + Math.cos(a) * r, h, target[2] + Math.sin(a) * r], target, fov };
};
