import { Outlines } from "@react-three/drei";
import React, { useMemo } from "react";
import * as THREE from "three";
import { colors } from "../theme";
import { toonGradient } from "./toon";

/*
 * Low-poly Vasa. Ship runs along x (bow at +x), waterline at y = 0.
 * Hull is 12 units long (the real ship was 69 m on deck incl. beakhead,
 * ~47.5 m keel). Proportions are stylized, not to scale.
 */

const STERN = -6;
const BOW = 6;
const LEN = BOW - STERN;
const BEAM = 1.75; // half-beam at the widest point

const u = (x: number) => (x - STERN) / LEN;

/** Half-beam at station x (before the section shape is applied). */
const beamAt = (x: number) => {
  const t = THREE.MathUtils.clamp(u(x), 0, 1);
  if (t < 0.4) return BEAM * (0.72 + 0.28 * Math.sin((t / 0.4) * (Math.PI / 2)));
  return BEAM * Math.pow(Math.cos(((t - 0.4) / 0.6) * (Math.PI / 2)), 0.7);
};
export const keelAt = (x: number) => {
  const t = u(x);
  return -1.2 + (t > 0.82 ? ((t - 0.82) / 0.18) * 1.1 : 0) + (t < 0.05 ? (0.05 - t) * 3 : 0);
};
/** Height of the top rail (sheer line rises aft). */
export const railAt = (x: number) => {
  const t = u(x);
  return 1.75 + 0.9 * Math.pow(1 - t, 3) + 0.45 * Math.pow(t, 4);
};
const sectionWidth = (v: number) =>
  v < 0.5
    ? Math.pow(Math.sin((v / 0.5) * (Math.PI / 2)), 0.6)
    : 1 - 0.12 * Math.pow((v - 0.5) / 0.5, 2);

/** Half-width of the hull at (x, y): used to place gunports on the skin. */
export const hullHalfWidth = (x: number, y: number) => {
  const k = keelAt(x);
  const v = THREE.MathUtils.clamp((y - k) / (railAt(x) - k), 0, 1);
  return beamAt(x) * sectionWidth(v);
};

/** Widest the hull skin gets inside a box region: superstructure must sit outside it. */
const maxHalfWidth = (xa: number, xb: number, ya: number, yb: number) => {
  let m = 0;
  for (let i = 0; i <= 24; i++) {
    for (let j = 0; j <= 8; j++) {
      const x = xa + ((xb - xa) * i) / 24;
      const y = ya + ((yb - ya) * j) / 8;
      if (y <= railAt(x)) m = Math.max(m, hullHalfWidth(x, y));
    }
  }
  return m;
};

const CASTLE_X0 = STERN - 0.15;
const CASTLE_X1 = -3.6;
const CASTLE_Y0 = railAt(-4.5) - 0.2;
/**
 * Stern castle half-width: 4% wider than the hull anywhere it overlaps, so its sides
 * never cross the curved hull skin. (A shallow crossing flickers as the camera moves.)
 */
export const CASTLE_HALF = maxHalfWidth(CASTLE_X0, CASTLE_X1, CASTLE_Y0, CASTLE_Y0 + 0.85) * 1.04;
const FORE_HALF = maxHalfWidth(3.6, 5.2, railAt(4.4) - 0.05, railAt(4.4) + 0.45) * 1.04;

