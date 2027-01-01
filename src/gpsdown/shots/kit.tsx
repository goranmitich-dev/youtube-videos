import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { colors, fonts } from "../theme";
import { ramp } from "./common";

/*
 * Shared 2D parts for the GPS video. Everything from the solar superstorm kit is re-exported (RealTag, RealFrame,
 * RealBg, Navy, Svg, T, Draw, Cap, TagAt, QDoc, Cover, PCard, Row, CheckBox, CalStrip, PostMortem, GeoMap, USMap,
 * Pin, Console, icons, ...). New here: the day counter (DayBar), the satellite, phone, cell tower, receiver box,
 * upload card, the ground-software flow diagram, the error graph, the week strip, clock faces and small scene icons.
 *
 * The two states: SCENARIO shots carry <DayBar>; REAL shots carry <RealTag> (+ <RealFrame>/<RealBg>) and never the DayBar.
 * No people, no logos, no agency seals. Real organizations in plain type only.
 */

export * from "../../solarstorm/shots/kit";
import { CommentCard as CommentCardBase } from "../../titan/shots/bits";
import { commentWord as gpsCommentWord } from "../remind";
import { INK, mono, OK, OUT, REAL, RED, SCN } from "../../solarstorm/shots/kit";

/** The comment card, timed to this video's own recording of the line (public/gpsdown/comment.mp3). */
export const CommentCard: React.FC<{ g: number }> = ({ g }) => <CommentCardBase g={g} word={gpsCommentWord} />;

export const SIG = colors.sig;
export const WARN = colors.warn;
export const OFF = colors.off;
const MONO = "IBM Plex Mono";
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

// =====================================================================
// The scenario's day counter
// =====================================================================

export const DAYS = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY", "MONDAY"] as const;

/**
 * The day counter, top left on every SCENARIO shot: a blue SCENARIO tag (plus REPLAY in the replay chapter),
 * "DAY 2 · WEDNESDAY" and eight pips (Monday to Monday) with the days so far lit. `day` may be fractional while
 * it ticks over. `a` = frame it eases in (negative when the previous shot already showed it). `note` adds a small
 * line (e.g. "4:30 p.m."). `big` 0..1 grows it to the center of the frame (chapter openers).
 */
export const DayBar: React.FC<{ day: number; a?: number; replay?: boolean; note?: string; big?: number; o?: number; off?: boolean }> = ({ day, a = -20, replay, note, big = 0, o = 1, off }) => {
  const f = useCurrentFrame();
  const p = ramp(f, a, a + 10) * o;
  if (p < 0.002) return null;
  const d = Math.max(0, Math.min(7, Math.round(day)));
  const s = 1 + 1.15 * big;
  return (
    <div style={{ position: "absolute", left: lerp(70, 960, big), top: lerp(56, 400, big), opacity: p, translate: `${lerp((1 - p) * -30, 0, big)}px 0px`, transform: `translate(${-50 * big}%, 0) scale(${s})`, transformOrigin: big > 0 ? "50% 0%" : "0 0" }}>
      <div style={{ display: "flex", gap: 10 }}>
        <div style={{ ...mono, fontSize: 26, letterSpacing: 6, color: "#06101f", background: SCN, padding: "4px 16px 3px" }}>SCENARIO</div>
        {replay ? <div style={{ ...mono, fontSize: 26, letterSpacing: 6, color: "#06101f", background: OK, padding: "4px 16px 3px" }}>REPLAY</div> : null}
      </div>
      <div style={{ background: "rgba(3,8,20,0.88)", border: `3px solid ${SCN}`, padding: "8px 22px 12px", display: "inline-block", minWidth: 372 }}>
        <div style={{ ...mono, fontSize: 46, letterSpacing: 3, color: "#ffffff", lineHeight: 1.12, whiteSpace: "nowrap" }}>
          DAY {d} <span style={{ color: SCN }}>·</span> <span style={{ fontSize: 34, letterSpacing: 4 }}>{DAYS[d]}</span>
        </div>
        {note ? <div style={{ ...mono, fontSize: 24, letterSpacing: 3, color: INK, opacity: 0.85 }}>{note}</div> : null}
        <div style={{ display: "flex", gap: 8, marginTop: 8 }}>
          {DAYS.map((_, i) => {
            const lit = clamp01(day - i + 1);
            return <div key={i} style={{ width: 36, height: 12, background: i === d ? (off ? WARN : "#ffffff") : lit > 0.5 ? SCN : "rgba(127,182,255,0.22)", border: `2px solid ${SCN}`, boxSizing: "border-box" }} />;
          })}
        </div>
      </div>
    </div>
  );
};

/** A plain dark tag for the top right (use on REAL shots, where the gold tag owns the top left; and for labels next to the DayBar). */
export const CapR: React.FC<{ a?: number; text: React.ReactNode; sub?: string; red?: boolean; size?: number; out?: number; y?: number; color?: string }> = ({ a = 4, y = 60, size = 40, text, sub, red, out, color }) => {
  const f = useCurrentFrame();
  const p = ramp(f, a, a + 10) * (out === undefined ? 1 : 1 - ramp(f, out, out + 8));
  if (p < 0.002) return null;
  return (
    <div style={{ position: "absolute", right: 70, top: y, opacity: p, translate: `${(1 - p) * 30}px 0`, textAlign: "right" }}>
      <div style={{ ...mono, display: "inline-block", fontSize: size, letterSpacing: 3, color: red ? "#fff" : (color ?? colors.gold), background: red ? RED : "rgba(3,8,20,0.9)", border: `3px solid ${red ? RED : (color ?? colors.gold)}`, padding: "8px 22px", boxShadow: "8px 10px 0 rgba(0,0,0,0.45)", whiteSpace: "nowrap" }}>{text}</div>
      {sub ? <div style={{ ...mono, fontSize: size * 0.6, letterSpacing: 3, color: INK, marginTop: 10, whiteSpace: "nowrap", textShadow: "0 2px 6px #000" }}>{sub}</div> : null}
    </div>
  );
};

