import React from "react";
import { AbsoluteFill, Composition } from "remotion";
import { BigText, ParchmentTag, Photo, Vignette } from "../vasa/Thumbnails";

/** Hyatt thumbnails: generated photo backgrounds (public/hyatt/thumbs/), text added here. 1920×1080, render at scale 2/3. */

type Ellipse = [number, number, number, number, number]; // cx, cy, rx, ry, rotation (deg)

const RedEllipse: React.FC<{ e: Ellipse }> = ({ e }) => (
  <svg width={1920} height={1080} style={{ position: "absolute" }}>
    <ellipse cx={e[0]} cy={e[1]} rx={e[2]} ry={e[3]} transform={`rotate(${e[4]} ${e[0]} ${e[1]})`} fill="none" stroke="#ff3b2f" strokeWidth={16} style={{ filter: "drop-shadow(0 4px 8px rgba(0,0,0,0.7))" }} />
  </svg>
);

/* 1. ONE CHANGE: the hanger rod and nut under a box beam; text in the empty left side */
export const HyattOneChange: React.FC = () => (
  <AbsoluteFill>
    <Photo src="hyatt/thumbs/nut.png" style={{ filter: "brightness(1.04) contrast(1.1)" }} />
    <Vignette strength={0.25} />
    <RedEllipse e={[1255, 672, 250, 150, -4]} />
    <BigText lines={["ONE", "CHANGE"]} underline={[1]} size={200} style={{ left: 56, top: 300 }} />
    <ParchmentTag text="1981" style={{ left: 64, top: 64, fontSize: 60 }} />
  </AbsoluteFill>
);

/* 2. A DEADLY SHORTCUT: designed connection (one rod) next to the built one (two rods) */
export const HyattDeadlyShortcut: React.FC = () => (
  <AbsoluteFill>
    <Photo src="hyatt/thumbs/blueprint.png" style={{ filter: "brightness(1.06) saturate(1.1)" }} />
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,0.45) 0%, rgba(0,0,0,0) 30%)" }} />
    <RedEllipse e={[1385, 350, 190, 290, 0]} />
    <ParchmentTag text="DESIGNED" style={{ left: 150, top: 560, fontSize: 54 }} />
    <ParchmentTag text="BUILT" style={{ left: 1560, top: 560, fontSize: 54, background: "#ff3b2f", color: "#fff" }} />
    <BigText lines={["A DEADLY SHORTCUT"]} underline={[0]} size={170} align="center" color="#ffffff" style={{ left: 0, right: 0, bottom: 60 }} />
  </AbsoluteFill>
);

/* 3. WHY IT FELL: the bright atrium, walkways on thin rods; text in the open glass roof */
export const HyattWhyItFell: React.FC = () => (
  <AbsoluteFill>
    <Photo src="hyatt/thumbs/atrium.png" style={{ filter: "brightness(1.02) contrast(1.08)" }} />
    <AbsoluteFill style={{ background: "linear-gradient(110deg, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 45%)" }} />
    <RedEllipse e={[1040, 285, 120, 170, 0]} />
    <BigText lines={["WHY IT", "FELL"]} underline={[1]} size={210} style={{ left: 56, top: 70 }} />
  </AbsoluteFill>
);

/* 4. FATAL FLAW: photoreal atrium, the upper walkway just letting go at one hanger; break circled */
export const HyattFatalFlaw: React.FC = () => (
  <AbsoluteFill>
    <Photo src="hyatt/thumbs/atrium-side-first-failure.png" style={{ filter: "brightness(1.03) contrast(1.08) saturate(1.08)" }} />
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,0.5) 0%, rgba(0,0,0,0) 30%)" }} />
    <RedEllipse e={[952, 440, 150, 200, 0]} />
    <BigText lines={["FATAL FLAW"]} underline={[0]} size={220} align="center" color="#ffffff" style={{ left: 0, right: 0, bottom: 50 }} />
  </AbsoluteFill>
);

/* 5. DEADLY DESIGN CHANGE (title #5): the intact atrium, a rod where it meets the upper walkway circled */
export const HyattDeadlyChange: React.FC = () => (
  <AbsoluteFill>
    <Photo src="hyatt/thumbs/atrium-side.png" style={{ filter: "brightness(1.03) contrast(1.08) saturate(1.08)" }} />
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,0.5) 0%, rgba(0,0,0,0) 30%)" }} />
    <RedEllipse e={[945, 370, 95, 130, 0]} />
    <BigText lines={["DEADLY DESIGN CHANGE"]} underline={[0]} size={140} align="center" color="#ffffff" style={{ left: 0, right: 0, bottom: 60 }} />
  </AbsoluteFill>
);

/* 6. DEADLY DESIGN CHANGE on the looking-up view (title #11): looking up at the stacked walkways; text in the skylight */
export const HyattDesignChangeUp: React.FC = () => (
  <AbsoluteFill>
    <Photo src="hyatt/thumbs/atrium-up.png" style={{ filter: "brightness(1.02) contrast(1.08) saturate(1.08)" }} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.45) 0%, rgba(0,0,0,0) 28%)" }} />
    <RedEllipse e={[720, 440, 95, 130, 0]} />
    <BigText lines={["DEADLY DESIGN CHANGE"]} underline={[0]} size={140} align="center" color="#ffffff" style={{ left: 0, right: 0, top: 36 }} />
  </AbsoluteFill>
);

export const HyattThumbnailCompositions: React.FC = () => (
  <>
    <Composition id="HyattOneChange" component={HyattOneChange} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="HyattDeadlyShortcut" component={HyattDeadlyShortcut} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="HyattFatalFlaw" component={HyattFatalFlaw} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="HyattDeadlyChange" component={HyattDeadlyChange} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="HyattDesignChangeUp" component={HyattDesignChangeUp} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="HyattWhyItFell" component={HyattWhyItFell} durationInFrames={1} fps={30} width={1920} height={1080} />
  </>
);
