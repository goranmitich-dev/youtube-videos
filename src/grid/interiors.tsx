import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { colors, fonts } from "./theme";
import { clamp, lerp } from "./ui";

/*
 * Flat 2D interiors for the eight o'clock montage: a warm room at night with
 * a window onto the snow, plus the props (dishwasher, bath, TV, gaming desk,
 * laptop, dryer, thermostat, light switch).
 */

const OUT = "#0b0f1c";

/** Warm room: wall, floor, a night window with snow, and a lamp glow. `warm` 0 = dark room. */
export const Room: React.FC<{ wall?: string; floor?: string; window?: [number, number]; warm?: number; children?: React.ReactNode; glowAt?: [number, number]; sky?: string }> = ({
  wall = "#c99b62",
  floor = "#6b4a33",
  window = [140, 150],
  warm = 1,
  children,
  glowAt = [960, 400],
  sky = "#16204a",
}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: wall }}>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <radialGradient id="roomGlow">
            <stop offset="0" stopColor="#ffe3b0" stopOpacity="0.45" />
            <stop offset="1" stopColor="#ffe3b0" stopOpacity="0" />
          </radialGradient>
        </defs>
        <ellipse cx={glowAt[0]} cy={glowAt[1]} rx={900} ry={600} fill="url(#roomGlow)" opacity={warm} />
        <rect x={0} y={820} width={1920} height={260} fill={floor} />
        <rect x={0} y={810} width={1920} height={14} fill="#3b2a1e" />
        {/* window */}
        <rect x={window[0]} y={window[1]} width={380} height={360} fill={sky} stroke="#4a3626" strokeWidth={16} />
        {Array.from({ length: 18 }, (_, i) => {
          const y = window[1] + ((i * 53 + f * (1.2 + (i % 3) * 0.4)) % 340);
          const x = window[0] + 12 + ((i * 97) % 356);
          return <circle key={i} cx={x} cy={y} r={3 + (i % 3)} fill="#eef3ff" opacity={0.8} />;
        })}
        <line x1={window[0] + 190} y1={window[1]} x2={window[0] + 190} y2={window[1] + 360} stroke="#4a3626" strokeWidth={10} />
        <rect x={window[0]} y={window[1] + 300} width={380} height={60} fill={colors.snow} opacity={0.75} />
      </svg>
      {children}
      <AbsoluteFill style={{ background: "#05070f", opacity: 1 - warm }} />
    </AbsoluteFill>
  );
};

export const Svg: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
    {children}
  </svg>
);

/** Dishwasher in a counter; `door` 0 = open, 1 = closed. */
export const Dishwasher: React.FC<{ x: number; y: number; door: number }> = ({ x, y, door }) => (
  <g transform={`translate(${x},${y})`}>
    <rect x={-40} y={-30} width={560} height={30} fill="#3b2c22" />
    <rect x={-40} y={0} width={560} height={330} fill="#7a5a3e" stroke={OUT} strokeWidth={4} />
    <rect x={20} y={10} width={240} height={310} fill="#2c3038" stroke={OUT} strokeWidth={4} />
    {/* door hinged at the bottom */}
    <g transform={`translate(20,320) scale(1,${lerp(-0.25, 1, door)}) translate(-20,-320)`}>
      <rect x={20} y={10} width={240} height={310} fill="#c9ced6" stroke={OUT} strokeWidth={4} />
      <rect x={50} y={30} width={180} height={14} rx={6} fill="#8a9098" />
    </g>
    <rect x={300} y={40} width={190} height={120} fill="#8d6a4a" stroke={OUT} strokeWidth={3} />
    <rect x={300} y={180} width={190} height={130} fill="#8d6a4a" stroke={OUT} strokeWidth={3} />
  </g>
);

/** Bathtub filling with water and a rubber duck. */
export const Bathtub: React.FC<{ x: number; y: number; fill: number }> = ({ x, y, fill }) => {
  const f = useCurrentFrame();
  const wl = lerp(170, 60, fill);
  return (
    <g transform={`translate(${x},${y})`}>
      <rect x={-20} y={-360} width={560} height={540} fill="#9fc3cf" />
      {Array.from({ length: 9 }, (_, i) => (
        <line key={i} x1={-20 + i * 70} y1={-360} x2={-20 + i * 70} y2={180} stroke="#86aab8" strokeWidth={3} />
      ))}
      <rect x={430} y={-110} width={16} height={60} fill="#b8bec6" stroke={OUT} strokeWidth={3} />
      <path d="M380,-60 L470,-60 L470,-40 L400,-40Z" fill="#b8bec6" stroke={OUT} strokeWidth={3} />
      <rect x={414} y={-40} width={10} height={wl + 40} fill="#9fd4f0" opacity={0.85} />
      <path d={`M0,40 L520,40 L500,170 Q490,200 460,200 L60,200 Q30,200 20,170Z`} fill="#f4f4f2" stroke={OUT} strokeWidth={5} />
      <clipPath id="tubClip">
        <path d="M10,44 L510,44 L492,168 Q484,192 460,192 L60,192 Q36,192 28,168Z" />
      </clipPath>
      <g clipPath="url(#tubClip)">
        <rect x={0} y={wl} width={520} height={200} fill="#7fc4e6" />
        <path d={`M0,${wl} ${Array.from({ length: 14 }, (_, i) => `Q${i * 40 + 20},${wl + Math.sin(f / 6 + i) * 6} ${i * 40 + 40},${wl}`).join(" ")}`} fill="#a9dcf2" />
        <g transform={`translate(240,${wl - 36 + Math.sin(f / 9) * 4})`}>
          <ellipse cx={30} cy={30} rx={40} ry={24} fill="#ffd23a" stroke={OUT} strokeWidth={4} />
          <circle cx={58} cy={4} r={20} fill="#ffd23a" stroke={OUT} strokeWidth={4} />
          <path d="M74,4 L94,10 L74,14Z" fill="#f08a24" stroke={OUT} strokeWidth={3} />
          <circle cx={62} cy={0} r={3} fill={OUT} />
        </g>
      </g>
    </g>
  );
};