/** A caption line near the bottom, above the subtitles' zone (keep on-screen text out of y > 900: captions live there). */
export const Lower: React.FC<{ a?: number; text: React.ReactNode; y?: number; size?: number; color?: string; out?: number }> = ({ a = 4, text, y = 820, size = 44, color = INK, out }) => {
  const f = useCurrentFrame();
  const p = ramp(f, a, a + 10) * (out === undefined ? 1 : 1 - ramp(f, out, out + 8));
  if (p < 0.002) return null;
  return <div style={{ position: "absolute", left: 960, top: y, translate: `-50% ${(1 - p) * 16}px`, opacity: p, ...mono, fontSize: size, letterSpacing: 4, color, whiteSpace: "nowrap", textShadow: "0 3px 10px rgba(0,0,0,0.8)" }}>{text}</div>;
};

// =====================================================================
// SVG icons (use inside <Svg>): all take x, y, s (scale), p (opacity)
// =====================================================================

type IconP = { x: number; y: number; s?: number; p?: number; rot?: number };
const G: React.FC<IconP & { children: React.ReactNode; sw?: number; color?: string; fill?: string }> = ({ x, y, s = 1, p = 1, rot = 0, children, sw = 5, color = INK, fill = "#16223f" }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} opacity={p} stroke={color} strokeWidth={sw} fill={fill} strokeLinejoin="round" strokeLinecap="round">
    {children}
  </g>
);

/** Color of a satellite state: 0 OK (white/blue), 1 BAD (amber), 2 UNHEALTHY (gray). */
export const stateInk = (state: number) => (state < 0.5 ? INK : state < 1.5 ? WARN : OFF);
export const stateSig = (state: number) => (state < 0.5 ? SIG : state < 1.5 ? WARN : OFF);

/** A navigation satellite, 2D: body, two wings, antenna cones pointing down. `state` 0 OK, 1 BAD, 2 UNHEALTHY (adds the red flag). About 220 wide at s=1. */
export const Sat2D: React.FC<IconP & { state?: number; flag?: number; worn?: boolean }> = ({ state = 0, flag, worn, ...r }) => {
  const ink = stateInk(state);
  const fl = flag ?? (state > 1.5 ? 1 : 0);
  return (
    <G {...r} color={ink}>
      <rect x={-104} y={-18} width={66} height={36} fill={state > 1.5 ? "#2a3044" : "#234a96"} />
      <rect x={38} y={-18} width={66} height={36} fill={state > 1.5 ? "#2a3044" : "#234a96"} />
      <path d="M -82 -18 V 18 M -60 -18 V 18 M 60 -18 V 18 M 82 -18 V 18" strokeWidth={3} />
      <rect x={-30} y={-34} width={60} height={68} rx={6} fill={worn ? "#4a4436" : "#1c2a4d"} />
      <path d="M -18 34 L -24 52 M 0 34 V 56 M 18 34 L 24 52" />
      <circle cx={0} cy={0} r={11} fill={stateSig(state)} stroke="none" opacity={state > 1.5 ? 0.35 : 1} />
      {fl > 0.02 ? (
        <g transform={`translate(20 -34) scale(1 ${fl})`}>
          <path d="M 0 0 V -46" stroke={INK} />
          <path d="M 0 -46 H 40 V -22 H 0 Z" fill={RED} stroke={RED} />
        </g>
      ) : null}
    </G>
  );
};

/** Signal arcs fanning down from a point (a satellite's broadcast). `t` animates; `bad` tints amber and jitters. */
export const SigArcs: React.FC<{ x: number; y: number; t: number; n?: number; reach?: number; state?: number; p?: number; spread?: number }> = ({ x, y, t, n = 3, reach = 260, state = 0, p = 1, spread = 0.9 }) => (
  <g opacity={p} fill="none" stroke={stateSig(state)} strokeLinecap="round">
    {Array.from({ length: n }, (_, k) => {
      const u = (((t * 0.6 + k / n) % 1) + 1) % 1;
      const rr = 30 + u * reach;
      const j = state > 0.5 && state < 1.5 ? Math.sin(t * 9 + k * 2) * 6 : 0;
      const a0 = Math.PI / 2 - spread / 2;
      const a1 = Math.PI / 2 + spread / 2;
      return <path key={k} d={`M ${x + j + Math.cos(a0) * rr} ${y + Math.sin(a0) * rr} A ${rr} ${rr} 0 0 1 ${x + j + Math.cos(a1) * rr} ${y + Math.sin(a1) * rr}`} strokeWidth={5} opacity={(1 - u) * 0.9} />;
    })}
  </g>
);

