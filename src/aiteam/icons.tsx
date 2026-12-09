import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { rand } from "../gimli/three/toon";
import { colors, fonts } from "./theme";

const clampOpts = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const OUT = "#0c0f18";
export const AI = { white: "#eef6ff", cyan: "#5fd4ff", orange: "#ff9a2e", red: "#ff3b30", off: "#3a4050", green: "#3ccf6e", paper: "#f4f1e8" };

type P = { size?: number; style?: React.CSSProperties };

/** An AI agent chip: dark block with pins, glowing top. `arms` adds little arms (an agent that acts). */
export const ChipIcon: React.FC<P & { color?: string; glow?: number; arms?: number; face?: string }> = ({ size = 200, color = AI.cyan, glow = 1, arms = 0, face, style }) => (
  <svg width={size} height={size} viewBox="-60 -60 320 320" style={{ overflow: "visible", ...style }}>
    <defs>
      <radialGradient id={`g${color.slice(1)}`}>
        <stop offset="0%" stopColor={color} stopOpacity={0.55} />
        <stop offset="100%" stopColor={color} stopOpacity={0} />
      </radialGradient>
    </defs>
    {glow > 0 ? <circle cx={100} cy={100} r={150} fill={`url(#g${color.slice(1)})`} opacity={glow} /> : null}
    {[40, 80, 120, 160].map((p) => (
      <g key={p} fill="#262c3a" stroke={OUT} strokeWidth={4}>
        <rect x={p - 7} y={6} width={14} height={26} />
        <rect x={p - 7} y={168} width={14} height={26} />
        <rect x={6} y={p - 7} width={26} height={14} />
        <rect x={168} y={p - 7} width={26} height={14} />
      </g>
    ))}
    <rect x={28} y={28} width={144} height={144} rx={14} fill="#1c2230" stroke={OUT} strokeWidth={8} />
    <rect x={52} y={52} width={96} height={96} rx={8} fill={color} opacity={0.35 + 0.65 * glow} stroke={OUT} strokeWidth={5} />
    {face ? (
      <text x={100} y={118} textAnchor="middle" fontFamily={fonts.mono} fontWeight={700} fontSize={52} fill={OUT}>
        {face}
      </text>
    ) : null}
    {arms > 0 ? (
      <g stroke={color} strokeWidth={10} strokeLinecap="round" fill="none" opacity={arms}>
        <path d={`M172 100 L ${215 + 10 * arms} ${70 - 20 * arms} L ${240 + 10 * arms} ${60 - 25 * arms}`} />
        <path d={`M28 100 L ${-15 - 10 * arms} ${130 + 10 * arms}`} />
      </g>
    ) : null}
  </svg>
);

/** A monitor drone: a cyan eye. `scan` sweeps the pupil; `closed` shuts the lid. */
export const EyeIcon: React.FC<P & { scan?: number; closed?: number; color?: string }> = ({ size = 160, scan = 0, closed = 0, color = AI.cyan, style }) => (
  <svg width={size} height={size * 0.62} viewBox="0 0 200 124" style={style}>
    <path d="M10 62 Q100 -20 190 62 Q100 144 10 62 Z" fill="#0f1a2c" stroke={color} strokeWidth={8} />
    <circle cx={100 + Math.sin(scan * Math.PI * 2) * 34} cy={62} r={26} fill={color} opacity={1 - closed} />
    <circle cx={100 + Math.sin(scan * Math.PI * 2) * 34} cy={62} r={10} fill="#0f1a2c" opacity={1 - closed} />
    {closed > 0 ? <path d={`M10 62 Q100 ${-20 + 82 * closed} 190 62`} fill="#0f1a2c" stroke={color} strokeWidth={8} /> : null}
  </svg>
);