/** Big TV with a football field, and a volume bar. */
export const TV: React.FC<{ x: number; y: number; volume: number; showVolume: number }> = ({ x, y, volume, showVolume }) => {
  const f = useCurrentFrame();
  return (
    <g transform={`translate(${x},${y})`}>
      <rect x={0} y={0} width={760} height={440} rx={10} fill="#111" stroke={OUT} strokeWidth={6} />
      <rect x={18} y={18} width={724} height={404} fill="#2f8a3e" />
      {Array.from({ length: 9 }, (_, i) => (
        <line key={i} x1={60 + i * 80} y1={18} x2={60 + i * 80} y2={422} stroke="#e9f5e9" strokeWidth={3} opacity={0.7} />
      ))}
      {[0, 1, 2, 3, 4].map((i) => (
        <circle key={i} cx={200 + i * 90 + Math.sin(f / 10 + i) * 30} cy={160 + (i % 2) * 90} r={14} fill={i % 2 ? "#c0392b" : "#f4efe2"} stroke={OUT} strokeWidth={3} />
      ))}
      <rect x={18} y={18} width={724} height={404} fill="#ffffff" opacity={0.06} />
      <g opacity={showVolume}>
        <rect x={60} y={360} width={420} height={40} rx={6} fill="rgba(0,0,0,0.65)" />
        <text x={80} y={389} fill="#fff" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={24}>
          VOL
        </text>
        <rect x={140} y={374} width={320} height={12} rx={6} fill="#555" />
        <rect x={140} y={374} width={320 * volume} height={12} rx={6} fill="#fff" />
      </g>
      <rect x={340} y={440} width={80} height={60} fill="#222" />
      <rect x={230} y={500} width={300} height={16} fill="#222" />
    </g>
  );
};

/** Gaming desk: a glowing monitor with a game, RGB keyboard, chair. */
export const GamingDesk: React.FC<{ x: number; y: number }> = ({ x, y }) => {
  const f = useCurrentFrame();
  const hue = (f * 4) % 360;
  return (
    <g transform={`translate(${x},${y})`}>
      <ellipse cx={300} cy={160} rx={520} ry={300} fill={`hsl(${hue},80%,60%)`} opacity={0.12} />
      <rect x={0} y={0} width={600} height={340} rx={8} fill="#0d0f18" stroke={OUT} strokeWidth={6} />
      <rect x={16} y={16} width={568} height={308} fill="#1b2450" />
      <rect x={16} y={220} width={568} height={104} fill="#2a6b4a" />
      {[0, 1, 2].map((i) => (
        <rect key={i} x={60 + ((f * 3 + i * 200) % 520)} y={140 - i * 20} width={40} height={80} fill="#7a7fa6" />
      ))}
      <circle cx={300} cy={200} r={22} fill="#ffd23a" stroke={OUT} strokeWidth={4} />
      <rect x={30} y={30} width={140} height={14} fill="#e04a4a" />
      <rect x={250} y={340} width={100} height={70} fill="#222" />
      <rect x={-80} y={410} width={760} height={24} fill="#2b2b33" />
      <rect x={60} y={380} width={360} height={30} rx={6} fill="#111" />
      {Array.from({ length: 10 }, (_, i) => (
        <rect key={i} x={72 + i * 34} y={386} width={26} height={8} fill={`hsl(${(hue + i * 30) % 360},90%,60%)`} />
      ))}
    </g>
  );
};

