import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { rand } from "./map";
import { colors, fonts, hzColor } from "./theme";
import { clamp, lerp } from "./ui";

/* ------------------------------------------------------------------ */
/* Snow                                                                */
/* ------------------------------------------------------------------ */

const FLAKES = (() => {
  const r = rand(11);
  return Array.from({ length: 160 }, () => ({ x: r() * 1920, y: r() * 1080, s: 1.5 + r() * 3.5, v: 0.8 + r() * 1.6, sway: r() * 6.28 }));
})();

/** Gently falling snow, a pure function of the frame (no flicker). */
export const Snow: React.FC<{ opacity?: number; speed?: number }> = ({ opacity = 0.85, speed = 1 }) => {
  const f = useCurrentFrame();
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity }}>
      {FLAKES.map((k, i) => {
        const y = (k.y + f * k.v * speed * k.s * 0.45) % 1120 - 20;
        const x = (k.x + Math.sin(f / 40 + k.sway) * 18 + f * 0.3 * speed + 1920) % 1920;
        return <circle key={i} cx={x} cy={y} r={k.s} fill="#f4f8ff" opacity={0.35 + k.s / 8} />;
      })}
    </svg>
  );
};

/* ------------------------------------------------------------------ */
/* Street                                                              */
/* ------------------------------------------------------------------ */

type House = { x: number; w: number; h: number; roof: number; color: string; windows: [number, number][]; chimney: number };

const HOUSES: House[] = [
  { x: 40, w: 300, h: 190, roof: 120, color: "#3c4a66", windows: [[50, 60], [190, 60]], chimney: 0.75 },
  { x: 420, w: 330, h: 230, roof: 140, color: "#5a4a48", windows: [[45, 40], [225, 40], [45, 140], [225, 140]], chimney: 0.25 },
  { x: 830, w: 290, h: 200, roof: 130, color: "#47566b", windows: [[40, 70], [180, 70]], chimney: 0.7 },
  { x: 1200, w: 340, h: 240, roof: 150, color: "#4f5a4c", windows: [[50, 45], [235, 45], [50, 150], [235, 150]], chimney: 0.3 },
  { x: 1620, w: 290, h: 195, roof: 120, color: "#5b4f63", windows: [[45, 65], [185, 65]], chimney: 0.7 },
];
const BASE = 760;

/** Lit state of window w of house h, 0..1. */
export type LitFn = (house: number, win: number) => number;
export const ALL_LIT: LitFn = () => 1;
/** 3 a.m.: almost every window dark. */
export const NIGHT_LIT: LitFn = (h, w) => ((h === 1 && w === 3) || (h === 3 && w === 0) ? 1 : 0);

const mixHex = (a: string, b: string, t: number) => {
  const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16));
  const pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16));
  return `rgb(${pa.map((v, i) => Math.round(lerp(v, pb[i], t))).join(",")})`;
};