/** Database cylinder; `crumble` 0–1 breaks it into falling blocks. */
export const DatabaseIcon: React.FC<P & { crumble?: number; color?: string; label?: string }> = ({ size = 200, crumble = 0, color = "#8fb6e8", label, style }) => {
  const rows = 4;
  return (
    <svg width={size} height={size * 1.2} viewBox="0 0 200 240" style={{ overflow: "visible", ...style }}>
      {Array.from({ length: rows }, (_, r) =>
        Array.from({ length: 4 }, (_, c) => {
          const k = r * 4 + c;
          const fall = Math.max(0, crumble * 1.6 - rand(k + 3) * 0.6);
          const dx = (rand(k) - 0.5) * 120 * fall;
          const dy = fall * fall * 220;
          return (
            <rect key={k} x={20 + c * 40 + dx} y={40 + r * 45 + dy} width={40} height={45} fill={color} stroke={OUT} strokeWidth={4} opacity={1 - Math.min(1, fall * 0.9)} transform={`rotate(${fall * (rand(k + 7) - 0.5) * 140} ${40 + c * 40} ${62 + r * 45})`} />
          );
        }),
      )}
      <ellipse cx={100} cy={40} rx={80} ry={22} fill="#b9d3f2" stroke={OUT} strokeWidth={5} opacity={1 - crumble} />
      {label ? (
        <text x={100} y={150} textAnchor="middle" fontFamily={fonts.mono} fontWeight={700} fontSize={30} fill={OUT} opacity={1 - crumble}>
          {label}
        </text>
      ) : null}
    </svg>
  );
};

/** Stopwatch showing `sec` seconds. */
export const Stopwatch: React.FC<P & { sec: number; color?: string }> = ({ size = 300, sec, color = AI.red, style }) => (
  <svg width={size} height={size} viewBox="0 0 200 200" style={style}>
    <rect x={88} y={4} width={24} height={20} fill="#cfd6e4" stroke={OUT} strokeWidth={4} />
    <circle cx={100} cy={112} r={80} fill="#f4f1e8" stroke={OUT} strokeWidth={8} />
    {Array.from({ length: 12 }, (_, i) => {
      const a = (i / 12) * Math.PI * 2;
      return <line key={i} x1={100 + Math.sin(a) * 64} y1={112 - Math.cos(a) * 64} x2={100 + Math.sin(a) * 72} y2={112 - Math.cos(a) * 72} stroke={OUT} strokeWidth={4} />;
    })}
    <path d={`M100 112 L ${100 + Math.sin((sec / 60) * Math.PI * 2) * 62} ${112 - Math.cos((sec / 60) * Math.PI * 2) * 62}`} stroke={color} strokeWidth={7} strokeLinecap="round" />
    <path d={`M100 112 L100 48 A64 64 0 ${sec > 30 ? 1 : 0} 1 ${100 + Math.sin((sec / 60) * Math.PI * 2) * 64} ${112 - Math.cos((sec / 60) * Math.PI * 2) * 64} Z`} fill={color} opacity={0.25} />
    <circle cx={100} cy={112} r={7} fill={OUT} />
  </svg>
);

/** Padlock: `open` 0–1 lifts the shackle. */
export const LockIcon: React.FC<P & { open?: number; color?: string }> = ({ size = 160, open = 0, color = colors.gold, style }) => (
  <svg width={size} height={size * 1.2} viewBox="0 0 160 192" style={style}>
    <path d={`M40 ${86 - open * 30} V${56 - open * 30} A40 40 0 0 1 120 ${56 - open * 30} V${86 - open * 30 + (open > 0 ? 0 : 0)}`} fill="none" stroke="#c9ced8" strokeWidth={16} />
    <rect x={18} y={84} width={124} height={100} rx={10} fill={color} stroke={OUT} strokeWidth={7} />
    <circle cx={80} cy={124} r={12} fill={OUT} />
    <rect x={74} y={128} width={12} height={28} fill={OUT} />
  </svg>
);

