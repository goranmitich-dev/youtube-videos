import React from "react";
import { AbsoluteFill, Composition } from "remotion";
import { BigText, Photo } from "../vasa/Thumbnails";

/** AI video thumbnails: generated photo backgrounds (public/aiteam/thumbs/), text added here. 1920×1080, render at scale 2/3. */

type Ellipse = [number, number, number, number, number]; // cx, cy, rx, ry, rotation (deg)

const RedEllipse: React.FC<{ e: Ellipse }> = ({ e }) => (
  <svg width={1920} height={1080} style={{ position: "absolute" }}>
    <ellipse cx={e[0]} cy={e[1]} rx={e[2]} ry={e[3]} transform={`rotate(${e[4]} ${e[0]} ${e[1]})`} fill="none" stroke="#ff3b2f" strokeWidth={16} style={{ filter: "drop-shadow(0 4px 8px rgba(0,0,0,0.7))" }} />
  </svg>
);

/* Draft: ALREADY STARTED on three AI chips secretly linked over a city; the link circled. */
export const AiAlreadyStarted: React.FC = () => (
  <AbsoluteFill>
    <Photo src="aiteam/thumbs/chips-linked.png" style={{ filter: "brightness(1.04) contrast(1.06) saturate(1.06)" }} />
    <RedEllipse e={[1470, 327, 150, 115, 0]} />
    <BigText lines={["ALREADY", "STARTED"]} underline={[1]} size={175} color="#ffffff" style={{ left: 50, top: 40 }} />
  </AbsoluteFill>
);

export const AiThumbnailCompositions: React.FC = () => (
  <>
    <Composition id="AiAlreadyStarted" component={AiAlreadyStarted} durationInFrames={1} fps={30} width={1920} height={1080} />
  </>
);
