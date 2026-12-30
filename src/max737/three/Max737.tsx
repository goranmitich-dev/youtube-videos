import { Outlines } from "@react-three/drei";
import React, { useMemo } from "react";
import * as THREE from "three";
import { toonGradient } from "../../gimli/three/toon";

/*
 * Low-poly Boeing 737 MAX 8, roughly to scale in meters (length 39.5, span 35.9,
 * fuselage diameter 3.8). Nose points to +x, up is +y, the right wing is +z.
 * Generic liveries only (no logos, no lettering).
 *
 * Built from the 767 in src/gimli/three/Jet767.tsx and reshaped: single-aisle body,
 * low stance on short gear, split-tip winglets, big round LEAP nacelles mounted
 * forward and high ahead of the wing. `oldEngines` gives the 1960s/NG look
 * (slim nacelles further aft and lower, under the wing).
 */

export const R = 1.88; // fuselage radius
const NOSE = 19.6;
const TAIL = -19.9;
export const GROUND_Y = -3.35; // tarmac under the wheels (plane origin at the fuselage axis)
export const VANE_X = 16.4;
export const STAB_PIVOT_X = -16.6;

const radiusAt = (x: number) => {
  if (x > 14.2) {
    const t = (x - 14.2) / (NOSE - 14.2);
    return R * Math.sqrt(Math.max(0, 1 - Math.pow(t, 2.6)));
  }
  if (x < -10.5) {
    const t = (x + 10.5) / (TAIL + 10.5);
    return R * (1 - 0.8 * Math.pow(t, 1.3));
  }
  return R;
};
/** The tail cone rises toward the tail; the nose drops slightly (the 737's droopy nose). */
const centerYAt = (x: number) => (x < -10.5 ? Math.pow((x + 10.5) / (TAIL + 10.5), 2) * 1.0 : x > 15 ? -((x - 15) / (NOSE - 15)) * 0.45 : 0);

const OUT = "#0d1117";

export type Livery = "white" | "red" | "stripe";
const LIVERY: Record<Livery, { fin: string; belly: string; cheat?: string }> = {
  white: { fin: "#d9dde2", belly: "#9aa1a8" },
  red: { fin: "#c8202c", belly: "#9aa1a8", cheat: "#c8202c" },
  stripe: { fin: "#eef0f2", belly: "#9aa1a8" },
};

const useToon = (color: string) => {
  const g = toonGradient();
  return useMemo(() => new THREE.MeshToonMaterial({ color, gradientMap: g }), [color, g]);
};