/** On/off lever switch. on = 1 up (ON), 0 down (OFF). */
export const SwitchIcon: React.FC<P & { on: number; label?: boolean }> = ({ size = 200, on, label = true, style }) => (
  <svg width={size} height={size * 1.3} viewBox="0 0 200 260" style={style}>
    <rect x={30} y={20} width={140} height={220} rx={14} fill="#2a3142" stroke={OUT} strokeWidth={8} />
    <rect x={80} y={60} width={40} height={140} rx={8} fill="#141924" />
    <g transform={`rotate(${interpolate(on, [0, 1], [35, -35])} 100 130)`}>
      <rect x={90} y={50} width={20} height={80} fill="#cfd6e4" stroke={OUT} strokeWidth={4} />
      <circle cx={100} cy={48} r={20} fill={on > 0.5 ? AI.green : AI.red} stroke={OUT} strokeWidth={5} />
    </g>
    {label ? (
      <>
        <text x={100} y={44} textAnchor="middle" fontFamily={fonts.mono} fontWeight={700} fontSize={22} fill={on > 0.5 ? AI.green : "#6b7385"}>
          ON
        </text>
        <text x={100} y={228} textAnchor="middle" fontFamily={fonts.mono} fontWeight={700} fontSize={22} fill={on > 0.5 ? "#6b7385" : AI.red}>
          OFF
        </text>
      </>
    ) : null}
  </svg>
);

/** A report card with a big grade. */
export const ReportCard: React.FC<{ grade: string; size?: number; stamp?: number; style?: React.CSSProperties; color?: string }> = ({ grade, size = 220, stamp = 1, style, color = AI.green }) => (
  <div style={{ width: size, height: size * 1.25, background: AI.paper, border: `4px solid ${OUT}`, boxShadow: "8px 10px 0 rgba(0,0,0,0.4)", position: "relative", ...style }}>
    {[0.18, 0.3, 0.42, 0.54].map((y) => (
      <div key={y} style={{ position: "absolute", left: size * 0.12, top: size * 1.25 * y, width: size * (0.45 + 0.2 * (y % 0.24)), height: size * 0.035, background: "#9aa3b5" }} />
    ))}
    <div style={{ position: "absolute", right: size * 0.08, bottom: size * 0.06, fontFamily: fonts.serif, fontWeight: 700, fontSize: size * 0.5, color, opacity: stamp, scale: String(1.4 - 0.4 * stamp), rotate: "-10deg" }}>{grade}</div>
  </div>
);

/** A chat bubble with text. */
export const Bubble: React.FC<{ children: React.ReactNode; color?: string; tail?: "left" | "right"; size?: number; style?: React.CSSProperties }> = ({ children, color = AI.white, tail = "left", size = 40, style }) => (
  <div style={{ position: "relative", background: color, color: OUT, fontFamily: fonts.mono, fontWeight: 600, fontSize: size, padding: `${size * 0.45}px ${size * 0.7}px`, borderRadius: size * 0.5, border: `4px solid ${OUT}`, boxShadow: "8px 10px 0 rgba(0,0,0,0.35)", ...style }}>
    {children}
    <div style={{ position: "absolute", bottom: -size * 0.5, [tail]: size * 0.8, width: 0, height: 0, borderLeft: `${size * 0.4}px solid transparent`, borderRight: `${size * 0.4}px solid transparent`, borderTop: `${size * 0.55}px solid ${OUT}` }} />
  </div>
);

/** A wall of orange digits (neuralese), seeded; `p` reveals it, `scroll` moves it. */
export const NumberWall: React.FC<{ p?: number; scroll?: number; rows?: number; cols?: number; size?: number; color?: string; seed?: number; style?: React.CSSProperties }> = ({ p = 1, scroll = 0, rows = 12, cols = 40, size = 34, color = AI.orange, seed = 1, style }) => {
  const lines = [];
  const off = Math.floor(scroll);
  for (let r = 0; r < rows; r++) {
    let s = "";
    for (let c = 0; c < cols; c++) {
      const v = rand((r + off) * 131 + c * 7 + seed * 1000);
      s += v < 0.08 ? " " : v < 0.16 ? "." : String(Math.floor(rand((r + off) * 17 + c * 3 + seed) * 10));
    }
    const vis = Math.max(0, Math.min(1, p * (rows + 4) - r));
    lines.push(
      <div key={r} style={{ opacity: vis * (0.55 + 0.45 * rand(r + off + seed)) }}>
        {s}
      </div>,
    );
  }
  return <div style={{ fontFamily: fonts.mono, fontSize: size, lineHeight: 1.15, color, whiteSpace: "pre", textShadow: `0 0 12px ${color}88`, ...style }}>{lines}</div>;
};

