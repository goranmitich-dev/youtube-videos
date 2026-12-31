import { geoBounds, geoEquirectangular, geoPath } from "d3-geo";
import type { Feature, FeatureCollection, Geometry } from "geojson";
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { feature } from "topojson-client";
import type { GeometryCollection, Topology } from "topojson-specification";
import world50 from "world-atlas/countries-50m.json";
import { NEIGHBOR_PATHS, project as usProject, US_PATH } from "../../grid/map";
import { colors, fonts } from "../theme";
import { ramp } from "./common";

/*
 * Solar superstorm 2D kit. Everything draws in 1920×1080 video pixels; SVG parts go inside <Svg>.
 * The two on-screen states: SCENARIO shots carry <ScenarioClock> (blue tag, time, T+) on navy;
 * REAL shots carry <RealTag> (gold) and <RealFrame> (a parchment-gold border) and never the clock.
 * No people, no logos, no agency seals.
 */

export { Navy, Mark, Struck } from "../../soyuz11/shots/parts";
export { PostMortem, Svg, T, Draw } from "../../keybridge/shots/kb";
export { BlackTag, Line, FadeIn, Layer, Zoom, Box, Arrow, Stopwatch } from "../../max737/shots/kit";
export { Stamp } from "../../orbit/ui";
export { TagAt, Cap, Hdr, QDoc, Cover, Row, CheckBox, CalStrip, Sticker, Pane, Seats, count } from "../../titan/shots/kit";
export { PCard, Big } from "../../titan/shots/bits";
import { CommentCard as CommentCardBase } from "../../titan/shots/bits";
import { commentWord as solarCommentWord } from "../remind";
/** The comment card, timed to this video's own recording of the line (public/solarstorm/comment.mp3). */
export const CommentCard: React.FC<{ g: number }> = ({ g }) => <CommentCardBase g={g} word={solarCommentWord} />;
export { LikeSubscribe } from "../../gimli/shots/Chapter4";
export { ramp };

export const INK = "#e9f1fb";
export const OUT = "#14161c";
export const GRAY = "#4a5570";
export const GOLD = colors.gold;
export const RED = "#e2483b";
export const OK = colors.ok;
export const AC = colors.ac;
export const GIC = colors.gic;
export const REAL = colors.real;
export const SCN = "#7fb6ff";
export const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;
export const serif = { fontFamily: fonts.serif, fontWeight: 700 } as const;
const MONO = "IBM Plex Mono";
const SERIF = "EB Garamond";

// =====================================================================
// The two states: SCENARIO clock and REAL tag
// =====================================================================

/**
 * The scenario clock, top-left: a blue SCENARIO tag (plus REPLAY in the replay chapter), the time of day, and T+.
 * `a` = frame it eases in (use a negative number when the previous shot already showed it).
 */
export const ScenarioClock: React.FC<{ time: string; tplus?: string; a?: number; replay?: boolean; note?: string; day?: string }> = ({ time, tplus, a = 4, replay, note, day }) => {
  const f = useCurrentFrame();
  const p = ramp(f, a, a + 10);
  return (
    <div style={{ position: "absolute", left: 70, top: 60, opacity: p, translate: `${(1 - p) * -30}px 0px` }}>
      <div style={{ display: "flex", gap: 10 }}>
        <div style={{ ...mono, fontSize: 26, letterSpacing: 6, color: "#06101f", background: SCN, padding: "4px 16px 3px" }}>SCENARIO</div>
        {replay ? <div style={{ ...mono, fontSize: 26, letterSpacing: 6, color: "#06101f", background: OK, padding: "4px 16px 3px" }}>REPLAY</div> : null}
      </div>
      <div style={{ background: "rgba(3,8,20,0.86)", border: `3px solid ${SCN}`, padding: "8px 24px 10px", display: "inline-block", minWidth: 300 }}>
        {day ? <div style={{ ...mono, fontSize: 24, letterSpacing: 5, color: INK, opacity: 0.8 }}>{day}</div> : null}
        <div style={{ ...mono, fontSize: 62, letterSpacing: 3, color: "#ffffff", lineHeight: 1.1, whiteSpace: "nowrap" }}>{time}</div>
        {tplus ? <div style={{ ...mono, fontSize: 28, letterSpacing: 4, color: SCN }}>{tplus}</div> : null}
        {note ? <div style={{ ...mono, fontSize: 24, letterSpacing: 3, color: INK, opacity: 0.85, marginTop: 2 }}>{note}</div> : null}
      </div>
    </div>
  );
};

/** The gold REAL tag ("REAL · 1989" + place/detail line). Top-left by default; never together with the clock. */
export const RealTag: React.FC<{ year: string; text?: React.ReactNode; a?: number; x?: number; y?: number; anchor?: "left" | "center" | "right"; size?: number; out?: number }> = ({ year, text, a = 4, x = 70, y = 60, anchor = "left", size = 44, out }) => {
  const f = useCurrentFrame();
  const p = ramp(f, a, a + 9) * (out === undefined ? 1 : 1 - ramp(f, out, out + 8));
  if (p < 0.002) return null;
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: anchor === "center" ? "-50% 0" : anchor === "right" ? "-100% 0" : undefined, opacity: p, scale: String(1.12 - 0.12 * p), transformOrigin: "left top", display: "flex", alignItems: "stretch", boxShadow: "8px 10px 0 rgba(0,0,0,0.45)", whiteSpace: "nowrap" }}>
      <div style={{ ...mono, fontSize: size, letterSpacing: 5, background: colors.ink, color: REAL, padding: "8px 20px", border: `3px solid ${REAL}` }}>REAL</div>
      <div style={{ background: REAL, color: colors.ink, padding: "8px 22px", border: `3px solid ${REAL}`, display: "flex", alignItems: "baseline", gap: 18 }}>
        <span style={{ ...mono, fontSize: size, letterSpacing: 3 }}>{year}</span>
        {text ? <span style={{ ...mono, fontSize: size * 0.66, letterSpacing: 3 }}>{text}</span> : null}
      </div>
    </div>
  );
};

/** A parchment-gold border around the frame: marks a REAL shot at a glance. */
export const RealFrame: React.FC<{ a?: number; p?: number }> = ({ a = 0, p }) => {
  const f = useCurrentFrame();
  const o = p ?? ramp(f, a, a + 10);
  return <AbsoluteFill style={{ top: 34, bottom: 34, height: "auto", border: `12px solid ${REAL}`, boxShadow: `inset 0 0 0 4px ${colors.ink}, inset 0 0 90px rgba(232,193,90,0.22)`, opacity: o, pointerEvents: "none" }} />;
};

/** Backdrop for REAL 2D shots: warm dark paper, so they read differently from the navy scenario cards. */
export const RealBg: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 40%, #3a3122 0%, #1f1a12 75%)" }}>
    <AbsoluteFill style={{ backgroundImage: "repeating-linear-gradient(0deg, rgba(232,193,90,0.035) 0 2px, transparent 2px 7px)" }} />
    {children}
  </AbsoluteFill>
);

// =====================================================================
// Small icons (SVG groups)
// =====================================================================

