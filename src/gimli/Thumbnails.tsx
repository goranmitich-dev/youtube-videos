import React from "react";
import { AbsoluteFill, Composition } from "remotion";
import { BigText, ParchmentTag, Photo, Vignette } from "../vasa/Thumbnails";

/** Gimli Glider thumbnails: generated photo backgrounds (public/gimli/thumbs/), text added here. 1920×1080, render at scale 2/3. */

type Ellipse = [number, number, number, number, number]; // cx, cy, rx, ry, rotation (deg)

const RedEllipse: React.FC<{ e: Ellipse }> = ({ e }) => (
  <svg width={1920} height={1080} style={{ position: "absolute" }}>
    <ellipse
      cx={e[0]}
      cy={e[1]}
      rx={e[2]}
      ry={e[3]}
      transform={`rotate(${e[4]} ${e[0]} ${e[1]})`}
      fill="none"
      stroke="#ff3b2f"
      strokeWidth={14}
      style={{ filter: "drop-shadow(0 4px 8px rgba(0,0,0,0.7))" }}
    />
  </svg>
);

const RED_TAG: React.CSSProperties = { background: "#ff3b2f", color: "#ffffff" };

/* 1. NOWHERE TO LAND? the silent jet gliding above the clouds */
export const GimliOutOfFuel: React.FC = () => (
  <AbsoluteFill>
    <Photo src="gimli/thumbs/glide.png" style={{ filter: "brightness(1.08) contrast(1.06) saturate(1.1)", transform: "translate(-100px, 60px) scale(1.5625)", transformOrigin: "75% 36%" }} />
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,0.5) 0%, rgba(0,0,0,0) 30%)" }} />
    <Vignette strength={0.3} />
    <ParchmentTag text="41,000 FT" style={{ left: 50, top: 50, fontSize: 64 }} />
    <BigText lines={["NOWHERE TO LAND?"]} underline={[0]} size={170} align="center" style={{ left: 0, right: 0, bottom: 44 }} />
  </AbsoluteFill>
);

/* 2. NO ENGINES: nose-gear collapse on the drag strip; red ellipse on the scraping nose */
export const GimliNoEngines: React.FC<{ circle?: Ellipse }> = ({ circle = [800, 655, 240, 115, -4] }) => (
  <AbsoluteFill>
    <Photo src="gimli/thumbs/landing.png" style={{ filter: "brightness(1.08) contrast(1.05)" }} />
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,0.6) 0%, rgba(0,0,0,0) 30%)" }} />
    <Vignette strength={0.35} />
    <RedEllipse e={circle} />
    <ParchmentTag text="23 JUL 1983" style={{ left: 50, top: 50, fontSize: 64 }} />
    <BigText lines={["NO ENGINES"]} underline={[0]} size={230} stretch={1.28} align="center" style={{ left: 0, right: 0, bottom: 44 }} />
  </AbsoluteFill>
);

/* 3. WRONG UNIT? the dark cockpit; pounds vs kilos tag */
export const GimliWrongUnit: React.FC<{ circle?: Ellipse }> = ({ circle = [1185, 590, 230, 150, 0] }) => (
  <AbsoluteFill>
    <Photo src="gimli/thumbs/cockpit.png" style={{ filter: "brightness(1.12) contrast(1.05)" }} />
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0) 30%)" }} />
    <Vignette strength={0.35} />
    <RedEllipse e={circle} />
    <ParchmentTag text="POUNDS ≠ KILOS" style={{ left: 50, top: 50, fontSize: 64, ...RED_TAG }} />
    <BigText lines={["OUT OF FUEL"]} underline={[0]} size={200} align="center" style={{ left: 0, right: 0, bottom: 44 }} />
  </AbsoluteFill>
);

export const GimliThumbnailCompositions: React.FC = () => (
  <>
    <Composition id="GimliOutOfFuel" component={GimliOutOfFuel} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="GimliNoEngines" component={GimliNoEngines} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="GimliWrongUnit" component={GimliWrongUnit} durationInFrames={1} fps={30} width={1920} height={1080} />
  </>
);