/** A message packet travelling between two points (2D): white bubble or orange digits. */
export const Packet: React.FC<{ x: number; y: number; mode: "white" | "orange" | "red"; size?: number; text?: string }> = ({ x, y, mode, size = 1, text }) =>
  mode === "white" ? (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", background: AI.white, border: `3px solid ${OUT}`, borderRadius: 10, padding: `${6 * size}px ${12 * size}px`, fontFamily: fonts.mono, fontSize: 22 * size, fontWeight: 600, color: OUT, whiteSpace: "nowrap", boxShadow: "4px 5px 0 rgba(0,0,0,0.35)" }}>
      {text ?? "▬▬ ▬▬▬ ▬"}
    </div>
  ) : (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", fontFamily: fonts.mono, fontSize: 26 * size, fontWeight: 700, color: mode === "red" ? AI.red : AI.orange, textShadow: `0 0 10px ${mode === "red" ? AI.red : AI.orange}`, whiteSpace: "nowrap" }}>
      {text ?? "0.73 -1.2 4.08"}
    </div>
  );

/** Stream of packets flowing from (x1,y1) to (x2,y2) along a gentle arc. */
export const PacketStream: React.FC<{ x1: number; y1: number; x2: number; y2: number; mode: "white" | "orange" | "red"; t: number; n?: number; lift?: number; size?: number; texts?: string[]; p?: number }> = ({ x1, y1, x2, y2, mode, t, n, lift = 120, size = 1, texts, p = 1 }) => {
  const count = n ?? (mode === "white" ? 2 : 6);
  const items = [];
  for (let k = 0; k < count; k++) {
    const u = (t * (mode === "white" ? 0.35 : 0.7) + k / count) % 1;
    if (u > p) continue;
    const x = x1 + (x2 - x1) * u;
    const y = y1 + (y2 - y1) * u - Math.sin(Math.PI * u) * lift;
    const fade = Math.min(1, u * 8, (1 - u) * 8);
    items.push(
      <div key={k} style={{ opacity: fade }}>
        <Packet x={x} y={y} mode={mode} size={size} text={texts ? texts[k % texts.length] : mode === "white" ? undefined : String(rand(k + 3)).slice(2, 9)} />
      </div>,
    );
  }
  const path = `M${x1} ${y1} Q ${(x1 + x2) / 2} ${(y1 + y2) / 2 - lift * 2} ${x2} ${y2}`;
  return (
    <>
      <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
        <path d={path} fill="none" stroke={mode === "white" ? "#cfe6ff" : mode === "orange" ? AI.orange : AI.red} strokeWidth={3} strokeDasharray="10 10" opacity={0.5 * p} />
      </svg>
      {items}
    </>
  );
};

/** Generic plain paper card (blog post, paper title page, headline) with no logos. */
export const PaperCard: React.FC<{ top: string; title: React.ReactNode; sub?: string; p?: number; w?: number; x?: number; y?: number; rot?: number; size?: number }> = ({ top, title, sub, p = 1, w = 1200, x = 960, y = 440, rot = -1, size = 64 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, translate: `-50% ${-50 + (1 - p) * 8}%`, rotate: `${rot}deg`, background: "#f7f5ef", color: OUT, padding: "30px 48px 38px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", opacity: p }}>
    <div style={{ fontFamily: fonts.mono, fontSize: 26, letterSpacing: 3, color: "#555", borderBottom: "3px solid #1a1a1a", paddingBottom: 12, marginBottom: 22, fontWeight: 600 }}>{top}</div>
    <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: size, lineHeight: 1.1 }}>{title}</div>
    {sub ? <div style={{ fontFamily: fonts.mono, fontSize: 28, color: "#444", marginTop: 20, letterSpacing: 1 }}>{sub}</div> : null}
  </div>
);

