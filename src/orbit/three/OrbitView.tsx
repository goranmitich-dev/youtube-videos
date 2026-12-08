import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import type { CameraSpec } from "../../gimli/three/World";
import { camAt } from "../../hyatt/three/AtriumScene";
import { Earth, Haze, Satellites, SatsProps, SpaceCanvas, Stars, V3 } from "./Space";

export type ViewProps = {
  d: number;
  from: CameraSpec;
  to?: CameraSpec;
  /** Start time for the satellites, in seconds (continuity across shots). */
  t0?: number;
  /** Frame offset (to continue a camera move from the previous shot). */
  f0?: number;
  spin0?: number;
  sats?: Omit<SatsProps, "t"> | false;
  haze?: number;
  lights?: number;
  sun?: V3;
  children?: (t: number, cam: CameraSpec, f: number) => React.ReactNode;
};

/** Earth, stars and satellites with a smooth camera move; extra 3D children get the time and camera. */
export const OrbitView: React.FC<ViewProps> = ({ d, from, to = from, t0 = 0, f0 = 0, spin0 = 0, sats = {}, haze = 0, lights = 1, sun, children }) => {
  const f = useCurrentFrame() + f0;
  const cam = { ...camAt(from, to, d, f), far: 4000 };
  const t = t0 + f / 30;
  return (
    <SpaceCanvas camera={cam} sun={sun}>
      <Stars />
      <Earth spin={spin0 + t * 0.01} lights={lights} sun={sun} />
      {sats ? <Satellites t={t} {...sats} /> : null}
      {haze > 0 ? <Haze t={t} amount={haze} /> : null}
      {children?.(t, cam, f)}
    </SpaceCanvas>
  );
};

const Test1: React.FC = () => <OrbitView d={150} from={{ position: [0, 8, 42], target: [0, 0, 0], fov: 40 }} to={{ position: [6, 7, 38], target: [0, 0, 0], fov: 40 }} />;
const Test2: React.FC = () => <OrbitView d={150} from={{ position: [26, 6, -20], target: [0, 0, 0], fov: 45 }} sats={{ dead: 0.2 }} haze={0.6} />;

export const OrbitPreviews: React.FC = () => (
  <>
    <Composition id="OrbitTest1" component={Test1} durationInFrames={150} fps={30} width={1920} height={1080} />
    <Composition id="OrbitTest2" component={Test2} durationInFrames={150} fps={30} width={1920} height={1080} />
  </>
);
