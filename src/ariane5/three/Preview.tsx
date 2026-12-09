import React from "react";
import { Composition } from "remotion";
import { Scene3D } from "../../gimli/three/World";
import { A5_HEIGHT, Ariane4, Ariane5, blastPuffs, flight, FlyingA5, Fragments, KourouScene, moodOf, Puffs, Swamp, trailPuffs } from "./Kourou";

/** Test stills of the 3D scenes (not part of the video). */
const V: Record<string, React.FC> = {
  pad: () => (
    <KourouScene mood="dawn" camera={{ position: [180, 60, 220], target: [0, 30, 0], fov: 40 }}>
      <group position={[0, 4, 0]}>
        <Ariane5 />
      </group>
    </KourouScene>
  ),
  liftoff: () => (
    <KourouScene camera={{ position: [90, 12, 120], target: [0, 40, 0], fov: 45 }}>
      <FlyingA5 t={3} main={1} boosters={1} />
      <Puffs puffs={trailPuffs(3)} />
    </KourouScene>
  ),
  climb: () => {
    const { p } = flight(20);
    return (
      <KourouScene camera={{ position: [p[0] + 140, p[1] - 40, 160], target: [p[0], p[1] + 20, 0], fov: 40 }}>
        <FlyingA5 t={20} main={1} boosters={1} />
        <Puffs puffs={trailPuffs(20)} />
      </KourouScene>
    );
  },
  wide: () => {
    const { p } = flight(30);
    return (
      <KourouScene camera={{ position: [2200, 90, 2600], target: [p[0], p[1] * 0.45, 0], fov: 40 }}>
        <FlyingA5 t={30} main={1} boosters={1} />
        <Puffs puffs={trailPuffs(30)} />
      </KourouScene>
    );
  },
  breakup: () => {
    const { p } = flight(32);
    const c: [number, number, number] = [p[0], p[1] + 25, p[2]];
    return (
      <KourouScene camera={{ position: [p[0] + 260, p[1] - 60, 300], target: c, fov: 40 }}>
        <FlyingA5 t={32} extraPitch={0.9} main={0.6} boosters={0.4} breakup={0.5} />
        <Puffs puffs={[...trailPuffs(32), ...blastPuffs(c, 0.8)]} />
        <Fragments center={c} k={0.8} />
      </KourouScene>
    );
  },
  compare: () => (
    <KourouScene mood="morning" pad={false} camera={{ position: [0, 30, 120], target: [0, 28, 0], fov: 40 }}>
      <group position={[-14, 0, 0]}>
        <Ariane4 />
      </group>
      <group position={[14, 3.5, 0]}>
        <Ariane5 />
      </group>
    </KourouScene>
  ),
  fairing: () => (
    <Scene3D studio camera={{ position: [10, A5_HEIGHT - 8, 22], target: [0, A5_HEIGHT - 10, 0], fov: 40 }} sky="radial-gradient(ellipse at 50% 40%, #1a2850 0%, #070b18 75%)" fog="#070b18" fogRange={[60, 200]}>
      <Ariane5 cutaway />
    </Scene3D>
  ),
  swamp: () => (
    <Scene3D camera={{ position: [40, 18, 60], target: [0, 0, -10], fov: 45 }} sky={moodOf("cloudy").sky} fog={moodOf("cloudy").fog} fogRange={[80, 420]}>
      <Swamp />
    </Scene3D>
  ),
};

export const A5Previews: React.FC = () => (
  <>
    {Object.entries(V).map(([k, C]) => (
      <Composition key={k} id={`A5Preview-${k}`} component={C} durationInFrames={30} fps={30} width={1920} height={1080} />
    ))}
  </>
);
