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

/* Title 1: THE FIRST DOMINO on two satellites colliding over the bright Earth; the impact circled. */
export const OrbitFirstDomino: React.FC = () => (
  <AbsoluteFill>
    <Photo src="orbit/thumbs/collision.png" style={{ filter: "brightness(1.04) contrast(1.06) saturate(1.06)" }} />
    <RedEllipse e={[1312, 380, 230, 175, 0]} />
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,0.45) 0%, rgba(0,0,0,0) 30%)" }} />
    <BigText lines={["THE FIRST DOMINO"]} underline={[0]} size={190} align="center" color="#ffffff" style={{ left: 0, right: 0, bottom: 44 }} />
  </AbsoluteFill>
);

/* Title 2: IT STARTS HERE: a missile climbing at the satellite, just before they meet; the missile circled. */
export const OrbitItStartsHere: React.FC = () => (
  <AbsoluteFill>
    <Photo src="orbit/thumbs/missile.png" style={{ filter: "brightness(1.04) contrast(1.06) saturate(1.06)" }} />
    <RedEllipse e={[1150, 405, 300, 120, -55]} />
    <BigText lines={["IT", "STARTS", "HERE"]} underline={[2]} size={190} color="#ffffff" style={{ left: 50, top: 10 }} />
  </AbsoluteFill>
);

/* Title 3: CHAIN REACTION: the debris ring around the bright Earth; the densest band circled; text fills the empty bottom left. */
export const OrbitChainReaction: React.FC = () => (
  <AbsoluteFill>
    <Photo src="orbit/thumbs/debris-ring.png" style={{ filter: "brightness(1.05) contrast(1.06) saturate(1.06)" }} />
    <RedEllipse e={[1120, 615, 250, 125, -22]} />
    <BigText lines={["CHAIN", "REACTION"]} underline={[1]} size={155} color="#ffffff" style={{ left: 50, bottom: 40 }} />
  </AbsoluteFill>
);

export const OrbitThumbnailCompositions: React.FC = () => (
  <>
    <Composition id="OrbitFirstDomino" component={OrbitFirstDomino} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="OrbitItStartsHere" component={OrbitItStartsHere} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="OrbitChainReaction" component={OrbitChainReaction} durationInFrames={1} fps={30} width={1920} height={1080} />
  </>
);
