import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { rand } from "../gimli/three/toon";
import { useEnter } from "../grid/ui";
import { colors, fonts } from "./theme";

const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const OUT = "#0c0f18";
export const ramp = (f: number, a: number, b: number, from = 0, to = 1) => interpolate(f, [a, b], [from, to], { ...C, easing: Easing.inOut(Easing.cubic) });

/** Navy grid backdrop with a soft vignette. */
export const Navy: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill
    style={{
      backgroundColor: colors.navy,
      backgroundImage: `radial-gradient(ellipse at 50% 42%, rgba(60,90,160,0.20) 0%, rgba(0,0,0,0) 62%), linear-gradient(${colors.grid} 1px, transparent 1px), linear-gradient(90deg, ${colors.grid} 1px, transparent 1px)`,
      backgroundSize: "100% 100%, 60px 60px, 60px 60px",
    }}
  >
    {children}
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.45) 100%)", pointerEvents: "none" }} />
  </AbsoluteFill>
);

/** Big label line (mono, boxed), centered at x. */
export const Caption: React.FC<{ children: React.ReactNode; x?: number; y: number; from?: number; size?: number; color?: string; bg?: boolean }> = ({ children, x = 960, y, from = 0, size = 50, color = colors.white, bg = true }) => {
  const p = useEnter(from);
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        translate: `-50% ${-50 + (1 - p) * 30}%`,
        opacity: p,
        fontFamily: fonts.mono,
        fontWeight: 600,
        fontSize: size,
        letterSpacing: size * 0.07,
        color,
        whiteSpace: "nowrap",
        background: bg ? "rgba(0,0,0,0.72)" : undefined,
        border: bg ? "1px solid rgba(255,255,255,0.22)" : undefined,
        padding: bg ? `${size * 0.2}px ${size * 0.5}px` : undefined,
      }}
    >
      {children}
    </div>
  );
};

/**
 * A number box: a container whose width shows its size. `value` is drawn inside; when
 * `overflow` > 0 the digits spill past the right edge in red and the box bulges.
 */
export const NumberBox: React.FC<{
  x: number;
  y: number;
  w: number;
  h?: number;
  label: string;
  value?: string;
  color?: string;
  overflow?: number;
  lid?: string;
  p?: number;
  guard?: number;
  size?: number;
}> = ({ x, y, w, h = 150, label, value = "", color = colors.gold, overflow = 0, lid, p = 1, guard = 0, size = 64 }) => {
  const bulge = 1 + 0.06 * overflow;
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p, scale: String(0.9 + 0.1 * p) }}>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 3, color: colors.white, marginBottom: 12, textAlign: "center" }}>{label}</div>
      {lid ? (
        <div style={{ width: w + 24, marginLeft: -12, background: "#2a2f3a", border: `5px solid ${OUT}`, color: colors.white, fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, textAlign: "center", padding: "6px 0", letterSpacing: 3 }}>{lid}</div>
      ) : null}
      <div
        style={{
          position: "relative",
          width: w,
          height: h,
          background: "rgba(10,14,26,0.9)",
          border: `8px solid ${overflow > 0.05 ? colors.alert : color}`,
          boxShadow: `12px 14px 0 rgba(0,0,0,0.45)${guard > 0 ? `, 0 0 0 ${10 * guard}px ${colors.ok}` : ""}`,
          scale: `${bulge} ${1 + 0.1 * overflow}`,
          display: "flex",
          alignItems: "center",
          justifyContent: "flex-start",
          overflow: "visible",
        }}
      >
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: size, color: colors.white, paddingLeft: 26, whiteSpace: "nowrap", letterSpacing: 2 }}>
          {overflow > 0 ? (
            <>
              <span>{value.slice(0, 5)}</span>
              <span style={{ color: colors.alert }}>{value.slice(5)}</span>
            </>
          ) : (
            value
          )}
        </div>
      </div>
    </div>
  );
};