export const Street: React.FC<{
  lit?: LitFn;
  /** 0 = deep night, 1 = dusk */
  dusk?: number;
  /** street lamps on, 0..1 */
  lamps?: number;
  snow?: number;
  children?: React.ReactNode;
}> = ({ lit = ALL_LIT, dusk = 0, lamps = 1, snow = 0.85, children }) => {
  const f = useCurrentFrame();
  const skyTop = mixHex("#04070f", "#1c2650", dusk);
  const skyLow = mixHex("#111a34", "#7d5a72", dusk);
  const stars = rand(3);
  return (
    <AbsoluteFill>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor={skyTop} />
            <stop offset="1" stopColor={skyLow} />
          </linearGradient>
          <linearGradient id="ground" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor={mixHex("#7d8aa3", "#9aa6c0", dusk)} />
            <stop offset="1" stopColor={mixHex("#4c5873", "#6b7896", dusk)} />
          </linearGradient>
          <radialGradient id="winGlow">
            <stop offset="0" stopColor={colors.window} stopOpacity="0.55" />
            <stop offset="1" stopColor={colors.window} stopOpacity="0" />
          </radialGradient>
          <radialGradient id="lampGlow">
            <stop offset="0" stopColor="#ffd9a0" stopOpacity="0.6" />
            <stop offset="1" stopColor="#ffd9a0" stopOpacity="0" />
          </radialGradient>
        </defs>
        <rect width={1920} height={BASE + 10} fill="url(#sky)" />
        {Array.from({ length: 90 }, (_, i) => {
          const x = stars() * 1920;
          const y = stars() * 520;
          const s = 0.6 + stars() * 1.4;
          return <circle key={i} cx={x} cy={y} r={s} fill="#fff" opacity={(1 - dusk) * (0.25 + 0.35 * Math.sin(i + f / 50) ** 2)} />;
        })}
        {/* distant tree line */}
        <path
          d={
            "M0," + (BASE - 40) +
            Array.from({ length: 49 }, (_, i) => `L${i * 40 + 20},${BASE - 70 - ((i * 37) % 50)} L${i * 40 + 40},${BASE - 40}`).join(" ") +
            ` L1920,${BASE} L0,${BASE}Z`
          }
          fill={mixHex("#0a1020", "#2a2f4a", dusk)}
        />
        {/* houses */}
        {HOUSES.map((h, hi) => {
          const top = BASE - h.h;
          const roofTop = top - h.roof;
          const body = mixHex(h.color, "#000000", 0.45 - dusk * 0.2);
          return (
            <g key={hi}>
              {/* chimney */}
              <rect x={h.x + h.w * h.chimney - 18} y={roofTop + h.roof * 0.25} width={36} height={h.roof * 0.6} fill={mixHex("#5a3a32", "#000000", 0.5)} />
              <rect x={h.x + h.w * h.chimney - 22} y={roofTop + h.roof * 0.25 - 10} width={44} height={14} fill={colors.snow} />
              <rect x={h.x} y={top} width={h.w} height={h.h} fill={body} stroke="#0b0f1c" strokeWidth={3} />
              {/* roof with snow */}
              <polygon points={`${h.x - 25},${top + 4} ${h.x + h.w / 2},${roofTop} ${h.x + h.w + 25},${top + 4}`} fill={mixHex("#2a2f3c", "#000000", 0.3)} stroke="#0b0f1c" strokeWidth={3} />
              <polygon
                points={`${h.x - 28},${top + 2} ${h.x + h.w / 2},${roofTop - 6} ${h.x + h.w + 28},${top + 2} ${h.x + h.w + 10},${top - 12} ${h.x + h.w / 2},${roofTop + 14} ${h.x - 10},${top - 12}`}
                fill={colors.snow}
                opacity={0.95}
              />
              {/* door */}
              <rect x={h.x + h.w / 2 - 26} y={BASE - 92} width={52} height={92} fill="#1a1414" stroke="#0b0f1c" strokeWidth={2} />
              {/* windows */}
              {h.windows.map(([wx, wy], wi) => {
                const on = clamp(lit(hi, wi));
                const x = h.x + wx;
                const y = top + wy;
                return (
                  <g key={wi}>
                    {on > 0 ? <ellipse cx={x + 32} cy={y + 32} rx={110} ry={90} fill="url(#winGlow)" opacity={on} /> : null}
                    <rect x={x} y={y} width={64} height={64} fill={colors.windowDark} stroke="#0b0f1c" strokeWidth={3} />
                    <rect x={x} y={y} width={64} height={64} fill={colors.window} opacity={on} />
                    <line x1={x + 32} y1={y} x2={x + 32} y2={y + 64} stroke="#0b0f1c" strokeWidth={3} />
                    <line x1={x} y1={y + 32} x2={x + 64} y2={y + 32} stroke="#0b0f1c" strokeWidth={3} />
                    <rect x={x - 4} y={y + 64} width={72} height={8} fill={colors.snow} />
                  </g>
                );
              })}
            </g>
          );
        })}
        {/* yard snow and road */}
        <rect y={BASE} width={1920} height={1080 - BASE} fill="url(#ground)" />
        <path d={`M0,${BASE + 6} Q480,${BASE - 6} 960,${BASE + 8} T1920,${BASE + 4} L1920,${BASE + 20} L0,${BASE + 20}Z`} fill={colors.snow} opacity={0.9} />
        <rect y={905} width={1920} height={120} fill={mixHex("#2a3142", "#3a4258", dusk)} />
        <rect y={895} width={1920} height={14} fill={colors.snow} opacity={0.85} />
        {[930, 990].map((y) => (
          <path key={y} d={`M0,${y} C600,${y - 6} 1300,${y + 6} 1920,${y}`} stroke="#4b5468" strokeWidth={10} fill="none" opacity={0.6} />
        ))}
        {/* street lamps */}
        {[360, 1160].map((x, i) => (
          <g key={x}>
            {lamps > 0 ? <ellipse cx={x + 40} cy={720} rx={200} ry={240} fill="url(#lampGlow)" opacity={lamps * 0.8} /> : null}
            <rect x={x - 6} y={560} width={12} height={340} fill="#151a26" />
            <path d={`M${x},${566} q30,-24 46,0`} stroke="#151a26" strokeWidth={10} fill="none" />
            <rect x={x + 30} y={566} width={34} height={14} rx={4} fill={lamps > 0 ? mixHex("#3a3a3a", "#ffe2b0", lamps) : "#3a3a3a"} />
            <rect x={x - 12} y={556} width={24} height={8} fill={colors.snow} key={i} />
          </g>
        ))}
      </svg>
      {children}
      {snow > 0 ? <Snow opacity={snow} /> : null}
    </AbsoluteFill>
  );
};

