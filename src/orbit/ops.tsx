// Tracking-room screens and lists for the orbit video.
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { RadarScreen } from "./diagrams";
import { colors, fonts } from "./theme";

const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Ground tracks on a plain grid (no country shapes). */
export const TrackMap: React.FC<{ x: number; y: number; w: number; h: number; tracks?: number; red?: number }> = ({ x, y, w, h, tracks = 8, red = 0 }) => {
  const f = useCurrentFrame();
  return (
    <svg width={w} height={h} style={{ position: "absolute", left: x, top: y }}>
      <rect width={w} height={h} fill="#06121f" stroke="#2c5a7a" strokeWidth={3} />
      {Array.from({ length: 11 }, (_, i) => (
        <line key={`v${i}`} x1={(i / 10) * w} y1={0} x2={(i / 10) * w} y2={h} stroke="#173247" strokeWidth={1.5} />
      ))}
      {Array.from({ length: 7 }, (_, i) => (
        <line key={`h${i}`} x1={0} y1={(i / 6) * h} x2={w} y2={(i / 6) * h} stroke="#173247" strokeWidth={1.5} />
      ))}
      {Array.from({ length: tracks }, (_, k) => {
        const pts: string[] = [];
        for (let i = 0; i <= 60; i++) {
          const xx = (i / 60) * w;
          const yy = h / 2 + Math.sin((i / 60) * Math.PI * 2 + k * 0.8 + f / 60) * h * (0.18 + 0.03 * (k % 4));
          pts.push(`${xx},${yy}`);
        }
        const isRed = k < red;
        return <polyline key={k} points={pts.join(" ")} fill="none" stroke={isRed ? colors.alert : "#4fb3e8"} strokeWidth={isRed ? 3 : 2} opacity={0.8} />;
      })}
    </svg>
  );
};

/** List of collision warnings that fills with red rows. */
export const WarningList: React.FC<{ rows: number; x: number; y: number; w: number; h: number; seed?: number }> = ({ rows, x, y, w, h, seed = 1 }) => {
  const f = useCurrentFrame();
  const shown = Math.floor(rows);
  const lineH = 46;
  const max = Math.floor((h - 60) / lineH);
  const start = Math.max(0, shown - max);
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, height: h, background: "#0a0d16", border: "3px solid #5a2a2a", fontFamily: fonts.mono, overflow: "hidden" }}>
      <div style={{ background: "#3a1414", color: colors.white, fontSize: 26, fontWeight: 600, padding: "10px 16px", letterSpacing: 2 }}>CONJUNCTION WARNINGS</div>
      {Array.from({ length: shown - start }, (_, i) => {
        const n = start + i;
        const id = 10000 + ((n * 7919 + seed * 131) % 89999);
        const mins = 5 + ((n * 37) % 300);
        const fresh = n === shown - 1 ? interpolate(f % 6, [0, 5], [1, 0.4], cl) : 0;
        return (
          <div key={n} style={{ display: "flex", justifyContent: "space-between", padding: "8px 16px", fontSize: 24, color: n % 3 === 0 ? colors.alert : "#ffb3a6", background: `rgba(255,75,62,${0.08 + fresh * 0.25})`, borderBottom: "1px solid #2a1515", height: lineH - 16 }}>
              <span>SAT-{id}</span>
              <span>{n % 4 === 0 ? "DEBRIS ??" : `OBJ ${(id * 3) % 99999}`}</span>
              <span>T-{mins >= 60 ? `${Math.floor(mins / 60)}H ${mins % 60}M` : `${mins}M`}</span>
            </div>
        );
      })}
    </div>
  );
};

/** A dark operations room: three wall screens over desk silhouettes. */
export const OpsRoom: React.FC<{ blips?: number; lost?: number; warnings?: number; red?: number; children?: React.ReactNode }> = ({ blips = 80, lost = 0, warnings = 3, red = 0, children }) => (
  <AbsoluteFill style={{ background: "linear-gradient(180deg, #060a14 0%, #0b1224 70%, #04060c 100%)" }}>
    <RadarScreen blips={blips} lost={lost} x={430} y={470} size={500} />
    <TrackMap x={720} y={190} w={560} h={470} red={red} />
    <WarningList rows={warnings} x={1320} y={190} w={520} h={470} />
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <rect x={0} y={760} width={1920} height={320} fill="#05070d" />
      {[220, 640, 1060, 1480].map((x) => (
        <g key={x} fill="#0e1424">
          <rect x={x} y={740} width={360} height={30} />
          <rect x={x + 40} y={700} width={110} height={44} fill="#112038" />
          <rect x={x + 200} y={700} width={110} height={44} fill="#112038" />
        </g>
      ))}
    </svg>
    {children}
  </AbsoluteFill>
);
