import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { Basement, DrillRig, FloorInterior, Fix, Foundation, GroundCutaway, Sensors, SurveyLevel, TransitDig, Worker } from "./Ground";
import { CAM, MidRise, MillenniumScene, NeighborTower, Tower, camAt } from "./Tower";

const Dusk: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <MillenniumScene mood="dusk" camera={camAt(CAM.streetDusk, CAM.streetDuskEnd, 90, f)}>
      <Tower />
      <MidRise />
    </MillenniumScene>
  );
};
const Crown: React.FC = () => (
  <MillenniumScene mood="dusk" camera={CAM.riseEnd}>
    <Tower />
    <MidRise />
  </MillenniumScene>
);
const Tilt: React.FC = () => (
  <MillenniumScene mood="day" camera={CAM.tiltWide}>
    <Tower tilt={4} sink={6} />
    <MidRise />
  </MillenniumScene>
);
const Cutaway: React.FC = () => (
  <MillenniumScene mood="dusk" camera={CAM.cutawayFull} cut={{ face: "south", at: 0 }}>
    <GroundCutaway ruler={1} clayGlow={0.6} />
    <Foundation friction={1} bulb={1} />
    <Tower />
    <MidRise />
  </MillenniumScene>
);
const Layers: React.FC = () => (
  <MillenniumScene mood="underground" camera={CAM.cutawaySoil} cut={{ face: "south", at: 0 }}>
    <GroundCutaway ruler={1} layers={{ fill: 1, bayMud: 1, sand: 0.6, clay: 0, rock: 0 }} />
    <Tower />
  </MillenniumScene>
);
const Tips: React.FC = () => (
  <MillenniumScene mood="underground" camera={CAM.pileTips} cut={{ face: "south", at: 0 }}>
    <GroundCutaway />
    <Foundation tips={1} />
  </MillenniumScene>
);
const Fixed: React.FC = () => (
  <MillenniumScene mood="day" camera={CAM.fixCorner} cut={{ face: "north", at: -74 }}>
    <GroundCutaway opacity={1} />
    <Foundation />
    <Fix plan={18} jacks={1} load={{ mission: 1, fremont: 0.5 }} />
    <Tower />
    <MidRise />
  </MillenniumScene>
);
const FixPlan: React.FC = () => (
  <MillenniumScene mood="day" camera={CAM.topDown} streetProps={{ context: false }}>
    <Foundation heat={1} />
    <Fix plan={52} trim={0.5} markers={1} />
  </MillenniumScene>
);
const Dig: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <MillenniumScene mood="day" pit camera={CAM.digAerial}>
      <TransitDig wall={1} dig={1} pumps={1} timber={1} frame={f} />
      <DrillRig position={[330, 0, 70]} frame={f} />
      <Tower />
      <MidRise />
    </MillenniumScene>
  );
};
const DigCut: React.FC = () => (
  <MillenniumScene mood="day" pit camera={{ position: [140, -40, 1500], target: [140, -90, 0], fov: 40 }} cut={{ face: "south", at: 95 }}>
    <GroundCutaway ruler={1} rulerX={-200} />
    <TransitDig wall={0.7} />
    <Foundation />
    <Tower />
    <MidRise />
    <NeighborTower x={700} z={-300} h={560} pileTo={240} />
  </MillenniumScene>
);
const Props: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <MillenniumScene mood="day" streets={false} camera={{ position: [70, 28, 90], target: [20, 5, 10], fov: 40 }}>
      <Basement count={60} />
      <SurveyLevel position={[28, 0, 22]} heading={0} laser={30} />
      <Worker position={[22, 0, 26]} heading={0.6} />
      <DrillRig position={[55, 0, -10]} frame={f} />
    </MillenniumScene>
  );
};
const Model: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <MillenniumScene mood="night" streets={false} camera={{ position: [-700, 320, 900], target: [0, 300, 0], fov: 40 }}>
      <Tower wire tilt={3} sway={12 * Math.sin(f * 0.3)} />
      <group position={[300, 0, 0]}>
        <Tower opacity={0.3} lit={0}>
          <Sensors frame={f} />
        </Tower>
      </group>
    </MillenniumScene>
  );
};
const Room: React.FC = () => (
  <MillenniumScene mood="day" streets={false} camera={{ position: [-5, 26, 88], target: [-26, 3, 24], fov: 40 }}>
    <FloorInterior />
  </MillenniumScene>
);
const Build: React.FC = () => (
  <MillenniumScene mood="day" streetProps={{ clearRadius: 700 }} camera={{ position: [-1000, 520, 1000], target: [0, 220, 0], fov: 38 }}>
    <Tower floors={31.5} />
    <MidRise />
  </MillenniumScene>
);
const TwoChoices: React.FC = () => (
  <MillenniumScene mood="underground" streets={false} camera={{ position: [0, -40, 1300], target: [0, -60, 0], fov: 40 }} cut={{ face: "south", at: 0 }}>
    <GroundCutaway clayGlow={0.5} />
    <NeighborTower x={-200} z={-30} w={80} d={80} h={380} opacity={0.5} pileTo={235} />
    <NeighborTower x={200} z={-30} w={80} d={80} h={380} opacity={0.5} pileTo={85} friction={1} />
  </MillenniumScene>
);

const P = { Dusk, Crown, Tilt, Cutaway, Layers, Tips, Fixed, FixPlan, Dig, DigCut, Props, Model, Room, Build, TwoChoices };
export const MtPreviews: React.FC = () => (
  <>
    {Object.entries(P).map(([k, C]) => (
      <Composition key={k} id={`MtPreview-${k}`} component={C} durationInFrames={90} fps={30} width={1920} height={1080} />
    ))}
  </>
);