type IconP = { x: number; y: number; s?: number; p?: number; color?: string; rot?: number };
const G: React.FC<IconP & { children: React.ReactNode; sw?: number; fill?: string }> = ({ x, y, s = 1, p = 1, color = INK, rot = 0, children, sw = 5, fill = "#16223f" }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} opacity={p} stroke={color} strokeWidth={sw} fill={fill} strokeLinejoin="round" strokeLinecap="round">
    {children}
  </g>
);
/** The Sun as a flat disk with short rays. r = 60 at s = 1. */
export const SunDisk: React.FC<IconP & { flash?: number; rays?: boolean }> = ({ x, y, s = 1, p = 1, flash = 0, rays = true }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p}>
    {rays ? Array.from({ length: 12 }, (_, i) => <line key={i} x1={0} y1={-74} x2={0} y2={-92} stroke={colors.sun} strokeWidth={7} strokeLinecap="round" transform={`rotate(${i * 30})`} />) : null}
    <circle r={60} fill={colors.sun} stroke={OUT} strokeWidth={5} />
    <circle cx={18} cy={-14} r={7} fill={colors.spot} />
    <circle cx={30} cy={-6} r={4.5} fill={colors.spot} />
    {flash > 0.01 ? <circle cx={24} cy={-12} r={16 + 30 * flash} fill="#fff" opacity={flash} /> : null}
  </g>
);
/** Earth as a flat disk with a day/night line. r = 46 at s = 1. `night` puts the dark side on the right (away from a Sun at left). */
export const EarthDisk: React.FC<IconP & { night?: boolean }> = ({ x, y, s = 1, p = 1, night = true }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p}>
    <circle r={46} fill="#2a66b0" stroke={OUT} strokeWidth={5} />
    <path d="M -30 -22 Q -14 -34 2 -24 Q 8 -8 -8 0 Q -24 4 -30 -22 Z M 0 8 Q 16 4 20 20 Q 12 36 2 30 Z" fill="#4f9a55" />
    {night ? <path d="M 0 -46 A 46 46 0 0 1 0 46 Z" fill="#05070f" opacity={0.62} /> : null}
    <circle r={46} fill="none" stroke={OUT} strokeWidth={5} />
  </g>
);
/** The cloud as an icon: a gold crescent bubble moving right, with loops inside. */
export const CloudIcon: React.FC<IconP & { q?: number }> = ({ x, y, s = 1, p = 1, q = 0 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p}>
    <path d="M -40 -52 Q 58 -44 58 0 Q 58 44 -40 52 Q 4 0 -40 -52 Z" fill="rgba(242,194,48,0.32)" stroke={GIC} strokeWidth={5} strokeLinejoin="round" />
    <path d="M -8 -30 Q 34 -22 34 0 Q 34 22 -8 30" fill="none" stroke="#fff1b8" strokeWidth={3.5} />
    <path d="M -22 -16 Q 14 -12 14 0 Q 14 12 -22 16" fill="none" stroke={GIC} strokeWidth={3} />
    {q > 0.01 ? (
      <text x={92} y={24} fontFamily={MONO} fontWeight={600} fontSize={72} fill="#fff" opacity={q} textAnchor="middle" stroke={OUT} strokeWidth={8} paintOrder="stroke">
        ?
      </text>
    ) : null}
  </g>
);
export const SatIcon: React.FC<IconP & { dead?: number }> = ({ dead = 0, ...r }) => (
  <G {...r} fill="#d2a94e">
    <rect x={-52} y={-11} width={34} height={22} fill={dead > 0.5 ? "#3a4050" : "#2f6fd6"} />
    <rect x={18} y={-11} width={34} height={22} fill={dead > 0.5 ? "#3a4050" : "#2f6fd6"} />
    <rect x={-16} y={-16} width={32} height={32} rx={4} />
    <path d="M 0 -16 L 0 -30 M -9 -32 Q 0 -22 9 -32" fill="none" />
  </G>
);
export const PlaneIcon: React.FC<IconP> = (r) => (
  <G {...r} fill={r.color ?? INK} sw={2}>
    <path d="M 0 -44 Q 7 -30 7 -10 L 44 14 L 44 24 L 7 12 L 6 34 L 20 44 L 20 50 L 0 44 L -20 50 L -20 44 L -6 34 L -7 12 L -44 24 L -44 14 L -7 -10 Q -7 -30 0 -44 Z" stroke={OUT} />
  </G>
);
export const TractorIcon: React.FC<IconP> = (r) => (
  <G {...r} fill="#3f9a4a" color={OUT} sw={4}>
    <rect x={-10} y={-22} width={56} height={26} rx={4} />
    <rect x={-34} y={-50} width={34} height={54} rx={4} fill="#9fb8d0" />
    <circle cx={-22} cy={12} r={26} fill="#1b1e26" />
    <circle cx={-22} cy={12} r={9} fill="#d9a02b" />
    <circle cx={36} cy={22} r={15} fill="#1b1e26" />
    <rect x={30} y={-40} width={6} height={18} fill="#3a3f46" />
  </G>
);
/** An empty-visored helmet (stands in for astronauts). */
export const HelmetIcon: React.FC<IconP> = (r) => (
  <G {...r} fill="#e6e9ee" color={OUT} sw={5}>
    <path d="M -44 10 Q -46 -50 0 -50 Q 46 -50 44 10 L 34 34 L -34 34 Z" />
    <path d="M -30 0 Q -30 -30 0 -30 Q 30 -30 30 0 Q 30 18 0 18 Q -30 18 -30 0 Z" fill="#0c1326" />
    <path d="M -16 -14 Q -6 -22 8 -20" fill="none" stroke="#5a78a8" strokeWidth={4} />
    <rect x={-38} y={34} width={76} height={14} rx={5} fill="#9aa3ad" />
  </G>
);
export const RadioIcon: React.FC<IconP & { off?: number }> = ({ off = 0, ...r }) => (
  <G {...r} fill="none">
    <path d="M 0 30 L 0 -6 M -16 30 L 16 30" />
    <circle cx={0} cy={-10} r={6} fill={r.color ?? INK} />
    {[18, 32, 46].map((k, i) => (
      <path key={k} d={`M ${-k * 0.7} ${-10 - k * 0.7} A ${k} ${k} 0 0 1 ${k * 0.7} ${-10 - k * 0.7}`} opacity={(1 - off) * (1 - i * 0.2) + 0.12} strokeDasharray={off > 0.5 ? "6 8" : undefined} />
    ))}
  </G>
);
export const Envelope: React.FC<IconP> = (r) => (
  <G {...r} fill={colors.parchment} color={OUT} sw={4}>
    <rect x={-40} y={-26} width={80} height={52} rx={4} />
    <path d="M -40 -22 L 0 6 L 40 -22" fill="none" />
    <path d="M -12 -40 L 0 -62 L 12 -40 Z M 0 -44 L 0 -30" fill={RED} stroke={OUT} />
  </G>
);
export const ShieldIcon: React.FC<IconP> = (r) => (
  <G {...r} fill="#17324a" color={OK}>
    <path d="M 0 -34 L 28 -24 L 26 6 Q 22 28 0 38 Q -22 28 -26 6 L -28 -24 Z" />
    <path d="M -12 2 L -3 12 L 14 -10" fill="none" />
  </G>
);
export const ConeIcon: React.FC<IconP> = (r) => (
  <G {...r} fill="#f2812e" color={OUT} sw={4}>
    <path d="M -8 -40 L 8 -40 L 24 22 L -24 22 Z" />
    <path d="M -15 -8 L 15 -8 L 19 6 L -19 6 Z" fill="#fff" />
    <rect x={-32} y={22} width={64} height={10} rx={2} />
  </G>
);
/** Power transformer icon (front view): tank, fins, three bushings. ~120 wide at s = 1. state: ok / hot (damaged) / off. */
export const XfmrIcon: React.FC<IconP & { hot?: number; off?: number; blocker?: number }> = ({ hot = 0, off = 0, blocker = 0, ...r }) => (
  <G {...r} fill={hot > 0.5 ? "#a8452c" : off > 0.5 ? "#394158" : "#7f8f86"} color={hot > 0.5 ? "#ff9d6b" : OUT} sw={4}>
    <rect x={-44} y={-30} width={88} height={64} rx={4} />
    {[-58, -51, 51, 58].map((k) => (
      <line key={k} x1={k} x2={k} y1={-22} y2={28} stroke={hot > 0.5 ? "#ff9d6b" : "#aab4ae"} strokeWidth={5} />
    ))}
    {[-26, 0, 26].map((k) => (
      <g key={k}>
        <path d={`M ${k - 7} -30 L ${k - 4} -62 L ${k + 4} -62 L ${k + 7} -30 Z`} fill="#8a4a2e" />
        <line x1={k} x2={k} y1={-62} y2={-72} />
      </g>
    ))}
    <rect x={-52} y={34} width={104} height={8} fill="#4e5850" />
    {blocker > 0.01 ? (
      <g opacity={blocker}>
        <line x1={0} x2={0} y1={42} y2={54} stroke={OK} />
        <rect x={-16} y={54} width={32} height={22} rx={3} fill="#17324a" stroke={OK} />
      </g>
    ) : null}
  </G>
);
export const TowerIcon: React.FC<IconP & { h?: number }> = ({ h = 150, ...r }) => (
  <G {...r} fill="none" sw={4}>
    <path d={`M -22 0 L -6 ${-h} L 6 ${-h} L 22 0 M -18 ${-h * 0.25} L 18 ${-h * 0.25} M -14 ${-h * 0.5} L 14 ${-h * 0.5} M -22 0 L 14 ${-h * 0.5} M 22 0 L -14 ${-h * 0.5} M -40 ${-h * 0.72} L 40 ${-h * 0.72} M -32 ${-h * 0.9} L 32 ${-h * 0.9}`} />
  </G>
);
export const PlantIcon: React.FC<IconP & { on?: number; frame?: number }> = ({ on = 1, frame = 0, ...r }) => (
  <G {...r} fill={on > 0.5 ? "#33456e" : "#222b44"}>
    <rect x={-60} y={-40} width={120} height={70} />
    <path d="M -44 -40 L -38 -96 L -22 -96 L -16 -40 Z M 6 -40 L 12 -80 L 28 -80 L 34 -40 Z" />
    {on > 0.5 ? [0, 1, 2].map((k) => <circle key={k} cx={-30 + k * 9 + 4 * Math.sin(frame / 14 + k)} cy={-112 - k * 22 - ((frame / 3) % 22)} r={10 + k * 4} fill="#c9d0de" stroke="none" opacity={0.5 - k * 0.14} />) : null}
    {[-38, -10, 18].map((k) => (
      <rect key={k} x={k} y={-18} width={18} height={18} fill={on > 0.5 ? colors.window : "#151b2b"} stroke="none" />
    ))}
  </G>
);
/** A small town: three houses; `lit` 0..1. */
export const TownIcon: React.FC<IconP & { lit?: number }> = ({ lit = 1, ...r }) => (
  <G {...r} fill="#2a3556" sw={4}>
    {[-70, 0, 70].map((k, i) => (
      <g key={k} transform={`translate(${k} ${i === 1 ? -8 : 0})`}>
        <path d="M -26 30 L -26 -6 L 0 -30 L 26 -6 L 26 30 Z" />
        <rect x={-14} y={2} width={11} height={11} fill={lit > (i + 0.5) / 3.2 ? colors.window : "#0c1326"} stroke="none" />
        <rect x={4} y={2} width={11} height={11} fill={lit > (i + 0.2) / 3.2 ? colors.window : "#0c1326"} stroke="none" />
      </g>
    ))}
  </G>
);