/** A car (side view) whose left edge is at x; headlights optional. */
export const Car: React.FC<{ x: number; y: number; color?: string; lights?: number; flip?: boolean }> = ({ x, y, color = "#6b2430", lights = 1, flip }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
    <g transform={`translate(${x},${y}) ${flip ? "scale(-1,1) translate(-260,0)" : ""}`}>
      {lights > 0 ? <polygon points="250,40 560,10 560,110" fill="#fff4cf" opacity={0.18 * lights} /> : null}
      <path d="M10,60 L30,30 L80,28 L110,0 L190,0 L225,30 L250,36 L255,70 L10,72Z" fill={color} stroke="#0b0f1c" strokeWidth={3} />
      <path d="M118,8 L185,8 L212,32 L118,32Z" fill="#26324a" />
      <path d="M108,8 L90,30 L112,32Z" fill="#26324a" />
      <rect x={60} y={-4} width={130} height={8} rx={4} fill={colors.snow} />
      <circle cx={65} cy={72} r={22} fill="#111" />
      <circle cx={200} cy={72} r={22} fill="#111" />
      <rect x={242} y={40} width={12} height={10} fill={lights > 0 ? "#fff4cf" : "#666"} />
      <rect x={8} y={42} width={8} height={10} fill="#d23" />
    </g>
  </svg>
);

/* ------------------------------------------------------------------ */
/* Frequency readout and control room                                 */
/* ------------------------------------------------------------------ */

export const FreqReadout: React.FC<{ hz: number; size?: number; label?: boolean }> = ({ hz, size = 220, label = true }) => {
  const c = hzColor(hz);
  return (
    <div style={{ textAlign: "center", fontFamily: fonts.mono }}>
      {label ? (
        <div style={{ color: "rgba(220,230,255,0.65)", fontSize: size * 0.13, letterSpacing: size * 0.03, marginBottom: size * 0.04 }}>SYSTEM FREQUENCY</div>
      ) : null}
      <div style={{ color: c, fontSize: size, fontWeight: 600, lineHeight: 1, textShadow: `0 0 ${size * 0.12}px ${c}88` }}>
        {hz.toFixed(2)}
        <span style={{ fontSize: size * 0.4, marginLeft: size * 0.08 }}>Hz</span>
      </div>
    </div>
  );
};

