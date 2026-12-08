import React from "react";
import { Composition } from "remotion";
import { AtriumShot } from "./AtriumScene";

/** Test stills of the atrium (not part of the video). */
const Wide: React.FC<{ mood: "evening" | "after" | "day" | "night" | "rebuilt" }> = ({ mood }) => (
  <AtriumShot
    d={90}
    mood={mood}
    dancers={mood === "evening" ? 60 : 0}
    onWalkways={mood === "evening" ? 30 : 0}
    band={mood === "evening"}
    rebuilt={mood === "rebuilt"}
    from={{ position: [18, 4, 15], target: [-6, 10, -6], fov: 55 }}
    to={{ position: [17, 4.5, 14], target: [-6, 10, -6], fov: 55 }}
  />
);

export const AtriumPreviews: React.FC = () => (
  <>
    {(["evening", "after", "day", "night", "rebuilt"] as const).map((m) => (
      <Composition key={m} id={`AtriumPreview-${m}`} component={() => <Wide mood={m} />} durationInFrames={90} fps={30} width={1920} height={1080} />
    ))}
  </>
);

import { AbsoluteFill } from "remotion";
import { Blueprint } from "../shots/common";
import { BoxBeam, CapacityBars, RodDiagram, Rope, ReviewStamp } from "../diagrams";
import { GridBackground } from "../../grid/ui";

const D: Record<string, React.FC> = {
  original: () => <Blueprint><RodDiagram mode="original" load4={1} load2={1} title="ORIGINAL" /></Blueprint>,
  asbuilt: () => <Blueprint><RodDiagram mode="asbuilt" load4={1} load2={1} double={1} title="AS BUILT" /></Blueprint>,
  beam: () => <Blueprint><BoxBeam tear={0.8} load={1} /></Blueprint>,
  rope: () => <GridBackground><Rope belt={1} meters={1} /></GridBackground>,
  rope0: () => <GridBackground><Rope belt={0} meters={1} /></GridBackground>,
  bars: () => <Blueprint><CapacityBars code={1} original={1} asBuilt={1} nightLoad={1} /></Blueprint>,
  stamp: () => <AbsoluteFill style={{ background: "#e8e2d0" }}><ReviewStamp at={0} /></AbsoluteFill>,
};
export const DiagramPreviews: React.FC = () => (
  <>
    {Object.entries(D).map(([k, C]) => (
      <Composition key={k} id={`DiagramPreview-${k}`} component={C} durationInFrames={30} fps={30} width={1920} height={1080} />
    ))}
  </>
);