const buildHull = () => {
  const nu = 64;
  const nv = 18;
  const pos: number[] = [];
  const col: number[] = [];
  const idx: number[] = [];
  const cBelow = new THREE.Color("#2a1b12");
  const cHull = new THREE.Color(colors.oak);
  const cTop = new THREE.Color(colors.oakLight);
  for (const side of [1, -1]) {
    const base = pos.length / 3;
    for (let i = 0; i <= nu; i++) {
      const x = STERN + (i / nu) * LEN;
      const k = keelAt(x);
      const r = railAt(x);
      for (let j = 0; j <= nv; j++) {
        const v = j / nv;
        const y = k + (r - k) * v;
        const w = beamAt(x) * sectionWidth(v);
        pos.push(x, y, side * Math.max(w, 0.001));
        const c =
          y < 0.05 ? cBelow : v > 0.9 ? cTop : cHull;
        col.push(c.r, c.g, c.b);
      }
    }
    for (let i = 0; i < nu; i++) {
      for (let j = 0; j < nv; j++) {
        const a = base + i * (nv + 1) + j;
        const b = a + nv + 1;
        if (side === 1) idx.push(a, b, a + 1, b, b + 1, a + 1);
        else idx.push(a, a + 1, b, b, a + 1, b + 1);
      }
    }
  }
  // Transom (flat stern face), fan from its center.
  const tBase = pos.length / 3;
  const k0 = keelAt(STERN);
  const r0 = railAt(STERN);
  pos.push(STERN, (k0 + r0) / 2, 0);
  col.push(cHull.r, cHull.g, cHull.b);
  const ring: number[] = [];
  for (const side of [1, -1]) {
    for (let j = 0; j <= nv; j++) {
      const jj = side === 1 ? j : nv - j;
      const v = jj / nv;
      pos.push(STERN, k0 + (r0 - k0) * v, side * beamAt(STERN) * sectionWidth(v));
      col.push(cHull.r, cHull.g, cHull.b);
      ring.push(pos.length / 3 - 1);
    }
  }
  for (let i = 0; i < ring.length; i++) {
    idx.push(tBase, ring[(i + 1) % ring.length], ring[i]);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
};

const buildDeck = () => {
  const n = 48;
  const pos: number[] = [];
  const idx: number[] = [];
  for (let i = 0; i <= n; i++) {
    const x = STERN + 0.05 + (i / n) * (LEN - 0.4);
    const y = railAt(x) - 0.3;
    const w = hullHalfWidth(x, y) * 0.98;
    pos.push(x, y, w, x, y, -w);
  }
  for (let i = 0; i < n; i++) {
    const a = i * 2;
    idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
};

/** Billowed sail: a plane in the y/z plane pushed toward +x. */
const buildSail = (w: number, h: number, bulge: number, triangle = false) => {
  const g = new THREE.PlaneGeometry(w, h, 10, 8);
  const p = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) {
    const px = p.getX(i);
    const py = p.getY(i);
    const s = (px / w + 0.5) * Math.PI;
    const t = (py / h + 0.5) * Math.PI;
    let x = px;
    if (triangle) {
      // Taper toward the top for a lateen-style mizzen sail.
      x *= (0.5 - py / h) + 0.02;
    }
    p.setXYZ(i, x, py, bulge * Math.sin(s) * Math.sin(t * 0.9 + 0.15));
  }
  g.rotateY(Math.PI / 2); // plane normal now along +x; width along z
  g.computeVertexNormals();
  return g;
};

const Rod: React.FC<{
  from: [number, number, number];
  to: [number, number, number];
  r?: number;
  color?: string;
  toon?: boolean;
}> = ({ from, to, r = 0.02, color = "#20160f", toon = false }) => {
  const { position, quaternion, length } = useMemo(() => {
    const a = new THREE.Vector3(...from);
    const b = new THREE.Vector3(...to);
    const dir = b.clone().sub(a);
    const q = new THREE.Quaternion().setFromUnitVectors(
      new THREE.Vector3(0, 1, 0),
      dir.clone().normalize(),
    );
    return { position: a.add(b).multiplyScalar(0.5), quaternion: q, length: dir.length() };
  }, [from, to]);
  return (
    <mesh position={position} quaternion={quaternion}>
      <cylinderGeometry args={[r, r, length, 6]} />
      {toon ? (
        <meshToonMaterial color={color} gradientMap={toonGradient()} />
      ) : (
        <meshBasicMaterial color={color} />
      )}
    </mesh>
  );
};

type MastSpec = { x: number; height: number; yard: number; lateen?: boolean };
const MASTS: MastSpec[] = [
  { x: 3.7, height: 8.6, yard: 3.4 },
  { x: 0.2, height: 10.2, yard: 4.0 },
  { x: -3.7, height: 7.2, yard: 2.6, lateen: true },
];

let flagTexture: THREE.CanvasTexture | null = null;
/** Swedish flag (proportions 5:2:9 by 4:2:4) painted once into a texture. */
const swedishFlagTexture = () => {
  if (!flagTexture) {
    const c = document.createElement("canvas");
    c.width = 320;
    c.height = 200;
    const g = c.getContext("2d")!;
    g.fillStyle = colors.swedenBlue;
    g.fillRect(0, 0, 320, 200);
    g.fillStyle = colors.swedenYellow;
    g.fillRect(100, 0, 40, 200);
    g.fillRect(0, 80, 320, 40);
    flagTexture = new THREE.CanvasTexture(c);
    flagTexture.colorSpace = THREE.SRGBColorSpace;
    flagTexture.anisotropy = 4;
  }
  return flagTexture;
};

/**
 * One textured cloth surface that ripples with `wave`. (It used to be a blue plane
 * with yellow strips a few millimeters in front, and the layers fought for depth
 * while waving, which flickered.)
 */
const Flag: React.FC<{ position: [number, number, number]; scale?: number; wave: number; visible?: boolean }> = ({
  position,
  scale = 1,
  wave,
  visible = true,
}) => {
  const geom = useMemo(() => new THREE.PlaneGeometry(1.2, 0.75, 16, 2), []);
  const base = useMemo(() => Float32Array.from(geom.attributes.position.array as Float32Array), [geom]);
  const p = geom.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) {
    const x = base[i * 3] + 0.6; // 0 at the pole, 1.2 at the fly
    p.setZ(i, Math.sin(x * 4.5 - wave * 2.2) * 0.07 * (x / 1.2));
  }
  p.needsUpdate = true;
  geom.computeVertexNormals();
  return (
    <group visible={visible} position={position} scale={scale} rotation={[0, 0, Math.sin(wave) * 0.04]}>
      <mesh geometry={geom} position={[0.6, -0.38, 0]}>
        <meshBasicMaterial map={swedishFlagTexture()} side={THREE.DoubleSide} />
      </mesh>
    </group>
  );
};

