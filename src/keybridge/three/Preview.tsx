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

// ---------- 2D kit sheet ----------
import { AbsoluteFill } from "remotion";
import { ALL, BridgeElevation, ForceArrow, FuelDiagram, HarborMap, HBars, MAP, MapPin, Navy, OneLine, PostMortem, ShipBow, ShipSide, ShipTop, TerminalBlock, TopDown, PoliceIcon, TruckIcon, CarIcon, tx, laneY, USBridges, WorkLights, Svg } from "../shots/kb";

const Kit: React.FC = () => {
  const f = useCurrentFrame();
  const panels: React.ReactNode[] = [
    <HarborMap key="m" bridge={1} tunnel1={1} tunnel2={1} tunnel2Dashed fort={1} channel={1}><MapPin at={MAP.berth} text="DALI" p={1} /></HarborMap>,
    <Navy key="e"><BridgeElevation spans={{ main: "dashed", ne: "dashed" }} swPier="dashed" /><Svg><ShipBow x={-150} /><ForceArrow len={300} label="> 4×" /></Svg></Navy>,
    <TopDown key="t"><CarIcon x={tx(-300)} y={laneY(0)} /><PoliceIcon x={tx(-440)} y={laneY(1)} frame={f} /><PoliceIcon x={tx(440)} y={laneY(2)} frame={f} />{[-40, 0, 40].map((x) => <TruckIcon key={x} x={tx(x)} y={laneY(x === 0 ? 1 : 2)} frame={f} mark={1} />)}<ShipTop bowY={640} /></TopDown>,
    <Navy key="o"><OneLine t1="off" t2="on" gens={ALL("on")} t2Ring={1} /></Navy>,
    <Navy key="fu"><FuelDiagram tags={1} flushTag="NO AUTO-RESTART" frame={f} /></Navy>,
    <Navy key="tb"><TerminalBlock gap={1} glow={1} pin={1} ruler={1} /></Navy>,
    <Navy key="th"><TerminalBlock thermal={1} /></Navy>,
    <Navy key="b"><HBars max={5} rows={[{ label: "PIER CAPACITY", value: 1, text: "1×" }, { label: "IMPACT FORCE", value: 4.4, color: "#c0392b", text: "> 4×" }]} /><Svg><ShipSide x={600} y={900} len={260} kind="1970s" label="1980" /><ShipSide x={1300} y={900} len={800} label="DALI" /></Svg></Navy>,
    <Navy key="pm"><PostMortem underline={1} fields={[{ label: "PROJECT", value: "KEY BRIDGE" }, { label: "ROOT CAUSE" }, { label: "CONTRIBUTING FACTORS", value: "1. THE BRIDGE" }, { label: "LESSONS" }]} /></Navy>,
    <Navy key="w"><WorkLights lit={[1, 1, 0.5, 0, 1, 1]} frame={f} /><USBridges p={0.4} dots={1} calc={1} /></Navy>,
  ];
  return (
    <AbsoluteFill style={{ background: "#000", flexDirection: "row", flexWrap: "wrap" }}>
      {panels.map((p, i) => (
        <div key={i} style={{ position: "absolute", left: (i % 4) * 480, top: Math.floor(i / 4) * 270, width: 1920, height: 1080, transform: "scale(0.25)", transformOrigin: "0 0", overflow: "hidden" }}>
          {p}
        </div>
      ))}
    </AbsoluteFill>
  );
};
export const KbKitPreview: React.FC = () => <Composition id="KbPreview-Kit" component={Kit} durationInFrames={30} fps={30} width={1920} height={1080} />;