/** A black terminal box with monospace lines (each line can have its own reveal frame). */
export const Terminal: React.FC<{ lines: { text: string; at: number; color?: string }[]; x?: number; y?: number; w?: number; size?: number; title?: string }> = ({ lines, x = 960, y = 420, w = 1300, size = 40, title = "agent-log" }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, translate: "-50% -50%", background: "rgba(6,9,16,0.95)", border: "2px solid rgba(255,255,255,0.25)", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)" }}>
      <div style={{ fontFamily: fonts.mono, fontSize: 22, color: "#8d97ab", padding: "10px 20px", borderBottom: "1px solid rgba(255,255,255,0.15)", letterSpacing: 2 }}>● ● ●  {title}</div>
      <div style={{ padding: "22px 30px", fontFamily: fonts.mono, fontSize: size, lineHeight: 1.5 }}>
        {lines.map((l, i) => {
          const n = Math.max(0, Math.min(l.text.length, Math.floor((f - l.at) / 1.2)));
          return (
            <div key={i} style={{ color: l.color ?? AI.white, minHeight: size * 1.5, whiteSpace: "pre-wrap" }}>
              {l.text.slice(0, n)}
            </div>
          );
        })}
      </div>
    </div>
  );
};

/** Faceless toon person (bust), for engineers and crowds. */
export const Person: React.FC<{ x: number; y: number; s?: number; color?: string; hood?: boolean; flip?: boolean }> = ({ x, y, s = 1, color = "#5a6a88", hood, flip }) => (
  <svg width={160 * s} height={200 * s} viewBox="0 0 160 200" style={{ position: "absolute", left: x, top: y, translate: "-50% -100%", scale: flip ? "-1 1" : undefined }}>
    <path d="M10 200 Q14 120 80 112 Q146 120 150 200 Z" fill={color} stroke={OUT} strokeWidth={6} />
    {hood ? <path d="M34 112 Q30 20 80 18 Q130 20 126 112 Z" fill={color} stroke={OUT} strokeWidth={6} /> : null}
    <circle cx={80} cy={70} r={hood ? 34 : 42} fill={hood ? "#1a1d26" : "#c9a68a"} stroke={OUT} strokeWidth={6} />
    {!hood ? <path d="M38 62 Q44 22 80 24 Q118 22 122 62 Q100 44 80 46 Q58 44 38 62 Z" fill="#2c2420" /> : null}
  </svg>
);

/** A dark backdrop with a faint circuit pattern. */
export const CircuitBg: React.FC<{ children?: React.ReactNode; tint?: string }> = ({ children, tint = "#0b1329" }) => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 42%, #16254a 0%, ${tint} 72%)` }}>
    <svg width={1920} height={1080} style={{ position: "absolute", opacity: 0.12 }}>
      {Array.from({ length: 40 }, (_, i) => {
        const x = rand(i) * 1920;
        const y = rand(i + 50) * 1080;
        const l = 80 + rand(i + 9) * 200;
        return <path key={i} d={`M${x} ${y} h${l} v${rand(i + 3) > 0.5 ? 60 : -60} h${l / 2}`} fill="none" stroke="#7fb4ff" strokeWidth={2} />;
      })}
      {Array.from({ length: 40 }, (_, i) => (
        <circle key={i} cx={rand(i) * 1920} cy={rand(i + 50) * 1080} r={5} fill="#7fb4ff" />
      ))}
    </svg>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 50%, rgba(3,6,15,0.6) 100%)" }} />
    {children}
  </AbsoluteFill>
);

/** A horizontal bar for simple charts. */
export const Bar: React.FC<{ label: string; value: string; p: number; frac: number; y: number; color?: string; x?: number; w?: number }> = ({ label, value, p, frac, y, color = AI.orange, x = 360, w = 1100 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w + 400 }}>
    <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: AI.white, letterSpacing: 2, marginBottom: 10, opacity: Math.min(1, p * 3) }}>{label}</div>
    <div style={{ display: "flex", alignItems: "center", gap: 24 }}>
      <div style={{ height: 56, width: w * frac * interpolate(p, [0, 1], [0, 1], clampOpts), background: color, border: `3px solid ${OUT}`, boxShadow: "6px 6px 0 rgba(0,0,0,0.35)" }} />
      <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 44, color, opacity: p }}>{value}</div>
    </div>
  </div>
);