/** The inertial reference box (SRI): gray avionics box with a status LED and a tag. */
export const SriBox: React.FC<{ x: number; y: number; s?: number; tag?: string; led?: "green" | "amber" | "red" | "off"; dark?: number; label?: string; p?: number; code?: string }> = ({ x, y, s = 1, tag, led = "green", dark = 0, label = "SRI", p = 1, code }) => {
  const ledColor = { green: colors.ok, amber: colors.amber, red: colors.alert, off: "#30343c" }[led];
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p, scale: String(s * (0.9 + 0.1 * p)) }}>
      <svg width={360} height={260} viewBox="0 0 360 260" style={{ overflow: "visible" }}>
        <path d="M40 60 L300 60 L340 30 L80 30 Z" fill="#9aa2ad" stroke={OUT} strokeWidth={6} strokeLinejoin="round" />
        <path d="M300 60 L340 30 L340 200 L300 230 Z" fill="#6f7782" stroke={OUT} strokeWidth={6} strokeLinejoin="round" />
        <rect x={40} y={60} width={260} height={170} fill="#868e99" stroke={OUT} strokeWidth={6} />
        {[0, 1, 2, 3, 4].map((k) => (
          <line key={k} x1={60} y1={100 + k * 22} x2={190} y2={100 + k * 22} stroke="#5d646e" strokeWidth={6} strokeLinecap="round" />
        ))}
        <rect x={210} y={90} width={70} height={50} rx={6} fill="#1b1f26" stroke={OUT} strokeWidth={4} />
        <text x={245} y={124} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={22} fill="#cfd6e0" textAnchor="middle">
          {label}
        </text>
        <circle cx={245} cy={185} r={18} fill={ledColor} stroke={OUT} strokeWidth={5} />
        {led !== "off" ? <circle cx={245} cy={185} r={30} fill={ledColor} opacity={0.25} /> : null}
        {dark > 0 ? <rect x={36} y={26} width={310} height={210} fill="#05070c" opacity={0.55 * dark} /> : null}
      </svg>
      {tag ? (
        <div style={{ position: "absolute", left: 170, top: -30, translate: "-50% -50%", fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, letterSpacing: 4, color: colors.white, background: "rgba(0,0,0,0.75)", border: "1px solid rgba(255,255,255,0.25)", padding: "4px 16px", whiteSpace: "nowrap" }}>{tag}</div>
      ) : null}
      {code ? (
        <div style={{ position: "absolute", left: 170, top: 285, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 26, color: colors.termGreen, background: colors.term, border: "2px solid rgba(255,255,255,0.2)", padding: "4px 14px", whiteSpace: "nowrap" }}>{code}</div>
      ) : null}
    </div>
  );
};

/** Flight computer box (OBC). */
export const ObcBox: React.FC<{ x: number; y: number; s?: number; p?: number; alert?: number; text?: string }> = ({ x, y, s = 1, p = 1, alert = 0, text = "FLIGHT COMPUTER" }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p, scale: String(s) }}>
    <div style={{ width: 330, height: 200, background: "#2b3344", border: `6px solid ${OUT}`, boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 14 }}>
      <div style={{ width: 250, height: 70, background: alert > 0.5 ? "#3a0d0d" : "#0d1a12", border: `3px solid ${OUT}`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 26, color: alert > 0.5 ? colors.termRed : colors.termGreen }}>{alert > 0.5 ? "CORRECTING" : "STEERING"}</div>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 24, letterSpacing: 2, color: "#cfd6e0" }}>{text}</div>
    </div>
  </div>
);

