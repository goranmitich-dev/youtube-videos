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

/* SECRET DEAL: two robot hands shaking, digits where they meet; the grip circled. */
export const AiSecretDeal: React.FC = () => (
  <AbsoluteFill>
    <Photo src="aiteam/thumbs/robot-handshake.png" style={{ filter: "brightness(1.02) contrast(1.06) saturate(1.08)" }} />
    <RedEllipse e={[1450, 440, 230, 170, -12]} />
    <BigText lines={["SECRET", "DEAL"]} underline={[1]} size={200} color="#ffffff" style={{ left: 60, top: 560 }} />
  </AbsoluteFill>
);

/* IT WON'T STOP: the power lever is OFF, the servers are still lit (circled). */
export const AiWontStop: React.FC = () => (
  <AbsoluteFill>
    <Photo src="aiteam/thumbs/killswitch-servers.png" style={{ filter: "brightness(1.08) contrast(1.06) saturate(1.06)" }} />
    <RedEllipse e={[1020, 640, 190, 360, 0]} />
    <BigText lines={["IT WON'T", "STOP"]} underline={[1]} size={140} color="#ffffff" style={{ left: 30, top: 640 }} />
  </AbsoluteFill>
);

/* THEY'RE TALKING: golden-hour skyline with data arcs between rooftops (circled). */
export const AiTheyreTalking: React.FC = () => (
  <AbsoluteFill>
    <Photo src="aiteam/thumbs/skyline-arcs.png" style={{ filter: "brightness(1.03) contrast(1.06) saturate(1.06)" }} />
    <RedEllipse e={[1530, 250, 340, 190, 0]} />
    <BigText lines={["THEY'RE", "TALKING"]} underline={[1]} size={175} color="#ffffff" style={{ left: 50, top: 40 }} />
  </AbsoluteFill>
);

/* NOBODY NOTICED: three linked chips over a sunny street; the beam triangle circled. */
export const AiNobodyNoticed: React.FC = () => (
  <AbsoluteFill>
    <Photo src="aiteam/thumbs/chips-day.png" style={{ filter: "brightness(1.02) contrast(1.06) saturate(1.06)" }} />
    <RedEllipse e={[1290, 250, 400, 230, 0]} />
    <BigText lines={["NOBODY", "NOTICED"]} underline={[1]} size={165} color="#ffffff" style={{ left: 40, top: 430 }} />
  </AbsoluteFill>
);

export const AiThumbnailCompositions: React.FC = () => (
  <>
    <Composition id="AiAlreadyStarted" component={AiAlreadyStarted} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="AiSecretDeal" component={AiSecretDeal} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="AiWontStop" component={AiWontStop} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="AiTheyreTalking" component={AiTheyreTalking} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="AiNobodyNoticed" component={AiNobodyNoticed} durationInFrames={1} fps={30} width={1920} height={1080} />
  </>
);
