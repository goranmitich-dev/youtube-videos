import React from "react";
import { AbsoluteFill, Composition, useCurrentFrame } from "remotion";
import { AirStreaks, AuroraRing, Cloud, CoronagraphSat, Earth, FieldLines, FlatSat, FlatStack, ll, MonitorSat, OrbitDots, SpaceCanvas, spinFor, Stars, Station, Sun } from "./Space";
import { HeavyHaul, Pickup, Town, Transformer, Yard } from "./Ground";

/** Test stills of the 3D scenes (not in the video). Frame number picks the view. */
const Views: React.FC = () => {
  const f = useCurrentFrame();
  const v = Math.floor(f / 10);
  const t = f / 30;
  switch (v) {
    case 0:
      return (
        <SpaceCanvas camera={{ position: [-9, 2, 34], target: [-7, 0, 0], fov: 40 }} sun={[0, 0, 1]} bg="#05070f">
          <Stars />
          <Sun flash={1} t={t} spin={0.1} />
        </SpaceCanvas>
      );
    case 1:
      return (
        <SpaceCanvas camera={{ position: [0, 4, 46], target: [6, 2, 0], fov: 40 }} sun={[0, 0, 1]} bg="#05070f">
          <Stars />
          <Sun flash={0.3} t={t} spin={-0.9} />
          <Cloud position={[13, 5, 4]} lookDir={[1, 0.3, 0.25]} scale={9} dir="undecided" spin={1} t={t} />
        </SpaceCanvas>
      );
    case 2:
      return (
        <SpaceCanvas camera={{ position: [0, 6, 34], target: [0, 0, 0], fov: 40 }} sun={[1, 0.15, 0.55]}>
          <Stars />
          <Earth spin={spinFor(-80)} sun={[1, 0.15, 0.55]}>
            <AuroraRing lat={62} t={t} />
          </Earth>
          <FieldLines />
        </SpaceCanvas>
      );
    case 3:
      return (
        <SpaceCanvas camera={{ position: [0, 14, 30], target: [0, 2, 0], fov: 40 }} sun={[-0.3, 0.1, -1]}>
          <Stars />
          <Earth spin={spinFor(-95)} sun={[-0.3, 0.1, -1]}>
            <AuroraRing lat={45} t={t} red={0.8} />
          </Earth>
          <OrbitDots t={t} climb={0.5} puff={1} />
        </SpaceCanvas>
      );
    case 4:
      return (
        <SpaceCanvas camera={{ position: [6, 4, 14], target: [0, 0, 0], fov: 40 }} sun={[0.4, 0.5, 1]} bg="#05070f">
          <Stars />
          <CoronagraphSat position={[-4, 2, 0]} rotation={[0.2, 0.6, 0]} />
          <CoronagraphSat position={[4, 2, 0]} rotation={[0.2, -0.6, 0]} worn={1} />
          <MonitorSat position={[-5, -3, 0]} rotation={[0.3, 0.5, 0.2]} hi={1} />
          <MonitorSat position={[-1, -3, 0]} rotation={[0.3, 0.9, 0.2]} variant={1} />
          <FlatSat position={[4, -3, 0]} rotation={[0.5, 0.4, 0]} />
          <AirStreaks o={1} t={t} position={[4, -3, 0]} />
        </SpaceCanvas>
      );
    case 5:
      return (
        <SpaceCanvas camera={{ position: [10, 6, 20], target: [0, 0, 0], fov: 40 }} sun={[0.4, 0.5, 1]} bg="#05070f">
          <Stars />
          <Station hi={1} rotation={[0.1, 0.5, 0]} position={[-4, 0, 0]} />
          <FlatStack position={[9, 0, 0]} rotation={[0.3, 0.4, 0.2]} scale={0.6} />
        </SpaceCanvas>
      );
    case 6:
      return <Town frame={f * 4} camera={{ position: [6, 3.2, 46], target: [0, 16, -40], fov: 46 }} lights={0.7} porch={1} aurora={1} />;
    case 7:
      return <Town frame={f} camera={{ position: [-14, 9, 52], target: [0, 8, -30], fov: 42 }} lights={0.3} glow={1} />;
    case 8:
      return <Town frame={f} mood="morning" camera={{ position: [6, 3.2, 40], target: [-6, 5, -20], fov: 42 }} lights={1} tv={1} tractor={1} />;
    case 9:
      return (
        <Yard camera={{ position: [22, 9, 26], target: [0, 3.4, 0], fov: 36 }}>
          <Transformer />
          <Pickup position={[2, 0, 7.5]} />
        </Yard>
      );
    case 10:
      return (
        <Yard pad={false} camera={{ position: [30, 12, 44], target: [4, 4, 0], fov: 36 }}>
          <HeavyHaul>
            <Transformer />
          </HeavyHaul>
          <HeavyHaul position={[-6, 0, 16]} len={12} axles={3}>
            <Transformer small />
          </HeavyHaul>
        </Yard>
      );
    case 11:
      return (
        <SpaceCanvas camera={{ position: [0, 3, 30], target: [0, 0, 0], fov: 40 }} sun={[-1, 0.1, 0.3]}>
          <Stars />
          <Earth spin={spinFor(-75)} sun={[-1, 0.1, 0.3]} />
          <FieldLines shake={1} t={t} />
          <Cloud position={[-26, 0, 6]} lookDir={[1, 0, -0.2]} scale={8} dir="south" t={t} />
          <mesh position={ll(-75, 40, 10.3)}>
            <sphereGeometry args={[0.2, 8, 8]} />
            <meshBasicMaterial color="#ff0000" />
          </mesh>
        </SpaceCanvas>
      );
    default:
      return <AbsoluteFill />;
  }
};

export const SolarPreviews: React.FC = () => <Composition id="SolarPreview3D" component={Views} durationInFrames={120} fps={30} width={1920} height={1080} />;
