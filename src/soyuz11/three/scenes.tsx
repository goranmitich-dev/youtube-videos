import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { Scene3D, type CameraSpec } from "../../gimli/three/World";
import { Earth, SpaceCanvas, Stars } from "../../orbit/three/Space";
import { camAt, orbit } from "../../molasses/three/Waterfront";
import { colors } from "../theme";
import { Figure, Helicopter, Moon, Parachute, Rocket, Salyut, Soyuz, Steppe, type V3 } from "./Craft";

export { camAt, orbit };
export type { CameraSpec };

/** Earth below the scene: radius 66 (scaled from the orbit video's 10), top of the atmosphere ~8 m-units under the craft. */
export const EARTH_SCALE = 6.6;
export const EARTH_Y = -66 - 9;

/** Low Earth orbit backdrop: stars, the planet curving below, the sun from the upper left. */
export const OrbitScene: React.FC<{ camera: CameraSpec & { up?: V3 }; spin?: number; children?: React.ReactNode; earth?: boolean; sun?: V3 }> = ({ camera, spin = 0, children, earth = true, sun = [-0.6, 0.45, 0.65] }) => (
  <SpaceCanvas camera={{ far: 4000, ...camera }} sun={sun} bg={`radial-gradient(ellipse at 50% 40%, ${colors.spaceLight} 0%, ${colors.space} 75%)`}>
    <Stars />
    {earth ? (
      <group position={[0, EARTH_Y, 0]} scale={EARTH_SCALE} rotation={[-0.95, 0, 0.2]}>
        <Earth spin={spin} lights={0.6} sun={sun} />
      </group>
    ) : null}
    {children}
  </SpaceCanvas>
);

/** Soyuz flying nose-forward along +X (rotated from its nose-up build). */
export const SoyuzFlying: React.FC<React.ComponentProps<typeof Soyuz> & { position?: V3; yaw?: number; pitch?: number; roll?: number }> = ({ position = [0, 0, 0], yaw = 0, pitch = 0, roll = 0, ...p }) => (
  <group position={position} rotation={[roll, yaw, pitch]}>
    <group rotation={[0, 0, -Math.PI / 2]}>
      <Soyuz {...p} />
    </group>
  </group>
);

/** Salyut 1 lying along X, docking port toward -X. */
export const SalyutFlying: React.FC<React.ComponentProps<typeof Salyut> & { position?: V3; yaw?: number }> = ({ position = [0, 0, 0], yaw = 0, ...p }) => (
  <group position={position} rotation={[0, yaw, 0]}>
    <group rotation={[0, 0, Math.PI / 2]}>
      <Salyut {...p} />
    </group>
  </group>
);

const DAWN = {
  sky: "linear-gradient(180deg, #1d2a4a 0%, #3c4f78 32%, #b97a5c 64%, #f0b070 82%, #f4c98a 100%)",
  fog: "#c99a74",
  sun: { position: [-200, 30, -300] as V3, color: "#ffc58a", intensity: 2.0 },
};

/** The steppe at dawn (Kazakhstan, 04:16 local). */
export const SteppeScene: React.FC<{ camera: CameraSpec; children?: React.ReactNode; light?: number }> = ({ camera, children, light = 1 }) => (
  <Scene3D camera={{ far: 3000, ...camera }} sky={DAWN.sky} fog={DAWN.fog} fogRange={[120, 1400]} sun={{ ...DAWN.sun, intensity: DAWN.sun.intensity * light }}>
    <Steppe />
    {children}
  </Scene3D>
);

/** The descent module sitting on the steppe (heat shield down), with the parachute lying beside it. */
export const LandedCapsule: React.FC<{ position?: V3; chute?: boolean; dust?: number }> = ({ position = [0, 0, 0], chute = true }) => (
  <group position={position}>
    <group position={[0, 0.25, 0]} rotation={[0, 0.6, 0.12]}>
      <Soyuz descentOnly char={0.85} />
    </group>
    {chute ? (
      <group position={[7, 0, -3]}>
        <Parachute open={1} height={9} collapse={1} />
      </group>
    ) : null}
  </group>
);

export { Figure, Helicopter, Moon, Parachute, Rocket, Salyut, Soyuz };

// ---------- Preview compositions (for stills while building) ----------

const PreviewOrbit: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <OrbitScene camera={orbit([0, 0, 0], 16, 3, 0.4, 1.2, 120, f)}>
      <SoyuzFlying position={[-4, 0, 0]} />
      <SalyutFlying position={[10, 0, 0]} lights={1} />
    </OrbitScene>
  );
};
const PreviewSteppe: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <SteppeScene camera={camAt({ position: [-24, 4, 22], target: [0, 2, 0], fov: 40 }, { position: [-18, 3, 18], target: [0, 2, 0], fov: 40 }, 120, f)}>
      <LandedCapsule />
      <group position={[-60, 0, -80]}>
        <Helicopter rotor={f * 0.2} />
      </group>
      <Figure position={[-30, 0, -40]} />
    </SteppeScene>
  );
};

export const SoyuzPreviews: React.FC = () => (
  <>
    <Composition id="SoyPreviewOrbit" component={PreviewOrbit} durationInFrames={120} fps={30} width={1920} height={1080} />
    <Composition id="SoyPreviewSteppe" component={PreviewSteppe} durationInFrames={120} fps={30} width={1920} height={1080} />
  </>
);