export const GUN_ROWS = [
  { y: 0.5, xs: Array.from({ length: 12 }, (_, i) => -4.1 + i * 0.68) },
  { y: 1.18, xs: Array.from({ length: 12 }, (_, i) => -4.3 + i * 0.7) },
];

const Gunports: React.FC<{ open: number; gunsOut: number }> = ({ open, gunsOut }) => {
  const toon = toonGradient();
  return (
    <group>
      {[1, -1].map((side) =>
        GUN_ROWS.map((row, ri) =>
          row.xs.map((x, i) => {
            const z = hullHalfWidth(x, row.y) * side;
            const size = ri === 0 ? 0.3 : 0.27;
            return (
              <group key={`${side}-${ri}-${i}`} position={[x, row.y, z]}>
                {/* Dark port opening */}
                <mesh position={[0, 0, side * 0.006]}>
                  <boxGeometry args={[size, size, 0.02]} />
                  <meshBasicMaterial color="#0a0604" />
                </mesh>
                {/* Lid, hinged at its top edge, painted red inside */}
                <group position={[0, size / 2, side * 0.045]} rotation={[-side * open * 1.25, 0, 0]}>
                  <mesh position={[0, -size / 2, 0]}>
                    <boxGeometry args={[size * 1.05, size * 1.05, 0.03]} />
                    <meshToonMaterial color={colors.hullRed} gradientMap={toon} />
                  </mesh>
                  <mesh position={[0, -size / 2, side * 0.04]}>
                    <circleGeometry args={[size * 0.22, 8]} />
                    <meshBasicMaterial color={colors.gold} side={THREE.DoubleSide} />
                  </mesh>
                </group>
                {/* Gun barrel */}
                <mesh
                  position={[0, -0.01, side * (-0.15 + gunsOut * 0.32)]}
                  rotation={[Math.PI / 2, 0, 0]}
                  visible={gunsOut > 0.01}
                >
                  <cylinderGeometry args={[0.06, 0.075, 0.5, 8]} />
                  <meshToonMaterial color="#2c2a26" gradientMap={toon} />
                </mesh>
              </group>
            );
          }),
        ),
      )}
    </group>
  );
};


