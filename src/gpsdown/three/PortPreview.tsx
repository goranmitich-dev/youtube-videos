import React from "react";
import { Composition, useCurrentFrame } from "remotion";
import { Port, PORT_CAMS } from "./Port";

/** Test stills of the container terminal (not in the video). */
const Wide: React.FC = () => <Port camera={PORT_CAMS.wide} t={useCurrentFrame() / 30} ticks={1} />;
const Top: React.FC = () => <Port camera={PORT_CAMS.top} t={useCurrentFrame() / 30} ticks={1} />;
const Day4: React.FC = () => <Port camera={PORT_CAMS.wide} t={useCurrentFrame() / 30} full={1} queue={5} ticks={0} cranes={["slow", "slow", "slow", "slow"]} />;
const Manual: React.FC = () => <Port camera={PORT_CAMS.yard} t={useCurrentFrame() / 30} ticks={0} clipboard={1} cranes={["stop", "slow", "stop", "slow"]} />;
const Quay: React.FC = () => <Port camera={PORT_CAMS.quay} t={useCurrentFrame() / 30} ticks={1} mood="dusk" />;

export const GpsPortPreviews: React.FC = () => (
  <>
    <Composition id="GpsPortPreview-wide" component={Wide} durationInFrames={120} fps={30} width={1920} height={1080} />
    <Composition id="GpsPortPreview-top" component={Top} durationInFrames={120} fps={30} width={1920} height={1080} />
    <Composition id="GpsPortPreview-day4" component={Day4} durationInFrames={120} fps={30} width={1920} height={1080} />
    <Composition id="GpsPortPreview-manual" component={Manual} durationInFrames={120} fps={30} width={1920} height={1080} />
    <Composition id="GpsPortPreview-quay" component={Quay} durationInFrames={120} fps={30} width={1920} height={1080} />
  </>
);