/** A clock face. `t` = seconds shown by the second hand (fractional = smooth); `hm` = hour-hand turns (0..1). */
export const ClockFace: React.FC<IconP & { r?: number; t?: number; hm?: number; color?: string; ticks?: boolean; face?: string; hot?: number }> = ({ r = 100, t = 0, hm = 0.12, color = INK, ticks = true, face = "#0f1830", hot = 0, ...g }) => (
  <G {...g} color={color} fill={face} sw={Math.max(4, r * 0.06)}>
    <circle r={r} />
    {ticks
      ? Array.from({ length: 12 }, (_, i) => {
          const a = (i / 12) * Math.PI * 2;
          return <path key={i} d={`M ${Math.sin(a) * r * 0.82} ${-Math.cos(a) * r * 0.82} L ${Math.sin(a) * r * 0.93} ${-Math.cos(a) * r * 0.93}`} strokeWidth={Math.max(3, r * 0.04)} />;
        })
      : null}
    <path d={`M 0 0 L ${Math.sin(hm * Math.PI * 2) * r * 0.5} ${-Math.cos(hm * Math.PI * 2) * r * 0.5}`} strokeWidth={Math.max(5, r * 0.08)} />
    <path d={`M 0 0 L ${Math.sin((t / 60) * Math.PI * 2) * r * 0.78} ${-Math.cos((t / 60) * Math.PI * 2) * r * 0.78}`} stroke={hot > 0.5 ? WARN : colors.gold} strokeWidth={Math.max(3, r * 0.04)} />
    <circle r={Math.max(4, r * 0.06)} fill={color} />
  </G>
);

/**
 * A phone showing a street map with a blue dot. About 300 x 600 at s=1, centered on x,y.
 * `dot` = the dot's offset on the map in px (0,0 = on the road at the center); `halo` = uncertainty radius;
 * `bars` = states of the five satellite-system bars (1 = lit, 0 = gray), omit to hide the strip; `on` 0..1 lights the screen.
 */
export const Phone: React.FC<IconP & { dot?: [number, number]; halo?: number; bars?: number[]; on?: number; id?: string }> = ({ dot = [0, 0], halo = 34, bars, on = 1, id = "ph", ...g }) => (
  <G {...g} color={OUT} sw={6} fill="#0b0f1a">
    <rect x={-150} y={-300} width={300} height={600} rx={38} />
    <clipPath id={`${id}-clip`}>
      <rect x={-132} y={-270} width={264} height={540} rx={18} />
    </clipPath>
    <g clipPath={`url(#${id}-clip)`} stroke="none">
      <rect x={-132} y={-270} width={264} height={540} fill="#e8e4d6" opacity={on} />
      <g opacity={on}>
        <path d="M -132 120 C -60 90 -20 150 132 100 L 132 180 C -10 230 -70 170 -132 200 Z" fill="#9fc9ea" />
        <rect x={-110} y={-250} width={84} height={96} fill="#d5d0bd" />
        <rect x={34} y={-250} width={80} height={150} fill="#d5d0bd" />
        <rect x={-110} y={-110} width={84} height={150} fill="#cfe0b8" />
        <rect x={34} y={-62} width={80} height={110} fill="#d5d0bd" />
        <path d="M 0 -270 V 270 M -132 -134 H 132 M -132 62 H 132" stroke="#ffffff" strokeWidth={22} fill="none" />
        <path d="M 0 -270 V 270" stroke="#f2c230" strokeWidth={4} strokeDasharray="14 12" fill="none" />
        <circle cx={dot[0]} cy={dot[1]} r={halo} fill="#2f7df6" opacity={0.22} />
        <circle cx={dot[0]} cy={dot[1]} r={15} fill="#2f7df6" stroke="#ffffff" strokeWidth={5} />
      </g>
      {bars ? (
        <g opacity={on}>
          <rect x={-132} y={206} width={264} height={64} fill="#0b0f1a" opacity={0.86} />
          {bars.map((b, i) => (
            <rect key={i} x={-110 + i * 46} y={250 - (16 + i * 5)} width={30} height={16 + i * 5} fill={b > 0.5 ? OK : "#4a5570"} />
          ))}
        </g>
      ) : null}
    </g>
    <rect x={-40} y={-292} width={80} height={10} rx={5} fill="#1d2333" stroke="none" />
  </G>
);

/**
 * A cell tower, side view, about 260 wide x 620 tall, base at x,y. A cabinet at its foot holds a clock (second hand `t`)
 * fed by a small GPS puck on the cabinet roof: `gps` 1 = link lit, 0 = gray (coasting). `good` draws the better clock
 * module (gold rim). `waves` 0..1 shows radio arcs from the antennas.
 */
export const CellTower: React.FC<IconP & { t?: number; gps?: number; good?: boolean; waves?: number; drift?: number; label?: string }> = ({ t = 0, gps = 1, good, waves = 0, drift = 0, label, ...g }) => (
  <G {...g} color={INK}>
    <path d="M -26 0 L -8 -560 H 8 L 26 0 Z" fill="#101a33" />
    <path d="M -24 -80 L 22 -160 M 22 -80 L -20 -160 M -20 -160 L 18 -250 M 18 -160 L -17 -250 M -17 -250 L 15 -340 M 15 -250 L -14 -340 M -14 -340 L 12 -430 M 12 -340 L -11 -430" strokeWidth={3} />
    {[-1, 1].map((k) => (
      <g key={k}>
        <rect x={k * 34 - 9} y={-548} width={18} height={76} rx={4} fill="#e9f1fb" />
        <rect x={k * 34 - 9} y={-452} width={18} height={60} rx={4} fill="#e9f1fb" />
        <path d={`M ${k * 8} -510 H ${k * 25} M ${k * 8} -422 H ${k * 25}`} strokeWidth={4} />
      </g>
    ))}
    <path d="M 0 -560 V -610" />
    {waves > 0.02
      ? [1, 2, 3].map((k) => (
          <g key={k} fill="none" stroke={SIG} strokeWidth={5} opacity={waves * (1 - k * 0.22)}>
            <path d={`M ${-50 - k * 26} ${-540 + k * 12} A ${40 + k * 30} ${40 + k * 30} 0 0 0 ${-50 - k * 26} ${-460 - k * 12}`} />
            <path d={`M ${50 + k * 26} ${-540 + k * 12} A ${40 + k * 30} ${40 + k * 30} 0 0 1 ${50 + k * 26} ${-460 - k * 12}`} />
          </g>
        ))
      : null}
    {/* cabinet with the clock */}
    <rect x={44} y={-150} width={150} height={150} rx={8} fill="#18233f" />
    <g transform="translate(119 -76)">
      <circle r={50} fill="#0b1226" stroke={good ? colors.gold : INK} strokeWidth={good ? 8 : 5} />
      <path d={`M 0 0 L ${Math.sin(((t + drift) / 60) * Math.PI * 2) * 38} ${-Math.cos(((t + drift) / 60) * Math.PI * 2) * 38}`} stroke={drift > 0.4 ? WARN : colors.gold} strokeWidth={5} />
      <path d="M 0 0 L 14 -18" strokeWidth={6} />
      <circle r={5} fill={INK} stroke="none" />
    </g>
    {/* GPS puck and its lead */}
    <path d="M 160 -150 V -176" stroke={gps > 0.5 ? SIG : OFF} strokeWidth={5} />
    <path d="M 140 -176 H 180 A 20 16 0 0 0 140 -176 Z" fill={gps > 0.5 ? SIG : "#39415a"} stroke={gps > 0.5 ? SIG : OFF} />
    {label ? (
      <text x={0} y={54} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={28} fill={INK} stroke="none" letterSpacing={3}>
        {label}
      </text>
    ) : null}
  </G>
);

