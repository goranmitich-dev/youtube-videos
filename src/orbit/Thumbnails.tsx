import React from "react";
import { AbsoluteFill, Composition } from "remotion";
import { BigText, Photo } from "../vasa/Thumbnails";

/** Orbit thumbnails: generated photo backgrounds (public/orbit/thumbs/), text added here. 1920×1080, render at scale 2/3. */

type Ellipse = [number, number, number, number, number]; // cx, cy, rx, ry, rotation (deg)

const RedEllipse: React.FC<{ e: Ellipse }> = ({ e }) => (
  <svg width={1920} height={1080} style={{ position: "absolute" }}>
    <ellipse cx={e[0]} cy={e[1]} rx={e[2]} ry={e[3]} transform={`rotate(${e[4]} ${e[0]} ${e[1]})`} fill="none" stroke="#ff3b2f" strokeWidth={16} style={{ filter: "drop-shadow(0 4px 8px rgba(0,0,0,0.7))" }} />
  </svg>
);

/* Title 1: SKY GOES DARK on the first domino: the nearest satellite shattering into the line behind it. */
export const OrbitSkyGoesDark: React.FC = () => (
  <AbsoluteFill>
    <Photo src="orbit/thumbs/first-domino.png" style={{ filter: "brightness(1.04) contrast(1.06) saturate(1.06)" }} />
    <RedEllipse e={[1650, 470, 230, 300, 12]} />
    <BigText lines={["SKY GOES", "DARK"]} underline={[1]} size={165} color="#ffffff" style={{ left: 56, top: 34 }} />
  </AbsoluteFill>
);

/* Title 2: IT STARTS HERE on the intercept: the interceptor a split second from the satellite; its tip circled. */
export const OrbitItStartsHere: React.FC = () => (
  <AbsoluteFill>
    <Photo src="orbit/thumbs/intercept.png" style={{ filter: "brightness(1.04) contrast(1.06) saturate(1.06)" }} />
    <RedEllipse e={[1168, 222, 95, 95, 0]} />
    <BigText lines={["IT STARTS", "HERE"]} underline={[1]} size={160} color="#ffffff" style={{ left: 56, top: 34 }} />
  </AbsoluteFill>
);

/* Title 3: CHAIN REACTION on the debris ring around the bright Earth; the densest band circled. */
export const OrbitChainReaction: React.FC = () => (
  <AbsoluteFill>
    <Photo src="orbit/thumbs/debris-ring.png" style={{ filter: "brightness(1.05) contrast(1.06) saturate(1.06)" }} />
    <RedEllipse e={[1060, 640, 260, 130, -22]} />
    <BigText lines={["CHAIN", "REACTION"]} underline={[1]} size={150} color="#ffffff" style={{ left: 50, top: 40 }} />
  </AbsoluteFill>
);

export const OrbitThumbnailCompositions: React.FC = () => (
  <>
    <Composition id="OrbitSkyGoesDark" component={OrbitSkyGoesDark} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="OrbitItStartsHere" component={OrbitItStartsHere} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="OrbitChainReaction" component={OrbitChainReaction} durationInFrames={1} fps={30} width={1920} height={1080} />
  </>
);