// =====================================================================
// TRACK: the Sun-to-Earth strip (NOT TO SCALE)
// =====================================================================

export const TRACK = { x0: 330, x1: 1640, y: [400, 540, 680] as const, sun: [170, 540] as const, earth: [1760, 540] as const, l1: 0.86 };
/** Screen x of a fraction u (0 = Sun, 1 = Earth) of the trip. */
export const trackX = (u: number) => TRACK.x0 + (TRACK.x1 - TRACK.x0) * u;

export type Lane = {
  /** 0..1 lane shown; label text on the lane's left; sub = its schedule (e.g. "8 MIN") */
  o?: number;
  label?: string;
  sub?: string;
  /** traveler progress 0..1 (undefined = no traveler) */
  u?: number;
  /** clock text riding with the traveler */
  clock?: string;
  /** question mark on the cloud 0..1 */
  q?: number;
  /** a second, faded traveler (e.g. the slow cloud) */
  u2?: number;
  clock2?: string;
  dim?: number;
};
/**
 * The strip: Sun at the left, Earth at the right, three lanes (0 LIGHT · 1 PROTONS · 2 THE CLOUD), the L1 lookout mark.
 * `lanes` has up to three entries (null = hidden). `l1` 0..1 shows the lookout mark. Children are drawn on top in the same SVG.
 */
export const Track: React.FC<{ p?: number; lanes: (Lane | null)[]; l1?: number; l1Label?: string; frame?: number; flash?: number; title?: string; children?: React.ReactNode; note?: boolean }> = ({ p = 1, lanes, l1 = 0, l1Label = "LOOKOUT POINT", frame = 0, flash = 0, title, children, note = true }) => {
  const kinds = ["ray", "dots", "cloud"] as const;
  const cols = ["#ffffff", "#ff9d6b", GIC];
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", left: 0, top: 0, opacity: p, overflow: "visible" }}>
      {title ? (
        <text x={960} y={250} textAnchor="middle" fontFamily={SERIF} fontWeight={700} fontSize={70} fill={INK} letterSpacing={4}>
          {title}
        </text>
      ) : null}
      <SunDisk x={TRACK.sun[0]} y={TRACK.sun[1]} s={2.1} flash={flash} />
      <EarthDisk x={TRACK.earth[0]} y={TRACK.earth[1]} s={1.5} />
      {lanes.map((ln, i) => {
        if (!ln || (ln.o ?? 1) < 0.01) return null;
        const y = TRACK.y[i];
        const o = (ln.o ?? 1) * (1 - 0.65 * (ln.dim ?? 0));
        const kind = kinds[i];
        const x = ln.u === undefined ? null : trackX(ln.u);
        return (
          <g key={i} opacity={o}>
            <line x1={TRACK.x0} x2={TRACK.x1} y1={y} y2={y} stroke="rgba(233,241,251,0.22)" strokeWidth={4} strokeDasharray="4 14" strokeLinecap="round" />
            {ln.label ? (
              <text x={TRACK.x0 + 6} y={y - 54} fontFamily={MONO} fontWeight={600} fontSize={34} fill={cols[i]} letterSpacing={4}>
                {ln.label}
                {ln.sub ? (
                  <tspan fill={INK} opacity={0.8} fontSize={28}>
                    {"  "}
                    {ln.sub}
                  </tspan>
                ) : null}
              </text>
            ) : null}
            {x !== null && kind === "ray" ? (
              <>
                <line x1={TRACK.x0} x2={x} y1={y} y2={y} stroke="#fff" strokeWidth={7} strokeLinecap="round" />
                <line x1={Math.max(TRACK.x0, x - 150)} x2={x} y1={y} y2={y} stroke="#fff" strokeWidth={15} strokeLinecap="round" opacity={0.35} />
              </>
            ) : null}
            {x !== null && kind === "dots"
              ? Array.from({ length: 26 }, (_, k) => {
                  const u = (ln.u ?? 0) - k * 0.03 - 0.008 * Math.sin(k * 5 + frame / 5);
                  if (u < 0) return null;
                  const yy = y + 26 * Math.sin(u * Math.PI) * Math.sin(k * 1.9) * 0.6 - 22 * Math.sin(u * Math.PI);
                  return <circle key={k} cx={trackX(u)} cy={yy} r={k === 0 ? 8 : 6} fill={cols[1]} opacity={1 - k * 0.03} />;
                })
              : null}
            {kind === "cloud" && ln.u2 !== undefined ? <CloudIcon x={trackX(ln.u2)} y={y} s={0.85} p={0.5} /> : null}
            {kind === "cloud" && ln.u2 !== undefined && ln.clock2 ? (
              <text x={trackX(ln.u2)} y={y + 86} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={30} fill={INK} opacity={0.7} letterSpacing={2}>
                {ln.clock2}
              </text>
            ) : null}
            {x !== null && kind === "cloud" ? <CloudIcon x={x} y={y + 8} s={1.05} q={ln.q ?? 0} /> : null}
            {x !== null && ln.clock ? (
              <g>
                <rect x={x - 96} y={y + (kind === "cloud" ? 62 : 22)} width={192} height={46} rx={6} fill="#05080d" stroke={cols[i]} strokeWidth={3} />
                <text x={x} y={y + (kind === "cloud" ? 96 : 56)} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={30} fill={cols[i]} letterSpacing={2}>
                  {ln.clock}
                </text>
              </g>
            ) : null}
          </g>
        );
      })}
      {l1 > 0.01 ? (
        <g opacity={l1}>
          <line x1={trackX(TRACK.l1)} x2={trackX(TRACK.l1)} y1={330} y2={760} stroke={SCN} strokeWidth={4} strokeDasharray="10 8" />
          <SatIcon x={trackX(TRACK.l1)} y={318} s={0.7} />
          <text x={trackX(TRACK.l1)} y={804} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={28} fill={SCN} letterSpacing={3}>
            {l1Label}
          </text>
        </g>
      ) : null}
      {note ? (
        <text x={960} y={872} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={22} fill={INK} opacity={0.45} letterSpacing={5}>
          NOT TO SCALE
        </text>
      ) : null}
      {children}
    </svg>
  );
};