/** Wall of screens with the big frequency readout; operators at desks in the foreground. */
export const ControlRoom: React.FC<{ hz: number; alarm?: number; operatorLook?: number; reserves?: number; children?: React.ReactNode }> = ({
  hz,
  alarm = 0,
  operatorLook = 0,
  reserves = 1,
  children,
}) => {
  const f = useCurrentFrame();
  const load = Array.from({ length: 40 }, (_, i) => 200 - i * 3.2 - Math.sin(i / 3) * 8);
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#0a1022, #05070f)" }}>
      {/* wall */}
      <div style={{ position: "absolute", left: 120, right: 120, top: 120, height: 560, background: "#0c1428", border: "3px solid #1f2b4a" }} />
      {/* side screens */}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <rect x={150} y={160} width={420} height={240} fill="#081022" stroke="#2c3d66" strokeWidth={4} />
        <text x={170} y={195} fill="#8fa3d0" fontFamily="IBM Plex Mono" fontSize={20}>EASTERN LOAD · GW</text>
        <polyline points={load.map((v, i) => `${170 + i * 10},${v + 180 + (i > 30 ? -Math.sin(f / 10) * 2 : 0)}`).join(" ")} fill="none" stroke={colors.hzAmber} strokeWidth={4} />
        <rect x={150} y={420} width={420} height={230} fill="#081022" stroke="#2c3d66" strokeWidth={4} />
        <text x={170} y={455} fill="#8fa3d0" fontFamily="IBM Plex Mono" fontSize={20}>RESERVES</text>
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <rect key={i} x={175 + i * 62} y={600 - (120 - i * 16) * reserves} width={42} height={(120 - i * 16) * reserves} fill={reserves < 0.35 ? colors.hzRed : i < 4 ? "#3c7fcf" : colors.hzAmber} />
        ))}
        <rect x={1350} y={160} width={420} height={490} fill="#081022" stroke="#2c3d66" strokeWidth={4} />
        <text x={1370} y={195} fill="#8fa3d0" fontFamily="IBM Plex Mono" fontSize={20}>ALARMS</text>
        {["GEN 14 · LOW FUEL PRESS", "LINE 345 · HIGH LOAD", "TEMP −25°F · ZONE 4"].map((t, i) => (
          <text key={t} x={1370} y={250 + i * 46} fill={i === 0 && alarm > 0 ? colors.hzRed : "#6a7ba6"} fontFamily="IBM Plex Mono" fontSize={22}>
            {t}
          </text>
        ))}
        {/* center screen frame */}
        <rect x={600} y={160} width={720} height={490} fill="#040a18" stroke="#3a4f80" strokeWidth={5} />
        {alarm > 0 ? <rect x={600} y={160} width={720} height={490} fill={colors.hzRed} opacity={0.08 * alarm} /> : null}
      </svg>
      <div style={{ position: "absolute", left: 600, top: 160, width: 720, height: 490, display: "flex", justifyContent: "center", alignItems: "center" }}>
        <FreqReadout hz={hz} size={170} />
      </div>
      {/* desks and operators */}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <rect x={0} y={820} width={1920} height={260} fill="#121a2e" />
        <rect x={0} y={810} width={1920} height={18} fill="#1d2944" />
        {[
          [520, 0],
          [1330, 1],
        ].map(([x, i]) => {
          const tilt = interpolate(operatorLook, [0, 1], [0, i === 0 ? 12 : -12]);
          return (
            <g key={i}>
              {/* monitors */}
              <rect x={x - 220} y={700} width={150} height={100} fill="#0b1630" stroke="#2c3d66" strokeWidth={3} />
              <rect x={x + 70} y={700} width={150} height={100} fill="#0b1630" stroke="#2c3d66" strokeWidth={3} />
              <rect x={x - 210} y={712} width={130} height={8} fill="#3c7fcf" opacity={0.5} />
              <rect x={x + 80} y={712} width={100} height={8} fill={colors.hzGreen} opacity={0.5} />
              {/* operator from behind */}
              <path d={`M${x - 120},1080 Q${x - 115},870 ${x},860 Q${x + 115},870 ${x + 120},1080Z`} fill="#070a12" />
              <g transform={`rotate(${tilt}, ${x}, 850)`}>
                <ellipse cx={x} cy={800} rx={52} ry={62} fill="#070a12" />
              </g>
            </g>
          );
        })}
      </svg>
      {children}
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* Wall clock                                                          */
/* ------------------------------------------------------------------ */