const Fuselage: React.FC<{ outline: boolean; livery: Livery }> = ({ outline, livery }) => {
  const geom = useMemo(() => {
    const stations = 64;
    const around = 28;
    const pos: number[] = [];
    const col: number[] = [];
    const idx: number[] = [];
    const white = new THREE.Color("#eef0f2");
    const gray = new THREE.Color(LIVERY[livery].belly);
    const cheat = LIVERY[livery].cheat ? new THREE.Color(LIVERY[livery].cheat) : null;
    for (let i = 0; i <= stations; i++) {
      const x = TAIL + ((NOSE - TAIL) * i) / stations;
      const r = Math.max(0.02, radiusAt(x));
      const cy = centerYAt(x);
      for (let j = 0; j <= around; j++) {
        const a = (j / around) * Math.PI * 2;
        const y = Math.cos(a) * r * 1.04;
        const z = Math.sin(a) * r;
        pos.push(x, cy + y, z);
        const c = Math.cos(a);
        const k = c < -0.45 ? gray : cheat && c < -0.05 && c > -0.4 && x > -14 && x < 15 ? cheat : white;
        col.push(k.r, k.g, k.b);
      }
    }
    for (let i = 0; i < stations; i++) {
      for (let j = 0; j < around; j++) {
        const a = i * (around + 1) + j;
        const b = a + around + 1;
        idx.push(a, a + 1, b, b, a + 1, b + 1);
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
    g.setIndex(idx);
    g.computeVertexNormals();
    return g;
  }, [livery]);
  const toon = toonGradient();
  return (
    <mesh geometry={geom}>
      <meshToonMaterial vertexColors gradientMap={toon} side={THREE.DoubleSide} />
      {outline ? <Outlines thickness={3} color={OUT} /> : null}
    </mesh>
  );
};

/** A flat swept surface from a 2D outline, extruded `t` thick. */
const Surface: React.FC<{
  pts: [number, number][];
  t: number;
  color: string;
  outline: boolean;
  plane: "xz" | "xy";
  position?: [number, number, number];
  rotation?: [number, number, number];
}> = ({ pts, t, color, outline, plane, position, rotation }) => {
  const geom = useMemo(() => {
    const s = new THREE.Shape(pts.map(([a, b]) => new THREE.Vector2(a, b)));
    const g = new THREE.ExtrudeGeometry(s, { depth: t, bevelEnabled: false });
    g.translate(0, 0, -t / 2);
    if (plane === "xz") g.rotateX(Math.PI / 2);
    return g;
  }, [pts, t, plane]);
  const mat = useToon(color);
  return (
    <mesh geometry={geom} material={mat} position={position} rotation={rotation}>
      {outline ? <Outlines thickness={2.4} color={OUT} /> : null}
    </mesh>
  );
};

// Wing outline in (x, span) for one side, from the centerline.
const WING: [number, number][] = [
  [3.6, 0],
  [3.0, 1.9],
  [-6.6, 16.6],
  [-8.0, 16.6],
  [-4.5, 6],
  [-5.0, 1.9],
  [-5.0, 0],
];
/** Inboard flap (span 2–10), hinged along the trailing edge. */
const FLAP: [number, number][] = [
  [-5.0, 2.1],
  [-4.5, 6],
  [-5.8, 10],
  [-7.0, 10],
  [-5.75, 6],
  [-6.25, 2.1],
];
// Horizontal stabilizer outline relative to its pivot (x measured from STAB_PIVOT_X).
const STAB: [number, number][] = [
  [3.1, 0],
  [2.9, 0.8],
  [-1.6, 7.0],
  [-2.8, 7.0],
  [-1.0, 0.8],
  [-1.0, 0],
];
const FIN: [number, number][] = [
  [-11.2, 0],
  [-12.4, 1.2],
  [-17.6, 7.4],
  [-19.4, 7.4],
  [-19.8, 0],
];

/** Keep the part of polygon `poly` on the side of line (point o, normal n) where (p - o)·n >= 0. */
const clipHalf = (poly: [number, number][], o: [number, number], n: [number, number]): [number, number][] => {
  const d = (p: [number, number]) => (p[0] - o[0]) * n[0] + (p[1] - o[1]) * n[1];
  const out: [number, number][] = [];
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i];
    const b = poly[(i + 1) % poly.length];
    const da = d(a);
    const db = d(b);
    if (da >= 0) out.push(a);
    if ((da >= 0) !== (db >= 0)) {
      const k = da / (da - db);
      out.push([a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]);
    }
  }
  return out;
};

/*
 * Tail stripes (the "stripe" livery): three diagonal bands, each the fin outline clipped
 * between two parallel lines, so they end exactly at the fin's edges. Slightly thicker than
 * the fin so they show on both sides.
 */
const STRIPE_DIR: [number, number] = [Math.cos(0.88), Math.sin(0.88)];
const STRIPE_N: [number, number] = [-STRIPE_DIR[1], STRIPE_DIR[0]];
const STRIPES = (["#2e8b3e", "#f2c230", "#c8202c"] as const).map((color, i) => {
  const c: [number, number] = [-15.6 - i * 0.75, 2.4 + i * 0.2];
  const h = 0.27;
  const lo: [number, number] = [c[0] - STRIPE_N[0] * h, c[1] - STRIPE_N[1] * h];
  const hi: [number, number] = [c[0] + STRIPE_N[0] * h, c[1] + STRIPE_N[1] * h];
  const pts = clipHalf(clipHalf(FIN, lo, STRIPE_N), hi, [-STRIPE_N[0], -STRIPE_N[1]]);
  return { color, pts };
});

/** Point on the skin at station x and angle phi (0 = top, +90° = right side). */
const skinPoint = (x: number, phi: number) => {
  const r = radiusAt(x);
  return new THREE.Vector3(x, centerYAt(x) + Math.cos(phi) * r * 1.04, Math.sin(phi) * r);
};

