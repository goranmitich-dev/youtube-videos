import React from "react";
import { Composition } from "remotion";
import { FIREHOUSE, MANHOLE, TANK, WaterfrontScene } from "./Waterfront";

/** Test stills of the 3D scenes (not part of the video). */
const V: Record<string, React.FC> = {
  wide: () => <WaterfrontScene camera={{ position: [-60, 55, 120], target: [30, 5, 0], fov: 40 }} />,
  street: () => <WaterfrontScene camera={{ position: [6, 2.2, 70], target: [14, 6, 0], fov: 50 }} />,
  harbor: () => <WaterfrontScene camera={{ position: [160, 30, 60], target: [40, 8, -10], fov: 40 }} />,
  build: () => <WaterfrontScene camera={{ position: [-20, 30, 70], target: [40, 6, 0], fov: 40 }} tank={{ built: 0.55 }} />,
  streaks: () => <WaterfrontScene camera={{ position: [TANK.x - 22, 4, 26], target: [TANK.x, 6, 0], fov: 45 }} tank={{ streaks: 1 }} />,
  paint: () => <WaterfrontScene camera={{ position: [TANK.x - 22, 4, 26], target: [TANK.x, 7, 0], fov: 40 }} tank={{ streaks: 1, paint: 0.6 }} />,
  manhole: () => <WaterfrontScene camera={{ position: [MANHOLE[0] - 10, 3, MANHOLE[2] + 4], target: MANHOLE, fov: 40 }} tank={{ bottomRing: 1 }} />,
  fire: () => <WaterfrontScene camera={{ position: [FIREHOUSE[0] - 4, 3, FIREHOUSE[2] + 40], target: [FIREHOUSE[0], 5, FIREHOUSE[2]], fov: 40 }} />,
};

export const MolPreviews: React.FC = () => (
  <>
    {Object.entries(V).map(([k, C]) => (
      <Composition key={k} id={`MolAltPreview-${k}`} component={C} durationInFrames={30} fps={30} width={1920} height={1080} />
    ))}
  </>
);
