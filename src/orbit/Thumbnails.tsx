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

/* Title 1: SKY GOES DARK on two satellites colliding over the bright Earth; the impact circled. */
export const OrbitSkyGoesDark: React.FC = () => (
  <AbsoluteFill>
    <Photo src="orbit/thumbs/collision.png" style={{ filter: "brightness(1.04) contrast(1.06) saturate(1.06)" }} />
    <RedEllipse e={[1312, 380, 230, 175, 0]} />
    <BigText lines={["SKY", "GOES", "DARK"]} underline={[2]} size={140} color="#ffffff" style={{ left: 50, top: 24 }} />
  </AbsoluteFill>
);

/* Title 2: IT STARTS HERE: a missile climbing at the satellite, just before they meet; the missile circled. */
export const OrbitItStartsHere: React.FC = () => (
  <AbsoluteFill>
    <Photo src="orbit/thumbs/missile.png" style={{ filter: "brightness(1.04) contrast(1.06) saturate(1.06)" }} />
    <RedEllipse e={[1150, 405, 300, 120, -55]} />
    <BigText lines={["IT STARTS", "HERE"]} underline={[1]} size={140} color="#ffffff" style={{ left: 50, top: 24 }} />
  </AbsoluteFill>
);

/* Title 3: CHAIN REACTION: the debris ring sweeping past the camera, wrecks filling the foreground; the nearest wreck circled. */
export const OrbitChainReaction: React.FC = () => (
  <AbsoluteFill>
    <Photo src="orbit/thumbs/debris-ring2.png" style={{ filter: "brightness(1.05) contrast(1.06) saturate(1.06)" }} />
    <RedEllipse e={[320, 830, 245, 170, -20]} />
    <BigText lines={["CHAIN", "REACTION"]} underline={[1]} size={130} color="#ffffff" style={{ left: 50, top: 24 }} />
  </AbsoluteFill>
);

export const OrbitThumbnailCompositions: React.FC = () => (
  <>
    <Composition id="OrbitSkyGoesDark" component={OrbitSkyGoesDark} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="OrbitItStartsHere" component={OrbitItStartsHere} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="OrbitChainReaction" component={OrbitChainReaction} durationInFrames={1} fps={30} width={1920} height={1080} />
  </>
);