// =====================================================================
// GRID: the one-line diagram (plant, step-up transformer, long line on towers, step-down transformer, town)
// =====================================================================

export const GRID = { plant: 230, t1: 470, t2: 1450, town: 1700, y: 520, wire: 388, ground: 700, towers: [640, 800, 960, 1120, 1280] };
const sinePath = (x0: number, x1: number, y: number, amp: number, phase: number, skew = 0) => {
  const n = Math.max(8, Math.round((x1 - x0) / 6));
  return Array.from({ length: n + 1 }, (_, i) => {
    const x = x0 + ((x1 - x0) * i) / n;
    const a = (x / 46) * Math.PI * 2 * 0.5 - phase;
    const s = Math.sin(a);
    // skew: lopsided wave (clipped on one side, sharpened on the other)
    const v = skew > 0 ? (s > 0 ? Math.pow(s, 1 + 2.2 * skew) * (1 + 0.5 * skew) : s * (1 - 0.55 * skew)) : s;
    return `${i ? "L" : "M"}${x.toFixed(1)} ${(y - amp * v).toFixed(1)}`;
  }).join(" ");
};
export { sinePath };

/**
 * The one-line grid diagram over a ground band. All amounts 0..1:
 * ac: blue sine ribbon along the wire; gic: flat gold ribbon rising from the ground through both transformer neutrals
 * and along the wire; open: the long line switched out (gray, gaps at each end); load: height of the load bar (0.5 = comfortable,
 * 0.9 = heavy); cones: maintenance cones on the line and transformer 2; extra: two more plants; blockers: boxes on the neutrals
 * (the gold stops there); hot: transformers overheating; lit: the town's windows; skew: distorted AC.
 */
export const GridLine: React.FC<{ p?: number; frame?: number; ac?: number; gic?: number; open?: number; load?: number; loadP?: number; cones?: number; extra?: number; blockers?: number; hot?: number; lit?: number; skew?: number; labels?: number; shields?: number; children?: React.ReactNode }> = ({ p = 1, frame = 0, ac = 1, gic = 0, open = 0, load = 0.6, loadP = 0, cones = 0, extra = 0, blockers = 0, hot = 0, lit = 1, skew = 0, labels = 0, shields = 0, children }) => {
  const { plant, t1, t2, town, y, wire, ground, towers } = GRID;
  const lineCol = open > 0.5 ? "#59627a" : INK;
  const gap = 46 * open;
  const gicLive = gic * (1 - blockers) * (1 - open);
  const dash = -(frame * 2.2) % 40;
  const neutral = (x: number) => `M ${x} ${y + 44} L ${x} ${ground}`;
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", left: 0, top: 0, opacity: p, overflow: "visible" }}>
      {/* ground band */}
      <rect x={0} y={ground} width={1920} height={1080 - ground} fill="#2a2520" />
      <line x1={0} x2={1920} y1={ground} y2={ground} stroke="#7b705c" strokeWidth={5} />
      {Array.from({ length: 30 }, (_, i) => (
        <line key={i} x1={20 + i * 66} x2={50 + i * 66} y1={ground + 34 + ((i * 37) % 3) * 30} y2={ground + 34 + ((i * 37) % 3) * 30} stroke="#4a4136" strokeWidth={4} strokeLinecap="round" />
      ))}
      {/* wires */}
      <path d={`M ${plant + 60} ${y - 6} L ${t1 - 50} ${y - 6}`} stroke={INK} strokeWidth={5} fill="none" />
      <path d={`M ${t2 + 50} ${y - 6} L ${town - 110} ${y - 6}`} stroke={INK} strokeWidth={5} fill="none" />
      <path d={`M ${t1} ${y - 72} L ${t1} ${wire} L ${t1 + 30} ${wire}`} stroke={INK} strokeWidth={5} fill="none" />
      <path d={`M ${t2} ${y - 72} L ${t2} ${wire} L ${t2 - 30} ${wire}`} stroke={INK} strokeWidth={5} fill="none" />
      <path d={`M ${t1 + 30 + gap} ${wire - (open > 0.02 ? 26 * open : 0)} L ${t1 + 30 + gap + (open > 0.02 ? 1 : 0)} ${wire} L ${t2 - 30 - gap} ${wire}`} stroke={lineCol} strokeWidth={6} fill="none" strokeLinejoin="round" />
      {open > 0.02 ? <path d={`M ${t2 - 30 - gap} ${wire} L ${t2 - 30 - gap} ${wire - 26 * open}`} stroke={lineCol} strokeWidth={6} /> : null}
      {towers.map((tx) => (
        <TowerIcon key={tx} x={tx} y={ground} h={ground - wire + 42} color={open > 0.5 ? "#59627a" : "#9fb0c8"} />
      ))}
      {/* AC ribbon */}
      {ac > 0.01 && open < 0.5 ? <path d={sinePath(t1 + 40, t2 - 40, wire - 50, 20, frame / 4, skew)} stroke={AC} strokeWidth={6} fill="none" opacity={ac * (1 - open * 2)} strokeLinecap="round" /> : null}
      {ac > 0.01 ? <path d={sinePath(t2 + 60, town - 120, y - 46, 14, frame / 4, skew)} stroke={AC} strokeWidth={5} fill="none" opacity={ac * (0.4 + 0.6 * lit)} /> : null}
      {ac > 0.01 ? <path d={sinePath(plant + 70, t1 - 60, y - 46, 14, frame / 4)} stroke={AC} strokeWidth={5} fill="none" opacity={ac} /> : null}
      {/* neutrals to ground */}
      {[t1, t2].map((x) => (
        <g key={x}>
          <path d={neutral(x)} stroke="#9fb0c8" strokeWidth={5} />
          <path d={`M ${x - 22} ${ground + 12} L ${x + 22} ${ground + 12} M ${x - 14} ${ground + 24} L ${x + 14} ${ground + 24} M ${x - 6} ${ground + 36} L ${x + 6} ${ground + 36}`} stroke="#9fb0c8" strokeWidth={5} strokeLinecap="round" />
        </g>
      ))}
      {/* the storm current: in the ground, up one neutral, along the wire, down the other */}
      {gic > 0.01 ? (
        <g fill="none" strokeLinecap="round">
          <path d={`M 60 ${ground + 120} L 1860 ${ground + 120}`} stroke={GIC} strokeWidth={12} opacity={0.3 * gic} />
          <path d={`M 60 ${ground + 120} L 1860 ${ground + 120}`} stroke={GIC} strokeWidth={6} strokeDasharray="22 18" strokeDashoffset={dash} opacity={gic} />
          <path d={`M ${t1} ${ground + 120} L ${t1} ${ground + (blockers > 0.5 ? 0 : -110)}`} stroke={GIC} strokeWidth={7} opacity={gic * (open > 0.5 ? 0.25 : 1)} strokeDasharray="22 18" strokeDashoffset={dash} />
          {gicLive > 0.01 ? (
            <g opacity={gicLive}>
              <path d={`M ${t1 + 16} ${ground} L ${t1 + 16} ${y + 44} M ${t1 + 16} ${y - 72} L ${t1 + 16} ${wire + 16} L ${t2 - 16} ${wire + 16} L ${t2 - 16} ${y - 72} M ${t2 - 16} ${y + 44} L ${t2 - 16} ${ground + 120}`} stroke={GIC} strokeWidth={14} opacity={0.3} />
              <path d={`M ${t1 + 16} ${ground} L ${t1 + 16} ${y + 44} M ${t1 + 16} ${y - 72} L ${t1 + 16} ${wire + 16} L ${t2 - 16} ${wire + 16} L ${t2 - 16} ${y - 72} M ${t2 - 16} ${y + 44} L ${t2 - 16} ${ground + 120}`} stroke={GIC} strokeWidth={7} strokeDasharray="22 18" strokeDashoffset={dash} />
            </g>
          ) : null}
        </g>
      ) : null}
      {/* equipment */}
      <PlantIcon x={plant} y={y} s={1.15} frame={frame} />
      {extra > 0.01 ? (
        <g opacity={extra}>
          <PlantIcon x={plant - 60} y={y - 190} s={0.75} frame={frame + 9} />
          <PlantIcon x={plant + 90} y={y - 200} s={0.75} frame={frame + 20} />
          <path d={`M ${plant - 60} ${y - 165} L ${plant - 60} ${y - 120} L ${plant + 150} ${y - 120} L ${plant + 150} ${y - 6} M ${plant + 90} ${y - 176} L ${plant + 90} ${y - 120}`} stroke={INK} strokeWidth={4} fill="none" />
        </g>
      ) : null}
      <XfmrIcon x={t1} y={y} s={1.05} hot={hot} blocker={0} />
      <XfmrIcon x={t2} y={y} s={1.05} hot={hot} blocker={0} />
      {blockers > 0.01
        ? [t1, t2].map((x) => (
            <g key={x} opacity={blockers}>
              <rect x={x - 34} y={ground - 78} width={68} height={50} rx={6} fill="#17324a" stroke={OK} strokeWidth={5} />
              <path d={`M ${x - 16} ${ground - 64} L ${x - 16} ${ground - 42} M ${x + 16} ${ground - 64} L ${x + 16} ${ground - 42}`} stroke={OK} strokeWidth={6} />
            </g>
          ))
        : null}
      {shields > 0.01 ? [t1, t2].map((x) => <ShieldIcon key={x} x={x + 92} y={y - 96} s={0.95} p={shields} />) : null}
      <TownIcon x={town} y={y - 24} s={1.1} lit={lit} />
      {cones > 0.01 ? (
        <g opacity={Math.min(1, cones * 2)} transform={`translate(0 ${(1 - cones) * -90})`}>
          <ConeIcon x={960} y={wire - 44} s={0.9} />
          <ConeIcon x={1045} y={wire - 44} s={0.9} />
          <ConeIcon x={t2 - 96} y={y + 8} s={0.9} />
        </g>
      ) : null}
      {/* load bar */}
      {loadP > 0.01 ? (
        <g opacity={loadP}>
          <rect x={1120} y={170} width={120} height={160} rx={6} fill="#05080d" stroke={INK} strokeWidth={4} />
          <rect x={1130} y={320 - 140 * load} width={100} height={140 * load} fill={load > 0.8 ? RED : load > 0.68 ? colors.amber : OK} />
          <line x1={1114} x2={1246} y1={320 - 140 * 0.85} y2={320 - 140 * 0.85} stroke={RED} strokeWidth={4} strokeDasharray="8 6" />
          <text x={1260} y={210} fontFamily={MONO} fontWeight={600} fontSize={26} fill={RED} letterSpacing={2}>
            LIMIT
          </text>
          <text x={1100} y={260} textAnchor="end" fontFamily={MONO} fontWeight={600} fontSize={26} fill={INK} letterSpacing={3}>
            LINE LOADING
          </text>
        </g>
      ) : null}
      {labels > 0.01 ? (
        <g opacity={labels} fontFamily={MONO} fontWeight={600} fontSize={24} fill={INK} letterSpacing={3} textAnchor="middle">
          <text x={plant} y={y + 76}>POWER PLANT</text>
          <text x={t1 + 250} y={wire - 96}>LONG TRANSMISSION LINE</text>
          <text x={town} y={y + 76}>TOWN</text>
          <text x={t1 - 34} y={ground - 14} textAnchor="end" fontSize={22}>TRANSFORMER</text>
          <text x={t2 + 34} y={ground - 14} textAnchor="start" fontSize={22}>TRANSFORMER</text>
        </g>
      ) : null}
      {children}
    </svg>
  );
};