/** Analog clock. `hours` is a decimal time (e.g. 15 = 3 p.m.). */
export const WallClock: React.FC<{ hours: number; size?: number }> = ({ hours, size = 460 }) => {
  const h = ((hours % 12) / 12) * 360;
  const m = ((hours % 1) * 360);
  return (
    <svg width={size} height={size} viewBox="-100 -100 200 200">
      <circle r={96} fill="#f1ead8" stroke="#1a1a1a" strokeWidth={6} />
      {Array.from({ length: 12 }, (_, i) => (
        <line key={i} x1={0} y1={-84} x2={0} y2={i % 3 === 0 ? -70 : -76} stroke="#1a1a1a" strokeWidth={i % 3 === 0 ? 5 : 3} transform={`rotate(${i * 30})`} />
      ))}
      <line x1={0} y1={8} x2={0} y2={-48} stroke="#1a1a1a" strokeWidth={7} strokeLinecap="round" transform={`rotate(${h})`} />
      <line x1={0} y1={10} x2={0} y2={-74} stroke="#1a1a1a" strokeWidth={4} strokeLinecap="round" transform={`rotate(${m})`} />
      <circle r={5} fill={colors.redBright} />
    </svg>
  );
};

/** Kitchen wall at dinner time: a thermostat being turned up, a pot steaming on the stove. */
export const Kitchen: React.FC<{ setpoint: number; turn: number; dark?: number }> = ({ setpoint, turn, dark = 0 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#e7c48d, #c79a62)" }}>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {/* wall tiles and counter */}
        {Array.from({ length: 14 }, (_, i) => (
          <line key={i} x1={1100 + i * 60} y1={520} x2={1100 + i * 60} y2={760} stroke="#b88c58" strokeWidth={2} />
        ))}
        <rect x={1060} y={760} width={860} height={40} fill="#3b2c22" />
        <rect x={1060} y={800} width={860} height={280} fill="#5a4030" />
        {/* stove and pot */}
        <rect x={1300} y={740} width={420} height={24} fill="#222" />
        <path d="M1380,620 L1640,620 L1620,742 L1400,742Z" fill="#8c9aa6" stroke="#1a1a1a" strokeWidth={4} />
        <rect x={1360} y={608} width={300} height={20} rx={8} fill="#6f7c88" stroke="#1a1a1a" strokeWidth={3} />
        {[0, 1, 2].map((i) => {
          const t = ((f + i * 25) % 75) / 75;
          return (
            <path
              key={i}
              d={`M${1460 + i * 50},${600 - t * 220} q20,-30 0,-60 q-20,-30 0,-60`}
              stroke="#fff"
              strokeWidth={10}
              fill="none"
              strokeLinecap="round"
              opacity={Math.sin(t * Math.PI) * 0.45}
            />
          );
        })}
        {/* window with the cold outside */}
        <rect x={140} y={140} width={520} height={420} fill="#1c2650" stroke="#4a3626" strokeWidth={18} />
        <line x1={400} y1={140} x2={400} y2={560} stroke="#4a3626" strokeWidth={12} />
        <rect x={140} y={500} width={520} height={60} fill={colors.snow} opacity={0.7} />
      </svg>
      {/* thermostat */}
      <div
        style={{
          position: "absolute",
          left: 790,
          top: 300,
          width: 300,
          height: 300,
          borderRadius: "50%",
          background: "radial-gradient(circle at 40% 35%, #f4f1ea, #c8c2b4)",
          border: "6px solid #1a1a1a",
          boxShadow: "8px 12px 0 rgba(0,0,0,0.25)",
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          rotate: `${turn * 40}deg`,
        }}
      >
        <div style={{ rotate: `${-turn * 40}deg`, fontFamily: fonts.mono, fontSize: 84, fontWeight: 600, color: "#d45a1a" }}>
          {Math.round(setpoint)}°
        </div>
        <div style={{ position: "absolute", top: 14, width: 10, height: 34, background: "#1a1a1a", borderRadius: 5 }} />
      </div>
      {dark > 0 ? <AbsoluteFill style={{ background: "#000", opacity: dark }} /> : null}
    </AbsoluteFill>
  );
};
