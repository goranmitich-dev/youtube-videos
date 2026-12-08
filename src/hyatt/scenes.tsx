import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { rand } from "../gimli/three/toon";
import { clamp, lerp } from "../grid/ui";
import { colors, fonts } from "./theme";

/* ------------------------------------------------------------------ */
/* Hotel exterior: tower, glass atrium, function block                 */
/* ------------------------------------------------------------------ */

export type ExteriorProps = {
  time?: "day" | "night" | "dawn" | "dusk";
  /** Emergency lights reflected on the glass (0..1). */
  emergency?: number;
  /** Crane silhouettes, 0..1 boom lift. */
  cranes?: number;
  /** Tents and lights on the drive. */
  tents?: number;
  /** Opening-day flags. */
  flags?: boolean;
  /** Construction state: steel frame, no glass (0..1 how built). */
  construction?: boolean;
};

const SKIES = {
  day: ["#7fb2dc", "#cfe3ef"],
  dusk: ["#2b3560", "#e7a06c"],
  night: ["#060a16", "#16203b"],
  dawn: ["#2a3a63", "#e9b48a"],
};

export const HotelExterior: React.FC<ExteriorProps> = ({ time = "day", emergency = 0, cranes = 0, tents = 0, flags = false, construction = false }) => {
  const f = useCurrentFrame();
  const [top, low] = SKIES[time];
  const night = time === "night";
  const lit = night || time === "dusk" ? 1 : time === "dawn" ? 0.6 : 0;
  const wall = night ? "#3a3f4c" : time === "dawn" ? "#a99a8f" : "#d9cdb5";
  const wallShade = night ? "#2a2e38" : time === "dawn" ? "#8a7d76" : "#bba98a";
  const glass = night ? "#1d2a44" : time === "dawn" ? "#6d84a8" : "#8fc0db";
  const r = rand;
  const blue = 0.5 + 0.5 * Math.sin(f / 4);
  const red = 0.5 + 0.5 * Math.sin(f / 4 + Math.PI);
  return (
    <AbsoluteFill>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id="hx-sky" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor={top} />
            <stop offset="1" stopColor={low} />
          </linearGradient>
          <linearGradient id="hx-glass" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor={glass} />
            <stop offset="1" stopColor={night ? "#0f1626" : "#cfe6f2"} />
          </linearGradient>
        </defs>
        <rect width={1920} height={1080} fill="url(#hx-sky)" />
        {night
          ? Array.from({ length: 80 }, (_, i) => <circle key={i} cx={r(i) * 1920} cy={r(i + 99) * 500} r={0.7 + r(i + 7) * 1.3} fill="#fff" opacity={0.3 + 0.3 * Math.sin(i + f / 40) ** 2} />)
          : null}
        {/* distant skyline */}
        {Array.from({ length: 16 }, (_, i) => {
          const w = 70 + r(i + 3) * 90;
          const h = 120 + r(i + 5) * 260;
          return <rect key={i} x={i * 125 - 20} y={760 - h} width={w} height={h} fill={night ? "#0d1324" : "#9fb0c0"} opacity={0.7} />;
        })}
        {/* guest-room tower */}
        <rect x={250} y={160} width={430} height={640} fill={construction ? "none" : wall} stroke="#141414" strokeWidth={4} />
        {construction
          ? Array.from({ length: 11 }, (_, i) => (
              <g key={i} stroke="#4a4f59" strokeWidth={6}>
                <line x1={250} y1={160 + i * 58} x2={680} y2={160 + i * 58} />
                <line x1={250 + i * 43} y1={160} x2={250 + i * 43} y2={800} />
              </g>
            ))
          : Array.from({ length: 13 }, (_, row) =>
              Array.from({ length: 8 }, (_, c) => {
                const on = lit > 0 && r(row * 8 + c) > 0.45;
                return <rect key={`${row}${c}`} x={275 + c * 51} y={185 + row * 47} width={34} height={26} fill={on ? colors.window : wallShade} opacity={on ? lit : 1} />;
              }),
            )}
        {/* function block */}
        <rect x={1300} y={480} width={480} height={320} fill={construction ? "none" : wall} stroke="#141414" strokeWidth={4} />
        {!construction
          ? Array.from({ length: 3 }, (_, row) => <rect key={row} x={1320} y={510 + row * 90} width={440} height={36} fill={lit ? colors.window : wallShade} opacity={lit ? 0.8 * lit : 1} />)
          : null}
        {/* the glass atrium between them, sloped roof */}
        {construction ? (
          <g stroke="#4a4f59" strokeWidth={6} fill="none">
            <path d="M680,420 L1300,500 L1300,800 L680,800 Z" />
            {Array.from({ length: 9 }, (_, i) => (
              <line key={i} x1={680 + i * 77.5} y1={420 + i * 10} x2={680 + i * 77.5} y2={800} />
            ))}
          </g>
        ) : (
          <g>
            <path d="M680,420 L1300,500 L1300,800 L680,800 Z" fill="url(#hx-glass)" stroke="#141414" strokeWidth={4} />
            {Array.from({ length: 9 }, (_, i) => (
              <line key={i} x1={680 + i * 77.5} y1={420 + i * 10} x2={680 + i * 77.5} y2={800} stroke={night ? "#2c3850" : "#e8eef3"} strokeWidth={4} />
            ))}
            {Array.from({ length: 4 }, (_, i) => (
              <line key={i} x1={680} y1={480 + i * 80} x2={1300} y2={540 + i * 70} stroke={night ? "#2c3850" : "#e8eef3"} strokeWidth={3} />
            ))}
            {lit > 0 ? <path d="M680,420 L1300,500 L1300,800 L680,800 Z" fill={colors.warm} opacity={0.18 * lit} /> : null}
          </g>
        )}
        {/* emergency light reflections on the glass */}
        {emergency > 0 ? (
          <g opacity={emergency}>
            <path d="M680,420 L1300,500 L1300,800 L680,800 Z" fill="#3f6dff" opacity={0.22 * blue} />
            <path d="M680,420 L1300,500 L1300,800 L680,800 Z" fill="#ff3b3b" opacity={0.18 * red} />
            {[760, 900, 1080, 1220].map((x, i) => (
              <ellipse key={x} cx={x} cy={850} rx={90} ry={16} fill={i % 2 ? "#ff3b3b" : "#3f6dff"} opacity={0.6 * (i % 2 ? red : blue)} />
            ))}
          </g>
        ) : null}
        {/* street */}
        <rect x={0} y={800} width={1920} height={280} fill={night ? "#121620" : "#6f747c"} />
        <rect x={0} y={800} width={1920} height={22} fill={night ? "#1d222d" : "#8b9098"} />
        {Array.from({ length: 12 }, (_, i) => (
          <rect key={i} x={i * 170 + 20} y={950} width={90} height={10} fill={night ? "#3a3f4a" : "#e8e2c8"} />
        ))}
        {/* mobile cranes (silhouettes): booms lean in over the atrium roof, cables lift */}
        {cranes > 0
          ? [
              { x: 540, side: 1 },
              { x: 1440, side: -1 },
            ].map(({ x, side }, i) => {
              const ang = ((lerp(52, 62, clamp(cranes)) + i * 3) * Math.PI) / 180;
              const len = 600;
              const bx = x + side * Math.cos(ang) * len;
              const by = 770 - Math.sin(ang) * len;
              const hook = lerp(470, 380, clamp(cranes)) + Math.sin(f / 30 + i) * 6;
              return (
                <g key={x} opacity={clamp(cranes * 3)}>
                  <rect x={x - 110} y={770} width={220} height={40} rx={8} fill="#0b0e16" />
                  <rect x={x - 60 - side * 20} y={735} width={120} height={40} fill="#0b0e16" />
                  <line x1={x} y1={765} x2={bx} y2={by} stroke="#0b0e16" strokeWidth={18} strokeLinecap="round" />
                  <line x1={x} y1={765} x2={bx} y2={by} stroke="#2a3346" strokeWidth={4} strokeDasharray="14 18" />
                  <line x1={bx} y1={by} x2={bx} y2={hook} stroke="#0b0e16" strokeWidth={4} />
                  <rect x={bx - 14} y={hook} width={28} height={22} fill="#0b0e16" />
                  <circle cx={bx} cy={by} r={6} fill="#ff5a3c" opacity={0.5 + 0.5 * Math.sin(f / 8 + i * 2)} />
                </g>
              );
            })
          : null}
        {/* tents on the drive */}
        {tents > 0
          ? [1380, 1600].map((x) => (
              <g key={x} opacity={tents}>
                <polygon points={`${x - 110},880 ${x},820 ${x + 110},880`} fill="#e9e6dc" stroke="#141414" strokeWidth={3} />
                <rect x={x - 100} y={880} width={200} height={70} fill="#d2cec2" stroke="#141414" strokeWidth={3} />
                <circle cx={x} cy={860} r={60} fill="#fff4c8" opacity={0.25} />
              </g>
            ))
          : null}
        {/* opening-day flags */}
        {flags
          ? [300, 420, 540, 660].map((x, i) => (
              <g key={x}>
                <line x1={x} y1={800} x2={x} y2={640} stroke="#2a2a2a" strokeWidth={5} />
                <path d={`M${x},640 q30,${8 + Math.sin(f / 8 + i) * 6} 60,0 l0,36 q-30,${8 + Math.sin(f / 8 + i + 1) * 6} -60,0z`} fill={[colors.redBright, colors.gold, "#2f6fb0", colors.redBright][i]} />
              </g>
            ))
          : null}
      </svg>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* Stylized Kansas City map                                            */
/* ------------------------------------------------------------------ */

export const CityMap: React.FC<{ highlight?: number; pin?: number }> = ({ highlight = 0, pin = 0 }) => {
  const f = useCurrentFrame();
  const ring = (f % 40) / 40;
  const px = 1010;
  const py = 610;
  return (
    <AbsoluteFill style={{ background: "#0f1a33" }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
        {/* river (Missouri) across the top */}
        <path d="M-20,190 C300,120 520,260 820,210 S1400,120 1940,230 L1940,300 C1400,200 1100,300 820,285 S300,200 -20,265 Z" fill="#2a5b86" />
        {/* street grid */}
        {Array.from({ length: 26 }, (_, i) => (
          <line key={`v${i}`} x1={i * 80} y1={300} x2={i * 80 - 40} y2={1080} stroke="#24345c" strokeWidth={i % 4 === 0 ? 7 : 3} />
        ))}
        {Array.from({ length: 12 }, (_, i) => (
          <line key={`h${i}`} x1={0} y1={330 + i * 66} x2={1920} y2={320 + i * 66} stroke="#24345c" strokeWidth={i % 3 === 0 ? 7 : 3} />
        ))}
        {/* downtown blocks */}
        {Array.from({ length: 40 }, (_, i) => (
          <rect key={i} x={560 + (i % 8) * 80 + 10} y={340 + Math.floor(i / 8) * 66 + 10} width={58} height={44} fill="#1c2a4c" />
        ))}
        {/* Crown Center district */}
        <rect x={px - 150} y={py - 70} width={300} height={170} fill={colors.gold} opacity={0.25 * highlight} stroke={colors.gold} strokeWidth={5} strokeDasharray="16 10" strokeOpacity={highlight} />
        <text x={px} y={py + 150} textAnchor="middle" fill={colors.gold} fontFamily={fonts.mono} fontWeight={600} fontSize={40} opacity={highlight}>
          CROWN CENTER
        </text>
        <text x={760} y={330} fill={colors.line} fontFamily={fonts.mono} fontSize={30} opacity={0.7}>
          DOWNTOWN
        </text>
        {pin > 0 ? (
          <g>
            <circle cx={px} cy={py} r={18 + ring * 50} fill="none" stroke={colors.overload} strokeWidth={4} opacity={(1 - ring) * pin} />
            <circle cx={px} cy={py} r={16 * pin} fill={colors.overload} stroke="#fff" strokeWidth={4} />
          </g>
        ) : null}
      </svg>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* Skywalk Memorial at dusk (stylized): a lit ring across the street   */
/* ------------------------------------------------------------------ */

export const Memorial: React.FC<{ glow?: number }> = ({ glow = 1 }) => {
  const f = useCurrentFrame();
  const r = rand;
  const shimmer = 0.85 + 0.15 * Math.sin(f / 40);
  return (
    <AbsoluteFill>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <defs>
          <linearGradient id="mem-sky" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#253058" />
            <stop offset="0.55" stopColor="#6d5a86" />
            <stop offset="1" stopColor="#efa46c" />
          </linearGradient>
          <radialGradient id="mem-glow">
            <stop offset="0" stopColor="#ffe3a6" stopOpacity="0.55" />
            <stop offset="1" stopColor="#ffe3a6" stopOpacity="0" />
          </radialGradient>
          <linearGradient id="mem-ground" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#3b3346" />
            <stop offset="1" stopColor="#1f1b27" />
          </linearGradient>
        </defs>
        <rect width={1920} height={1080} fill="url(#mem-sky)" />
        {/* hotel across the street */}
        <rect x={180} y={200} width={360} height={460} fill="#3a3550" />
        {Array.from({ length: 10 }, (_, row) =>
          Array.from({ length: 7 }, (_, c) => (r(row * 7 + c + 400) > 0.5 ? <rect key={`${row}${c}`} x={205 + c * 48} y={225 + row * 42} width={30} height={20} fill={colors.window} opacity={0.8} /> : null)),
        )}
        <path d="M540,400 L1080,460 L1080,660 L540,660 Z" fill="#4a5578" />
        {Array.from({ length: 8 }, (_, i) => (
          <line key={i} x1={540 + i * 77} y1={400 + i * 8.6} x2={540 + i * 77} y2={660} stroke="#6f7ca0" strokeWidth={3} />
        ))}
        <path d="M540,400 L1080,460 L1080,660 L540,660 Z" fill={colors.warm} opacity={0.18} />
        <rect x={1080} y={500} width={420} height={160} fill="#3a3550" />
        <rect x={1100} y={540} width={380} height={26} fill={colors.window} opacity={0.6} />
        {/* street and park */}
        <rect x={0} y={660} width={1920} height={60} fill="#2a2633" />
        {Array.from({ length: 12 }, (_, i) => (
          <rect key={i} x={i * 170 + 30} y={686} width={80} height={6} fill="#8a8295" opacity={0.6} />
        ))}
        <rect x={0} y={720} width={1920} height={360} fill="url(#mem-ground)" />
        {/* trees */}
        {[120, 300, 1560, 1760].map((x, i) => (
          <g key={x}>
            <rect x={x - 8} y={640 + (i % 2) * 20} width={16} height={110} fill="#1a1620" />
            <circle cx={x} cy={620 + (i % 2) * 20} r={70} fill="#2a2a3a" />
          </g>
        ))}
        {/* plaza */}
        <ellipse cx={960} cy={900} rx={620} ry={120} fill="#4a4152" />
        <ellipse cx={960} cy={900} rx={560} ry={100} fill="none" stroke="#6b5f73" strokeWidth={4} />
        {/* the lit ring */}
        <ellipse cx={960} cy={640} rx={420} ry={300} fill="url(#mem-glow)" opacity={glow * shimmer} />
        <rect x={930} y={820} width={60} height={70} fill="#2a2430" />
        <ellipse cx={960} cy={620} rx={200} ry={220} fill="none" stroke="#2a2430" strokeWidth={34} />
        <ellipse cx={960} cy={620} rx={200} ry={220} fill="none" stroke="#ffd98a" strokeWidth={12} opacity={0.35 + 0.65 * glow * shimmer} />
        {/* lamp posts */}
        {[520, 1400].map((x) => (
          <g key={x}>
            <rect x={x - 5} y={760} width={10} height={150} fill="#1a1620" />
            <circle cx={x} cy={756} r={14} fill="#ffe3a6" />
            <circle cx={x} cy={756} r={60} fill="url(#mem-glow)" />
          </g>
        ))}
      </svg>
    </AbsoluteFill>
  );
};