/**
 * A GPS receiver box, about 220 x 150, centered. `mode`: "ok" (green, position shown), "ignored" (GPS: IGNORED, green),
 * "wrong" (shows a position, amber, unaware), "frozen" (dark display, padlock), "off" (dark).
 */
export const Receiver: React.FC<IconP & { mode?: "ok" | "ignored" | "wrong" | "frozen" | "off"; label?: boolean; reset?: number }> = ({ mode = "ok", label = true, reset = 0, ...g }) => {
  const c = mode === "ok" || mode === "ignored" ? OK : mode === "wrong" ? WARN : mode === "frozen" ? RED : OFF;
  return (
    <G {...g} color={INK} sw={5}>
      <rect x={-110} y={-70} width={220} height={140} rx={12} fill="#18233f" />
      <rect x={-90} y={-50} width={180} height={76} rx={6} fill="#060b18" stroke={c} strokeWidth={4} />
      <circle cx={-72} cy={48} r={8} fill={c} stroke="none" />
      <path d="M 60 -70 V -104 M 44 -104 H 76" />
      {label ? (
        <text x={0} y={-2} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={20} fill={c} stroke="none" letterSpacing={1}>
          {mode === "ok" ? "POSITION OK" : mode === "ignored" ? "GPS: IGNORED" : mode === "wrong" ? "POSITION OK" : mode === "frozen" ? "- - - - -" : ""}
        </text>
      ) : null}
      {mode === "frozen" ? (
        <g transform="translate(60 44)" stroke={RED} strokeWidth={5} fill="none">
          <rect x={-16} y={-8} width={32} height={26} rx={4} fill={RED} />
          <path d="M -9 -8 V -18 A 9 9 0 0 1 9 -18 V -8" />
        </g>
      ) : null}
      {reset > 0.02 ? <path d="M -150 -30 A 44 44 0 1 1 -150 30 M -150 30 l -16 -16 m 16 16 l 18 -12" fill="none" stroke={colors.gold} strokeWidth={6} opacity={reset} /> : null}
    </G>
  );
};

// =====================================================================
// Cards and diagrams (HTML or SVG, as noted)
// =====================================================================

const UP_ROWS = [
  ["SAT", "17"],
  ["ORBIT  a", "26 559 710.4 m"],
  ["ORBIT  e", "0.012 204 9"],
  ["ORBIT  i", "55.073 81 deg"],
  ["CLOCK  af0", "-2.184e-05 s"],
  ["CLOCK  af1", "+1.1e-12 s/s"],
  ["WEEK", "2 468"],
  ["VALID", "4 h"],
];

/**
 * HTML: the "NAV UPLOAD" table card (monospace rows of orbit and clock numbers for one satellite). `bad` = indices of
 * rows that turn amber (with `badP` 0..1); `p` fades the card in; `rows` 0..1 types the rows in order. Centered on x,y.
 * The numbers are illustrative (the card is labeled so in small type).
 */
export const UploadCard: React.FC<{ x?: number; y?: number; s?: number; p?: number; rows?: number; bad?: number[]; badP?: number; title?: string; rot?: number; stamp?: string; stampP?: number }> = ({ x = 960, y = 520, s = 1, p = 1, rows = 1, bad = [], badP = 0, title = "NAV UPLOAD", rot = 0, stamp, stampP = 0 }) =>
  p < 0.002 ? null : (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", rotate: `${rot}deg`, scale: String(s * (0.96 + 0.04 * p)), opacity: p, width: 720, background: "#071022", border: `4px solid ${badP > 0.5 ? WARN : SIG}`, boxShadow: "14px 16px 0 rgba(0,0,0,0.5)", padding: "18px 30px 20px", boxSizing: "border-box", fontFamily: fonts.mono, fontWeight: 600, color: INK }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", borderBottom: `3px solid ${SIG}`, paddingBottom: 8, marginBottom: 10 }}>
        <span style={{ fontSize: 40, letterSpacing: 6, color: SIG }}>{title}</span>
        <span style={{ fontSize: 18, letterSpacing: 3, opacity: 0.6 }}>ILLUSTRATIVE VALUES</span>
      </div>
      {UP_ROWS.map(([k, v], i) => {
        const on = clamp01(rows * UP_ROWS.length - i);
        const isBad = bad.includes(i) ? badP : 0;
        return (
          <div key={i} style={{ display: "flex", justifyContent: "space-between", fontSize: 31, letterSpacing: 2, lineHeight: 1.5, opacity: on, color: isBad > 0.5 ? WARN : INK, background: isBad > 0.5 ? "rgba(242,165,49,0.14)" : undefined, padding: "0 8px" }}>
            <span style={{ opacity: 0.75 }}>{k}</span>
            <span>{v}</span>
          </div>
        );
      })}
      {stamp && stampP > 0.02 ? <div style={{ position: "absolute", right: 26, bottom: 22, rotate: "-7deg", scale: String(1.4 - 0.4 * stampP), opacity: stampP, border: `5px solid ${RED}`, color: RED, fontSize: 40, letterSpacing: 5, padding: "2px 16px", background: "rgba(7,16,34,0.85)" }}>{stamp}</div> : null}
    </div>
  );