/** Outward surface normal of the skin at (x, phi). */
const skinNormal = (x: number, phi: number) => {
  const e = 1e-3;
  const dx = skinPoint(x + e, phi).sub(skinPoint(x - e, phi));
  const dp = skinPoint(x, phi + e).sub(skinPoint(x, phi - e));
  return new THREE.Vector3().crossVectors(dp, dx).normalize();
};

/*
 * Cockpit windows: a band of dark panes lying on the nose skin. The band's center line runs
 * from the front of the nose back along each side (62° from the top), at a near-constant
 * height (see wsCenter), so from the side its sill sits level just above the cabin windows and
 * from the front the panes form a gentle arc. Everything is built in the skin's own (x, angle) coordinates and then lifted a
 * hair off the skin along its normal, so the panes can never stand out past the body outline.
 * Gaps between the panes leave white window posts.
 */
const WS_FRONT_X = 18.95;
const WS_SIDE_X = 15.7;
const WS_PHI = 1.08;
const WS_HALF = 0.3; // half the band's height, meters
const WS_PANES: [number, number][] = [
  [0.03, 0.3],
  [0.35, 0.58],
  [0.63, 0.81],
  [0.86, 1.0],
];
/**
 * Center line of the band at t in [-1, 1] (left side → front → right side). The angle runs
 * evenly around the nose; x is solved so the line's height rises gently from the front
 * (WS_FRONT_H) to the sides (WS_SIDE_H). A level line reads as a straight sill from the side
 * and as a flat row of panes from the front, with no V at the center post.
 */
const WS_FRONT_H = 0.74;
const WS_SIDE_H = 0.86;
const wsCenter = (t: number): [number, number] => {
  const phi = t * WS_PHI;
  const target = WS_FRONT_H + (WS_SIDE_H - WS_FRONT_H) * t * t;
  // height of the skin at (x, phi) falls as x moves forward on the nose: bisect
  let lo = WS_SIDE_X - 0.6;
  let hi = WS_FRONT_X + 0.3;
  for (let i = 0; i < 40; i++) {
    const mid = (lo + hi) / 2;
    if (skinPoint(mid, phi).y > target) lo = mid;
    else hi = mid;
  }
  return [(lo + hi) / 2, phi];
};

