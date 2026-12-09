import React from "react";
import { Composition } from "remotion";
import { CAM, CHIP, CityShot, NAMED, linkBetween } from "./City";

const T1: React.FC = () => <CityShot d={150} from={CAM.high} mood="dusk" />;
const T2: React.FC = () => (
  <CityShot d={150} from={CAM.between(NAMED.bank, NAMED.store)} mood="night" link={(l) => ({ mode: l === linkBetween(NAMED.bank, NAMED.store) ? "white" : l.k % 2 ? "orange" : "off" })} chip={(b) => ({ color: b.i % 3 ? CHIP.orange : CHIP.cyan, glow: 1 })} />
);

export const AiPreviews: React.FC = () => (
  <>
    <Composition id="AiCityTest1" component={T1} durationInFrames={150} fps={30} width={1920} height={1080} />
    <Composition id="AiCityTest2" component={T2} durationInFrames={150} fps={30} width={1920} height={1080} />
  </>
);