/**
 * SVG: the ground-software flow diagram. CONSTELLATION LIST → GROUND SOFTWARE → (CHECK) → UPLOAD → satellite.
 * p: draw-in 0..1 · strike: 0..1 strikes one row of the list (the retired satellite) · jolt: 0..1 the software box
 * stumbles (shake + amber) · bad: 0..1 the output turns amber · check: 0..1 shows the CHECK box · held: 0..1 the
 * check stops the bad upload (red bar, nothing reaches the dish) · sent: 0..1 a packet travels the last arrow.
 * Occupies x 160..1760, y about 330..720; `y` moves it.
 */
export const Flow: React.FC<{ p?: number; strike?: number; jolt?: number; bad?: number; check?: number; held?: number; sent?: number; frame?: number; y?: number; b?: boolean }> = ({ p = 1, strike = 0, jolt = 0, bad = 0, check = 0, held = 0, sent = 0, frame = 0, y = 520, b }) => {
  const shake = jolt > 0 && jolt < 1 ? Math.sin(frame * 2.4) * 7 * Math.sin(jolt * Math.PI) : 0;
  const xs = check > 0.02 ? [330, 770, 1150, 1500] : [330, 860, 0, 1420];
  const col = bad > 0.5 ? WARN : SIG;
  const box = (cx: number, w: number, h: number, title: string, color: string, extra?: React.ReactNode, dx = 0) => (
    <g transform={`translate(${cx + dx} ${y})`}>
      <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={12} fill="#0f1830" stroke={color} strokeWidth={5} />
      <text x={0} y={-h / 2 - 16} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={28} fill={color} letterSpacing={4}>
        {title}
      </text>
      {extra}
    </g>
  );
  const arrow = (x0: number, x1: number, color: string, o = 1) => (
    <g opacity={o} stroke={color} strokeWidth={6} fill="none" strokeLinecap="round" strokeLinejoin="round">
      <path d={`M ${x0} ${y} H ${x1 - 6}`} />
      <path d={`M ${x1 - 24} ${y - 14} L ${x1 - 4} ${y} L ${x1 - 24} ${y + 14}`} />
    </g>
  );
  return (
    <g opacity={p}>
      {box(
        xs[0],
        300,
        250,
        b ? "LIST (COPY)" : "CONSTELLATION LIST",
        INK,
        <g fontFamily={MONO} fontWeight={600} fontSize={24} fill={INK} letterSpacing={2}>
          {["SAT 01", "SAT 02", "SAT 03", "SAT 04", "SAT 05"].map((s, i) => (
            <g key={s}>
              <text x={-110} y={-70 + i * 40} opacity={i === 2 ? 1 - 0.55 * strike : 1}>
                {s}
              </text>
              <rect x={30} y={-88 + i * 40} width={80} height={20} fill={i === 2 && strike > 0.5 ? "#39415a" : OK} opacity={0.85} />
              {i === 2 ? <path d={`M -124 ${-78 + i * 40} H ${-124 + 250 * strike}`} stroke={RED} strokeWidth={6} /> : null}
            </g>
          ))}
        </g>,
      )}
      {arrow(xs[0] + 160, xs[1] - 170, INK)}
      {box(
        xs[1],
        320,
        200,
        b ? "SOFTWARE (COPY)" : "GROUND SOFTWARE",
        jolt > 0.3 ? WARN : INK,
        <g stroke={jolt > 0.3 ? WARN : INK} strokeWidth={5} fill="none" strokeLinecap="round">
          <circle r={46} />
          {Array.from({ length: 8 }, (_, i) => {
            const a = (i / 8) * Math.PI * 2 + (jolt > 0.3 ? 0.2 : frame * 0.03);
            return <path key={i} d={`M ${Math.cos(a) * 46} ${Math.sin(a) * 46} L ${Math.cos(a) * 62} ${Math.sin(a) * 62}`} strokeWidth={10} />;
          })}
          <circle r={14} fill={jolt > 0.3 ? WARN : INK} stroke="none" />
          {jolt > 0.3 ? <path d="M 84 -70 l 22 -22 m -22 0 l 22 22" stroke={WARN} strokeWidth={7} /> : null}
        </g>,
        shake,
      )}
      {check > 0.02 ? (
        <>
          {arrow(xs[1] + 170, xs[2] - 130, col)}
          <g opacity={check}>
            {box(
              xs[2],
              240,
              200,
              "CHECK",
              held > 0.5 ? RED : OK,
              <g fill="none" strokeLinecap="round" strokeLinejoin="round" strokeWidth={12}>
                {held > 0.5 ? <path d="M -34 -34 L 34 34 M 34 -34 L -34 34" stroke={RED} /> : <path d="M -40 4 L -12 32 L 42 -30" stroke={OK} />}
              </g>,
            )}
          </g>
          {arrow(xs[2] + 130, xs[3] - 130, held > 0.5 ? OFF : col, held > 0.5 ? 0.35 : 1)}
        </>
      ) : (
        arrow(xs[1] + 170, xs[3] - 130, col)
      )}
      {box(
        xs[3],
        240,
        200,
        "UPLOAD",
        held > 0.5 ? OFF : col,
        <g fontFamily={MONO} fontWeight={600} fontSize={22} fill={held > 0.5 ? OFF : col} letterSpacing={2}>
          {[0, 1, 2, 3].map((i) => (
            <rect key={i} x={-86} y={-66 + i * 36} width={172 - ((i * 37) % 60)} height={18} opacity={0.85} />
          ))}
        </g>,
      )}
      {/* the dish and the last hop */}
      <g transform={`translate(1700 ${y})`} opacity={held > 0.5 ? 0.4 : 1}>
        <path d="M -30 60 H 30 M 0 60 V 10" stroke={INK} strokeWidth={6} />
        <path d="M -46 -10 A 50 50 0 0 0 40 24 Z" fill="#16223f" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
        <path d="M 4 4 L 34 -36" stroke={INK} strokeWidth={5} />
      </g>
      {arrow(xs[3] + 130, 1640, held > 0.5 ? OFF : col, held > 0.5 ? 0.3 : 1)}
      {sent > 0.02 && held < 0.5 ? <rect x={lerp(xs[3] + 130, 1700, sent) - 12} y={y - 12 - (sent > 0.8 ? (sent - 0.8) * 500 : 0)} width={24} height={24} fill={col} /> : null}
    </g>
  );
};

