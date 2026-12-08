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

/** An unmistakable electric arc: forked blue-white bolts, a hot core lighting the ice, and orange sparks falling in arcs. */
const Spark: React.FC<{ x: number; y: number }> = ({ x, y }) => {
  let seed = 11;
  const rnd = () => {
    seed = (seed * 16807) % 2147483647;
    return seed / 2147483647;
  };
  const bolt = (x0: number, y0: number, angle: number, len: number, steps: number) => {
    const pts: [number, number][] = [[x0, y0]];
    let cx = x0;
    let cy = y0;
    for (let i = 1; i <= steps; i++) {
      const a = angle + (rnd() - 0.5) * 1.4;
      cx += (Math.cos(a) * len) / steps;
      cy += (Math.sin(a) * len) / steps;
      pts.push([cx, cy]);
    }
    return pts;
  };
  const main = [-2.5, -1.7, -0.6, 0.15, 0.9, 1.9, 2.8].map((a, i) => bolt(x, y, a, 140 + (i % 3) * 50, 7));
  // small forks off the main bolts
  const forks = main.flatMap((pts, i) => [3, 5].map((k) => bolt(pts[k][0], pts[k][1], [-2.5, -1.7, -0.6, 0.15, 0.9, 1.9, 2.8][i] + (rnd() - 0.5) * 2, 40 + rnd() * 40, 4)));
  const toStr = (pts: [number, number][]) => pts.map((p) => p.map((v) => v.toFixed(1)).join(",")).join(" ");
  const sparks = Array.from({ length: 34 }, () => {
    const a = -Math.PI * (0.05 + rnd() * 0.9) + (rnd() < 0.35 ? Math.PI : 0); // mostly up and sideways, then they fall
    const v = 120 + rnd() * 200;
    const x1 = x + Math.cos(a) * v * 0.35;
    const y1 = y + Math.sin(a) * v * 0.35;
    const mx = x + Math.cos(a) * v * 0.6;
    const my = y + Math.sin(a) * v * 0.6 - 10;
    const x2 = x + Math.cos(a) * v;
    const y2 = y + Math.sin(a) * v * 0.5 + 30 + rnd() * 90; // gravity
    return { d: `M${x1},${y1} Q${mx},${my} ${x2},${y2}`, w: 2 + rnd() * 3, hot: rnd() < 0.5, o: 0.6 + rnd() * 0.4 };
  });
  return (
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      <defs>
        <radialGradient id="sparkGlow">
          <stop offset="0" stopColor="#ffffff" stopOpacity="0.95" />
          <stop offset="0.15" stopColor="#d6ecff" stopOpacity="0.8" />
          <stop offset="0.45" stopColor="#6aa8ff" stopOpacity="0.35" />
          <stop offset="1" stopColor="#3f7cff" stopOpacity="0" />
        </radialGradient>
      </defs>
      <circle cx={x} cy={y} r={300} fill="url(#sparkGlow)" style={{ mixBlendMode: "screen" }} />
      {sparks.map((sp, i) => (
        <path key={i} d={sp.d} fill="none" stroke={sp.hot ? "#fff6c8" : "#ffa526"} strokeWidth={sp.w} strokeLinecap="round" opacity={sp.o} style={{ filter: "drop-shadow(0 0 4px #ff7a00)" }} />
      ))}
      {[...main, ...forks].map((pts, i) => (
        <g key={i}>
          <polyline points={toStr(pts)} fill="none" stroke="#7ab8ff" strokeWidth={i < main.length ? 20 : 10} strokeLinejoin="round" opacity={0.6} style={{ filter: "blur(4px)" }} />
          <polyline points={toStr(pts)} fill="none" stroke="#f4faff" strokeWidth={i < main.length ? 6 : 3} strokeLinejoin="round" />
        </g>
      ))}
      <circle cx={x} cy={y} r={44} fill="#ffffff" style={{ filter: "blur(8px)" }} />
      <circle cx={x} cy={y} r={16} fill="#ffffff" />
    </svg>
  );
};

/* 3. IT STARTS HERE: an iced line arcing onto a snowy branch at dusk; glow and red ellipse on the arc */
export const GridItStarts: React.FC<{ circle?: Ellipse }> = ({ circle = [858, 505, 240, 190, -15] }) => (
  <AbsoluteFill>
    <Photo src="grid/thumbs/arc4.png" style={{ filter: "brightness(1.08) contrast(1.05) saturate(1.1)" }} />
    {/* darker sky (top and right), the iced pole and lines stay bright */}
    <AbsoluteFill style={{ background: "linear-gradient(195deg, rgba(4,8,26,0.62) 0%, rgba(4,8,26,0.42) 35%, rgba(4,8,26,0) 62%)" }} />
    <Spark x={858} y={495} />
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