// =====================================================================
// XFMR: the transformer cutaway
// =====================================================================

export const XF = { x: 760, y: 500, neutralX: 760, groundY: 840 };
/**
 * A transformer in cutaway: tank, a three-leg laminated core, windings, three bushings, the neutral lead to ground.
 * gic: gold current up the neutral into the windings; heat: the core and windings glow; wave: 0 = clean sine out,
 * 1 = lopsided; spots: melt marks on the winding connections; blocker: the box on the neutral (gold stops below it);
 * acIn: the blue AC keeps flowing (0..1).
 */
export const XfmrCut: React.FC<{ p?: number; frame?: number; gic?: number; heat?: number; wave?: number; spots?: number; blocker?: number; acIn?: number; x?: number; y?: number; s?: number; outWave?: number; labels?: number }> = ({ p = 1, frame = 0, gic = 0, heat = 0, wave = 0, spots = 0, blocker = 0, acIn = 1, x = XF.x, y = XF.y, s = 1, outWave = 1, labels = 0 }) => {
  const legs = [-170, 0, 170];
  const hotC = (a: string, b: string) => {
    const pa = parseInt(a.slice(1), 16);
    const pb = parseInt(b.slice(1), 16);
    const ch = (sh: number) => Math.round(((pa >> sh) & 255) + ((((pb >> sh) & 255) - ((pa >> sh) & 255)) * heat));
    return `rgb(${ch(16)},${ch(8)},${ch(0)})`;
  };
  const dash = -(frame * 2.2) % 40;
  const gicIn = gic * (1 - blocker);
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", left: 0, top: 0, opacity: p, overflow: "visible" }}>
      <g transform={`translate(${x} ${y}) scale(${s})`}>
        {/* tank (cut open) */}
        <rect x={-330} y={-200} width={660} height={410} rx={14} fill="#0f1830" stroke={INK} strokeWidth={6} />
        <rect x={-330} y={-200} width={660} height={410} rx={14} fill="#c2603a" opacity={0.16 * heat} />
        <path d="M -330 -150 L -372 -150 L -372 170 L -330 170 M 330 -150 L 372 -150 L 372 170 L 330 170" stroke="#9fb0c8" strokeWidth={5} fill="none" />
        {[-110, -70, -30, 10, 50, 90, 130].map((k) => (
          <path key={k} d={`M -372 ${k} L -352 ${k} M 352 ${k} L 372 ${k}`} stroke="#9fb0c8" strokeWidth={4} />
        ))}
        {/* core */}
        <g fill={hotC("#5a6475", "#e0532c")} stroke={OUT} strokeWidth={4}>
          <rect x={-250} y={-160} width={500} height={44} />
          <rect x={-250} y={126} width={500} height={44} />
          {legs.map((k) => (
            <rect key={k} x={k - 26} y={-116} width={52} height={242} />
          ))}
        </g>
        {legs.map((k) =>
          [-14, 0, 14].map((d) => <line key={`${k}${d}`} x1={k + d} x2={k + d} y1={-112} y2={122} stroke="rgba(20,22,28,0.45)" strokeWidth={2} />),
        )}
        {/* windings */}
        {legs.map((k) => (
          <g key={k}>
            {Array.from({ length: 9 }, (_, i) => (
              <rect key={i} x={k - 62} y={-98 + i * 23} width={124} height={17} rx={8} fill={hotC("#b87333", "#ff9d3b")} stroke={OUT} strokeWidth={3} />
            ))}
          </g>
        ))}
        {heat > 0.05 ? legs.map((k) => <ellipse key={k} cx={k} cy={6} rx={96} ry={140} fill="#ff6a2a" opacity={0.2 * heat * (0.8 + 0.2 * Math.sin(frame / 5 + k))} />) : null}
        {/* bushings */}
        {legs.map((k) => (
          <g key={k}>
            <path d={`M ${k - 16} -200 L ${k - 9} -296 L ${k + 9} -296 L ${k + 16} -200 Z`} fill="#8a4a2e" stroke={OUT} strokeWidth={4} />
            <line x1={k} x2={k} y1={-296} y2={-330} stroke={INK} strokeWidth={5} />
            <line x1={k} x2={k} y1={-200} y2={-100} stroke="#b87333" strokeWidth={5} />
          </g>
        ))}
        {/* neutral: star point under the windings, lead out through the tank floor */}
        <path d={`M -170 112 L -170 190 L 170 190 L 170 112 M 0 112 L 0 ${XF.groundY - XF.y}`} stroke="#9fb0c8" strokeWidth={6} fill="none" />
        <path d={`M -34 ${XF.groundY - XF.y + 8} L 34 ${XF.groundY - XF.y + 8} M -22 ${XF.groundY - XF.y + 22} L 22 ${XF.groundY - XF.y + 22} M -10 ${XF.groundY - XF.y + 36} L 10 ${XF.groundY - XF.y + 36}`} stroke="#9fb0c8" strokeWidth={6} strokeLinecap="round" />
        {/* melt marks */}
        {spots > 0.01
          ? [[-170, 112], [0, 112], [170, 112], [-170, -100]].map(([sx, sy], i) => (
              <g key={i} opacity={Math.min(1, spots * 4 - i * 0.6)}>
                <circle cx={sx} cy={sy} r={20} fill="#1a0c08" stroke="#ff6a2a" strokeWidth={5} />
                <path d={`M ${sx - 10} ${sy - 4} L ${sx} ${sy + 8} L ${sx + 10} ${sy - 6}`} stroke="#ff6a2a" strokeWidth={4} fill="none" />
              </g>
            ))
          : null}
        {/* the storm current */}
        {gic > 0.01 ? (
          <g fill="none" strokeLinecap="round">
            <path d={`M 22 ${XF.groundY - XF.y + 100} L 22 ${blocker > 0.5 ? 292 : 190}`} stroke={GIC} strokeWidth={9} strokeDasharray="22 16" strokeDashoffset={dash} opacity={gic} />
            {gicIn > 0.01 ? (
              <g opacity={gicIn}>
                <path d="M 22 190 L 22 130 M -150 190 L -150 130 M 190 190 L 190 130 M -150 206 L 190 206" stroke={GIC} strokeWidth={9} strokeDasharray="22 16" strokeDashoffset={dash} />
                {legs.map((k) => (
                  <path key={k} d={`M ${k + 74} 104 L ${k + 74} -96`} stroke={GIC} strokeWidth={9} strokeDasharray="22 16" strokeDashoffset={dash} />
                ))}
              </g>
            ) : null}
          </g>
        ) : null}
        {blocker > 0.01 ? (
          <g opacity={blocker}>
            <rect x={-70} y={250} width={140} height={64} rx={8} fill="#17324a" stroke={OK} strokeWidth={6} />
            <path d="M -26 264 L -26 300 M 26 264 L 26 300" stroke={OK} strokeWidth={8} />
          </g>
        ) : null}
        {/* AC in (left) and out (right) */}
        {acIn > 0.01 ? <path d={sinePath(-760, -400, -250, 26, frame / 4).replace(/M/, "M")} stroke={AC} strokeWidth={6} fill="none" opacity={acIn} transform="translate(0 0)" /> : null}
        {outWave > 0.01 ? <path d={sinePath(400, 900, -250, 30, frame / 4, wave)} stroke={wave > 0.5 ? "#ff9d6b" : AC} strokeWidth={6} fill="none" opacity={outWave} /> : null}
        {labels > 0.01 ? (
          <g opacity={labels} fontFamily={MONO} fontWeight={600} fontSize={26} fill={INK} letterSpacing={3}>
            <text x={-420} y={-40} textAnchor="end">CORE</text>
            <line x1={-410} x2={-256} y1={-48} y2={-138} stroke={INK} strokeWidth={3} />
            <text x={-420} y={40} textAnchor="end">WINDINGS</text>
            <line x1={-410} x2={-236} y1={32} y2={10} stroke={INK} strokeWidth={3} />
            <text x={-90} y={270} textAnchor="end">NEUTRAL LEAD</text>
            <text x={60} y={XF.groundY - XF.y + 30}>GROUND</text>
          </g>
        ) : null}
      </g>
    </svg>
  );
};

