import React from "react";
import { Composition } from "remotion";
import { TCAM, TrackShot } from "./Track";
import { RCAM, RegionShot } from "./Region";

const T1: React.FC = () => <TrackShot d={150} from={TCAM.rear} speed={30} cars={() => ({ A: { x: 1, brake: 1 }, B: { x: 0 }, C: { x: -1 } })} cables={{ lit: 1, draw: 1 }} />;
const T2: React.FC = () => <TrackShot d={150} from={TCAM.brakeA} speed={0} cars={() => ({ A: { brake: 1 } })} cables={{ lit: 0.5, draw: 1 }} gantry={{ x: 14, red: 3, go: 0 }} />;
const R1: React.FC = () => <RegionShot d={150} from={RCAM.wide} lineFlow={1} />;
const R2: React.FC = () => <RegionShot d={150} from={RCAM.wide} mood="night" dark={1} plants={[0, 0]} campus={{ A: { grid: 0, backup: 1 }, B: { grid: 0, backup: 1 }, C: { grid: 0, backup: 1 } }} />;
const R3: React.FC = () => <RegionShot d={150} from={RCAM.campus("A")} campus={{ A: { grow: 1.5 } }} lineFlow={1} />;
const R4: React.FC = () => <RegionShot d={150} from={RCAM.fault} fault={1} units={0.3} />;

export const RacePreviews: React.FC = () => (
  <>
    {[["RaceTrack1", T1], ["RaceTrack2", T2], ["RaceRegion1", R1], ["RaceRegion2", R2], ["RaceRegion3", R3], ["RaceRegion4", R4]].map(([id, C]) => (
      <Composition key={id as string} id={id as string} component={C as React.FC} durationInFrames={150} fps={30} width={1920} height={1080} />
    ))}
  </>
);
