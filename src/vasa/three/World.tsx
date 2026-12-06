import { PerspectiveCamera } from "@react-three/drei";
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame, useDelayRender, useVideoConfig } from "remotion";
import * as THREE from "three";
import { colors } from "../theme";
import { rand, toonGradient } from "./toon";

/** Gentle frame-driven swell. Exported so the ship can bob on the same surface. */
export const waveHeight = (x: number, z: number, t: number, amp = 1) =>
  amp *
  (0.07 * Math.sin(x * 0.35 + t * 1.1) +
    0.05 * Math.sin(z * 0.5 - t * 0.8) +
    0.03 * Math.sin((x + z) * 0.9 + t * 1.7));

export const Water: React.FC<{ t: number; amp?: number; color?: string }> = ({
  t,
  amp = 1,
  color = colors.water,
}) => {
  const geom = useMemo(() => {
    const g = new THREE.PlaneGeometry(420, 420, 140, 140);
    g.rotateX(-Math.PI / 2);
    return g;
  }, []);
  const base = useMemo(
    () => Float32Array.from(geom.attributes.position.array as Float32Array),
    [geom],
  );
  // Deterministic per frame: recompute heights from the base grid.
  const p = geom.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) {
    const x = base[i * 3];
    const z = base[i * 3 + 2];
    p.setY(i, waveHeight(x, z, t, amp));
  }
  p.needsUpdate = true;
  geom.computeVertexNormals();
  return (
    <mesh geometry={geom}>
      <meshStandardMaterial color={color} roughness={0.55} metalness={0.15} flatShading />
    </mesh>
  );
};

/** Low-poly 1620s Stockholm: town on a ridge, church spires, the Tre Kronor tower, hills. */
export const Harbor: React.FC = () => {
  const toon = toonGradient();
  const houses = useMemo(() => {
    const out: { x: number; z: number; w: number; h: number; d: number; c: string; roof: string }[] = [];
    const walls = ["#d8c49a", "#c9a46b", "#b5653e", "#e3d6b8", "#a9573a", "#cdb488"];
    const roofs = ["#6b2b1f", "#4a3a33", "#7c3a24", "#3d3a3a"];
    for (let i = 0; i < 70; i++) {
      const x = -70 + i * 2.1 + rand(i) * 1.2;
      const ridge = 4 * Math.exp(-Math.pow((x - 5) / 35, 2));
      out.push({
        x,
        z: -62 - rand(i + 100) * 10,
        w: 1.6 + rand(i + 200) * 1.4,
        h: 2.2 + rand(i + 300) * 2.5 + ridge,
        d: 2 + rand(i + 400) * 2,
        c: walls[Math.floor(rand(i + 500) * walls.length)],
        roof: roofs[Math.floor(rand(i + 600) * roofs.length)],
      });
    }
    return out;
  }, []);
  return (
    <group>
      {/* Hills behind the town */}
      {Array.from({ length: 9 }, (_, i) => (
        <mesh
          key={i}
          position={[-110 + i * 28 + rand(i + 900) * 10, -2, -95 - rand(i + 950) * 25]}
          scale={[22 + rand(i + 970) * 14, 9 + rand(i + 990) * 9, 14]}
        >
          <icosahedronGeometry args={[1, 0]} />
          <meshToonMaterial color={i % 2 ? "#4f5f3c" : "#5d6b45"} gradientMap={toon} />
        </mesh>
      ))}
      {/* Shore */}
      <mesh position={[0, 0.3, -68]}>
        <boxGeometry args={[260, 1.2, 18]} />
        <meshToonMaterial color="#6b6248" gradientMap={toon} />
      </mesh>
      {houses.map((h, i) => (
        <group key={i} position={[h.x, 0.9, h.z]}>
          <mesh position={[0, h.h / 2, 0]}>
            <boxGeometry args={[h.w, h.h, h.d]} />
            <meshToonMaterial color={h.c} gradientMap={toon} />
          </mesh>
          <mesh position={[0, h.h + 0.6, 0]} rotation={[0, Math.PI / 4, 0]} scale={[h.w * 0.75, 1, h.d * 0.75]}>
            <coneGeometry args={[1, 1.2, 4]} />
            <meshToonMaterial color={h.roof} gradientMap={toon} />
          </mesh>
        </group>
      ))}
      {/* Church spires */}
      {[
        [-18, -66, 16],
        [22, -70, 19],
        [48, -64, 13],
      ].map(([x, z, h], i) => (
        <group key={i} position={[x, 0.9, z]}>
          <mesh position={[0, h / 2, 0]}>
            <boxGeometry args={[2.6, h, 2.6]} />
            <meshToonMaterial color="#b07a52" gradientMap={toon} />
          </mesh>
          <mesh position={[0, h + 4, 0]} rotation={[0, Math.PI / 4, 0]}>
            <coneGeometry args={[1.9, 8, 4]} />
            <meshToonMaterial color="#3f5f52" gradientMap={toon} />
          </mesh>
        </group>
      ))}
      {/* Tre Kronor castle */}
      <group position={[-40, 0.9, -64]}>
        <mesh position={[0, 4, 0]}>
          <boxGeometry args={[16, 8, 7]} />
          <meshToonMaterial color="#d2c3a0" gradientMap={toon} />
        </mesh>
        <mesh position={[0, 11, 0]}>
          <boxGeometry args={[3.6, 14, 3.6]} />
          <meshToonMaterial color="#d2c3a0" gradientMap={toon} />
        </mesh>
        <mesh position={[0, 20, 0]}>
          <coneGeometry args={[2.4, 5, 8]} />
          <meshToonMaterial color="#3f5f52" gradientMap={toon} />
        </mesh>
        <mesh position={[0, 23.2, 0]}>
          <sphereGeometry args={[0.5, 8, 6]} />
          <meshToonMaterial color={colors.gold} gradientMap={toon} />
        </mesh>
      </group>
      {/* Small boats in the harbor */}
      {Array.from({ length: 10 }, (_, i) => (
        <group key={i} position={[-60 + i * 13 + rand(i + 50) * 5, 0.1, -40 - rand(i + 60) * 15]} rotation={[0, rand(i + 70) * 3, 0]}>
          <mesh>
            <boxGeometry args={[2.2, 0.5, 0.8]} />
            <meshToonMaterial color="#4a3220" gradientMap={toon} />
          </mesh>
          <mesh position={[0, 1.4, 0]}>
            <cylinderGeometry args={[0.04, 0.04, 2.6, 4]} />
            <meshBasicMaterial color="#20160f" />
          </mesh>
        </group>
      ))}
    </group>
  );
};

