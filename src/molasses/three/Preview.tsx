import React from "react";
import { Composition } from "remotion";
import { StreetLife, TANK, Wave, Waterfront } from "./Waterfront";

/** Test stills of the 3D scenes (not part of the video). */
const V: Record<string, React.FC> = {
  wide: () => (
    <Waterfront camera={{ position: [-70, 45, -80], target: [0, 6, 15], fov: 40 }} el={{ train: -20 }}>
      <StreetLife frame={0} />
    </Waterfront>
  ),
  street: () => (
    <Waterfront camera={{ position: [-45, 3, -9], target: [10, 7, 18], fov: 45 }}>
      <StreetLife frame={0} />
    </Waterfront>
  ),
  harbor: () => <Waterfront camera={{ position: [40, 25, 120], target: [0, 8, 20], fov: 40 }} tank={{ paint: 0 }} />,
  leaks: () => <Waterfront camera={{ position: [-20, 6, -4], target: [0, 7, TANK.z], fov: 40 }} tank={{ paint: 0, leaks: 1 }} />,
  cut: () => <Waterfront camera={{ position: [-50, 30, -30], target: [0, 7, TANK.z], fov: 40 }} tank={{ cutaway: 1, hoop: 1 }} />,
  burst: () => (
    <Waterfront camera={{ position: [-60, 30, -50], target: [0, 5, 15], fov: 42 }} tank={{ burst: 0.45 }} el={{ buckle: 0.6 }}>
      <Wave R={30} H={7.6} />
    </Waterfront>
  ),
  after: () => (
    <Waterfront camera={{ position: [-60, 30, -50], target: [0, 3, 15], fov: 42 }} tank={{ burst: 1 }} el={{ buckle: 1 }} firehouse={{ crush: 1 }} yard={{ flatten: 1 }} mood="gray">
      <Wave R={70} H={1.2} />
    </Waterfront>
  ),
  park: () => <Waterfront camera={{ position: [-50, 30, -40], target: [0, 2, 25], fov: 40 }} tank={false} el={false} park mood="summer" steamer={false} />,
};

export const MolassesPreviews: React.FC = () => (
  <>
    {Object.entries(V).map(([k, C]) => (
      <Composition key={k} id={`MolPreview-${k}`} component={C} durationInFrames={30} fps={30} width={1920} height={1080} />
    ))}
  </>
);