/**
 * SVG: error against time. The curve starts on zero and bends up past a dashed limit. `p` 0..1 = how far the curve is
 * drawn. Frame: x0..x1, baseline y0, height h. Returns the point of the curve's tip via `tip` render prop (optional).
 */
export const ErrorGraph: React.FC<{ p: number; x0?: number; x1?: number; y0?: number; h?: number; limit?: number; labels?: boolean; o?: number; xLabel?: string; yLabel?: string; limitLabel?: string }> = ({ p, x0 = 360, x1 = 1560, y0 = 780, h = 460, limit = 0.22, labels = true, o = 1, xLabel = "TIME", yLabel = "ERROR", limitLabel = "WHAT A RECEIVER CAN ABSORB" }) => {
  const fn = (u: number) => Math.pow(u, 2.4);
  const n = 60;
  const pts = Array.from({ length: n + 1 }, (_, i) => {
    const u = (i / n) * p;
    return `${i ? "L" : "M"} ${(x0 + (x1 - x0) * u).toFixed(1)} ${(y0 - h * fn(u)).toFixed(1)}`;
  }).join(" ");
  const over = fn(p) > limit;
  return (
    <g opacity={o} fontFamily={MONO} fontWeight={600} letterSpacing={3}>
      <path d={`M ${x0} ${y0 - h - 30} V ${y0} H ${x1 + 30}`} fill="none" stroke={INK} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" />
      <path d={`M ${x0} ${y0 - h * limit} H ${x1}`} stroke={over ? RED : INK} strokeWidth={4} strokeDasharray="16 12" opacity={0.85} />
      {labels ? (
        <>
          <text x={x1} y={y0 - h * limit - 16} textAnchor="end" fontSize={26} fill={over ? RED : INK}>
            {limitLabel}
          </text>
          <text x={x0 - 20} y={y0 - h - 44} textAnchor="start" fontSize={28} fill={INK}>
            {yLabel}
          </text>
          <text x={x1 + 30} y={y0 + 44} textAnchor="end" fontSize={28} fill={INK}>
            {xLabel}
          </text>
        </>
      ) : null}
      <path d={pts} fill="none" stroke={over ? WARN : SIG} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" />
      <circle cx={x0 + (x1 - x0) * p} cy={y0 - h * fn(p)} r={13} fill={over ? WARN : SIG} />
    </g>
  );
};

/**
 * SVG: a strip of day boxes. `days` labels; `fill(i)` 0..1 fills box i with `color`. Centered on x; box w x h.
 */