// =====================================================================
// Compass, bars
// =====================================================================

/** The field-direction compass: N at the top, S at the bottom. deg: 0 = north, 180 = south. `pin` 0..1 shows the stop at S. */
export const Compass: React.FC<{ x?: number; y?: number; r?: number; deg: number; p?: number; pin?: number; label?: string; hot?: number }> = ({ x = 960, y = 520, r = 250, deg, p = 1, pin = 0, label = "THE CLOUD'S MAGNETIC FIELD", hot = 0 }) => (
  <g opacity={p}>
    <circle cx={x} cy={y} r={r} fill="#0c1326" stroke={INK} strokeWidth={7} />
    <circle cx={x} cy={y} r={r * 0.86} fill="none" stroke="rgba(233,241,251,0.18)" strokeWidth={3} />
    {Array.from({ length: 24 }, (_, i) => (
      <line key={i} x1={x} y1={y - r * 0.86} x2={x} y2={y - r * (i % 6 === 0 ? 0.74 : 0.8)} stroke={INK} strokeWidth={i % 6 === 0 ? 5 : 3} opacity={0.7} transform={`rotate(${i * 15} ${x} ${y})`} />
    ))}
    <text x={x} y={y - r * 0.5} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={r * 0.26} fill="#7fd3ff">
      N
    </text>
    <text x={x} y={y + r * 0.69} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={r * 0.26} fill={hot > 0.5 ? "#ff6b4a" : "#ff9d6b"}>
      S
    </text>
    {pin > 0.01 ? <rect x={x + r * 0.09} y={y + r * 0.72} width={r * 0.07} height={r * 0.16} fill={RED} opacity={pin} /> : null}
    <g transform={`rotate(${deg} ${x} ${y})`}>
      <path d={`M ${x} ${y - r * 0.78} L ${x + r * 0.09} ${y} L ${x - r * 0.09} ${y} Z`} fill={hot > 0.5 ? "#ff6b4a" : GIC} stroke={OUT} strokeWidth={4} strokeLinejoin="round" />
      <path d={`M ${x} ${y + r * 0.5} L ${x + r * 0.09} ${y} L ${x - r * 0.09} ${y} Z`} fill="#59627a" stroke={OUT} strokeWidth={4} strokeLinejoin="round" />
    </g>
    <circle cx={x} cy={y} r={r * 0.07} fill={INK} stroke={OUT} strokeWidth={4} />
    {label ? (
      <text x={x} y={y + r + 54} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={30} fill={INK} letterSpacing={4} opacity={0.85}>
        {label}
      </text>
    ) : null}
  </g>
);

/** A horizontal bar with a label above and a value at its end. frac 0..1 of w. */
export const WarnBar: React.FC<{ x: number; y: number; w: number; frac: number; label: string; value?: string; color?: string; p?: number; h?: number; valueP?: number; size?: number }> = ({ x, y, w, frac, label, value, color = OK, p = 1, h = 64, valueP = 1, size = 34 }) => (
  <g opacity={p}>
    <text x={x} y={y - 18} fontFamily={MONO} fontWeight={600} fontSize={size} fill={INK} letterSpacing={3}>
      {label}
    </text>
    <rect x={x} y={y} width={w} height={h} rx={6} fill="#05080d" stroke={INK} strokeWidth={4} />
    <rect x={x + 6} y={y + 6} width={Math.max(0, (w - 12) * frac)} height={h - 12} rx={3} fill={color} />
    {value ? (
      <text x={x + 6 + (w - 12) * frac + 18} y={y + h * 0.5 + size * 0.42} fontFamily={MONO} fontWeight={600} fontSize={size * 1.3} fill={color} letterSpacing={2} opacity={valueP} stroke={OUT} strokeWidth={7} paintOrder="stroke">
        {value}
      </text>
    ) : null}
  </g>
);

// =====================================================================
// The forecaster's / operator's desk (no people: an empty chair and a headset)
// =====================================================================

/**
 * CONSOLE: a desk seen from behind an empty chair, with a wall display area above it. Children are drawn on the wall
 * (an SVG group; the wall display spans x 360..1560, y 150..560). `dawn` 0..1 warms the room.
 */
