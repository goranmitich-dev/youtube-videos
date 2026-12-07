import { Outlines } from "@react-three/drei";
import React, { useMemo } from "react";
import * as THREE from "three";
import { colors } from "../theme";
import { toonGradient } from "./toon";

/*
 * Low-poly Boeing 767-200, roughly to scale in meters (length 48.5, span 47.6,
 * fuselage diameter 5). Nose points to +x, up is +y, the right wing is +z
 * (forward × up). Livery is suggested, not copied: white body, gray belly, red
 * tail, no logo or lettering.
 */

const R = 2.5; // fuselage radius
const NOSE = 24;
const TAIL = -24.5;

/** Fuselage radius along x. */
const radiusAt = (x: number) => {
  if (x > 18) {
    const t = (x - 18) / (NOSE - 18);
    return R * Math.sqrt(Math.max(0, 1 - t * t * t));
  }
  if (x < -13) {
    const t = (x + 13) / (TAIL + 13); // 0 → 1 toward the tail
    return R * (1 - 0.82 * Math.pow(t, 1.4));
  }
  return R;
};
/** Tail cone rises toward the tail (the 767's upswept rear fuselage). */
const centerYAt = (x: number) => (x < -13 ? Math.pow((x + 13) / (TAIL + 13), 2) * 1.1 : 0);

const useToon = (color: string) => {
  const g = toonGradient();
  return useMemo(() => new THREE.MeshToonMaterial({ color, gradientMap: g }), [color, g]);
};

const OUT = "#0d1117";