/** A dark terminal panel with lines that type on at their own frames. */
export const Term: React.FC<{ lines: { text: string; at: number; color?: string }[]; x?: number; y?: number; w?: number; size?: number; title?: string; perChar?: number }> = ({ lines, x = 960, y = 420, w = 1300, size = 40, title = "SRI · flight software", perChar = 1 }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, translate: "-50% -50%", background: colors.term, border: "2px solid rgba(255,255,255,0.25)", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)" }}>
      <div style={{ fontFamily: fonts.mono, fontSize: 22, color: "#8d97ab", padding: "10px 20px", borderBottom: "1px solid rgba(255,255,255,0.15)", letterSpacing: 2 }}>● ● ●  {title}</div>
      <div style={{ padding: "20px 30px", fontFamily: fonts.mono, fontSize: size, lineHeight: 1.45 }}>
        {lines.map((l, i) => {
          const n = Math.max(0, Math.min(l.text.length, Math.floor((f - l.at) / perChar)));
          return (
            <div key={i} style={{ color: l.color ?? colors.termGreen, minHeight: size * 1.45, whiteSpace: "pre" }}>
              {l.text.slice(0, n)}
            </div>
          );
        })}
      </div>
    </div>
  );
};

/** A parchment document with a title and ruled lines; `rows` can highlight or strike lines. */
export const Doc: React.FC<{
  x?: number;
  y?: number;
  w?: number;
  title: string;
  sub?: string;
  rows?: { text: string; mark?: "hl" | "strike" | "blank" | "red"; at?: number; strikeAt?: number }[];
  p?: number;
  rot?: number;
  size?: number;
}> = ({ x = 960, y = 450, w = 1100, title, sub, rows = [], p = 1, rot = -1, size = 38 }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, translate: `-50% ${-50 + (1 - p) * 6}%`, rotate: `${rot}deg`, opacity: p, background: colors.parchment, color: colors.ink, padding: "34px 52px 40px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84" }}>
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 52, lineHeight: 1.1, borderBottom: "3px solid #1a1a1a", paddingBottom: 14 }}>{title}</div>
      {sub ? <div style={{ fontFamily: fonts.mono, fontSize: 24, color: "#5a4a30", letterSpacing: 3, marginTop: 10 }}>{sub}</div> : null}
      <div style={{ marginTop: 18 }}>
        {rows.map((r, i) => {
          const vis = r.at === undefined ? 1 : interpolate(f, [r.at, r.at + 10], [0, 1], C);
          const strike = r.strikeAt === undefined ? 0 : interpolate(f, [r.strikeAt, r.strikeAt + 12], [0, 1], C);
          return (
            <div key={i} style={{ position: "relative", fontFamily: fonts.mono, fontWeight: 600, fontSize: size, lineHeight: 1.6, opacity: vis, color: r.mark === "red" ? colors.redBright : r.mark === "blank" ? "#9a8f72" : colors.ink, background: r.mark === "hl" ? "rgba(240,200,60,0.55)" : undefined, padding: "0 8px" }}>
              {r.text}
              {strike > 0 ? <div style={{ position: "absolute", left: 0, top: "52%", height: 6, width: `${strike * 100}%`, background: colors.redBright }} /> : null}
            </div>
          );
        })}
      </div>
    </div>
  );
};

/** Load gauge (0–100%) with a red line. */
export const Gauge: React.FC<{ x: number; y: number; value: number; red?: number; label?: string; p?: number; size?: number }> = ({ x, y, value, red = 80, label = "CPU LOAD", p = 1, size = 460 }) => {
  const a = (v: number) => Math.PI * (1 - v / 100);
  const r = 170;
  const pt = (v: number, rr = r): [number, number] => [200 + Math.cos(a(v)) * rr, 210 - Math.sin(a(v)) * rr];
  const [nx, ny] = pt(value, 150);
  const [r1x, r1y] = pt(red, r + 20);
  const [r2x, r2y] = pt(red, r - 30);
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p }}>
      <svg width={size} height={size * 0.62} viewBox="0 0 400 248">
        <path d={`M ${pt(0)[0]} ${pt(0)[1]} A ${r} ${r} 0 0 1 ${pt(red)[0]} ${pt(red)[1]}`} fill="none" stroke="#3b4660" strokeWidth={28} />
        <path d={`M ${pt(red)[0]} ${pt(red)[1]} A ${r} ${r} 0 0 1 ${pt(100)[0]} ${pt(100)[1]}`} fill="none" stroke="#7a2422" strokeWidth={28} />
        <line x1={r1x} y1={r1y} x2={r2x} y2={r2y} stroke={colors.alert} strokeWidth={8} />
        <line x1={200} y1={210} x2={nx} y2={ny} stroke={value > red ? colors.alert : colors.white} strokeWidth={10} strokeLinecap="round" />
        <circle cx={200} cy={210} r={16} fill={colors.white} stroke={OUT} strokeWidth={5} />
        <text x={200} y={246} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={26} fill={colors.white} textAnchor="middle" letterSpacing={3}>
          {label} {Math.round(value)}%
        </text>
      </svg>
    </div>
  );
};