export type CameraSpec = {
  position: [number, number, number];
  target: [number, number, number];
  fov?: number;
};

const CameraRig: React.FC<CameraSpec> = ({ position, target, fov = 40 }) => {
  const ref = React.useRef<THREE.PerspectiveCamera>(null);
  // Set before R3F advances the frame (that happens in an effect after render).
  React.useLayoutEffect(() => {
    ref.current?.lookAt(...target);
  });
  return <PerspectiveCamera ref={ref} makeDefault position={position} fov={fov} near={0.5} far={500} />;
};

/** Golden-afternoon sky behind a transparent 3D canvas, with fog and a warm low sun. */
/**
 * Renders the 3D frame only after React Three Fiber has committed this frame's
 * props. Without it, a frame could be captured with the previous frame's camera
 * and ship state, which made the picture jump back and forth (strobing).
 * Must be the last child of the canvas so its layout effect runs last.
 */
const CommitSync: React.FC<{ frame: number; onDone: (frame: number) => void }> = ({ frame, onDone }) => {
  const advance = useThree((s) => s.advance);
  React.useLayoutEffect(() => {
    advance(performance.now());
    onDone(frame);
  }, [frame, advance, onDone]);
  return null;
};

export const Scene3D: React.FC<{
  camera: CameraSpec;
  children: React.ReactNode;
  sky?: string;
  fog?: string;
  /** Lighting preset: golden afternoon or a dark studio for objects. */
  studio?: boolean;
}> = ({
  camera,
  children,
  sky = "linear-gradient(180deg, #5f7fa3 0%, #9fb2bd 38%, #e9c48a 62%, #f1cf92 100%)",
  fog = "#e2c799",
  studio = false,
}) => {
  const { width, height } = useVideoConfig();
  const frame = useCurrentFrame();
  const { delayRender, continueRender } = useDelayRender();
  const committed = React.useRef(-1);
  const handle = React.useRef<number | null>(null);
  React.useLayoutEffect(() => {
    if (committed.current === frame) return;
    const h = delayRender(`Waiting for the 3D scene to commit frame ${frame}`);
    handle.current = h;
    return () => {
      if (handle.current === h) {
        continueRender(h);
        handle.current = null;
      }
    };
  }, [frame, delayRender, continueRender]);
  const onDone = React.useCallback(
    (f: number) => {
      committed.current = f;
      if (handle.current !== null) {
        continueRender(handle.current);
        handle.current = null;
      }
    },
    [continueRender],
  );
  return (
    <AbsoluteFill style={{ background: sky }}>
      <ThreeCanvas
        width={width}
        height={height}
        gl={{ alpha: true, antialias: true, preserveDrawingBuffer: true }}
        onCreated={(state) => {
          state.gl.localClippingEnabled = true;
        }}
      >
        <CameraRig {...camera} />
        <fog attach="fog" args={[fog, studio ? 30 : 40, studio ? 80 : 190]} />
        <hemisphereLight args={["#ffe6b8", "#2b3a40", 0.9]} />
        <ambientLight intensity={0.35} />
        <directionalLight position={[-30, 22, 25]} intensity={2.4} color="#ffd59a" />
        {children}
        <CommitSync frame={frame} onDone={onDone} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

export const useT = () => useCurrentFrame() / 30;

/** Where a world point lands on the 1920×1080 frame for a given camera (for 2D labels). */
export const toScreen = (cam: CameraSpec, p: [number, number, number]): [number, number] => {
  const c = new THREE.PerspectiveCamera(cam.fov ?? 40, 1920 / 1080, 0.5, 500);
  c.position.set(...cam.position);
  c.lookAt(...cam.target);
  c.updateMatrixWorld();
  const v = new THREE.Vector3(...p).project(c);
  return [(v.x + 1) * 960, (1 - v.y) * 540];
};