export const Console: React.FC<{ p?: number; dawn?: number; cup?: boolean; headset?: boolean; children?: React.ReactNode; screens?: boolean; frame?: number }> = ({ p = 1, dawn = 0, cup = false, headset = true, children, screens = true, frame = 0 }) => (
  <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", left: 0, top: 0, opacity: p, overflow: "visible" }}>
    <rect width={1920} height={1080} fill={dawn > 0.5 ? "#2b2a33" : "#0c1224"} />
    {dawn > 0.01 ? <rect width={1920} height={1080} fill="#f6c98a" opacity={0.1 * dawn} /> : null}
    {/* wall display */}
    <rect x={340} y={130} width={1240} height={450} rx={10} fill="#060b18" stroke="#3d4a6b" strokeWidth={6} />
    {children}
    {/* desk */}
    <path d="M 120 760 L 1800 760 L 1920 900 L 0 900 Z" fill="#27304a" stroke={OUT} strokeWidth={5} />
    <rect x={0} y={900} width={1920} height={180} fill="#1a2136" />
    {screens
      ? [520, 960, 1400].map((sx, i) => (
          <g key={sx}>
            <rect x={sx - 150} y={610} width={300} height={150} rx={6} fill="#0a1124" stroke="#3d4a6b" strokeWidth={5} />
            <path d={sinePath(sx - 130, sx + 130, 690, 16 + i * 6, frame / (6 + i * 2))} stroke={i === 1 ? GIC : AC} strokeWidth={4} fill="none" opacity={0.8} />
            <rect x={sx - 16} y={760} width={32} height={14} fill="#3d4a6b" />
          </g>
        ))
      : null}
    {cup ? (
      <g>
        <rect x={1560} y={792} width={54} height={56} rx={6} fill={colors.parchment} stroke={OUT} strokeWidth={5} />
        <path d="M 1614 804 Q 1640 806 1638 822 Q 1636 838 1614 836" fill="none" stroke={OUT} strokeWidth={5} />
        <path d={`M 1576 782 Q ${1570 + 6 * Math.sin(frame / 12)} 762 1582 744 M 1596 782 Q ${1602 + 6 * Math.sin(frame / 10)} 760 1594 740`} fill="none" stroke="rgba(233,241,251,0.4)" strokeWidth={4} strokeLinecap="round" />
      </g>
    ) : null}
    {headset ? (
      <g fill="none" stroke="#9fb0c8" strokeWidth={7} strokeLinecap="round">
        <path d="M 300 836 Q 300 786 350 786 Q 400 786 400 836" />
        <rect x={288} y={826} width={24} height={36} rx={8} fill="#27304a" />
        <rect x={388} y={826} width={24} height={36} rx={8} fill="#27304a" />
      </g>
    ) : null}
    {/* the empty chair, from behind */}
    <g fill="#141a2c" stroke={OUT} strokeWidth={6} strokeLinejoin="round">
      <rect x={800} y={820} width={320} height={300} rx={44} />
      <rect x={760} y={960} width={44} height={130} rx={16} />
      <rect x={1116} y={960} width={44} height={130} rx={16} />
    </g>
  </svg>
);