const Windshield: React.FC = () => {
  const geom = useMemo(() => {
    const pos: number[] = [];
    const idx: number[] = [];
    const LIFT = 0.025;
    /** Edge point of the band at center-line parameter t, side s (-1 = sill, +1 = top). */
    const edge = (t: number, s: number) => {
      const [x, phi] = wsCenter(t);
      const e = 1e-3;
      const [x1, p1] = wsCenter(t + e);
      const [x0, p0] = wsCenter(t - e);
      // metric scale factors of the skin (meters per unit x and per radian)
      const gx = skinPoint(x + e, phi).distanceTo(skinPoint(x - e, phi)) / (2 * e);
      const gp = skinPoint(x, phi + e).distanceTo(skinPoint(x, phi - e)) / (2 * e);
      // tangent in meters, then its perpendicular on the surface, back to (x, phi) steps
      const tx = (x1 - x0) * gx;
      const tp = (p1 - p0) * gp;
      const len = Math.hypot(tx, tp) || 1;
      // perpendicular pointing up the nose (toward the top / the rear)
      let nx = -tp / len;
      let np = tx / len;
      const up = skinPoint(x + (nx / gx) * 0.01, phi + (np / gp) * 0.01).y - skinPoint(x, phi).y;
      if (up < 0) {
        nx = -nx;
        np = -np;
      }
      const ex = x + (s * WS_HALF * nx) / gx;
      const ep = phi + (s * WS_HALF * np) / gp;
      return skinPoint(ex, ep).add(skinNormal(ex, ep).multiplyScalar(LIFT));
    };
    const N = 10;
    for (const side of [1, -1]) {
      for (const [a, b] of WS_PANES) {
        const base = pos.length / 3;
        for (let i = 0; i <= N; i++) {
          const t = side * (a + ((b - a) * i) / N);
          for (const s of [-1, 1]) {
            const p = edge(t, s);
            pos.push(p.x, p.y, p.z);
          }
          if (i < N) {
            const k = base + i * 2;
            idx.push(k, k + 2, k + 1, k + 1, k + 2, k + 3);
          }
        }
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setIndex(idx);
    g.computeVertexNormals();
    return g;
  }, []);
  return (
    <mesh geometry={geom}>
      <meshBasicMaterial color="#1b2636" side={THREE.DoubleSide} polygonOffset polygonOffsetFactor={-2} polygonOffsetUnits={-2} />
    </mesh>
  );
};

/** LEAP-1B (new) or slim (old) turbofan on a pylon. `slide` 0 → hung low under the wing, 1 → forward and up. */
const Engine: React.FC<{ z: number; old: boolean; slide: number; fanAngle: number; outline: boolean; cover: boolean; nacelleColor?: string }> = ({ z, old, slide, fanAngle, outline, cover, nacelleColor }) => {
  const body = useToon(nacelleColor ?? "#cfd4d8");
  const dark = useToon("#2a2f36");
  const metal = useToon("#7d858c");
  const red = useToon("#b3261e");
  const blades = useMemo(() => Array.from({ length: 14 }, (_, i) => (i / 14) * Math.PI * 2), []);
  const r = old ? 0.92 : 1.08;
  const len = old ? 3.8 : 4.3;
  // Old: tucked right under the wing (the wing has dihedral, so its underside at z 4.9 is
  // about y -0.75), further aft. New: forward and high.
  const x0 = old ? 1.7 : 1.7 + 1.6 * slide;
  const y0 = old ? -1.72 : -2.75 + 0.9 * slide;
  return (
    <group position={[x0, y0, z]}>
      <mesh position={[-1.4, r + 0.25, 0]} material={body}>
        <boxGeometry args={[len * 0.8, 0.7 + (old ? 0.15 : 0), 0.32]} />
        {outline ? <Outlines thickness={1.8} color={OUT} /> : null}
      </mesh>
      <mesh rotation={[0, 0, -Math.PI / 2]} material={body}>
        <cylinderGeometry args={[r, r * 0.82, len, 26, 1, true]} />
        {outline ? <Outlines thickness={2.2} color={OUT} /> : null}
      </mesh>
      <mesh position={[len / 2, 0, 0]} rotation={[0, Math.PI / 2, 0]} material={metal}>
        <torusGeometry args={[r * 0.97, 0.09, 8, 26]} />
      </mesh>
      <mesh position={[-len / 2 - 0.45, 0, 0]} rotation={[0, 0, Math.PI / 2]} material={dark}>
        <coneGeometry args={[r * 0.55, 1.1, 16]} />
      </mesh>
      <group position={[len / 2 - 0.3, 0, 0]} rotation={[fanAngle, 0, 0]}>
        <mesh rotation={[0, Math.PI / 2, 0]} material={dark}>
          <circleGeometry args={[r * 0.95, 26]} />
        </mesh>
        <mesh position={[0.2, 0, 0]} rotation={[0, 0, -Math.PI / 2]} material={metal}>
          <coneGeometry args={[r * 0.3, 0.55, 16]} />
        </mesh>
        {blades.map((a) => (
          <mesh key={a} position={[0.05, Math.cos(a) * r * 0.55, Math.sin(a) * r * 0.55]} rotation={[a, 0, 0]} material={metal}>
            <boxGeometry args={[0.05, r * 0.7, 0.18]} />
          </mesh>
        ))}
      </group>
      {cover ? (
        <mesh position={[len / 2 + 0.06, 0, 0]} rotation={[0, Math.PI / 2, 0]} material={red}>
          <circleGeometry args={[r * 1.04, 26]} />
        </mesh>
      ) : null}
    </group>
  );
};

const Gear: React.FC<{ x: number; z: number; length: number; wheels: number; down: number; top: number }> = ({ x, z, length, wheels, down, top }) => {
  const metal = useToon("#7d858c");
  const tire = useToon("#1b1d20");
  if (down <= 0.01) return null;
  const swing = (1 - down) * (Math.PI / 2);
  return (
    <group position={[x, top, z]} rotation={[0, 0, swing]}>
      <mesh position={[0, -length / 2, 0]} material={metal}>
        <cylinderGeometry args={[0.12, 0.12, length, 8]} />
      </mesh>
      {Array.from({ length: wheels }, (_, i) => (
        <mesh key={i} position={[0, -length, i % 2 ? 0.32 : -0.32]} rotation={[Math.PI / 2, 0, 0]} material={tire}>
          <cylinderGeometry args={[0.5, 0.5, 0.32, 14]} />
        </mesh>
      ))}
    </group>
  );
};

/** Split-tip winglet: a tall fin up and a short one down at each wing tip. */
const Winglet: React.FC<{ side: 1 | -1; color: string; outline: boolean }> = ({ side, color, outline }) => {
  const up: [number, number][] = [
    [0, 0],
    [-1.2, 2.4],
    [-1.9, 2.4],
    [-1.6, 0],
  ];
  const down: [number, number][] = [
    [0, 0],
    [-0.9, -1.0],
    [-1.4, -1.0],
    [-1.4, 0],
  ];
  const tipY = -1.0 + 16.6 * Math.tan(0.1);
  return (
    <group position={[-6.5, tipY, side * 16.6]} rotation={[side * 0.12, 0, 0]}>
      <Surface pts={up} t={0.14} color={color} outline={outline} plane="xy" />
      <Surface pts={down} t={0.14} color={color} outline={outline} plane="xy" />
    </group>
  );
};

/** One angle-of-attack vane on the nose (a small swept fin on a round base). */
const Vane: React.FC<{ side: 1 | -1; color: string; deg: number }> = ({ side, color, deg }) => {
  const mat = useToon(color);
  const base = useToon("#9aa1a8");
  const r = radiusAt(VANE_X);
  const y = centerYAt(VANE_X) + 0.15;
  return (
    <group position={[VANE_X, y, side * (r - 0.02)]} rotation={[side * Math.PI / 2, 0, 0]}>
      <mesh material={base} rotation={[0, 0, 0]}>
        <cylinderGeometry args={[0.13, 0.13, 0.05, 16]} />
      </mesh>
      <group rotation={[0, (side * deg * Math.PI) / 180, 0]}>
        <mesh material={mat} position={[-0.12, 0.17, 0]} rotation={[0, 0, 0.5]}>
          <boxGeometry args={[0.28, 0.26, 0.025]} />
        </mesh>
      </group>
    </group>
  );
};

export type MaxProps = {
  livery?: Livery;
  /** Slim 1960s/NG engines under the wing. */
  oldEngines?: boolean;
  /** New engines: 0 = hung low under the wing (no room), 1 = forward and up (as built). */
  engineSlide?: number;
  /** Horizontal stabilizer angle in degrees (leading edge up = nose-down trim). Visual, exaggerated by the caller. */
  stabDeg?: number;
  /** Stabilizer color (highlight). */
  stabColor?: string;
  /** Flaps 0..1 down. */
  flaps?: number;
  gear?: number;
  fan?: number;
  outline?: boolean;
  /** Red engine covers (storage). */
  covers?: boolean;
  /** Vane colors (highlight one; vaneLeft "none" hides it for the close-up model) and vane deflection in degrees. */
  vaneLeft?: string;
  vaneRight?: string;
  vaneDeg?: number;
  /** Nacelle color (highlight). */
  nacelleColor?: string;
};

export const Max737: React.FC<MaxProps> = ({
  livery = "white",
  oldEngines = false,
  engineSlide = 1,
  stabDeg = 0,
  stabColor,
  flaps = 0,
  gear = 1,
  fan = 0,
  outline = true,
  covers = false,
  vaneLeft = "#3a4048",
  vaneRight = "#3a4048",
  vaneDeg = 0,
  nacelleColor,
}) => {
  const white = "#eef0f2";
  const L = LIVERY[livery];
  const winMat = useMemo(() => new THREE.MeshBasicMaterial({ color: "#1d2633" }), []);
  const windows = useMemo(() => {
    const out: [number, number][] = [];
    for (let x = -10.8; x <= 13.2; x += 0.88) {
      if (Math.abs(x - 12.6) < 0.5 || Math.abs(x + 9.9) < 0.5 || Math.abs(x - 0.4) < 0.4) continue;
      out.push([x, 1]);
      out.push([x, -1]);
    }
    return out;
  }, []);
  const stripes = livery === "stripe";
  return (
    <group>
      <Fuselage outline={outline} livery={livery} />
      {windows.map(([x, side], i) => (
        <mesh key={i} position={[x, 0.55, side * (R * 0.99)]} material={winMat}>
          <boxGeometry args={[0.26, 0.34, 0.05]} />
        </mesh>
      ))}
      <Windshield />
      {vaneLeft === "none" ? null : <Vane side={-1} color={vaneLeft} deg={vaneDeg} />}
      <Vane side={1} color={vaneRight} deg={vaneDeg} />
      {/* Wings, low on the body, with dihedral */}
      <Surface pts={WING} t={0.42} color={white} outline={outline} plane="xz" position={[0, -1.0, 0]} rotation={[-0.1, 0, 0]} />
      <Surface pts={WING} t={0.42} color={white} outline={outline} plane="xz" position={[0, -1.0, 0]} rotation={[Math.PI + 0.1, 0, 0]} />
      {/* Flaps (hinge near the trailing edge) */}
      {[-1, 1].map((s) => (
        <group key={s} position={[-5.0, -1.0 - 0.25 * (1 - 0) + 0.25, 0]} rotation={[s === 1 ? Math.PI + 0.1 : -0.1, 0, 0]}>
          <group rotation={[0, 0, (s === 1 ? 1 : -1) * flaps * 0.55]}>
            <Surface pts={FLAP.map(([x, y]) => [x + 5.0, y])} t={0.2} color="#dfe3e7" outline={outline} plane="xz" position={[0, s === 1 ? 0.05 : -0.05, 0]} />
          </group>
        </group>
      ))}
      <Winglet side={1} color={L.fin === white ? "#d9dde2" : L.fin} outline={outline} />
      <Winglet side={-1} color={L.fin === white ? "#d9dde2" : L.fin} outline={outline} />
      <mesh position={[-0.8, -1.35, 0]} scale={[6.2, 0.7, 2.0]}>
        <sphereGeometry args={[1, 18, 10]} />
        <meshToonMaterial color={L.belly} gradientMap={toonGradient()} />
      </mesh>
      {/* Movable horizontal stabilizer: pivots near its rear spar; leading edge up = nose down */}
      <group position={[STAB_PIVOT_X, 0.45, 0]} rotation={[0, 0, (stabDeg * Math.PI) / 180]}>
        <Surface pts={STAB} t={0.26} color={stabColor ?? white} outline={outline} plane="xz" rotation={[-0.12, 0, 0]} />
        <Surface pts={STAB} t={0.26} color={stabColor ?? white} outline={outline} plane="xz" rotation={[Math.PI + 0.12, 0, 0]} />
      </group>
      {/* Fin */}
      <Surface pts={FIN} t={0.3} color={L.fin} outline={outline} plane="xy" position={[0, 1.4, 0]} />
      {stripes
        ? STRIPES.map(({ color, pts }) => <Surface key={color} pts={pts} t={0.36} color={color} outline={false} plane="xy" position={[0, 1.4, 0]} />)
        : null}
      <Engine z={-4.9} old={oldEngines} slide={engineSlide} fanAngle={fan} outline={outline} cover={covers} nacelleColor={nacelleColor} />
      <Engine z={4.9} old={oldEngines} slide={engineSlide} fanAngle={fan} outline={outline} cover={covers} nacelleColor={nacelleColor} />
      <Gear x={-1.8} z={-2.9} length={1.4} wheels={2} down={gear} top={-1.45} />
      <Gear x={-1.8} z={2.9} length={1.4} wheels={2} down={gear} top={-1.45} />
      <Gear x={15.2} z={0} length={1.15} wheels={2} down={gear} top={-1.7} />
    </group>
  );
};

/** World positions (plane frame) used for 2D overlays. */
export const MAXPTS = {
  nose: [NOSE, -0.2, 0] as [number, number, number],
  vaneL: [VANE_X, 0.15, -R] as [number, number, number],
  vaneR: [VANE_X, 0.15, R] as [number, number, number],
  nacelleNew: [4.4, -1.85, 4.9] as [number, number, number],
  wingCenterOfLift: [-2.0, -0.8, 4.9] as [number, number, number],
  stab: [STAB_PIVOT_X + 1, 0.45, 3.5] as [number, number, number],
  tail: [-18.5, 4.5, 0] as [number, number, number],
  engineBottomOld: [1.7, -2.64, 4.9] as [number, number, number],
};