/** Laptop at a kitchen table with a mug and a lamp. */
export const LaptopTable: React.FC<{ x: number; y: number }> = ({ x, y }) => {
  const f = useCurrentFrame();
  return (
    <g transform={`translate(${x},${y})`}>
      <ellipse cx={420} cy={40} rx={380} ry={220} fill="#cfe2ff" opacity={0.18} />
      <rect x={-200} y={240} width={1200} height={30} fill="#5a3a24" stroke={OUT} strokeWidth={4} />
      <rect x={-160} y={270} width={30} height={300} fill="#5a3a24" />
      <rect x={930} y={270} width={30} height={300} fill="#5a3a24" />
      <path d="M260,240 L300,0 L620,0 L580,240Z" fill="#2a2e38" stroke={OUT} strokeWidth={5} />
      <path d="M282,222 L316,18 L602,18 L566,222Z" fill="#dfeaff" />
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <rect key={i} x={330 - i * 3} y={40 + i * 28} width={180 + ((i * 37) % 80)} height={10} fill="#7f8fb0" />
      ))}
      <rect x={220} y={236} width={420} height={14} fill="#3a3f4a" stroke={OUT} strokeWidth={3} />
      {/* mug */}
      <rect x={720} y={160} width={80} height={80} rx={8} fill="#c0392b" stroke={OUT} strokeWidth={4} />
      <path d="M800,180 q30,0 30,24 q0,24 -30,24" stroke={OUT} strokeWidth={6} fill="none" />
      {[0, 1].map((i) => {
        const t = ((f + i * 30) % 60) / 60;
        return <path key={i} d={`M${745 + i * 28},${150 - t * 70} q12,-18 0,-36`} stroke="#fff" strokeWidth={7} fill="none" opacity={Math.sin(t * Math.PI) * 0.5} strokeLinecap="round" />;
      })}
      {/* lamp */}
      <path d="M-60,-120 L60,-120 L100,-20 L-100,-20Z" fill="#f4d28a" stroke={OUT} strokeWidth={4} />
      <rect x={-6} y={-20} width={12} height={250} fill="#333" />
      <rect x={-60} y={225} width={120} height={16} fill="#333" />
    </g>
  );
};

/** Front-loading dryer, drum spinning. */
export const Dryer: React.FC<{ x: number; y: number }> = ({ x, y }) => {
  const f = useCurrentFrame();
  const a = f * 9;
  return (
    <g transform={`translate(${x},${y})`}>
      <rect x={0} y={0} width={460} height={520} rx={18} fill="#e9ecef" stroke={OUT} strokeWidth={6} />
      <rect x={0} y={0} width={460} height={90} rx={18} fill="#d3d8de" stroke={OUT} strokeWidth={6} />
      <circle cx={360} cy={45} r={24} fill="#9aa1a8" stroke={OUT} strokeWidth={4} />
      <rect x={40} y={30} width={140} height={30} fill="#1c2a3a" />
      <text x={52} y={54} fill={colors.hzGreen} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={22}>
        0:42
      </text>
      <circle cx={230} cy={300} r={165} fill="#9aa1a8" stroke={OUT} strokeWidth={6} />
      <circle cx={230} cy={300} r={135} fill="#2c333d" />
      <g transform={`rotate(${a},230,300)`}>
        {[
          ["#c0392b", 0],
          ["#3c7fcf", 120],
          ["#d4a23a", 240],
        ].map(([c, r]) => (
          <ellipse key={String(r)} cx={230 + 70 * Math.cos(((r as number) * Math.PI) / 180)} cy={300 + 70 * Math.sin(((r as number) * Math.PI) / 180)} rx={55} ry={30} fill={c as string} transform={`rotate(${r},230,300)`} />
        ))}
      </g>
      <circle cx={230} cy={300} r={135} fill="#ffffff" opacity={0.12} />
    </g>
  );
};

/** Round thermostat; `setpoint` is displayed, `click` 0..1 flashes the ring. */
export const Thermostat: React.FC<{ setpoint: number; size?: number; click?: number }> = ({ setpoint, size = 360, click = 0 }) => (
  <div
    style={{
      width: size,
      height: size,
      borderRadius: "50%",
      background: "radial-gradient(circle at 40% 35%, #f4f1ea, #c8c2b4)",
      border: `${size * 0.02}px solid #1a1a1a`,
      boxShadow: `0 0 0 ${size * 0.03 * click}px ${colors.orange}, 8px 12px 0 rgba(0,0,0,0.25)`,
      display: "flex",
      justifyContent: "center",
      alignItems: "center",
      fontFamily: fonts.mono,
      fontWeight: 600,
      fontSize: size * 0.28,
      color: "#d45a1a",
    }}
  >
    {Math.round(setpoint)}°
  </div>
);

/** Wall light switch; `on` 0..1. */
export const LightSwitch: React.FC<{ on: number }> = ({ on }) => (
  <svg width={300} height={440} viewBox="0 0 300 440">
    <rect x={20} y={20} width={260} height={400} rx={20} fill="#f1ede4" stroke={OUT} strokeWidth={6} />
    <rect x={110} y={120} width={80} height={200} rx={10} fill="#d7d1c4" stroke={OUT} strokeWidth={4} />
    <rect x={120} y={lerp(220, 130, clamp(on))} width={60} height={90} rx={10} fill="#fbf8f2" stroke={OUT} strokeWidth={4} />
    <circle cx={150} cy={60} r={8} fill="#999" />
    <circle cx={150} cy={380} r={8} fill="#999" />
  </svg>
);