/** Frames (ribs) and keel, shown while the ship is being built. */
const Ribs: React.FC<{ grow: number }> = ({ grow }) => {
  const toon = toonGradient();
  const tubes = useMemo(() => {
    const out: THREE.TubeGeometry[] = [];
    for (let x = STERN + 0.4; x < BOW - 0.5; x += 1.1) {
      const k = keelAt(x);
      const r = railAt(x);
      const pts: THREE.Vector3[] = [];
      for (let j = 12; j >= 0; j--) {
        const v = j / 12;
        pts.push(new THREE.Vector3(x, k + (r - k) * v, beamAt(x) * sectionWidth(v) * 0.97));
      }
      for (let j = 1; j <= 12; j++) {
        const v = j / 12;
        pts.push(new THREE.Vector3(x, k + (r - k) * v, -beamAt(x) * sectionWidth(v) * 0.97));
      }
      out.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 32, 0.05, 5));
    }
    return out;
  }, []);
  return (
    <group>
      <mesh position={[0, -1.22, 0]}>
        <boxGeometry args={[LEN - 0.3, 0.2, 0.22]} />
        <meshToonMaterial color="#9a7a52" gradientMap={toon} />
      </mesh>
      <group position={[0, -1.3, 0]} scale={[1, Math.max(0.001, grow), 1]}>
        <group position={[0, 1.3, 0]}>
          {tubes.map((g, i) => (
            <mesh key={i} geometry={g}>
              <meshToonMaterial color="#a8865a" gradientMap={toon} />
            </mesh>
          ))}
        </group>
      </group>
    </group>
  );
};

/** Leaping lion figurehead (gilded), at the tip of the beakhead. */
const Lion: React.FC = () => {
  const toon = toonGradient();
  const gold = <meshToonMaterial color={colors.gold} gradientMap={toon} />;
  return (
    <group position={[6.85, 1.7, 0]} rotation={[0, 0, 0.45]}>
      <mesh rotation={[0, 0, Math.PI / 2]}>
        <capsuleGeometry args={[0.17, 0.55, 3, 8]} />
        {gold}
      </mesh>
      <mesh position={[0.42, 0.08, 0]}>
        <icosahedronGeometry args={[0.27, 0]} />
        <meshToonMaterial color={colors.goldDark} gradientMap={toon} />
      </mesh>
      <mesh position={[0.58, 0.1, 0]}>
        <dodecahedronGeometry args={[0.17, 0]} />
        {gold}
      </mesh>
      {[0.12, -0.12].map((z) => (
        <group key={z}>
          <mesh position={[0.5, -0.22, z]} rotation={[0, 0, 0.9]}>
            <capsuleGeometry args={[0.06, 0.35, 2, 6]} />
            {gold}
          </mesh>
          <mesh position={[-0.42, -0.2, z]} rotation={[0, 0, -0.5]}>
            <capsuleGeometry args={[0.07, 0.35, 2, 6]} />
            {gold}
          </mesh>
        </group>
      ))}
      <mesh position={[-0.55, 0.2, 0]} rotation={[0, 0, -0.9]}>
        <capsuleGeometry args={[0.035, 0.45, 2, 5]} />
        {gold}
      </mesh>
    </group>
  );
};

/** Hundreds of gilded sculptures, suggested by rows of small figures on the stern and castle. */
const Carvings: React.FC<{ highlight: number }> = ({ highlight }) => {
  const toon = toonGradient();
  const mat = (
    <meshToonMaterial color={colors.gold} gradientMap={toon} emissive={colors.gold} emissiveIntensity={highlight * 0.9} />
  );
  const sternX = STERN - 0.25;
  const statues: [number, number, number][] = [];
  for (const y of [1.95, 2.42, 3.2]) {
    for (let z = -1.15; z <= 1.16; z += 0.23) statues.push([sternX, y, z]);
  }
  const medallions: [number, number, number][] = [];
  const w = CASTLE_HALF;
  for (let x = -5.9; x <= -3.8; x += 0.3) {
    medallions.push([x, 2.35, w + 0.03], [x, 2.35, -w - 0.03], [x, 3.05, w * 0.83 + 0.03], [x, 3.05, -w * 0.83 - 0.03]);
  }
  // Along the forecastle side (it sits just outside the hull).
  for (let x = 3.8; x <= 5.0; x += 0.3) {
    const y = railAt(4.4) + 0.2;
    medallions.push([x, y, FORE_HALF + 0.03], [x, y, -FORE_HALF - 0.03]);
  }
  return (
    <group>
      {statues.map((p, i) => (
        <mesh key={`s${i}`} position={p}>
          <capsuleGeometry args={[0.055, 0.2, 2, 5]} />
          {mat}
        </mesh>
      ))}
      {medallions.map((p, i) => (
        <mesh key={`m${i}`} position={p}>
          <octahedronGeometry args={[0.07, 0]} />
          {mat}
        </mesh>
      ))}
    </group>
  );
};

