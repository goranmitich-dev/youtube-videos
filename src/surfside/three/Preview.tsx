import React from "react";
import { Composition } from "remotion";
import { BeachScene, CRACK_PLANTER, GATE } from "./Beach";

/** Test stills of the 3D scenes (not part of the video). */
const V: Record<string, React.FC> = {
  dawn: () => <BeachScene mood="dawn" camera={{ position: [260, 40, 160], target: [0, 18, 10], fov: 38 }} />,
  day: () => <BeachScene camera={{ position: [150, 70, 170], target: [0, 15, 15], fov: 40 }} />,
  xray: () => <BeachScene camera={{ position: [120, 50, 140], target: [0, 18, 0], fov: 40 }} tower={{ facade: 0 }} deck={false} />,
  deckCut: () => <BeachScene camera={{ position: [30, 16, 85], target: [-5, -1.5, 28], fov: 40 }} deck={{ deck: 0.25, glow: 0.8 }} />,
  under: () => <BeachScene camera={{ position: [-3, -1.6, 40], target: [-5, -0.5, 30], fov: 50 }} deck={{ deck: 1 }} />,
  planter: () => <BeachScene camera={{ position: [CRACK_PLANTER[0] + 6, 4, CRACK_PLANTER[2] + 14], target: CRACK_PLANTER, fov: 40 }} deck={{ crack: 1 }} />,
  gate: () => <BeachScene camera={{ position: [GATE[0] - 9, 3, GATE[2] + 6], target: GATE, fov: 40 }} />,
  build: () => <BeachScene camera={{ position: [150, 50, 170], target: [0, 15, 15], fov: 40 }} tower={{ built: 6.5 }} deck={{ planters: 0 }} />,
};

export const SurfPreviews: React.FC = () => (
  <>
    {Object.entries(V).map(([k, C]) => (
      <Composition key={k} id={`SurfPreview-${k}`} component={C} durationInFrames={30} fps={30} width={1920} height={1080} />
    ))}
  </>
);
