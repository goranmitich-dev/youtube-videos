import { PerspectiveCamera } from "@react-three/drei";
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import React from "react";
import { AbsoluteFill, useCurrentFrame, useDelayRender, useVideoConfig } from "remotion";
import * as THREE from "three";

export type CameraSpec = {
  position: [number, number, number];
  target: [number, number, number];
  fov?: number;
  /** Far clip plane (default 2000; raise it for wide aerial views). */
  far?: number;
};

const CameraRig: React.FC<CameraSpec> = ({ position, target, fov = 40, far = 2000 }) => {
  const ref = React.useRef<THREE.PerspectiveCamera>(null);
  // Set before R3F advances the frame (that happens in an effect after render).
  React.useLayoutEffect(() => {
    ref.current?.lookAt(...target);
  });
  return <PerspectiveCamera ref={ref} makeDefault position={position} fov={fov} near={far > 2000 ? 1 : 0.3} far={far} />;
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

/**
 * The pixel size the 3D canvas draws at. Defaults to the composition's size; set it when a 1920×1080
 * scene is shown inside a composition of another shape (e.g. a vertical Short), or the canvas draws
 * at the wrong size and part of the frame stays empty.
 */
export const CanvasSize = React.createContext<{ width: number; height: number } | null>(null);

export const Scene3D: React.FC<{
  camera: CameraSpec;
  children: React.ReactNode;
  sky?: string;
  fog?: string;
  /** Lighting preset: golden afternoon or a dark studio for objects. */
  studio?: boolean;
  /** Fog distances [near, far]. */
  fogRange?: [number, number];
  /** Sun direction and color. */
  sun?: { position: [number, number, number]; color: string; intensity: number };
  /** Logarithmic depth buffer: for huge scenes with flat layers close together (no z-fighting). */
  logDepth?: boolean;
  /** Render at 2× and scale down (supersampling): steadies thin, distant detail. Slower. */
  supersample?: boolean;
}> = ({
  camera,
  children,
  sky = "linear-gradient(180deg, #5f7fa3 0%, #9fb2bd 38%, #e9c48a 62%, #f1cf92 100%)",
  fog = "#e2c799",
  studio = false,
  fogRange,
  sun = { position: [-30, 22, 25], color: "#ffd59a", intensity: 2.4 },
  logDepth = false,
  supersample = false,
}) => {
  const video = useVideoConfig();
  const size = React.useContext(CanvasSize);
  const width = size?.width ?? video.width;
  const height = size?.height ?? video.height;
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
        dpr={supersample ? 2 : 1}
        gl={{ alpha: true, antialias: true, preserveDrawingBuffer: true, logarithmicDepthBuffer: logDepth }}
        onCreated={(state) => {
          state.gl.localClippingEnabled = true;
        }}
      >
        <CameraRig {...camera} />
        <fog attach="fog" args={[fog, fogRange?.[0] ?? (studio ? 30 : 40), fogRange?.[1] ?? (studio ? 80 : 190)]} />
        <hemisphereLight args={["#ffe6b8", "#2b3a40", 0.9]} />
        <ambientLight intensity={0.35} />
        <directionalLight position={sun.position} intensity={sun.intensity} color={sun.color} />
        {children}
        <CommitSync frame={frame} onDone={onDone} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

export const useT = () => useCurrentFrame() / 30;

/** Where a world point lands on the 1920×1080 frame for a given camera (for 2D labels). */
export const toScreen = (cam: CameraSpec, p: [number, number, number]): [number, number] => {
  const c = new THREE.PerspectiveCamera(cam.fov ?? 40, 1920 / 1080, 0.3, 2000);
  c.position.set(...cam.position);
  c.lookAt(...cam.target);
  c.updateMatrixWorld();
  const v = new THREE.Vector3(...p).project(c);
  return [(v.x + 1) * 960, (1 - v.y) * 540];
};