export const WeekStrip: React.FC<{ x?: number; y: number; days?: string[]; fill?: (i: number) => number; color?: string; w?: number; h?: number; p?: number; gap?: number; mark?: string }> = ({ x = 960, y, days = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"], fill = () => 0, color = REAL, w = 170, h = 150, p = 1, gap = 14, mark }) => (
  <g opacity={p} fontFamily={MONO} fontWeight={600} letterSpacing={3}>
    {days.map((d, i) => {
      const cx = x + (i - (days.length - 1) / 2) * (w + gap);
      const k = clamp01(fill(i));
      return (
        <g key={i} transform={`translate(${cx} ${y})`}>
          <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={8} fill="#0f1830" stroke={INK} strokeWidth={4} />
          <rect x={-w / 2 + 4} y={-h / 2 + 4} width={(w - 8) * k} height={h - 8} rx={5} fill={color} opacity={0.92} />
          <text x={0} y={-h / 2 - 14} textAnchor="middle" fontSize={26} fill={INK}>
            {d}
          </text>
          {mark && k < 0.5 ? (
            <text x={0} y={18} textAnchor="middle" fontSize={56} fill={INK} opacity={0.5}>
              {mark}
            </text>
          ) : null}
        </g>
      );
    })}
  </g>
);

/** SVG: a horizontal bar with a label and a value (bar charts: 14 HOURS vs 4 DAYS, 1 DAY vs 1 MONTH). `frac` 0..1 of width w. */
export const HBar: React.FC<{ x: number; y: number; w: number; frac: number; label: string; value?: string; color?: string; p?: number; h?: number; size?: number; valueP?: number }> = ({ x, y, w, frac, label, value, color = SIG, p = 1, h = 60, size = 32, valueP = 1 }) => (
  <g opacity={p} fontFamily={MONO} fontWeight={600} letterSpacing={3}>
    <text x={x} y={y - 16} fontSize={size} fill={INK}>
      {label}
    </text>
    <rect x={x} y={y} width={w} height={h} fill="#0f1830" stroke={INK} strokeWidth={3} opacity={0.6} />
    <rect x={x} y={y} width={Math.max(4, w * clamp01(frac))} height={h} fill={color} />
    {value ? (
      <text x={x + Math.max(4, w * clamp01(frac)) + 20} y={y + h * 0.5 + size * 0.36} fontSize={size * 1.15} fill={color} opacity={valueP}>
        {value}
      </text>
    ) : null}
  </g>
);

// =====================================================================
// Small scene pieces (SVG)
// =====================================================================

/** The control building with its big dish, side view at dusk (the opening). Ground line at y; building left, dish right. About 900 wide. */
export const DishSite: React.FC<IconP & { beam?: number; lit?: number; bad?: number }> = ({ beam = 0, lit = 1, bad = 0, ...g }) => (
  <G {...g} color={OUT} sw={6}>
    <rect x={-420} y={-150} width={430} height={150} fill="#232c44" />
    <rect x={-420} y={-176} width={430} height={30} fill="#2f3a58" />
    {Array.from({ length: 6 }, (_, i) => (
      <rect key={i} x={-390 + i * 66} y={-110} width={40} height={50} fill={`rgba(255,214,130,${0.25 + 0.6 * lit})`} strokeWidth={4} />
    ))}
    <rect x={-60} y={-70} width={36} height={70} fill="#151c30" strokeWidth={4} />
    {/* the dish */}
    <path d="M 210 0 L 250 -170 H 290 L 330 0 Z" fill="#39435f" />
    <g transform="translate(270 -200) rotate(-32)">
      <path d="M -170 0 A 170 120 0 0 0 170 0 Z" fill="#dfe5ee" />
      <path d="M -170 0 H 170" />
      <path d="M 0 0 V -110 M -60 0 L 0 -110 L 60 0" strokeWidth={5} fill="none" />
      <circle cx={0} cy={-112} r={12} fill={bad > 0.5 ? WARN : SIG} />
      {beam > 0.02 ? <path d={`M 0 -124 V ${-124 - 900 * beam}`} stroke={bad > 0.5 ? WARN : SIG} strokeWidth={7} strokeDasharray="26 18" /> : null}
    </g>
    <path d="M -620 0 H 620" strokeWidth={7} />
  </G>
);

/** An equipment rack (about 200 x 420, base at y) with a small display line. `state`: "ok" | "bad" | "off". */
export const Rack: React.FC<IconP & { state?: "ok" | "bad" | "off"; text?: string; label?: string; glow?: number; module?: number }> = ({ state = "ok", text, label, glow = 0, module = 0, ...g }) => {
  const c = state === "ok" ? OK : state === "bad" ? WARN : OFF;
  return (
    <G {...g} color={INK}>
      <rect x={-100} y={-420} width={200} height={420} rx={8} fill="#131c36" />
      {[0, 1, 2, 3, 4].map((i) => (
        <g key={i}>
          <rect x={-82} y={-400 + i * 76} width={164} height={60} rx={4} fill="#0b1226" strokeWidth={3} />
          <circle cx={-62} cy={-370 + i * 76} r={6} fill={i === 1 ? c : state === "off" ? OFF : OK} stroke="none" />
        </g>
      ))}
      {text ? (
        <text x={12} y={-286} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={30} fill={c} stroke="none" letterSpacing={2}>
          {text}
        </text>
      ) : null}
      {module > 0.02 ? <rect x={-82} y={-172} width={164 * module} height={60} rx={4} fill={colors.gold} stroke={colors.gold} opacity={0.5 + 0.5 * glow} /> : null}
      {label ? (
        <text x={0} y={48} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={30} fill={INK} stroke="none" letterSpacing={4}>
          {label}
        </text>
      ) : null}
    </G>
  );
};

/** A tall guyed radio mast on the ground (the Loran / eLoran kind), base at x,y, about 520 tall. `on` 0..1 lights it; `waves` 0..1 draws long ground waves. */
export const Mast: React.FC<IconP & { on?: number; waves?: number; t?: number }> = ({ on = 1, waves = 0, t = 0, ...g }) => (
  <G {...g} color={on > 0.5 ? INK : OFF}>
    <path d="M 0 0 V -520" strokeWidth={9} />
    <path d="M 0 -500 L -190 0 M 0 -500 L 190 0 M 0 -320 L -120 0 M 0 -320 L 120 0" strokeWidth={3} />
    <circle cx={0} cy={-530} r={10} fill={on > 0.5 ? RED : "#39415a"} stroke="none" />
    <rect x={-34} y={-26} width={68} height={26} fill="#18233f" />
    {waves > 0.02
      ? [0, 1, 2, 3].map((k) => {
          const u = (((t * 0.25 + k / 4) % 1) + 1) % 1;
          return <ellipse key={k} cx={0} cy={-10} rx={80 + u * 620} ry={18 + u * 120} fill="none" stroke={colors.gold} strokeWidth={5} opacity={waves * (1 - u) * 0.9 * (on > 0.5 ? 1 : 0)} />;
        })
      : null}
  </G>
);

/** A radio navigation beacon hut (round white building with a cone antenna), base at x,y, about 240 wide. `waves` 0..1 */
export const Beacon: React.FC<IconP & { waves?: number; t?: number }> = ({ waves = 0, t = 0, ...g }) => (
  <G {...g} color={OUT} sw={6}>
    <ellipse cx={0} cy={-64} rx={170} ry={16} fill="#c9cfd8" />
    <rect x={-70} y={-64} width={140} height={64} fill="#eef1f5" />
    <path d="M -40 -80 L 0 -170 L 40 -80 Z" fill="#eef1f5" />
    <rect x={-14} y={-40} width={28} height={40} fill="#39435f" strokeWidth={4} />
    {waves > 0.02
      ? [0, 1, 2].map((k) => {
          const u = (((t * 0.4 + k / 3) % 1) + 1) % 1;
          return <path key={k} d={`M ${-60 - u * 240} ${-170 - u * 60} A ${80 + u * 300} ${80 + u * 300} 0 0 1 ${60 + u * 240} ${-170 - u * 60}`} fill="none" stroke={colors.gold} strokeWidth={5} opacity={waves * (1 - u)} />;
        })
      : null}
  </G>
);

/** An airliner in side view flying right, about 420 long, centered. No livery. */
export const Airliner: React.FC<IconP> = (g) => (
  <G {...g} color={OUT} sw={6} fill="#e9eef5">
    <path d="M -200 6 C -200 -22 -150 -30 -120 -30 H 130 C 180 -30 210 -6 214 6 C 200 22 170 28 130 28 H -150 C -180 28 -200 20 -200 6 Z" />
    <path d="M -196 -8 L -230 -86 H -190 L -140 -30 Z" fill="#d3dae6" />
    <path d="M -20 14 L -110 96 H -60 L 60 14 Z" fill="#c7cfdc" />
    <rect x={-10} y={40} width={62} height={26} rx={12} fill="#aeb8c8" />
    <path d="M 150 -12 H 186" strokeWidth={5} />
    {Array.from({ length: 9 }, (_, i) => (
      <rect key={i} x={-110 + i * 26} y={-14} width={12} height={10} fill="#39435f" stroke="none" />
    ))}
  </G>
);

/** A farm tractor from above with its planter bar (for field shots), about 120 long, heading right. */
export const TractorTop: React.FC<IconP & { hand?: number }> = ({ hand = 0, ...g }) => (
  <G {...g} color={OUT} sw={5}>
    <rect x={-70} y={-110} width={22} height={220} fill="#8a919a" />
    <rect x={-40} y={-30} width={90} height={60} rx={8} fill="#3f9a4a" />
    <rect x={-8} y={-22} width={36} height={44} rx={4} fill="#1d2b22" />
    <rect x={-46} y={-44} width={36} height={16} fill="#1a1a1a" />
    <rect x={-46} y={28} width={36} height={16} fill="#1a1a1a" />
    <rect x={28} y={-38} width={22} height={12} fill="#1a1a1a" />
    <rect x={28} y={26} width={22} height={12} fill="#1a1a1a" />
    {hand > 0.02 ? (
      <g transform="translate(10 -86)" opacity={hand} fill="none" stroke={colors.gold} strokeWidth={6}>
        <circle r={24} />
        <path d="M -24 0 H 24 M 0 0 V 24" />
      </g>
    ) : null}
  </G>
);

/** A pager / phone on a nightstand buzzing (the on-call joke). Centered; `buzz` 0..1 shakes it and lights its screen. */
export const Pager: React.FC<IconP & { buzz?: number; frame?: number }> = ({ buzz = 0, frame = 0, ...g }) => (
  <G {...g} color={OUT} sw={6}>
    <rect x={-330} y={60} width={660} height={34} fill="#5a4630" />
    <rect x={-300} y={94} width={30} height={170} fill="#4a3927" />
    <rect x={270} y={94} width={30} height={170} fill="#4a3927" />
    <g transform={`translate(${buzz * Math.sin(frame * 2.7) * 7} ${0}) rotate(${buzz * Math.sin(frame * 3.1) * 2.5})`}>
      <rect x={-110} y={-6} width={220} height={66} rx={12} fill="#1d2333" />
      <rect x={-92} y={8} width={130} height={38} rx={4} fill={buzz > 0.3 ? "#b7f0a0" : "#39415a"} strokeWidth={4} />
      <circle cx={74} cy={27} r={12} fill={buzz > 0.3 ? RED : "#4a5570"} strokeWidth={4} />
    </g>
    {buzz > 0.3
      ? [-1, 1].map((k) => (
          <path key={k} d={`M ${k * 140} 0 q ${k * 16} 14 0 28 M ${k * 170} -10 q ${k * 22} 24 0 48`} fill="none" stroke={INK} strokeWidth={5} opacity={0.5 + 0.5 * Math.sin(frame * 1.3)} />
        ))
      : null}
    {/* a lamp and an alarm clock, so the room reads as night */}
    <path d="M -250 60 V -40 M -300 -40 H -200 L -220 -110 H -280 Z" fill="#8f7a45" />
    <rect x={190} y={0} width={90} height={60} rx={8} fill="#0b0f1a" />
    <text x={235} y={42} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={30} fill={RED} stroke="none">
      3:12
    </text>
  </G>
);

/** A full-frame backdrop for scenario 2D shots (navy) with an optional horizon band. Use Navy for plain cards. */
export const Dusk: React.FC<{ children?: React.ReactNode; k?: number }> = ({ children, k = 1 }) => (
  <AbsoluteFill style={{ background: `linear-gradient(180deg, #0c1430 0%, #1b2a55 ${46 * k}%, #7a4a52 ${78 * k}%, #e0905a 100%)` }}>{children}</AbsoluteFill>
);