/** Faceless toon person (bust). */
export const Person: React.FC<{ x: number; y: number; s?: number; color?: string; flip?: boolean; opacity?: number }> = ({ x, y, s = 1, color = "#5a6a88", flip, opacity = 1 }) => (
  <svg width={160 * s} height={200 * s} viewBox="0 0 160 200" style={{ position: "absolute", left: x, top: y, translate: "-50% -100%", scale: flip ? "-1 1" : undefined, opacity }}>
    <path d="M10 200 Q14 120 80 112 Q146 120 150 200 Z" fill={color} stroke={OUT} strokeWidth={6} />
    <circle cx={80} cy={70} r={42} fill="#c9a68a" stroke={OUT} strokeWidth={6} />
    <path d="M38 62 Q44 22 80 24 Q118 22 122 62 Q100 44 80 46 Q58 44 38 62 Z" fill="#2c2420" />
  </svg>
);

/** Speech bubble. */
export const Bubble: React.FC<{ x: number; y: number; children: React.ReactNode; p?: number; size?: number; tail?: "left" | "right" | "down" }> = ({ x, y, children, p = 1, size = 48, tail = "down" }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -100%", opacity: p, scale: String(0.8 + 0.2 * p) }}>
    <div style={{ background: "#f7f5ef", color: colors.ink, border: `5px solid ${OUT}`, borderRadius: 24, padding: "18px 34px", fontFamily: fonts.serif, fontWeight: 700, fontSize: size, whiteSpace: "nowrap", boxShadow: "10px 12px 0 rgba(0,0,0,0.4)" }}>{children}</div>
    <svg width={60} height={40} style={{ position: "absolute", left: tail === "left" ? 30 : tail === "right" ? "calc(100% - 90px)" : "calc(50% - 30px)", top: "100%", marginTop: -5 }}>
      <path d="M0 0 L60 0 L18 38 Z" fill="#f7f5ef" stroke={OUT} strokeWidth={5} strokeLinejoin="round" />
      <rect x={4} y={-6} width={52} height={8} fill="#f7f5ef" />
    </svg>
  </div>
);