/** A ring binder lying on the desk, with a tab label; `open` 0..1 swings the cover. */
export const Binder: React.FC<{ x: number; y: number; label: string; open?: number; p?: number; s?: number; lines?: string[]; lineP?: (i: number) => number }> = ({ x, y, label, open = 0, p = 1, s = 1, lines = [], lineP = () => 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", scale: String(s * (0.95 + 0.05 * p)), opacity: p, perspective: 1600 }}>
    <div style={{ width: 620, height: 400, background: colors.parchment, border: `4px solid ${OUT}`, boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", padding: "30px 40px 30px 70px", boxSizing: "border-box", color: colors.ink }}>
      {[70, 190, 310].map((k) => (
        <div key={k} style={{ position: "absolute", left: 14, top: k, width: 34, height: 34, borderRadius: 20, border: `6px solid #7b848d` }} />
      ))}
      {lines.map((t, i) => (
        <div key={i} style={{ ...mono, fontSize: 30, letterSpacing: 2, margin: "14px 0", opacity: lineP(i), borderBottom: "2px solid rgba(26,26,26,0.25)", paddingBottom: 6 }}>
          {t}
        </div>
      ))}
    </div>
    <div style={{ position: "absolute", inset: 0, background: "#2b3d5c", border: `4px solid ${OUT}`, transformOrigin: "left center", transform: `rotateY(${-open * 150}deg)`, backfaceVisibility: "hidden", display: open > 0.58 ? "none" : "flex", alignItems: "center", justifyContent: "center", boxSizing: "border-box" }}>
      <div style={{ background: "#f4efe2", color: colors.ink, border: `3px solid ${OUT}`, padding: "14px 30px", ...mono, fontSize: 40, letterSpacing: 4, textAlign: "center", whiteSpace: "pre-line" }}>{label}</div>
    </div>
  </div>
);

// =====================================================================
// Maps: any part of the world (equirectangular, 50 m coastlines), and the lower 48 with regions
// =====================================================================

type Countries = Feature<Geometry, { name: string }>[];
const BASE = geoEquirectangular().scale(180 / Math.PI).translate([0, 0]);
const basePath = geoPath(BASE);
let cache: { name: string; d: string; b: [[number, number], [number, number]] }[] | null = null;
const allPaths = () => {
  if (!cache) {
    const topo = world50 as unknown as Topology<{ countries: GeometryCollection<{ name: string }> }>;
    const feats = (feature(topo, topo.objects.countries) as FeatureCollection<Geometry, { name: string }>).features as Countries;
    cache = feats.filter((f) => f.properties.name !== "Antarctica").map((f) => ({ name: f.properties.name, d: basePath(f) ?? "", b: geoBounds(f) }));
  }
  return cache;
};
export type MapView = { lon: number; lat: number; scale: number };
/** Screen position of a lon/lat in a view (scale = pixels per degree). */
export const proj = (v: MapView, lon: number, lat: number): [number, number] => [960 + (lon - v.lon) * v.scale, 540 - (lat - v.lat) * v.scale];
export const mixView = (a: MapView, b: MapView, t: number): MapView => ({ lon: a.lon + (b.lon - a.lon) * t, lat: a.lat + (b.lat - a.lat) * t, scale: Math.exp(Math.log(a.scale) + (Math.log(b.scale) - Math.log(a.scale)) * t) });
export const VIEWS = {
  northAmerica: { lon: -96, lat: 44, scale: 17 } as MapView,
  eastUS: { lon: -84, lat: 36, scale: 34 } as MapView,
  atlantic: { lon: -40, lat: 48, scale: 17 } as MapView,
  quebec: { lon: -71, lat: 52.5, scale: 44 } as MapView,
  newEngland: { lon: -70.6, lat: 43.2, scale: 230 } as MapView,
  newZealand: { lon: 172.5, lat: -41.4, scale: 56 } as MapView,
  southAfrica: { lon: 25, lat: -29.5, scale: 50 } as MapView,
  gulf: { lon: -92, lat: 27, scale: 34 } as MapView,
  wisconsin: { lon: -96, lat: 39.5, scale: 26 } as MapView,
  world: { lon: 10, lat: 20, scale: 5.2 } as MapView,
};
/** Path (screen px) through lon/lat points in a view. */
export const llPath = (v: MapView, pts: [number, number][], close = false) => pts.map(([lo, la], i) => `${i ? "L" : "M"}${proj(v, lo, la).map((n) => n.toFixed(1)).join(" ")}`).join(" ") + (close ? " Z" : "");
/** Québec's outline (approximate, lon/lat), for highlighting the province on a country map. */
export const QUEBEC: [number, number][] = [[-79.5, 51.5], [-79.5, 54.6], [-77.5, 58.5], [-78.4, 60.8], [-77.6, 62.4], [-73.8, 62.4], [-71.6, 61.2], [-69.6, 60.9], [-69.4, 58.9], [-66.6, 58.6], [-64.6, 60.3], [-64.0, 58.9], [-64.2, 57.0], [-66.0, 55.2], [-67.4, 55.0], [-67.0, 52.8], [-63.6, 52.0], [-57.1, 52.0], [-57.1, 51.4], [-60.0, 50.2], [-66.4, 50.2], [-68.2, 49.2], [-64.3, 49.2], [-64.2, 48.6], [-66.3, 48.05], [-68.3, 47.9], [-69.2, 47.45], [-70.0, 46.7], [-70.3, 45.9], [-71.5, 45.0], [-74.7, 45.0], [-76.5, 45.5], [-79.5, 47.5]];

/**
 * A map of any part of the world. `fills` colors countries by name (e.g. {"New Zealand": "#3b5a3f"}). The render prop
 * draws on top in an SVG (use proj(v, lon, lat) and llPath). `dim` darkens the base. `clips={["Canada"]}` defines
 * clipPath "ss-clip-Canada" (the country's land), e.g. <g clipPath="url(#ss-clip-Canada)"> around a province outline.
 */
export const GeoMap: React.FC<{ view: MapView; fills?: Record<string, string>; p?: number; children?: (v: MapView) => React.ReactNode; dim?: number; sea?: string; land?: string; night?: boolean; clips?: string[] }> = ({ view, fills = {}, p = 1, children, dim = 0, sea, land, night, clips }) => {
  const paths = useMemo(allPaths, []);
  const vis = useMemo(() => {
    const hw = 960 / view.scale + 4;
    const hh = 540 / view.scale + 4;
    return paths.filter((c) => c.b[1][0] > view.lon - hw && c.b[0][0] < view.lon + hw && c.b[1][1] > view.lat - hh && c.b[0][1] < view.lat + hh || c.b[0][0] > c.b[1][0]);
  }, [paths, Math.round(view.lon), Math.round(view.lat), Math.round(view.scale)]); // eslint-disable-line react-hooks/exhaustive-deps
  const tf = `translate(${960 - view.lon * view.scale} ${540 + view.lat * view.scale}) scale(${view.scale})`;
  return (
    <AbsoluteFill style={{ background: sea ?? (night ? "#070d1c" : colors.sea), opacity: p }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute" }}>
        <defs>
          <pattern id="ssgrid" width={60} height={60} patternUnits="userSpaceOnUse">
            <path d="M 60 0 L 0 0 0 60" fill="none" stroke="rgba(233,241,251,0.05)" strokeWidth={1} />
          </pattern>
        </defs>
        <rect width={1920} height={1080} fill="url(#ssgrid)" />
        <g transform={tf}>
          {vis.map((c, i) => (
            <path key={i} d={c.d} fill={fills[c.name] ?? land ?? (night ? "#16213b" : colors.land)} stroke={colors.landEdge} strokeWidth={1.4} vectorEffect="non-scaling-stroke" strokeLinejoin="round" />
          ))}
        </g>
        <rect width={1920} height={1080} fill="#000" opacity={dim} />
      </svg>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(4,10,24,0.55) 100%)" }} />
      {children ? (
        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
          <defs>
            {(clips ?? []).map((name) => (
              <clipPath key={name} id={`ss-clip-${name.replace(/[^A-Za-z]/g, "")}`}>
                {vis.filter((c) => c.name === name).map((c, i) => (
                  <path key={i} d={c.d} transform={tf} />
                ))}
              </clipPath>
            ))}
          </defs>
          {children(view)}
        </svg>
      ) : null}
    </AbsoluteFill>
  );
};

/** A map pin with a label (SVG). */
export const Pin: React.FC<{ x: number; y: number; text?: string; sub?: string; p?: number; color?: string; size?: number; dx?: number; dy?: number; anchor?: "start" | "middle" | "end" }> = ({ x, y, text, sub, p = 1, color = REAL, size = 32, dx = 24, dy = 10, anchor = "start" }) => (
  <g opacity={p} transform={`translate(0 ${(1 - p) * -26})`}>
    <path d={`M ${x} ${y} L ${x - 13} ${y - 30} A 16 16 0 1 1 ${x + 13} ${y - 30} Z`} fill={color} stroke={OUT} strokeWidth={4} strokeLinejoin="round" />
    <circle cx={x} cy={y - 36} r={6} fill={OUT} />
    {text ? (
      <text x={x + dx} y={y - 26 + dy} fontFamily={MONO} fontWeight={600} fontSize={size} fill={INK} letterSpacing={3} textAnchor={anchor} stroke={OUT} strokeWidth={7} paintOrder="stroke">
        {text}
      </text>
    ) : null}
    {sub ? (
      <text x={x + dx} y={y - 26 + dy + size} fontFamily={MONO} fontWeight={600} fontSize={size * 0.72} fill={INK} opacity={0.85} letterSpacing={2} textAnchor={anchor} stroke={OUT} strokeWidth={6} paintOrder="stroke">
        {sub}
      </text>
    ) : null}
  </g>
);

/** Lon/lat → screen on the lower-48 map (Albers), for <USMap>. */
export const usXY = (lon: number, lat: number) => usProject(lon, lat);
const usRing = (ring: [number, number][]) => ring.map(([lo, la], i) => `${i ? "L" : "M"}${usProject(lo, la).map((v) => v.toFixed(1)).join(",")}`).join("") + "Z";
/** Named regions of the lower 48 (approximate outlines, clipped to the coast). */
export const US_REGIONS: Record<string, [number, number][]> = {
  northeast: [[-80.6, 42.4], [-79.0, 43.6], [-76.5, 44.3], [-74.8, 45.3], [-71.4, 45.4], [-69.2, 47.6], [-66.5, 47.5], [-66.3, 44.0], [-69.5, 42.8], [-69.6, 41.0], [-73.5, 40.0], [-74.5, 38.6], [-75.8, 39.4], [-78.0, 39.5], [-80.6, 39.9]],
  upperMidwest: [[-97.3, 49.6], [-95.0, 49.6], [-89.0, 48.3], [-87.5, 47.0], [-86.6, 45.5], [-87.4, 42.0], [-87.6, 40.2], [-91.6, 40.2], [-96.0, 40.4], [-96.8, 43.0], [-96.6, 46.0]],
  // high geoelectric hazard, after the USGS maps: the Upper Midwest and the East (Appalachians and Piedmont up through New England)
  hazardMidwest: [[-98.0, 49.6], [-95.0, 49.6], [-89.4, 48.2], [-87.2, 46.6], [-87.0, 44.6], [-88.4, 42.6], [-91.0, 41.2], [-94.6, 40.9], [-97.2, 42.8], [-98.4, 46.0]],
  hazardEast: [[-84.2, 34.2], [-81.6, 33.6], [-78.6, 34.8], [-76.6, 37.0], [-75.2, 38.6], [-73.6, 40.4], [-69.8, 41.4], [-69.6, 43.4], [-66.6, 44.4], [-66.8, 47.6], [-69.4, 47.6], [-71.2, 45.4], [-74.6, 45.2], [-76.0, 43.6], [-77.6, 41.2], [-80.4, 39.2], [-82.6, 36.6]],
  maine: [[-71.1, 43.0], [-70.6, 43.0], [-66.8, 44.6], [-67.6, 47.4], [-69.3, 47.6], [-70.4, 46.2], [-71.1, 45.3]],
};
/**
 * The lower 48 (Albers), 1920×1080, with optional neighbors. `regions` paints named regions (clipped to the country).
 * The render prop draws on top (use usXY(lon, lat)).
 */
export const USMap: React.FC<{ p?: number; land?: string; regions?: { id: keyof typeof US_REGIONS | string; fill: string; o?: number; hatch?: boolean }[]; neighbors?: boolean; children?: React.ReactNode; bg?: string; s?: number; dy?: number }> = ({ p = 1, land = "#27365a", regions = [], neighbors = true, children, bg = colors.sea, s = 1, dy = 0 }) => (
  <AbsoluteFill style={{ background: bg, opacity: p }}>
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", overflow: "visible" }}>
      <defs>
        <clipPath id="ss-us">
          <path d={US_PATH} />
        </clipPath>
        <pattern id="ss-hatch" width={18} height={18} patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <rect width={9} height={18} fill="rgba(242,165,49,0.75)" />
        </pattern>
      </defs>
      <g transform={`translate(${960 * (1 - s)} ${500 * (1 - s) + dy}) scale(${s})`}>
        {neighbors ? NEIGHBOR_PATHS.map((d, i) => <path key={i} d={d} fill="#182340" stroke="#2c3d66" strokeWidth={2} />) : null}
        <path d={US_PATH} fill={land} stroke={colors.landEdge} strokeWidth={3} strokeLinejoin="round" />
        <g clipPath="url(#ss-us)">
          {regions.map((r, i) => (
            <path key={i} d={usRing(US_REGIONS[r.id])} fill={r.hatch ? "url(#ss-hatch)" : r.fill} opacity={r.o ?? 1} />
          ))}
        </g>
        <path d={US_PATH} fill="none" stroke={colors.landEdge} strokeWidth={3} strokeLinejoin="round" />
        {children}
      </g>
    </svg>
  </AbsoluteFill>
);