export type ShipProps = {
  /** 0 = sails furled, 1 = set */
  sailsSet?: number;
  /** 0 = gunport lids shut, 1 = open */
  gunportsOpen?: number;
  /** 0 = guns in, 1 = run out */
  gunsOut?: number;
  /** Frame-driven phase for flags and small motion. */
  wave?: number;
  outline?: boolean;
  /** Construction progress for the shipyard time-lapse: 0 = keel only, 1 = finished. */
  build?: number;
  /** 0..1: the stern ensign unfurls. */
  ensign?: number;
  /** 0..1: carvings glow gold. */
  highlight?: number;
};

const ramp01 = (v: number, a: number, b: number) => THREE.MathUtils.clamp((v - a) / (b - a), 0, 1);

export const Ship: React.FC<ShipProps> = ({
  sailsSet = 1,
  gunportsOpen = 0,
  gunsOut = 0,
  wave = 0,
  outline = true,
  build = 1,
  ensign = 1,
  highlight = 0,
}) => {
  // Build stages: frames rise, planking closes upward (a clipping plane), then the rig.
  const ribsGrow = ramp01(build, 0, 0.3);
  const plankTop = -1.35 + ramp01(build, 0.25, 0.8) * 5.8;
  const rig = ramp01(build, 0.82, 1);
  const building = build < 1;
  const clip = useMemo(() => new THREE.Plane(new THREE.Vector3(0, -1, 0), 0), []);
  clip.constant = plankTop;
  const hullGroup = React.useRef<THREE.Group>(null);
  React.useLayoutEffect(() => {
    // Clipping planes live in world space: shift by the ship's world height so the
    // build line is measured on the ship (it sits raised on the slipway). Without
    // this the stern castle stayed sliced open until the last frame and shimmered.
    if (hullGroup.current) {
      hullGroup.current.updateWorldMatrix(true, false);
      clip.constant = plankTop + hullGroup.current.getWorldPosition(new THREE.Vector3()).y;
    }
    const planes = building ? [clip] : [];
    hullGroup.current?.traverse((o) => {
      const m = (o as THREE.Mesh).material as THREE.Material | undefined;
      if (m && m.clippingPlanes?.length !== planes.length) {
        m.clippingPlanes = planes;
        m.needsUpdate = true;
      }
    });
  });
  const hull = useMemo(buildHull, []);
  const deck = useMemo(buildDeck, []);
  const toon = toonGradient();
  const sails = useMemo(
    () =>
      MASTS.map((m) => ({
        course: buildSail(m.yard * 2 * 0.95, m.height * 0.3, 0.55),
        top: buildSail(m.yard * 2 * 0.72, m.height * 0.25, 0.45),
        lateen: buildSail(m.yard * 2, m.height * 0.42, 0.4, true),
      })),
    [],
  );
  const outlineEl = outline && !building ? <Outlines thickness={0.035} color="#120c08" /> : null;
  const castleX0 = STERN - 0.15;
  const castleX1 = -3.6;
  const castleTop = 3.75;

  return (
    <group>
      {building ? <Ribs grow={ribsGrow} /> : null}
      <group ref={hullGroup}>
      {/* Hull */}
      <mesh geometry={hull}>
        <meshToonMaterial vertexColors gradientMap={toon} side={THREE.DoubleSide} polygonOffset polygonOffsetFactor={2} polygonOffsetUnits={2} />
      </mesh>
      <mesh geometry={deck}>
        <meshToonMaterial color="#8a6a45" gradientMap={toon} side={THREE.DoubleSide} />
      </mesh>

      {/* Stern castle: red with gold trim; the high, heavy stern of a 1620s warship */}
      {[0, 1].map((tier) => {
        const x0 = castleX0 + tier * 0.4;
        const x1 = castleX1 - tier * 0.6;
        const y0 = railAt(-4.5) - 0.2 + tier * 0.75;
        const h = tier === 0 ? 0.85 : castleTop - y0;
        const w = tier === 0 ? CASTLE_HALF : CASTLE_HALF * 0.83;
        return (
          <group key={tier}>
            <mesh position={[(x0 + x1) / 2, y0 + h / 2, 0]}>
              <boxGeometry args={[x1 - x0, h, w * 2]} />
              <meshToonMaterial color={colors.hullRed} gradientMap={toon} />
              {outlineEl}
            </mesh>
            <mesh position={[(x0 + x1) / 2, y0 + h - 0.045, 0]}>
              <boxGeometry args={[x1 - x0 + 0.03, 0.12, w * 2 + 0.05]} />
              <meshToonMaterial color={colors.gold} gradientMap={toon} />
            </mesh>
          </group>
        );
      })}
      {/* Gilded stern face with windows */}
      <group position={[castleX0 - 0.07, 0, 0]}>
        <mesh position={[0, 2.75, 0]} rotation={[0, -Math.PI / 2, 0]}>
          <planeGeometry args={[2.6, 2.2]} />
          <meshToonMaterial color={colors.goldDark} gradientMap={toon} side={THREE.DoubleSide} />
        </mesh>
        {[-0.7, 0, 0.7].map((z) => (
          <mesh key={z} position={[-0.03, 2.9, z]} rotation={[0, -Math.PI / 2, 0]}>
            <planeGeometry args={[0.35, 0.45]} />
            <meshBasicMaterial color="#1a0f08" side={THREE.DoubleSide} />
          </mesh>
        ))}
        <mesh position={[-0.05, 3.55, 0]} rotation={[0, -Math.PI / 2, 0]}>
          <circleGeometry args={[0.38, 12]} />
          <meshToonMaterial color={colors.gold} gradientMap={toon} side={THREE.DoubleSide} />
        </mesh>
        <mesh position={[-0.08, 3.55, 0]}>
          <boxGeometry args={[0.02, 0.12, 0.9]} />
          <meshBasicMaterial color={colors.swedenBlue} />
        </mesh>
      </group>
      {/* Stern lanterns */}
      {[-0.8, 0, 0.8].map((z) => (
        <mesh key={z} position={[castleX0 + 0.2, castleTop + 0.3, z]}>
          <coneGeometry args={[0.12, 0.45, 6]} />
          <meshToonMaterial color={colors.gold} gradientMap={toon} />
        </mesh>
      ))}

      {/* Forecastle */}
      <mesh position={[4.4, railAt(4.4) + 0.2, 0]}>
        <boxGeometry args={[1.6, 0.5, FORE_HALF * 2]} />
        <meshToonMaterial color={colors.hullRed} gradientMap={toon} />
        {outlineEl}
      </mesh>

      {/* Beakhead and lion figurehead */}
      <mesh position={[6.3, 1.45, 0]} rotation={[0, 0, -0.35]}>
        <boxGeometry args={[1.4, 0.25, 0.35]} />
        <meshToonMaterial color={colors.oak} gradientMap={toon} />
        {outlineEl}
      </mesh>
      <Lion />
      <Carvings highlight={highlight} />
      <Gunports open={gunportsOpen} gunsOut={gunsOut} />
      </group>

      {/* Stern ensign */}
      <group visible={rig > 0.99}>
        <Rod from={[STERN - 0.5, 3.3, 0]} to={[STERN - 1.3, 5.6, 0]} r={0.05} color="#4a3220" toon />
        <group position={[STERN - 1.3, 5.6, 0]} rotation={[0, Math.PI, 0]} scale={[Math.max(0.001, ensign), 1, 1]} visible={ensign > 0.01}>
          <Flag position={[0, 0, 0]} scale={1.3} wave={wave * 0.8} />
        </group>
      </group>

      <group scale={[1, Math.max(0.001, rig), 1]} visible={rig > 0}>
      {/* Bowsprit */}
      <Rod from={[4.8, railAt(4.8) + 0.1, 0]} to={[9.2, 3.6, 0]} r={0.09} color={colors.oak} toon />

      {/* Masts, yards, sails */}
      {MASTS.map((m, mi) => {
        const deckY = railAt(m.x) - 0.3;
        const top = deckY + m.height;
        const courseYard = deckY + m.height * 0.52;
        const topYard = deckY + m.height * 0.82;
        const s = Math.max(0.06, sailsSet);
        return (
          <group key={m.x}>
            <Rod from={[m.x, deckY, 0]} to={[m.x, top, 0]} r={0.12} color="#4a3220" toon />
            {/* Fighting top */}
            <mesh position={[m.x, deckY + m.height * 0.6, 0]}>
              <cylinderGeometry args={[0.45, 0.3, 0.25, 8]} />
              <meshToonMaterial color="#3b2618" gradientMap={toon} />
            </mesh>
            {m.lateen ? (
              <group>
                <Rod
                  from={[m.x + 2.0, deckY + 1.2, 0]}
                  to={[m.x - 2.4, deckY + m.height * 0.75, 0]}
                  r={0.06}
                  color="#4a3220"
                  toon
                />
                <mesh
                  geometry={sails[mi].lateen}
                  position={[m.x - 0.1, deckY + m.height * 0.47, 0]}
                  rotation={[0, Math.PI / 2, 0]}
                  scale={[1, s, 1]} visible={!building}
                >
                  <meshToonMaterial color={colors.sail} gradientMap={toon} side={THREE.DoubleSide} />
                </mesh>
              </group>
            ) : (
              <group>
                <Rod from={[m.x, courseYard, -m.yard]} to={[m.x, courseYard, m.yard]} r={0.07} color="#4a3220" toon />
                <Rod
                  from={[m.x, topYard, -m.yard * 0.75]}
                  to={[m.x, topYard, m.yard * 0.75]}
                  r={0.055}
                  color="#4a3220"
                  toon
                />
                {/* Course (lower sail), hangs from its yard */}
                <group position={[m.x + 0.08, courseYard, 0]} scale={[1, s, 1]} visible={!building}>
                  <mesh geometry={sails[mi].course} position={[0, -m.height * 0.15, 0]}>
                    <meshToonMaterial color={colors.sail} gradientMap={toon} side={THREE.DoubleSide} />
                  </mesh>
                </group>
                <group position={[m.x + 0.08, topYard, 0]} scale={[1, s, 1]} visible={!building}>
                  <mesh geometry={sails[mi].top} position={[0, -m.height * 0.125, 0]}>
                    <meshToonMaterial color={colors.sail} gradientMap={toon} side={THREE.DoubleSide} />
                  </mesh>
                </group>
              </group>
            )}
            {/* Shrouds */}
            {[1, -1].map((side) =>
              [-0.5, 0, 0.5].map((dx) => (
                <Rod
                  key={`${side}${dx}`}
                  from={[m.x + dx, railAt(m.x) - 0.05, side * hullHalfWidth(m.x, 1.7)]}
                  to={[m.x, deckY + m.height * 0.6, side * 0.3]}
                  r={0.012}
                />
              )),
            )}
            <Flag visible={!building} position={[m.x, top + 0.05, 0]} scale={mi === 1 ? 1.4 : 1} wave={wave + mi} />
          </group>
        );
      })}
      {/* Stays */}
      <Rod from={[MASTS[0].x, railAt(MASTS[0].x) - 0.3 + MASTS[0].height * 0.95, 0]} to={[9.0, 3.55, 0]} r={0.015} />
      <Rod
        from={[MASTS[1].x, railAt(MASTS[1].x) - 0.3 + MASTS[1].height * 0.95, 0]}
        to={[MASTS[0].x, railAt(MASTS[0].x) + 0.5, 0]}
        r={0.015}
      />
      <Rod
        from={[MASTS[2].x, railAt(MASTS[2].x) - 0.3 + MASTS[2].height * 0.95, 0]}
        to={[MASTS[1].x, railAt(MASTS[1].x) + 0.8, 0]}
        r={0.015}
      />
      </group>
    </group>
  );
};