/** Two-dimensional plot frame with polyline series drawn up to reveal p. */
export const Plot: React.FC<{
  x?: number;
  y?: number;
  w?: number;
  h?: number;
  p: number;
  series: { color: string; fn: (t: number) => number; label?: string; width?: number; dash?: boolean }[];
  xLabel?: string;
  yLabel?: string;
  limit?: { v: number; label: string };
}> = ({ x = 960, y = 470, w = 1300, h = 600, p, series, xLabel, yLabel, limit }) => {
  const N = 80;
  const X = (t: number) => 90 + t * (w - 130);
  const Y = (v: number) => h - 60 - v * (h - 110);
  return (
    <svg width={w} height={h} style={{ position: "absolute", left: x - w / 2, top: y - h / 2, overflow: "visible" }}>
      <rect x={0} y={0} width={w} height={h} fill="rgba(6,10,22,0.6)" stroke="rgba(255,255,255,0.2)" strokeWidth={2} />
      <line x1={90} y1={h - 60} x2={w - 30} y2={h - 60} stroke="#cfd6e4" strokeWidth={4} />
      <line x1={90} y1={30} x2={90} y2={h - 60} stroke="#cfd6e4" strokeWidth={4} />
      {xLabel ? (
        <text x={w - 40} y={h - 18} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={26} fill="#cfd6e4" textAnchor="end" letterSpacing={2}>
          {xLabel}
        </text>
      ) : null}
      {yLabel ? (
        <text x={104} y={56} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={26} fill="#cfd6e4" letterSpacing={2}>
          {yLabel}
        </text>
      ) : null}
      {limit ? (
        <g>
          <line x1={90} y1={Y(limit.v)} x2={w - 30} y2={Y(limit.v)} stroke={colors.alert} strokeWidth={5} strokeDasharray="18 12" />
          <text x={w - 40} y={Y(limit.v) - 14} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={colors.alert} textAnchor="end" letterSpacing={2}>
            {limit.label}
          </text>
        </g>
      ) : null}
      {series.map((s, i) => {
        const pts = Array.from({ length: N + 1 }, (_, k) => k / N)
          .filter((t) => t <= p)
          .map((t) => `${X(t)},${Y(s.fn(t))}`)
          .join(" ");
        const last = Math.min(p, 1);
        return (
          <g key={i}>
            <polyline points={pts} fill="none" stroke={s.color} strokeWidth={s.width ?? 9} strokeLinejoin="round" strokeLinecap="round" strokeDasharray={s.dash ? "16 12" : undefined} />
            {p > 0.02 ? <circle cx={X(last)} cy={Y(s.fn(last))} r={13} fill={s.color} stroke="#000" strokeWidth={3} /> : null}
            {s.label && p > 0.3 ? (
              <text x={X(last) + 22} y={Y(s.fn(last)) + 10} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={s.color} letterSpacing={2}>
                {s.label}
              </text>
            ) : null}
          </g>
        );
      })}
    </svg>
  );
};

/** Flight clock (T+ seconds from main-engine ignition), top-left. */
export const FlightClock: React.FC<{ t: number; red?: boolean; p?: number }> = ({ t, red, p = 1 }) => (
  <div style={{ position: "absolute", top: 76, left: 80, opacity: p, background: "rgba(0,0,0,0.78)", border: "1px solid rgba(255,255,255,0.25)", padding: "10px 24px", fontFamily: fonts.mono, fontWeight: 600, color: red ? colors.alert : colors.white }}>
    <div style={{ fontSize: 22, letterSpacing: 3, color: "#aab3c5" }}>FROM IGNITION</div>
    <div style={{ fontSize: 54, letterSpacing: 3 }}>T+{t.toFixed(1).padStart(4, "0")} S</div>
  </div>
);

/** A green check or red cross mark that draws on. */
export const Mark: React.FC<{ x: number; y: number; kind: "check" | "cross"; p: number; size?: number }> = ({ x, y, kind, p, size = 90 }) => (
  <svg width={size} height={size} viewBox="0 0 100 100" style={{ position: "absolute", left: x, top: y, translate: "-50% -50%" }}>
    {kind === "check" ? (
      <path d="M18 54 L40 76 L84 24" fill="none" stroke={colors.ok} strokeWidth={14} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={100} strokeDashoffset={100 * (1 - p)} />
    ) : (
      <path d="M22 22 L78 78 M78 22 L22 78" fill="none" stroke={colors.alert} strokeWidth={14} strokeLinecap="round" strokeDasharray={160} strokeDashoffset={160 * (1 - p)} />
    )}
  </svg>
);

