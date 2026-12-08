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
    {/* The blacked-out half, lifted so the dark skyline still reads as a city (moonlit sky behind it). */}
    <Photo
      src="grid/thumbs/city.png"
      style={{
        filter: "brightness(3.0) contrast(1.15) saturate(0.85)",
        WebkitMaskImage: "linear-gradient(90deg, transparent 49%, black 53%)",
        maskImage: "linear-gradient(90deg, transparent 49%, black 53%)",
      }}
    />
    {/* lift the blacked-out buildings to dark navy, so their shapes read (lighten: brighter sky stays as it is) */}
    <AbsoluteFill style={{ background: "#111723", mixBlendMode: "lighten", WebkitMaskImage: "linear-gradient(90deg, transparent 49%, black 53%)", maskImage: "linear-gradient(90deg, transparent 49%, black 53%)" }} />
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
    <Photo src="grid/thumbs/street.png" style={{ filter: "brightness(1.38) contrast(1.04) saturate(1.12)" }} />
    {/* The one lit window (house on the right) switched off: same photo, darkened inside the window. */}
    <Photo src="grid/thumbs/street.png" style={{ filter: "brightness(0.55) saturate(0.4)", clipPath: "inset(668px 148px 340px 1714px)" }} />
    <div style={{ position: "absolute", left: 1727, top: 680, width: 40, height: 52, background: "linear-gradient(160deg, #3a4866 0%, #1b2335 70%)", opacity: 0.92, filter: "blur(0.6px)" }} />
    <Vignette strength={0.22} />
    <ParchmentTag text="COLDEST NIGHT" style={{ left: 60, top: 300, fontSize: 56 }} />
    <BigText lines={["NO POWER."]} underline={[0]} size={200} align="left" style={{ left: 120, top: 50, whiteSpace: "nowrap" }} />
  </AbsoluteFill>
);

/* 3. IT STARTS HERE: an iced line arcing onto a snowy branch at dusk; glow and red ellipse on the arc */
export const GridItStarts: React.FC<{ circle?: Ellipse }> = ({ circle = [858, 500, 150, 110, -20] }) => (
  <AbsoluteFill>
    <Photo src="grid/thumbs/arc3.png" style={{ filter: "brightness(1.08) contrast(1.05) saturate(1.1)" }} />
    {/* darker sky (top and right), the iced pole and lines stay bright */}
    <AbsoluteFill style={{ background: "linear-gradient(195deg, rgba(4,8,26,0.62) 0%, rgba(4,8,26,0.42) 35%, rgba(4,8,26,0) 62%)" }} />
    {/* a bigger flash, so the arc reads at phone size */}
    <AbsoluteFill style={{ background: "radial-gradient(circle at 858px 495px, rgba(235,245,255,0.95) 0px, rgba(150,200,255,0.55) 45px, rgba(120,170,255,0.18) 130px, rgba(120,170,255,0) 230px)", mixBlendMode: "screen" }} />
    <Vignette strength={0.2} />
    <RedEllipse e={circle} />
    <BigText lines={["IT STARTS", "HERE"]} underline={[1]} size={170} align="center" style={{ right: 30, top: 70, width: 900, whiteSpace: "nowrap" }} />
    <ParchmentTag text="3:04 A.M." style={{ right: 230, top: 470, fontSize: 58, background: "#ff3b2f", color: "#ffffff" }} />
  </AbsoluteFill>
);

export const GridThumbnailCompositions: React.FC = () => (
  <>
    <Composition id="GridLightsOut" component={GridLightsOut} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="GridNoPower" component={GridNoPower} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="GridItStarts" component={GridItStarts} durationInFrames={1} fps={30} width={1920} height={1080} />
  </>
);
