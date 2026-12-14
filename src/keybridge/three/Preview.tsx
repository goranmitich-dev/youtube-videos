import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { BRIDGE, Dali, HarborScene, PoliceCar, Terminal, Tug, WorkTruck, camAt } from "./Harbor";

const Night: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <HarborScene mood="night" camera={camAt({ position: [-260, 40, -1500], target: [0, 50, 0], fov: 32 }, { position: [-240, 38, -1400], target: [0, 50, 0], fov: 32 }, 90, f)}>
      <Dali position={[-120, 0, -900]} lit={1} />
    </HarborScene>
  );
};
const Day: React.FC = () => (
  <HarborScene mood="day" camera={{ position: [-700, 260, -900], target: [0, 30, 0], fov: 40 }}>
    <Dali position={[-140, 0, -700]} />
    <Tug position={[-80, 0, -560]} heading={-Math.PI / 2} />
  </HarborScene>
);
const Pier: React.FC = () => (
  <HarborScene mood="day" camera={{ position: [-260, 30, -160], target: [-183, 15, 0], fov: 40 }} />
);
const Ship: React.FC = () => (
  <HarborScene mood="day" bridge={false} camera={{ position: [260, 60, 240], target: [0, 20, 0], fov: 40 }}>
    <Dali position={[0, 0, 0]} heading={0} />
  </HarborScene>
);
const Deck: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <HarborScene mood="night" camera={{ position: [-60, 80, -90], target: [0, 56, 0], fov: 40 }}>
      <PoliceCar x={-380} z={-4} heading={Math.PI / 2} frame={f} />
      {[-12, 4, 20].map((x, i) => (
        <WorkTruck key={x} x={x} z={i % 2 ? 4 : -4} frame={f} />
      ))}
    </HarborScene>
  );
};
const NewB: React.FC = () => <HarborScene mood="day" bridge="new" camera={{ position: [-900, 200, -1100], target: [0, 60, 0], fov: 40 }} />;
const Port: React.FC = () => (
  <HarborScene mood="day" bridge={false} camera={{ position: [-300, 120, 300], target: [0, 20, 0], fov: 40 }}>
    <Terminal />
    <Dali position={[0, 0, 40]} heading={0} />
  </HarborScene>
);

const P = { Night, Day, Pier, Ship, Deck, NewB, Port };
export const KbPreviews: React.FC = () => (
  <>
    {Object.entries(P).map(([k, C]) => (
      <Composition key={k} id={`KbPreview-${k}`} component={C} durationInFrames={90} fps={30} width={1920} height={1080} />
    ))}
  </>
);
export const BRIDGE_INFO = BRIDGE;