/** Fuselage as a tube built station by station, with a gray belly via vertex colors. */
const Fuselage: React.FC<{ outline: boolean }> = ({ outline }) => {
  const geom = useMemo(() => {
    const stations = 64;
    const around = 28;
    const pos: number[] = [];
    const col: number[] = [];
    const idx: number[] = [];
    const white = new THREE.Color(colors.fuselage);
    const gray = new THREE.Color(colors.belly);
    for (let i = 0; i <= stations; i++) {
      const x = TAIL + ((NOSE - TAIL) * i) / stations;
      const r = Math.max(0.02, radiusAt(x));
      const cy = centerYAt(x);
      for (let j = 0; j <= around; j++) {
        const a = (j / around) * Math.PI * 2;
        const y = Math.cos(a) * r * 1.04;
        const z = Math.sin(a) * r;
        pos.push(x, cy + y, z);
        const c = Math.cos(a) < -0.45 ? gray : white;
        col.push(c.r, c.g, c.b);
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
  }, []);
  const toon = toonGradient();
  return (
    <mesh geometry={geom}>
      <meshToonMaterial vertexColors gradientMap={toon} side={THREE.DoubleSide} />
      {outline ? <Outlines thickness={3.2} color={OUT} /> : null}
    </mesh>
  );
};

/** A flat swept surface from a 2D outline, extruded `t` thick. */
const Surface: React.FC<{
  pts: [number, number][];
  t: number;
  color: string;
  outline: boolean;
  /** Plane the outline lives in: "xz" for wings and tailplanes, "xy" for the fin. */
  plane: "xz" | "xy";
  position?: [number, number, number];
  rotation?: [number, number, number];
}> = ({ pts, t, color, outline, plane, position, rotation }) => {
  const geom = useMemo(() => {
    const s = new THREE.Shape(pts.map(([a, b]) => new THREE.Vector2(a, b)));
    const g = new THREE.ExtrudeGeometry(s, { depth: t, bevelEnabled: false });
    g.translate(0, 0, -t / 2);
    if (plane === "xz") g.rotateX(Math.PI / 2); // shape y → world z (flipped), extrusion → y
    return g;
  }, [pts, t, plane]);
  const mat = useToon(color);
  return (
    <mesh geometry={geom} material={mat} position={position} rotation={rotation}>
      {outline ? <Outlines thickness={2.6} color={OUT} /> : null}
    </mesh>
  );
};

/** Wing outline in (x, span) for one side; span measured from the centerline. */
const WING: [number, number][] = [
  [5.5, 0],
  [4.6, 2.4],
  [-8.4, 23.8],
  [-10.6, 23.8],
  [-6.2, 9],
  [-7.6, 2.4],
  [-7.6, 0],
];
const TAILPLANE: [number, number][] = [
  [-16.5, 0],
  [-17, 1],
  [-22.6, 9.3],
  [-24.2, 9.3],
  [-22.4, 1],
  [-22.6, 0],
];
const FIN: [number, number][] = [
  [-13.5, 0],
  [-21.4, 9.6],
  [-24, 9.6],
  [-24.4, 0],
];

/** Point on the fuselage skin at station x and angle phi (0 = top, +90° = right side), with its normal. */
const skinPoint = (x: number, phi: number) => {
  const r = radiusAt(x);
  const dr = (radiusAt(x + 0.05) - radiusAt(x - 0.05)) / 0.1;
  const p = new THREE.Vector3(x, centerYAt(x) + Math.cos(phi) * r * 1.04, Math.sin(phi) * r);
  const n = new THREE.Vector3(-dr, Math.cos(phi), Math.sin(phi)).normalize();
  return { p, n };
};

/** Windshield: one continuous level band of glass wrapping around the nose. */
const CockpitWindows: React.FC = () => {
  const { frameGeom, glassGeom } = useMemo(() => {
    const BAND = 1.45; // height of the band's center above the fuselage axis
    const X_BACK = 20.9; // aft end of the side windows
    // phi at which the band meets the skin at station x
    const phiAt = (x: number) => Math.acos(Math.max(-1, Math.min(1, (BAND - centerYAt(x)) / (radiusAt(x) * 1.04))));
    // Station x where the band reaches angle phi (phi shrinks toward the nose): bisection.
    let xTip = X_BACK;
    while (phiAt(xTip + 0.01) > 1e-3 && xTip < NOSE) xTip += 0.01;
    const phiBack = phiAt(X_BACK);
    const xFor = (phi: number) => {
      let lo = X_BACK;
      let hi = xTip;
      for (let k = 0; k < 40; k++) {
        const m = (lo + hi) / 2;
        if (phiAt(m) > phi) lo = m;
        else hi = m;
      }
      return (lo + hi) / 2;
    };
    const N = 160;
    const pts = Array.from({ length: N + 1 }, (_, i) => {
      const phi = -phiBack + (2 * phiBack * i) / N;
      return skinPoint(xFor(Math.abs(phi)), phi);
    });
    const frames = pts.map((q, i) => {
      const a = pts[Math.max(0, i - 1)].p;
      const b = pts[Math.min(N, i + 1)].p;
      const t = b.clone().sub(a).normalize();
      let up = new THREE.Vector3().crossVectors(t, q.n).normalize();
      if (up.y < 0) up = up.negate();
      return { p: q.p, n: q.n, t, up };
    });
    const ribbon = (h: number, off: number) => {
      const pos: number[] = [];
      const idx: number[] = [];
      frames.forEach(({ p, n, up }, i) => {
        for (const s of [-1, 1]) {
          const v = p.clone().addScaledVector(n, off).addScaledVector(up, (s * h) / 2);
          pos.push(v.x, v.y, v.z);
        }
        if (i < N) {
          const k = i * 2;
          idx.push(k, k + 2, k + 1, k + 1, k + 2, k + 3);
        }
      });
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
      g.setIndex(idx);
      g.computeVertexNormals();
      return g;
    };
    return { frameGeom: ribbon(0.66, 0.03), glassGeom: ribbon(0.5, 0.055) };
  }, []);
  return (
    <group>
      <mesh geometry={frameGeom}>
        <meshToonMaterial attach="material" color="#111820" side={THREE.DoubleSide} gradientMap={toonGradient()} />
      </mesh>
      <mesh geometry={glassGeom}>
        <meshToonMaterial attach="material" color="#22344d" side={THREE.DoubleSide} gradientMap={toonGradient()} />
      </mesh>
    </group>
  );
};

/** Turbofan engine on a pylon; the fan turns at `fanAngle`. */
const Engine: React.FC<{ z: number; fanAngle: number; outline: boolean }> = ({ z, fanAngle, outline }) => {
  const body = useToon(colors.engine);
  const dark = useToon("#2a2f36");
  const metal = useToon(colors.metal);
  const blades = useMemo(() => Array.from({ length: 12 }, (_, i) => (i / 12) * Math.PI * 2), []);
  const markMat = useMemo(() => new THREE.MeshBasicMaterial({ color: "#ffffff" }), []);
  const x0 = 1.2; // nacelle center
  return (
    <group position={[x0, -2.9, z]}>
      {/* Pylon */}
      <mesh position={[-1.6, 1.35, 0]} material={body}>
        <boxGeometry args={[4.6, 1.3, 0.45]} />
        {outline ? <Outlines thickness={2} color={OUT} /> : null}
      </mesh>
      {/* Nacelle */}
      <mesh rotation={[0, 0, -Math.PI / 2]} material={body}>
        <cylinderGeometry args={[1.35, 1.05, 5.6, 24, 1, true]} />
        {outline ? <Outlines thickness={2.4} color={OUT} /> : null}
      </mesh>
      {/* Intake lip */}
      <mesh position={[2.8, 0, 0]} rotation={[0, Math.PI / 2, 0]} material={metal}>
        <torusGeometry args={[1.3, 0.12, 8, 24]} />
      </mesh>
      {/* Exhaust cone */}
      <mesh position={[-3.3, 0, 0]} rotation={[0, 0, Math.PI / 2]} material={dark}>
        <coneGeometry args={[0.7, 1.4, 16]} />
      </mesh>
      {/* Fan: dark disk, spinner, blades */}
      <group position={[2.45, 0, 0]} rotation={[fanAngle, 0, 0]}>
        <mesh rotation={[0, Math.PI / 2, 0]} material={dark}>
          <circleGeometry args={[1.25, 24]} />
        </mesh>
        <mesh position={[0.25, 0, 0]} rotation={[0, 0, -Math.PI / 2]} material={metal}>
          <coneGeometry args={[0.42, 0.7, 16]} />
        </mesh>
        {/* White spinner mark: makes the rotation (and the stop) easy to see */}
        <mesh position={[0.33, 0.2, 0]} rotation={[0, 0, -0.55]} material={markMat}>
          <boxGeometry args={[0.05, 0.42, 0.1]} />
        </mesh>
        {blades.map((a) => (
          <mesh key={a} position={[0.05, Math.cos(a) * 0.72, Math.sin(a) * 0.72]} rotation={[a, 0, 0]} material={metal}>
            <boxGeometry args={[0.06, 0.9, 0.22]} />
          </mesh>
        ))}
      </group>
    </group>
  );
};

/** A gear leg with wheels. `down` 0 → stowed (hidden), 1 → fully down. */
const Gear: React.FC<{ x: number; z: number; length: number; wheels: number; down: number; tilt?: number }> = ({
  x,
  z,
  length,
  wheels,
  down,
  tilt = 0,
}) => {
  const metal = useToon(colors.metal);
  const tire = useToon("#1b1d20");
  if (down <= 0.01) return null;
  const swing = (1 - down) * (Math.PI / 2);
  return (
    <group position={[x, -2.2, z]} rotation={[0, 0, swing + tilt]}>
      <mesh position={[0, -length / 2, 0]} material={metal}>
        <cylinderGeometry args={[0.16, 0.16, length, 8]} />
      </mesh>
      {Array.from({ length: wheels }, (_, i) => {
        const dx = wheels > 2 ? (i < 2 ? 0.7 : -0.7) : 0;
        const dz = i % 2 ? 0.45 : -0.45;
        return (
          <mesh key={i} position={[dx, -length, dz]} rotation={[Math.PI / 2, 0, 0]} material={tire}>
            <cylinderGeometry args={[0.6, 0.6, 0.42, 14]} />
          </mesh>
        );
      })}
    </group>
  );
};

/** Ram air turbine: a small two-blade propeller that swings out of the belly. */
const RAT: React.FC<{ out: number; spin: number }> = ({ out, spin }) => {
  const metal = useToon(colors.metal);
  const body = useToon(colors.belly);
  if (out <= 0.01) return null;
  return (
    <group position={[-2, -2.3, 2.1]} rotation={[0, 0, (1 - out) * 1.4]}>
      <mesh position={[0, -0.7, 0]} material={body}>
        <boxGeometry args={[0.25, 1.4, 0.25]} />
      </mesh>
      <group position={[0.25, -1.4, 0]} rotation={[spin, 0, 0]}>
        <mesh material={metal}>
          <boxGeometry args={[0.1, 1.9, 0.22]} />
        </mesh>
        <mesh position={[0.12, 0, 0]} rotation={[0, 0, -Math.PI / 2]} material={metal}>
          <coneGeometry args={[0.16, 0.35, 10]} />
        </mesh>
      </group>
    </group>
  );
};

export type JetProps = {
  /** Fan rotation angles (radians) for the left and right engines. */
  fanLeft?: number;
  fanRight?: number;
  /** Main gear 0..1 down. */
  gear?: number;
  /** Nose gear 0..1 down. */
  noseGear?: number;
  /** Nose gear collapse 0..1 (folds back under the nose). */
  noseCollapse?: number;
  /** Ram air turbine 0..1 deployed, and its spin angle. */
  rat?: number;
  ratSpin?: number;
  /** Cabin and cockpit windows lit (0..1), for dusk shots. */
  lit?: number;
  outline?: boolean;
};

export const Jet767: React.FC<JetProps> = ({
  fanLeft = 0,
  fanRight = 0,
  gear = 0,
  noseGear,
  noseCollapse = 0,
  rat = 0,
  ratSpin = 0,
  lit = 0,
  outline = true,
}) => {
  const white = colors.fuselage;
  const winMat = useMemo(
    () => new THREE.MeshBasicMaterial({ color: new THREE.Color(colors.window).lerp(new THREE.Color("#ffd58a"), lit) }),
    [lit],
  );
  const windows = useMemo(() => {
    const out: [number, number][] = [];
    for (let x = -15.5; x <= 14.5; x += 0.95) {
      if (Math.abs(x - 3.2) < 0.6 || Math.abs(x + 9.4) < 0.6) continue; // door gaps
      out.push([x, 1]);
      out.push([x, -1]);
    }
    return out;
  }, []);
  return (
    <group>
      <Fuselage outline={outline} />
      {/* Cabin windows */}
      {windows.map(([x, side], i) => (
        <mesh key={i} position={[x, 0.75, side * (R * 0.985)]} material={winMat}>
          <boxGeometry args={[0.32, 0.42, 0.06]} />
        </mesh>
      ))}
      <CockpitWindows />
      {/* Wings (low, with dihedral) */}
      <Surface pts={WING} t={0.5} color={white} outline={outline} plane="xz" position={[0, -1.6, 0]} rotation={[-0.1, 0, 0]} />
      <Surface pts={WING} t={0.5} color={white} outline={outline} plane="xz" position={[0, -1.6, 0]} rotation={[Math.PI + 0.1, 0, 0]} />
      {/* Wing-to-body fairing */}
      <mesh position={[-1.5, -1.9, 0]} scale={[8.5, 1, 2.75]}>
        <sphereGeometry args={[1, 18, 10]} />
        <meshToonMaterial color={colors.belly} gradientMap={toonGradient()} />
      </mesh>
      {/* Tailplanes */}
      <Surface pts={TAILPLANE} t={0.3} color={white} outline={outline} plane="xz" position={[0, 0.75, 0]} rotation={[-0.1, 0, 0]} />
      <Surface pts={TAILPLANE} t={0.3} color={white} outline={outline} plane="xz" position={[0, 0.75, 0]} rotation={[Math.PI + 0.1, 0, 0]} />
      {/* Fin */}
      <Surface pts={FIN} t={0.34} color={colors.tail} outline={outline} plane="xy" position={[0, 1.8, 0]} />
      {/* Engines (left wing is -z) */}
      <Engine z={-7.9} fanAngle={fanLeft} outline={outline} />
      <Engine z={7.9} fanAngle={fanRight} outline={outline} />
      {/* Landing gear */}
      <Gear x={-2.2} z={-4.6} length={2.7} wheels={4} down={gear} />
      <Gear x={-2.2} z={4.6} length={2.7} wheels={4} down={gear} />
      <Gear x={17.2} z={0} length={2.4 * (1 - noseCollapse * 0.85)} wheels={2} down={noseGear ?? gear} tilt={-noseCollapse * 1.2} />
      <RAT out={rat} spin={ratSpin} />
    </group>
  );
};

/** Fan angle for an engine that runs at full speed and spools down from `stopFrame` over `spool` frames. */
export const fanAngleAt = (frame: number, stopFrame = Infinity, spool = 30, rpm = 0.22) => {
  if (frame <= stopFrame) return frame * rpm;
  const s = Math.min(frame - stopFrame, spool);
  // Speed decays linearly to zero: angle = integral of speed.
  const extra = rpm * (s - (s * s) / (2 * spool));
  return stopFrame * rpm + extra;
};
