import React from "react";
import { AbsoluteFill, Composition } from "remotion";
import { BigText, ParchmentTag, Photo, Vignette } from "../vasa/Thumbnails";

/** Power-grid thumbnails: generated photo backgrounds (public/grid/thumbs/), text added here. 1920×1080, render at scale 2/3. */

type Ellipse = [number, number, number, number, number]; // cx, cy, rx, ry, rotation (deg)

const RedEllipse: React.FC<{ e: Ellipse }> = ({ e }) => (
  <svg width={1920} height={1080} style={{ position: "absolute" }}>
    <ellipse cx={e[0]} cy={e[1]} rx={e[2]} ry={e[3]} transform={`rotate(${e[4]} ${e[0]} ${e[1]})`} fill="none" stroke="#ff3b2f" strokeWidth={14} style={{ filter: "drop-shadow(0 4px 8px rgba(0,0,0,0.7))" }} />
  </svg>
);

const RED_TAG: React.CSSProperties = { background: "#ff3b2f", color: "#ffffff" };

/* 1. HALF THE CITY DARK: lit skyline on the left, blacked out on the right */
export const GridLightsOut: React.FC = () => (
  <AbsoluteFill>
    <Photo src="grid/thumbs/city.png" style={{ filter: "brightness(1.12) contrast(1.06) saturate(1.1)" }} />
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0) 32%)" }} />
    <Vignette strength={0.3} />
    <ParchmentTag text="3:04 A.M." style={{ right: 50, top: 50, fontSize: 64, ...RED_TAG }} />
    <ParchmentTag text="−25°F" style={{ left: 50, top: 50, fontSize: 64 }} />
    <BigText lines={["LIGHTS OUT"]} underline={[0]} size={230} stretch={1.2} align="center" style={{ left: 0, right: 0, bottom: 44 }} />
  </AbsoluteFill>
);

/* 2. NO POWER: the dark, frozen street under the moon; text in the empty sky */
export const GridNoPower: React.FC = () => (
  <AbsoluteFill>
    <Photo src="grid/thumbs/street.png" style={{ filter: "brightness(1.2) contrast(1.05) saturate(1.1)" }} />
    <Vignette strength={0.3} />
    <ParchmentTag text="COLDEST NIGHT" style={{ left: 60, top: 300, fontSize: 56 }} />
    <BigText lines={["NO POWER."]} underline={[0]} size={200} align="left" style={{ left: 120, top: 50, whiteSpace: "nowrap" }} />
  </AbsoluteFill>
);

/* 3. IT STARTS HERE: the iced line arcing into a tree; red ellipse on the arc */
export const GridItStarts: React.FC<{ circle?: Ellipse }> = ({ circle = [650, 410, 190, 140, -10] }) => (
  <AbsoluteFill>
    <Photo src="grid/thumbs/arc.png" style={{ filter: "brightness(1.15) contrast(1.05)" }} />
    <Vignette strength={0.3} />
    <RedEllipse e={circle} />
    <ParchmentTag text="3:04 A.M." style={{ right: 60, bottom: 60, fontSize: 64, ...RED_TAG }} />
    <BigText lines={["IT STARTS", "HERE"]} underline={[1]} size={180} align="center" style={{ right: 20, top: 440, width: 1120, whiteSpace: "nowrap" }} />
  </AbsoluteFill>
);

export const GridThumbnailCompositions: React.FC = () => (
  <>
    <Composition id="GridLightsOut" component={GridLightsOut} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="GridNoPower" component={GridNoPower} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="GridItStarts" component={GridItStarts} durationInFrames={1} fps={30} width={1920} height={1080} />
  </>
);