/** Rocket side-view icon (2D), facing up; `kind` 4 or 5. */
export const RocketGlyph: React.FC<{ kind: 4 | 5; x: number; y: number; h?: number; color?: string; flame?: number; p?: number }> = ({ kind, x, y, h = 420, color = colors.rocket, flame = 0, p = 1 }) => {
  const s = h / 420;
  return (
    <svg width={200 * s} height={(420 + 120) * s} viewBox="0 0 200 540" style={{ position: "absolute", left: x, top: y, translate: "-50% -100%", opacity: p, overflow: "visible" }}>
      {flame > 0 ? <path d={`M85 420 L100 ${420 + 110 * flame} L115 420 Z`} fill={colors.flame} /> : null}
      {kind === 5 ? (
        <g stroke={OUT} strokeWidth={6} strokeLinejoin="round">
          <rect x={72} y={110} width={56} height={300} fill={color} />
          <path d="M72 110 L72 70 Q100 10 128 70 L128 110 Z" fill={color} />
          <rect x={30} y={170} width={36} height={240} fill={color} />
          <path d="M30 170 L48 130 L66 170 Z" fill={color} />
          <rect x={134} y={170} width={36} height={240} fill={color} />
          <path d="M134 170 L152 130 L170 170 Z" fill={color} />
          <rect x={72} y={290} width={56} height={10} fill={colors.esaBlue} strokeWidth={0} />
          <path d="M88 410 L84 430 L116 430 L112 410 Z" fill={colors.nozzle} />
        </g>
      ) : (
        <g stroke={OUT} strokeWidth={6} strokeLinejoin="round">
          <rect x={82} y={130} width={36} height={280} fill={color} />
          <path d="M82 130 L82 100 Q100 40 118 100 L118 130 Z" fill={color} />
          <rect x={56} y={270} width={22} height={140} fill={color} />
          <path d="M56 270 L67 246 L78 270 Z" fill={color} />
          <rect x={122} y={270} width={22} height={140} fill={color} />
          <path d="M122 270 L133 246 L144 270 Z" fill={color} />
          <rect x={82} y={300} width={36} height={10} fill={colors.a4} strokeWidth={0} />
          <path d="M90 410 L86 428 L114 428 L110 410 Z" fill={colors.nozzle} />
        </g>
      )}
    </svg>
  );
};

/** Price tag. */
export const PriceTag: React.FC<{ x: number; y: number; text: string; p?: number; color?: string; rot?: number; size?: number }> = ({ x, y, text, p = 1, color = colors.gold, rot = -6, size = 54 }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", rotate: `${rot}deg`, opacity: p, scale: String(0.7 + 0.3 * p) }}>
    <div style={{ display: "flex", alignItems: "center" }}>
      <svg width={size * 1.1} height={size * 2} viewBox="0 0 50 100">
        <path d="M50 0 L50 100 L0 50 Z" fill={color} stroke={OUT} strokeWidth={5} strokeLinejoin="round" />
        <circle cx={30} cy={50} r={7} fill="#0b1329" />
      </svg>
      <div style={{ background: color, border: `5px solid ${OUT}`, borderLeft: "none", height: size * 2, display: "flex", alignItems: "center", padding: `0 ${size * 0.5}px`, fontFamily: fonts.mono, fontWeight: 600, fontSize: size, color: OUT, whiteSpace: "nowrap", marginLeft: -2 }}>{text}</div>
    </div>
  </div>
);

/** Scattered static noise digits (for "memory readout"). */
export const HexDump: React.FC<{ rows?: number; cols?: number; seed?: number; p?: number; size?: number; hl?: number }> = ({ rows = 12, cols = 16, seed = 1, p = 1, size = 30, hl = -1 }) => (
  <div style={{ fontFamily: fonts.mono, fontSize: size, lineHeight: 1.35, color: colors.termGreen, opacity: p, whiteSpace: "pre" }}>
    {Array.from({ length: rows }, (_, r) => (
      <div key={r} style={{ color: r === hl ? colors.termRed : undefined, background: r === hl ? "rgba(255,95,86,0.15)" : undefined }}>
        {(r * 16).toString(16).padStart(4, "0").toUpperCase() + "  "}
        {Array.from({ length: cols }, (_, c) => Math.floor(rand(seed * 1000 + r * 37 + c) * 256)
          .toString(16)
          .padStart(2, "0")
          .toUpperCase()).join(" ")}
      </div>
    ))}
  </div>
);
