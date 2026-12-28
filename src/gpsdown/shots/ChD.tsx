import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { rng } from "../../orbit/three/Space";
import { camAt, Port } from "../three/Port";
import type { CameraSpec, CraneState } from "../three/Port";
import { colors, fonts } from "../theme";
import { at, beatAt, ramp, shotLen } from "./common";
import { Airliner, Beacon, CapR, ClockFace, Console, DayBar, GeoMap, INK, mono, Navy, OFF, OK, OUT, Phone, Pin, REAL, RealBg, RealFrame, RealTag, RED, Sat2D, SIG, SigArcs, Svg, T, TractorTop, USMap, usXY, WARN } from "./kit";

/*
 * Part D: shots 74–99, "Day 1: where am I?". The phone is fine (five satellite systems), airliners keep flying,
 * small airports and ports are the problem, farms in April, 9-1-1. SCENARIO shots carry DayBar day 1; REAL shots
 * (80, 81, 83, 84, 85, 89, 94) carry the gold tag. No people, no airline or company names, no logos.
 */

const MONO = "IBM Plex Mono";
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const hex = (c: string) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
const mix = (a: string, b: string, t: number) => {
  const A = hex(a);
  const B = hex(b);
  return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], clamp01(t)))).join(",")})`;
};
const num = (n: number) => Math.round(n).toLocaleString("en-US");

/** SVG text with a dark outline (labels that sit on drawings). */
const TL: React.FC<{ x: number; y: number; children: React.ReactNode; size?: number; color?: string; anchor?: "start" | "middle" | "end"; o?: number; sw?: number; ls?: number }> = ({ x, y, children, size = 28, color = INK, anchor = "middle", o = 1, sw = 8, ls = 3 }) =>
  o < 0.002 ? null : (
    <text x={x} y={y} fontFamily={MONO} fontWeight={600} fontSize={size} fill={color} textAnchor={anchor} letterSpacing={ls} opacity={o} stroke={OUT} strokeWidth={sw} paintOrder="stroke" strokeLinejoin="round">
      {children}
    </text>
  );

/** The second line of a top-right caption. */
const CapR2: React.FC<{ a: number; text: React.ReactNode; color?: string; red?: boolean; out?: number; size?: number; y?: number }> = ({ y = 146, ...r }) => <CapR y={y} {...r} />;

/** Motion time (s) at frame f when the pace eases from 1 to r over d frames starting at f0. */
const paceT = (f: number, f0: number, d: number, r: number) => {
  if (f <= f0) return f / 30;
  const x = Math.min(f - f0, d);
  return (f0 + x - ((1 - r) * x * x) / (2 * d) + r * Math.max(0, f - f0 - d)) / 30;
};

// =====================================================================
// 74–77 · the phone and its five satellite systems
// =====================================================================

const SYS = [
  { name: "GPS", c: SIG },
  { name: "GLONASS", c: "#ff8a6a" },
  { name: "GALILEO", c: "#f2c230" },
  { name: "BEIDOU", c: "#b58cff" },
  { name: "QZSS", c: "#4be38a" },
];
const PH0 = { x: 960, y: 520, s: 1 };
const PH1 = { x: 960, y: 650, s: 0.7 };
const arcR = (i: number) => 470 - i * 55;

/** The five signal bars at the bottom of the phone's screen, one per system (drawn over <Phone>, same transform). */
const PhoneBars: React.FC<{ x: number; y: number; s: number; rot?: number; o: number; lit: number[]; gpsOff?: number }> = ({ x, y, s, rot = 0, o, lit, gpsOff = 0 }) =>
  o < 0.002 ? null : (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} opacity={o}>
      <clipPath id="d-bars">
        <rect x={-132} y={-270} width={264} height={540} rx={18} />
      </clipPath>
      <g clipPath="url(#d-bars)">
        <rect x={-132} y={196} width={264} height={74} fill="#0b0f1a" opacity={0.9} />
        {SYS.map((sy, i) => {
          const h = 22 + i * 6;
          const on = lit[i] ?? 0;
          return <rect key={i} x={-112 + i * 47} y={256 - h} width={32} height={h} rx={3} fill={i === 0 && gpsOff > 0.5 ? "#4a5570" : on > 0.5 ? sy.c : "#343c52"} />;
        })}
      </g>
    </g>
  );

/** The phone under its dome of five arcs of satellites (shots 75 and 76). */
const PhoneSky: React.FC<{ g: number; ph: { x: number; y: number; s: number }; prog: number[]; off?: number; halo?: number; dot?: [number, number]; count: number; countLabel: string; countColor?: string }> = ({ g, ph, prog, off = 0, halo = 34, dot = [0, 0], count, countLabel, countColor = INK }) => {
  const cx = PH1.x;
  const cy = PH1.y;
  return (
    <Svg>
      {SYS.map((sy, i) => {
        const p = prog[i];
        if (p < 0.002) return null;
        const r = arcR(i);
        const col = i === 0 && off > 0.5 ? OFF : sy.c;
        const n = 5 + (i % 2);
        const speed = (0.0011 + i * 0.00023) * (i % 2 ? -1 : 1);
        return (
          <g key={i} opacity={i === 0 ? 1 - 0.35 * off : 1}>
            <path d={`M ${cx - r} ${cy} A ${r} ${r} 0 0 1 ${cx + r} ${cy}`} fill="none" stroke={col} strokeWidth={3} opacity={0.3} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
            {Array.from({ length: n }, (_, k) => {
              const u = (((k / n + g * speed + i * 0.13) % 1) + 1) % 1;
              if (u > p) return null;
              const a = Math.PI + u * Math.PI;
              const x = cx + Math.cos(a) * r;
              const y = cy + Math.sin(a) * r;
              const edge = Math.min(1, Math.sin(u * Math.PI) * 5);
              return (
                <g key={k} transform={`translate(${x} ${y}) rotate(${(a * 180) / Math.PI + 90})`} opacity={edge}>
                  <path d="M -19 0 H 19" stroke={col} strokeWidth={7} strokeLinecap="round" />
                  <circle r={9} fill={col} stroke={OUT} strokeWidth={3} />
                </g>
              );
            })}
          </g>
        );
      })}
      <Phone x={ph.x} y={ph.y} s={ph.s} halo={halo} dot={dot} />
      <PhoneBars x={ph.x} y={ph.y} s={ph.s} o={clamp01(prog[0] * 3)} lit={prog} gpsOff={off} />
      {/* legend */}
      {SYS.map((sy, i) => {
        const p = clamp01(prog[i] * 2);
        const dead = i === 0 && off > 0.5;
        return (
          <g key={i} opacity={p} transform={`translate(${(1 - p) * -20} 0)`}>
            <circle cx={124} cy={330 + i * 60} r={12} fill={dead ? OFF : sy.c} stroke={OUT} strokeWidth={3} />
            <T x={154} y={341 + i * 60} size={32} anchor="start" color={dead ? OFF : INK}>
              {sy.name}
            </T>
            {i === 0 && off > 0.02 ? <path d={`M 104 ${330} H ${104 + 150 * off}`} stroke={RED} strokeWidth={6} strokeLinecap="round" /> : null}
          </g>
        );
      })}
      {/* count */}
      <g opacity={clamp01(prog[0] * 2)}>
        <T x={1640} y={560} size={230} color={countColor}>
          {count}
        </T>
        <T x={1640} y={624} size={30}>
          {countLabel}
        </T>
      </g>
    </Svg>
  );
};

/** 74 · a dark phone on a table; beat: it lights up, the dot exactly on the road. */
const Shot74: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(74, 0);
  const pick = ramp(f, at(74, "S111:Your"), at(74, "S111:Your") + 24);
  const on = ramp(f, b, b + 9);
  const ok = ramp(f, at(74, "S112:fine"), at(74, "S112:fine") + 8);
  const drift = f * 0.02;
  return (
    <Navy>
      <Svg>
        {/* the table, from above */}
        <rect x={150 - drift} y={170} width={1620 + 2 * drift} height={1000} rx={36} fill="#2b2019" stroke={OUT} strokeWidth={6} />
        {[250, 372, 505, 640, 790, 925].map((y, i) => (
          <path key={y} d={`M ${190 - drift} ${y} C 600 ${y + (i % 2 ? 14 : -12)} 1300 ${y + (i % 2 ? -10 : 12)} ${1730 + drift} ${y + 4}`} fill="none" stroke="#3a2b21" strokeWidth={5} />
        ))}
        {/* a cup, from above */}
        <g transform={`translate(${1480 + drift} 690)`} stroke={OUT} strokeWidth={5}>
          <circle r={96} fill="#d9d2c0" />
          <circle r={58} fill="#eee8d8" />
          <circle r={46} fill="#4a3022" />
          <path d="M 52 -24 Q 96 -30 96 0 Q 96 30 52 24" fill="none" strokeWidth={14} stroke="#eee8d8" />
          <ellipse cx={-12} cy={-12} rx={16} ry={9} fill="#6a4a36" stroke="none" opacity={0.7 + 0.2 * Math.sin(f / 11)} />
        </g>
        {/* the phone and its shadow */}
        <g transform={`translate(${lerp(880, PH0.x, pick) + 16} ${lerp(575, PH0.y, pick) + 20}) rotate(${lerp(-13, 0, pick)}) scale(${lerp(0.84, 1, pick)})`}>
          <rect x={-150} y={-300} width={300} height={600} rx={38} fill="#000" opacity={0.35} />
        </g>
        <Phone x={lerp(880, PH0.x, pick)} y={lerp(575, PH0.y, pick)} s={lerp(0.84, 1, pick)} rot={lerp(-13, 0, pick)} on={on} halo={34 + 4 * Math.sin(f / 7)} />
        {/* check mark */}
        {ok > 0.01 ? (
          <g transform={`translate(1330 420) scale(${0.6 + 0.4 * ok})`} opacity={ok}>
            <circle r={74} fill="#0f2a1a" stroke={OK} strokeWidth={8} />
            <path d="M -34 4 L -10 30 L 38 -26" fill="none" stroke={OK} strokeWidth={15} strokeLinecap="round" strokeLinejoin="round" />
          </g>
        ) : null}
      </Svg>
      <DayBar day={1} a={4} />
      <CapR text="WHERE AM I?" a={8} />
      <CapR2 text="YOUR PHONE IS FINE" a={at(74, "S112:fine") - 4} color={OK} />
    </Navy>
  );
};

/** 75 · one phone, five satellite systems. */
const Shot75: React.FC = () => {
  const f = useCurrentFrame();
  const mv = ramp(f, 0, 26);
  const five = at(75, "S114:It") - 10;
  const prog = SYS.map((_, i) => (i === 0 ? ramp(f, 12, 40) : ramp(f, five + (i - 1) * 9, five + (i - 1) * 9 + 16)));
  const count = prog.filter((p) => p > 0.5).length;
  return (
    <Navy>
      <PhoneSky g={f} ph={{ x: lerp(PH0.x, PH1.x, mv), y: lerp(PH0.y, PH1.y, mv), s: lerp(PH0.s, PH1.s, mv) }} prog={prog} count={Math.max(1, count)} countLabel={count > 1 ? "SATELLITE SYSTEMS" : "SATELLITE SYSTEM"} halo={34 + 4 * Math.sin((f + shotLen(74)) / 7)} />
      <DayBar day={1} />
      <CapR text="ONE PHONE · FIVE SATELLITE SYSTEMS" size={34} a={at(75, "S113:one") - 4} />
    </Navy>
  );
};

/** 76 · GPS goes gray; four are left; the dot barely notices. */
const Shot76: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + shotLen(75);
  const away = at(76, "S115:away");
  const off = ramp(f, away, away + 12);
  const bl = at(76, "S115:blue");
  const wide = ramp(f, bl, bl + 14) - 0.8 * ramp(f, at(76, "S115:barely"), at(76, "S115:barely") + 22);
  return (
    <Navy>
      <PhoneSky g={g} ph={PH1} prog={[1, 1, 1, 1, 1]} off={off} count={off > 0.5 ? 4 : 5} countLabel={off > 0.5 ? "STILL LISTENING" : "SATELLITE SYSTEMS"} countColor={off > 0.5 ? OK : INK} halo={34 + 4 * Math.sin((g + shotLen(74)) / 7) + 30 * wide} dot={[5 * wide * Math.sin(f / 3), 4 * wide * Math.cos(f / 4)]} />
      <DayBar day={1} />
      <CapR text="ONE PHONE · FIVE SATELLITE SYSTEMS" size={34} a={-20} out={away - 6} />
      <CapR text="GPS GONE · FOUR LEFT" a={away + 2} />
    </Navy>
  );
};

/** 77 · kinetic: SURPRISE No. 1: FOUR SPARES. */
const Shot77: React.FC = () => {
  const f = useCurrentFrame();
  const up = ramp(f, at(77, "S117:The") - 8, at(77, "S117:The") + 10);
  const st = ramp(f, 2, 12);
  const four = at(77, "S117:four");
  const sp = ramp(f, at(77, "S117:spares") - 4, at(77, "S117:spares") + 6);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: lerp(450, 215, up), translate: "-50% 0", scale: String((1.5 - 0.5 * st) * lerp(1.15, 0.86, up)), opacity: st, whiteSpace: "nowrap", fontFamily: fonts.serif, fontWeight: 700, fontSize: 130, letterSpacing: 6, color: colors.gold, borderBottom: `7px solid ${colors.gold}`, paddingBottom: 2, lineHeight: 1.15 }}>SURPRISE No. 1</div>
      <Svg>
        {SYS.map((sy, i) => {
          const p = ramp(f, at(77, "S117:The") + i * 5, at(77, "S117:The") + i * 5 + 10);
          const x = 960 + (i - 2) * 230;
          const hit = i > 0 ? ramp(f, four + (i - 1) * 4, four + (i - 1) * 4 + 6) : 0;
          const pulse = i > 0 ? hit * (1 - ramp(f, four + (i - 1) * 4 + 6, four + (i - 1) * 4 + 18)) : 0;
          const col = i === 0 ? OFF : sy.c;
          return (
            <g key={i} opacity={p} transform={`translate(${x} ${520 + (1 - p) * 30}) scale(${1 + 0.14 * pulse})`}>
              <circle r={70} fill={i === 0 ? "#1a2032" : "#0f1830"} stroke={col} strokeWidth={8} />
              <g transform="rotate(-25)">
                <path d="M -40 0 H 40" stroke={col} strokeWidth={12} strokeLinecap="round" />
                <circle r={18} fill={col} stroke={OUT} strokeWidth={4} />
              </g>
              {i === 0 ? <path d="M -48 48 L 48 -48" stroke={RED} strokeWidth={9} strokeLinecap="round" /> : null}
              <T x={0} y={116} size={28} color={i === 0 ? OFF : INK}>
                {sy.name}
              </T>
              {i > 0 && hit > 0.02 ? (
                <g transform="translate(52 -52)" opacity={hit}>
                  <circle r={24} fill="#0f2a1a" stroke={OK} strokeWidth={5} />
                  <path d="M -11 1 L -3 10 L 12 -8" fill="none" stroke={OK} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" />
                </g>
              ) : null}
            </g>
          );
        })}
      </Svg>
      <div style={{ position: "absolute", left: 960, top: 690, translate: "-50% 0", scale: String(1.25 - 0.25 * sp + 0.0006 * Math.max(0, f - four)), opacity: sp, whiteSpace: "nowrap", ...mono, fontSize: 120, letterSpacing: 10, color: "#fff", textShadow: "0 6px 0 rgba(0,0,0,0.5)" }}>FOUR SPARES</div>
      <DayBar day={1} />
    </Navy>
  );
};

// =====================================================================
// 78–79 · airliners
// =====================================================================

const CLOUDS = (() => {
  const r = rng(78);
  return Array.from({ length: 18 }, (_, i) => ({ x: -1700 + r() * 3400, y: i < 4 ? -330 + r() * 120 : 110 + r() * 330, w: 150 + r() * 190, v: 2.2 + r() * 1.6, k: r() }));
})();

const Cloud: React.FC<{ x: number; y: number; w: number; o: number; tone: number }> = ({ x, y, w, o, tone }) => (
  <g transform={`translate(${x} ${y})`} opacity={o}>
    <g fill={mix("#35548c", "#5578b0", tone)}>
      <ellipse cx={0} cy={0} rx={w} ry={w * 0.2} />
      <circle cx={-w * 0.42} cy={-w * 0.1} r={w * 0.22} />
      <circle cx={-w * 0.05} cy={-w * 0.2} r={w * 0.32} />
      <circle cx={w * 0.38} cy={-w * 0.1} r={w * 0.24} />
    </g>
    <g fill={mix("#4a6ca6", "#7d9ccc", tone)}>
      <circle cx={-w * 0.1} cy={-w * 0.27} r={w * 0.22} />
      <circle cx={w * 0.34} cy={-w * 0.15} r={w * 0.15} />
    </g>
  </g>
);

/** Arcs traveling from a source toward an angle (a directed signal). */
const Emit: React.FC<{ x: number; y: number; ang: number; t: number; color: string; reach: number; n?: number; spread?: number; o?: number }> = ({ x, y, ang, t, color, reach, n = 4, spread = 0.5, o = 1 }) => (
  <g fill="none" stroke={color} strokeWidth={5} strokeLinecap="round" opacity={o}>
    {Array.from({ length: n }, (_, k) => {
      const u = (((t + k / n) % 1) + 1) % 1;
      const rr = 30 + u * reach;
      const a0 = ang - spread / 2;
      const a1 = ang + spread / 2;
      return <path key={k} d={`M ${x + Math.cos(a0) * rr} ${y + Math.sin(a0) * rr} A ${rr} ${rr} 0 0 1 ${x + Math.cos(a1) * rr} ${y + Math.sin(a1) * rr}`} opacity={Math.sin(u * Math.PI) * 0.95} />;
    })}
  </g>
);

const Radar: React.FC<{ x: number; y: number; s?: number; g: number }> = ({ x, y, s = 1, g }) => {
  const c = Math.cos(g / 9);
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`} stroke={OUT} strokeWidth={6} strokeLinejoin="round">
      <path d="M -38 0 L -20 -130 H 20 L 38 0 Z" fill="#39435f" />
      <path d="M -30 -60 L 26 -100 M 30 -60 L -26 -100" strokeWidth={4} />
      <rect x={-34} y={-146} width={68} height={18} fill="#8a919a" />
      <rect x={-6} y={-168} width={12} height={24} fill="#8a919a" strokeWidth={4} />
      <g transform="translate(0 -196)">
        <ellipse rx={12 + 82 * Math.abs(c)} ry={34} fill={c > 0 ? "#eef1f5" : "#b9c0cc"} />
        {Math.abs(c) > 0.25 ? <path d={`M ${-82 * Math.abs(c)} 0 H ${82 * Math.abs(c)} M 0 -32 V 32`} strokeWidth={3} opacity={0.5} /> : null}
        {c > 0.2 ? <circle r={8} fill="#39435f" /> : null}
      </g>
    </g>
  );
};

/** The airliner over the clouds; from shot 79 the view pulls back to the ground stations. g = frames since shot 78 began. */
const AirScene: React.FC<{ g: number }> = ({ g }) => {
  const q = g - shotLen(78);
  const p = ramp(q, 0, 40);
  const S = lerp(1.55, 0.72, p);
  const px = lerp(960, 1040, p);
  const py = lerp(450, 345, p) + 7 * Math.sin(g / 19);
  const gy = lerp(1560, 800, p);
  const link = ramp(q, at(79, "S120:radio"), at(79, "S120:radio") + 14);
  const rad = ramp(q, at(79, "S120:radar"), at(79, "S120:radar") + 14);
  const bx = 450;
  const rx = 1470;
  const btop: [number, number] = [bx, gy - 221];
  const rtop: [number, number] = [rx, gy - 235];
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #0b1533 0%, #1a2f63 46%, #36558f 82%, #4f73a8 100%)" }}>
      <Svg>
        <g transform={`translate(${px} ${py}) scale(${S})`}>
          {CLOUDS.map((c, i) => {
            const x = ((((c.x - g * c.v) % 3400) + 3400 + 1700) % 3400) - 1700;
            return <Cloud key={i} x={x} y={c.y} w={c.w} tone={c.k} o={(c.y > 220 ? 1 - p : c.y > 0 ? 1 - 0.45 * p : 1) * (0.75 + 0.25 * c.k)} />;
          })}
        </g>
        {/* ground */}
        {p > 0.01 ? (
          <g>
            <path d={`M 0 ${gy - 40} Q 300 ${gy - 110} 640 ${gy - 46} T 1280 ${gy - 60} T 1920 ${gy - 50} V 1100 H 0 Z`} fill="#16264a" />
            <rect x={0} y={gy} width={1920} height={400} fill="#0e1a36" />
            <path d={`M 0 ${gy} H 1920`} stroke="#3d4f7c" strokeWidth={6} />
            {link > 0.01 ? <path d={`M ${btop[0]} ${btop[1]} L ${px - 60 * S} ${py + 34 * S}`} stroke={colors.gold} strokeWidth={5} strokeDasharray="6 20" strokeDashoffset={-g * 2.4} strokeLinecap="round" opacity={link * 0.9} /> : null}
            {rad > 0.01 ? <path d={`M ${rtop[0]} ${rtop[1]} L ${px + 90 * S} ${py + 34 * S}`} stroke={SIG} strokeWidth={5} strokeDasharray="6 20" strokeDashoffset={-g * 2.4} strokeLinecap="round" opacity={rad * 0.9} /> : null}
            <Beacon x={bx} y={gy} s={1.3} waves={link} t={g / 30} />
            <Radar x={rx} y={gy} s={1.2} g={g} />
            {rad > 0.01 ? <Emit x={rtop[0]} y={rtop[1]} ang={Math.atan2(py - rtop[1], px + 90 * S - rtop[0])} t={g / 26} color={SIG} reach={300} o={rad} spread={0.6} /> : null}
            <TL x={bx} y={gy + 54} size={30} o={link}>
              RADIO BEACON
            </TL>
            <TL x={rx} y={gy + 54} size={30} o={rad}>
              RADAR
            </TL>
          </g>
        ) : null}
        {/* speed lines and the airliner */}
        {[0, 1, 2].map((k) => {
          const u = (((g / 22 + k / 3) % 1) + 1) % 1;
          return <path key={k} d={`M ${px - (250 + u * 260) * S} ${py + (-30 + k * 30) * S} h ${-90 * S}`} stroke={INK} strokeWidth={4} strokeLinecap="round" opacity={0.35 * Math.sin(u * Math.PI)} />;
        })}
        <Airliner x={px} y={py} s={S} rot={-1.5 + 1.2 * Math.sin(g / 23)} />
      </Svg>
    </AbsoluteFill>
  );
};

const Shot78: React.FC = () => {
  const f = useCurrentFrame();
  const still = at(78, "S119:Still");
  return (
    <AbsoluteFill>
      <AirScene g={f} />
      <DayBar day={1} />
      <CapR text="AIRLINERS?" a={2} out={still - 6} />
      <CapR text="AIRLINERS: STILL FLYING" a={still} />
    </AbsoluteFill>
  );
};

const Shot79: React.FC = () => {
  const f = useCurrentFrame();
  const old = at(79, "S120:old");
  return (
    <AbsoluteFill>
      <AirScene g={f + shotLen(78)} />
      <DayBar day={1} />
      <CapR text="AIRLINERS: STILL FLYING" a={-20} out={old - 8} />
      <CapR text="OLD RADIO BEACONS + RADAR" a={old} />
      <CapR2 text="KEPT ON PURPOSE" a={at(79, "S120:exactly")} color={OK} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 80–81 · REAL · January 2022 · Denver
// =====================================================================

const CO = (lon: number, lat: number): [number, number] => [250 + (lon + 109.05) * 108.8, 250 + (41 - lat) * 140];
const CO_MTS = (() => {
  const r = rng(80);
  return Array.from({ length: 34 }, () => [-108.5 + r() * 2.9, 37.3 + r() * 3.4, 0.7 + r() * 0.6] as const).filter(([lo, la]) => !(la < 38.1 && lo < -106.4));
})();

const Shot80: React.FC = () => {
  const f = useCurrentFrame();
  const draw = ramp(f, 2, 30);
  const tx = at(80, "S121:stray");
  const txP = ramp(f, tx, tx + 10);
  const jam = at(80, "S121:jammed");
  const jamP = ramp(f, jam, jam + 26);
  const air = ramp(f, at(80, "S121:Denver's") - 4, at(80, "S121:Denver's") + 8);
  const h0 = at(80, "S121:for") - 20;
  const hours = 33 * ramp(f, h0, at(80, "S121:hours") + 8, 0, 1, (x) => x);
  const hP = ramp(f, 6, 18);
  const [x0, y0] = CO(-109.05, 41);
  const [x1, y1] = CO(-102.05, 37);
  const [ax, ay] = CO(-104.67, 39.86);
  const [dx, dy] = CO(-104.99, 39.74);
  const R = 116;
  const z = 1 + 0.03 * ramp(f, 0, shotLen(80), 0, 1, (x) => x);
  return (
    <RealBg>
      <Svg>
        <g transform={`translate(640 530) scale(${z}) translate(-640 -530)`}>
          <rect x={x0} y={y0} width={x1 - x0} height={y1 - y0} fill="#2c2a22" opacity={draw} />
          <Drawn d={`M ${x0} ${y0} H ${x1} V ${y1} H ${x0} Z`} p={draw} color={REAL} w={6} />
          <g opacity={draw * 0.7} fill="none" stroke="#8a7d5c" strokeWidth={4} strokeLinejoin="round" strokeLinecap="round">
            {CO_MTS.map(([lo, la, k], i) => {
              const [mx, my] = CO(lo, la);
              return <path key={i} d={`M ${mx - 16 * k} ${my + 10 * k} L ${mx} ${my - 12 * k} L ${mx + 16 * k} ${my + 10 * k}`} />;
            })}
          </g>
          <T x={x0 + 28} y={y1 - 28} size={36} anchor="start" color={REAL} opacity={draw * 0.75}>
            COLORADO
          </T>
          {/* the affected area */}
          <clipPath id="d80clip">
            <rect x={x0 - 60} y={y0 - 60} width={x1 - x0 + 120} height={y1 - y0 + 120} />
          </clipPath>
          <g clipPath="url(#d80clip)">
            <circle cx={ax} cy={ay} r={R * (0.3 + 0.7 * jamP)} fill={WARN} opacity={0.2 * jamP} />
            <circle cx={ax} cy={ay} r={R * (0.3 + 0.7 * jamP)} fill="none" stroke={WARN} strokeWidth={4} strokeDasharray="14 10" opacity={jamP} />
            {jamP > 0.01
              ? [0, 1, 2].map((k) => {
                  const u = (((f / 34 + k / 3) % 1) + 1) % 1;
                  return <circle key={k} cx={ax + 34} cy={ay + 22} r={10 + u * R * 1.1} fill="none" stroke={WARN} strokeWidth={4} opacity={jamP * (1 - u) * 0.8} />;
                })
              : null}
          </g>
          {/* the airport */}
          <g transform={`translate(${ax} ${ay})`} opacity={air}>
            <circle r={17} fill="#1f1a12" stroke={INK} strokeWidth={4} />
            <path d="M -9 6 L 9 -6 M -3 -8 L 5 9" stroke={INK} strokeWidth={4} strokeLinecap="round" />
          </g>
          <TL x={ax + 16} y={ay - 34} size={28} o={air} anchor="start">
            AIRPORT
          </TL>
          {/* the stray transmitter */}
          <g transform={`translate(${ax + 34} ${ay + 22}) scale(${0.5 + 0.5 * txP})`} opacity={txP} stroke={WARN} strokeWidth={5} strokeLinecap="round" fill="none">
            <path d="M 0 16 V -14 M -10 16 H 10" />
            <circle cy={-18} r={6} fill={WARN} />
          </g>
          <g opacity={txP}>
            <path d={`M ${ax + 44} ${ay + 44} L ${ax + 96} ${ay + 170}`} stroke={WARN} strokeWidth={3} />
            <TL x={ax + 100} y={ay + 204} size={28} color={WARN}>
              STRAY TRANSMITTER
            </TL>
          </g>
          <Pin x={dx} y={dy} text="DENVER" anchor="end" dx={-24} p={ramp(f, 22, 32)} />
        </g>
        {/* the clock */}
        <g opacity={hP}>
          <ClockFace x={1440} y={430} r={150} hm={hours / 12} t={hours * 15} face="#1f1a12" color={REAL} hot={1} />
          <T x={1440} y={720} size={120} color={hours >= 32.5 ? WARN : INK}>
            {`${Math.round(hours)} H`}
          </T>
          <T x={1440} y={776} size={30} color={INK}>
            OF GPS INTERFERENCE
          </T>
        </g>
        <T x={1440} y={850} size={26} opacity={0.75 * ramp(f, 30, 44)}>
          SOURCE: CISA, DECEMBER 2022
        </T>
      </Svg>
      <RealFrame />
      <RealTag year="JANUARY 2022" text="DENVER" />
      <CapR text="33 HOURS" a={at(80, "S121:thirty-three")} />
    </RealBg>
  );
};

/** A stroked path that draws on with p (kit's Draw, local so the dash math stays here). */
const Drawn: React.FC<{ d: string; p: number; color?: string; w?: number; o?: number }> = ({ d, p, color = INK, w = 5, o = 1 }) => <path d={d} fill="none" stroke={color} strokeWidth={w} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} opacity={p < 0.002 ? 0 : o} strokeLinecap="round" strokeLinejoin="round" />;

const BOARD = [
  ["10:05", "FLIGHT 204", "B12"],
  ["10:12", "FLIGHT 517", "A31"],
  ["10:20", "FLIGHT 088", "C24"],
  ["10:26", "FLIGHT 1432", "B7"],
  ["10:31", "FLIGHT 660", "A18"],
  ["10:40", "FLIGHT 375", "C9"],
  ["10:48", "FLIGHT 921", "B22"],
];

const Shot81: React.FC = () => {
  const f = useCurrentFrame();
  const z = 1 + 0.025 * ramp(f, 0, shotLen(81), 0, 1, (x) => x);
  const cell = { ...mono, fontSize: 38, letterSpacing: 3 } as const;
  return (
    <RealBg>
      <div style={{ position: "absolute", left: 380, top: 220, width: 1160, scale: String(z), transformOrigin: "50% 50%", background: "#0b0d12", border: `6px solid ${OUT}`, outline: "4px solid #5a5140", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "18px 34px 22px", boxSizing: "border-box", opacity: ramp(f, 0, 8) }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", borderBottom: `4px solid ${REAL}`, paddingBottom: 8, marginBottom: 8 }}>
          <span style={{ ...mono, fontSize: 50, letterSpacing: 10, color: REAL }}>ARRIVALS</span>
          <span style={{ ...mono, fontSize: 38, letterSpacing: 4, color: INK }}>
            10<span style={{ opacity: Math.floor(f / 15) % 2 ? 0.25 : 1 }}>:</span>02
          </span>
        </div>
        <div style={{ display: "flex", ...mono, fontSize: 26, letterSpacing: 5, color: INK, opacity: 0.6, padding: "2px 0 6px" }}>
          <span style={{ width: 210 }}>TIME</span>
          <span style={{ width: 420 }}>FLIGHT</span>
          <span style={{ width: 190 }}>GATE</span>
          <span>STATUS</span>
        </div>
        {BOARD.map((r, i) => {
          const p = ramp(f, 3 + i * 3, 11 + i * 3);
          const s0 = at(81, "S122:couldn't") - 4 + i * 5;
          const st = ramp(f, s0, s0 + 7);
          return (
            <div key={i} style={{ display: "flex", alignItems: "center", height: 64, borderTop: "2px solid #23262e", opacity: p }}>
              <span style={{ ...cell, width: 210, color: "#f4e9c8" }}>{r[0]}</span>
              <span style={{ ...cell, width: 420, color: "#f4e9c8" }}>{r[1]}</span>
              <span style={{ ...cell, width: 190, color: "#f4e9c8" }}>{r[2]}</span>
              <span style={{ ...cell, color: st > 0.5 ? OK : "#6b7388", display: "inline-block", scale: `1 ${st > 0.5 ? (st - 0.5) * 2 : 1 - st * 2}`, background: st > 0.5 ? "rgba(60,207,110,0.12)" : undefined, padding: "0 12px" }}>{st > 0.5 ? "ON TIME" : "· · · ·"}</span>
            </div>
          );
        })}
      </div>
      <RealFrame p={1} />
      <RealTag year="JANUARY 2022" text="DENVER" a={-20} />
      <CapR text="NO EFFECT FOUND ON FLIGHTS" size={36} a={at(81, "S122:find") - 6} />
    </RealBg>
  );
};

// =====================================================================
// The small airfield, from above (82, 83 beat, 85, 86)
// =====================================================================

/** A light airplane from above, nose toward +x, about 90 long. */
const LightPlane: React.FC<{ x: number; y: number; s?: number; rot?: number; o?: number; shadow?: [number, number] }> = ({ x, y, s = 1, rot = 0, o = 1, shadow }) => {
  const body = (
    <>
      <rect x={0} y={-56} width={22} height={112} rx={6} />
      <rect x={-42} y={-21} width={12} height={42} rx={4} />
      <path d="M -44 0 C -44 -7 -22 -10 18 -10 C 36 -10 48 -4 48 0 C 48 4 36 10 18 10 C -22 10 -44 7 -44 0 Z" />
    </>
  );
  return (
    <g opacity={o}>
      {shadow ? (
        <g transform={`translate(${x + shadow[0]} ${y + shadow[1]}) rotate(${rot}) scale(${s * 0.94})`} fill="#000" opacity={0.3}>
          {body}
        </g>
      ) : null}
      <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} fill="#eef1f5" stroke={OUT} strokeWidth={4} strokeLinejoin="round">
        {body}
        <rect x={16} y={-5} width={14} height={10} rx={3} fill="#39435f" stroke="none" />
      </g>
    </g>
  );
};

const PATCHES = (() => {
  const r = rng(82);
  const out: { x: number; y: number; w: number; h: number; k: number }[] = [];
  for (let i = -4; i < 4; i++) for (let j = -3; j < 3; j++) out.push({ x: i * 520 + r() * 60, y: j * 420 + r() * 50, w: 430 + r() * 70, h: 330 + r() * 70, k: Math.floor(r() * 3) });
  return out;
})();

/**
 * The airfield in its own coordinates (runway along x, centered on 0,0, 1100 long); `sun` 0..1 brightens it.
 * Children are drawn in the same coordinates (approach paths, airplanes).
 */
const Airfield: React.FC<{ f: number; x: number; y: number; s?: number; rot?: number; sun?: number; children?: React.ReactNode }> = ({ f, x, y, s = 1, rot = 0, sun = 0.4, children }) => {
  const grass = mix("#1a302c", "#4c8a4e", sun);
  const tones = [mix("#1f3a33", "#5f9a54", sun), mix("#263a2c", "#8c9450", sun), mix("#182b29", "#3f7a48", sun)];
  const tar = mix("#333948", "#5a606c", sun);
  const sock = 24 + 10 * Math.sin(f / 9) + 4 * Math.sin(f / 4);
  return (
    <>
      <rect width={1920} height={1080} fill={grass} />
      <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
        {PATCHES.map((p, i) => (
          <rect key={i} x={p.x} y={p.y} width={p.w} height={p.h} fill={tones[p.k]} opacity={0.75} />
        ))}
        {/* a country road */}
        <path d="M -2600 430 H 2600 M 760 -1600 V 1600" stroke={mix("#3a3f4a", "#9a9388", sun)} strokeWidth={16} fill="none" />
        {/* runway, taxiway, apron */}
        <g stroke={OUT} strokeWidth={5} strokeLinejoin="round">
          <rect x={176} y={30} width={48} height={130} fill={tar} />
          <rect x={40} y={150} width={400} height={150} fill={tar} />
          <rect x={-550} y={-38} width={1100} height={76} fill={tar} />
        </g>
        <path d="M -430 0 H 430" stroke="#e9f1fb" strokeWidth={5} strokeDasharray="44 36" opacity={0.85} />
        {[-1, 1].map((k) => (
          <g key={k} stroke="#e9f1fb" strokeWidth={6} opacity={0.85}>
            {[-24, -12, 0, 12, 24].map((d) => (
              <path key={d} d={`M ${k * 530} ${d} H ${k * 480}`} />
            ))}
          </g>
        ))}
        {/* hangar and a small building */}
        <g stroke={OUT} strokeWidth={5} strokeLinejoin="round">
          <rect x={470} y={160} width={170} height={130} fill={mix("#59616c", "#aeb6c0", sun)} />
          <path d="M 470 225 H 640" strokeWidth={4} />
          <rect x={-70} y={200} width={80} height={60} fill={mix("#6a5a48", "#c9b89a", sun)} />
        </g>
        <LightPlane x={110} y={226} rot={-90} s={0.9} />
        <LightPlane x={220} y={226} rot={-90} s={0.9} />
        <LightPlane x={340} y={222} rot={-78} s={0.9} />
        {/* windsock */}
        <g transform="translate(-330 130)">
          <circle r={34} fill="none" stroke="#e9f1fb" strokeWidth={5} opacity={0.7} />
          <g transform={`rotate(${sock})`}>
            <path d="M 0 -9 L 62 -4 L 62 4 L 0 9 Z" fill="#f2812e" stroke={OUT} strokeWidth={4} strokeLinejoin="round" />
            <path d="M 22 -7 V 7 M 42 -5.5 V 5.5" stroke="#fff" strokeWidth={5} />
          </g>
          <circle r={6} fill={OUT} />
        </g>
        {children}
      </g>
    </>
  );
};

/** 82 · the trouble is the small airports. */
const Shot82: React.FC = () => {
  const f = useCurrentFrame();
  const z = ramp(f, 0, shotLen(82), 0, 1, (x) => x);
  return (
    <AbsoluteFill>
      <Svg>
        <Airfield f={f} x={960 - 20 * z} y={560} rot={-10} s={1 + 0.1 * z} sun={0.42} />
      </Svg>
      <DayBar day={1} a={4} />
      <CapR text="THE TROUBLE: SMALL AIRPORTS" size={38} a={at(82, "S123:trouble") - 2} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 83 · REAL · 4,985 against 1,290
// =====================================================================

/** A pile of approach charts: n sheets, the top one showing a small plan view. Base center at x,y. */
const PILE_TH = 7.4;
const ChartPile: React.FC<{ x: number; y: number; n: number; color: string }> = ({ x, y, n, color }) => {
  const th = PILE_TH;
  return (
    <g transform={`translate(${x} ${y})`}>
      <ellipse cx={30} cy={6} rx={230} ry={26} fill="#000" opacity={0.3} />
      {Array.from({ length: Math.max(1, n) }, (_, i) => (
        <path key={i} d="M -180 0 L 120 0 L 190 -70 L -110 -70 Z" transform={`translate(0 ${-i * th})`} fill={i % 2 ? "#e6dcc0" : "#d2c7a8"} stroke={OUT} strokeWidth={2.5} strokeLinejoin="round" />
      ))}
      {/* the top sheet's drawing: x' = u - v - 180, y' = v */}
      <g transform={`translate(0 ${-(Math.max(1, n) - 1) * th}) matrix(1 0 -1 1 -180 0)`} fill="none" stroke={color} strokeWidth={4} strokeLinecap="round">
        <path d="M 22 -58 H 150" strokeWidth={7} />
        <path d="M 40 -22 H 180" strokeDasharray="10 8" />
        <rect x={186} y={-27} width={70} height={10} fill={color} stroke="none" />
        <circle cx={92} cy={-22} r={12} />
        <path d="M 200 -56 H 270 M 200 -44 H 250" strokeWidth={3} opacity={0.7} />
      </g>
    </g>
  );
};

const Shot83: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(83, 0);
  const gA = at(83, "S124:need") - 10;
  const gp = ramp(f, gA, gA + 46, 0, 1, (x) => 1 - (1 - x) * (1 - x));
  const rA = at(83, "S124:old") - 6;
  const rp = ramp(f, rA, rA + 26, 0, 1, (x) => 1 - (1 - x) * (1 - x));
  const four = at(83, "S124:four") - 6;
  const fp = ramp(f, four, four + 10);
  const hdr = ramp(f, at(83, "S124:landing") - 8, at(83, "S124:landing") + 4);
  const nG = Math.round(50 * gp);
  const nR = Math.round(13 * rp);
  if (f >= b) {
    const u = f - b;
    const drop = ramp(u, 2, 16);
    const z = ramp(u, 0, shotLen(83) - b, 0, 1, (x) => x);
    const none = ramp(f, at(83, "S125:nothing") - 2, at(83, "S125:nothing") + 8);
    return (
      <AbsoluteFill>
        <Svg>
          <Airfield f={f} x={660 - 16 * z} y={600} rot={-10} s={0.92 + 0.06 * z} sun={0.3} />
          <rect width={1920} height={1080} fill="#1f1a12" opacity={0.3} />
          {/* the one approach chart */}
          <g transform={`translate(1480 ${520 - (1 - drop) * 60}) rotate(${5 - (1 - drop) * 8}) scale(${1.25 - 0.25 * drop})`} opacity={drop}>
            <rect x={-176} y={-246} width={380} height={520} fill="#000" opacity={0.35} />
            <rect x={-190} y={-260} width={380} height={520} fill="#e6dcc0" stroke={OUT} strokeWidth={6} />
            <path d="M -160 -214 H 60" stroke="#3a3324" strokeWidth={9} />
            <path d="M -160 -186 H 160 M -160 -166 H 100" stroke="#3a3324" strokeWidth={4} opacity={0.6} />
            <rect x={-160} y={-140} width={320} height={190} fill="#d2c7a8" stroke="#3a3324" strokeWidth={4} />
            <path d="M -140 10 L 40 -66" stroke="#1d5fae" strokeWidth={6} strokeDasharray="14 10" />
            <rect x={40} y={-86} width={86} height={16} fill="#3a3324" transform="rotate(-23 40 -70)" />
            <circle cx={-60} cy={-24} r={16} fill="none" stroke="#1d5fae" strokeWidth={5} />
            <rect x={-160} y={76} width={320} height={84} fill="#0f1830" stroke="#1d5fae" strokeWidth={6} />
            <text x={0} y={136} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={52} letterSpacing={5} fill={SIG}>
              GPS ONLY
            </text>
            <g opacity={none}>
              <text x={-160} y={214} fontFamily={MONO} fontWeight={600} fontSize={30} letterSpacing={2} fill="#3a3324">
                RADIO:
              </text>
              <text x={160} y={214} textAnchor="end" fontFamily={MONO} fontWeight={600} fontSize={30} letterSpacing={2} fill="#b3352a">
                NONE
              </text>
            </g>
          </g>
        </Svg>
        <RealFrame p={1} />
        <RealTag year="2026" text="FAA COUNT" a={-20} />
        <CapR text="MANY SMALL FIELDS" a={4} />
        <CapR2 text="NOTHING ELSE" a={at(83, "S125:nothing") - 2} color={WARN} />
      </AbsoluteFill>
    );
  }
  return (
    <RealBg>
      <Svg>
        <T x={270} y={214} size={36} anchor="start" opacity={hdr}>
          U.S. LANDING APPROACHES
        </T>
        <path d="M 250 806 H 1290" stroke="#5a5140" strokeWidth={6} opacity={hdr} />
        {gp > 0.002 ? (
          <g>
            <ChartPile x={520} y={800} n={nG} color="#1d5fae" />
            <T x={525} y={800 - nG * PILE_TH - 96} size={96} color={SIG}>
              {num(4985 * gp)}
            </T>
            <T x={520} y={858} size={36}>
              NEED GPS
            </T>
          </g>
        ) : null}
        {rp > 0.002 ? (
          <g>
            <ChartPile x={1020} y={800} n={nR} color="#8a5a1c" />
            <T x={1025} y={800 - nR * PILE_TH - 96} size={96} color={REAL}>
              {num(1290 * rp)}
            </T>
            <T x={1020} y={858} size={36}>
              OLD RADIO KIND
            </T>
          </g>
        ) : null}
        <g opacity={fp} transform={`translate(1570 ${520 + (1 - fp) * 20})`}>
          <rect x={-210} y={-130} width={420} height={230} fill="#14110b" stroke={REAL} strokeWidth={5} />
          <T x={0} y={-66} size={36}>
            ABOUT
          </T>
          <T x={0} y={50} size={104} color={REAL}>
            4 TO 1
          </T>
        </g>
        <T x={1570} y={856} size={26} opacity={0.75 * hdr}>
          SOURCE: FAA, MARCH 2026
        </T>
      </Svg>
      <RealFrame />
      <RealTag year="2026" text="FAA COUNT" />
    </RealBg>
  );
};

// =====================================================================
// 84–85 · REAL · 2024 · Tartu, Estonia
// =====================================================================

const BV = { lon: 24.6, lat: 59.3, scale: 112 };
const BK = 1.94; // 1 / cos(59°): stretch north-south so the Baltic keeps its shape
const bxy = (lon: number, lat: number): [number, number] => [960 + (lon - BV.lon) * BV.scale, 540 - (lat - BV.lat) * BV.scale * BK];

const CalLeaf: React.FC<{ x: number; y: number; mon: string; day: string; p: number }> = ({ x, y, mon, day, p }) => (
  <g transform={`translate(${x} ${y + (1 - p) * 24}) scale(${0.9 + 0.1 * p})`} opacity={p}>
    <rect x={-92} y={-96} width={196} height={212} fill="#000" opacity={0.35} />
    <rect x={-100} y={-104} width={196} height={212} rx={8} fill="#f3efe2" stroke={OUT} strokeWidth={6} />
    <path d="M -100 -44 V -96 Q -100 -104 -92 -104 H 88 Q 96 -104 96 -96 V -44 Z" fill={REAL} stroke={OUT} strokeWidth={6} strokeLinejoin="round" />
    <text x={-2} y={-58} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={38} letterSpacing={5} fill="#14110b">
      {mon}
    </text>
    <text x={-2} y={78} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={112} fill="#14110b">
      {day}
    </text>
  </g>
);

const Shot84: React.FC = () => {
  const f = useCurrentFrame();
  const H = bxy(24.94, 60.17);
  const Tt = bxy(26.72, 58.38);
  const fly = ramp(f, 8, at(84, "S126:suspended") - 4);
  const sus = at(84, "S126:suspended");
  const sp = ramp(f, sus, sus + 10);
  const mo = at(84, "S126:for") - 8;
  const z = ramp(f, 0, shotLen(84), 0, 1, (x) => x);
  const px = lerp(H[0], Tt[0], fly);
  const py = lerp(H[1], Tt[1], fly);
  const ang = (Math.atan2(Tt[1] - H[1], Tt[0] - H[0]) * 180) / Math.PI;
  return (
    <AbsoluteFill style={{ background: colors.sea }}>
      <AbsoluteFill style={{ scale: String(1 + 0.03 * z), transformOrigin: "55% 50%" }}>
        <AbsoluteFill style={{ transform: `scaleY(${BK})` }}>
          <GeoMap view={BV} fills={{ Estonia: "#3f5a92" }} />
        </AbsoluteFill>
        <Svg>
          <TL x={bxy(25.2, 58.78)[0]} y={bxy(25.2, 58.78)[1]} size={34} o={0.8} ls={8}>
            ESTONIA
          </TL>
          <TL x={bxy(25.6, 61.25)[0]} y={bxy(25.6, 61.25)[1]} size={30} o={0.55} ls={8}>
            FINLAND
          </TL>
          <TL x={bxy(22.2, 59.72)[0]} y={bxy(22.2, 59.72)[1]} size={26} o={0.45} ls={6}>
            BALTIC SEA
          </TL>
          {/* the route */}
          <path d={`M ${H[0]} ${H[1]} L ${px} ${py}`} stroke={sp > 0.5 ? "#9aa3b5" : INK} strokeWidth={7} strokeLinecap="round" strokeDasharray={sp > 0.5 ? "4 22" : undefined} opacity={1 - 0.25 * sp} />
          {sp < 0.98 ? <LightPlane x={px} y={py} rot={ang} s={0.8} o={1 - sp} /> : null}
          {sp > 0.01 ? (
            <g transform={`translate(${(H[0] + Tt[0]) / 2} ${(H[1] + Tt[1]) / 2}) scale(${1.5 - 0.5 * sp})`} opacity={sp}>
              <circle r={36} fill="#1f1a12" stroke={RED} strokeWidth={7} />
              <path d="M -15 -15 L 15 15 M 15 -15 L -15 15" stroke={RED} strokeWidth={9} strokeLinecap="round" />
            </g>
          ) : null}
          <Pin x={H[0]} y={H[1]} text="HELSINKI" anchor="end" dx={-26} p={ramp(f, 2, 12)} size={34} />
          <Pin x={Tt[0]} y={Tt[1]} text="TARTU" p={ramp(f, 10, 20)} size={34} />
          {/* the calendar */}
          <CalLeaf x={250} y={600} mon="APR" day="29" p={ramp(f, mo, mo + 10)} />
          <g opacity={ramp(f, mo + 8, mo + 16)} stroke={INK} strokeWidth={8} fill="none" strokeLinecap="round" strokeLinejoin="round">
            <path d="M 366 604 H 428 M 408 584 L 430 604 L 408 624" />
          </g>
          <CalLeaf x={550} y={600} mon="JUN" day="1" p={ramp(f, mo + 12, mo + 22)} />
          <TL x={398} y={770} size={30} o={ramp(f, mo + 16, mo + 26)}>
            NO FLIGHTS ON THE ROUTE
          </TL>
        </Svg>
      </AbsoluteFill>
      <RealFrame />
      <RealTag year="2024" text="TARTU, ESTONIA" />
      <CapR text="ROUTE SUSPENDED" a={sus} />
      <CapR2 text="FOR A MONTH" a={at(84, "S126:for")} />
    </AbsoluteFill>
  );
};

const PATH_N = (() => {
  const r = rng(85);
  return Array.from({ length: 17 }, () => [r() - 0.5, r() * 6] as const);
})();

const Shot85: React.FC = () => {
  const f = useCurrentFrame();
  const jam = at(85, "S127:jammed") - 14;
  const br = ramp(f, jam + 10, jam + 62);
  const rip = ramp(f, jam, jam + 12);
  const z = ramp(f, 0, shotLen(85), 0, 1, (x) => x);
  const every = at(85, "S127:every");
  const planeX = -1560 + 5.2 * f;
  const wob = br * 9 * Math.sin(f / 6);
  return (
    <AbsoluteFill>
      <Svg>
        <Airfield f={f} x={1330 - 14 * z} y={585} rot={-8} s={0.8 + 0.03 * z} sun={0.28}>
          {/* the approach path: chevrons along the runway's line */}
          {PATH_N.map(([n, ph], i) => {
            const x = -1700 + i * 68;
            if (x < planeX + 70) return null;
            const off = br * n * 150 * (0.4 + 0.6 * Math.sin(f / 5 + ph) ** 2);
            const o = 1 - br * (0.35 + 0.6 * (0.5 + 0.5 * Math.sin(f * 0.8 + ph * 3)));
            return <path key={i} d={`M ${x - 14} ${off - 20} L ${x + 12} ${off} L ${x - 14} ${off + 20}`} fill="none" stroke={br > 0.45 ? "#9aa3b5" : SIG} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" opacity={o} transform={`rotate(${br * n * 70} ${x} ${off})`} />;
          })}
          <LightPlane x={planeX} y={wob} rot={br * 5 * Math.sin(f / 7)} s={1.5} shadow={[26, 34]} />
        </Airfield>
        <rect width={1920} height={1080} fill="#1f1a12" opacity={0.22} />
        {/* interference */}
        {rip > 0.01
          ? [0, 1, 2, 3, 4].map((k) => {
              const u = ((((f - jam) / 70 + k / 5) % 1) + 1) % 1;
              return <circle key={k} cx={1080} cy={-260} r={160 + u * 1250} fill="none" stroke={WARN} strokeWidth={7} opacity={rip * Math.sin(u * Math.PI) * 0.75} />;
            })
          : null}
        <TL x={430} y={566} size={30} color={br > 0.45 ? "#c5ccd8" : SIG} o={ramp(f, 6, 16)}>
          GPS APPROACH PATH
        </TL>
        {br > 0.02 ? <path d={`M 262 556 H ${262 + 336 * ramp(f, jam + 34, jam + 48)}`} stroke={RED} strokeWidth={6} strokeLinecap="round" /> : null}
      </Svg>
      <RealFrame p={1} />
      <RealTag year="2024" text="TARTU, ESTONIA" a={-20} />
      <CapR text="GPS JAMMED" a={at(85, "S127:jammed") - 4} color={WARN} />
      <CapR2 text="EVERY APPROACH NEEDED IT" size={34} a={every} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 86 · clear day: open · cloudy day: closed
// =====================================================================

const OVERCAST = (() => {
  const r = rng(86);
  const out: { x: number; y: number; r: number; k: number }[] = [];
  for (let j = 0; j < 6; j++) for (let i = 0; i < 10; i++) out.push({ x: -80 + i * 230 + r() * 120, y: 40 + j * 200 + r() * 110, r: 150 + r() * 80, k: r() });
  return out;
})();

const Shot86: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(86, 0);
  const cl = ramp(f, b - 8, b + 12);
  const land = ramp(f, 0, 84, 0, 1, (x) => 1 - (1 - x) ** 2.2);
  const alt = 1 - ramp(f, 0, 56);
  const lx = -1320 + 1250 * land;
  const u = f - b;
  // the second airplane: one circle above the cloud, then away
  const R = 215;
  const w = 0.078;
  const th = 0.33 + w * Math.min(u, 48);
  const ext = Math.max(0, u - 48) * R * w * 1.5;
  const cxp = 1010 + R * Math.cos(th) - ext * Math.sin(th);
  const cyp = 510 + R * Math.sin(th) + ext * Math.cos(th);
  const z = ramp(f, 0, shotLen(86), 0, 1, (x) => x);
  return (
    <AbsoluteFill>
      <Svg>
        <Airfield f={f} x={960 + 12 * z} y={590} rot={-10} s={1.02 + 0.04 * z} sun={1 - 0.55 * cl}>
          <LightPlane x={lx} y={0} s={1.5 + 0.3 * alt} shadow={[30 * alt + 6, 46 * alt + 8]} />
        </Airfield>
        {/* sun glare, then the overcast */}
        {cl > 0.002 ? (
          <g>
            <rect width={1920} height={1080} fill="#0c1326" opacity={0.3 * cl} />
            <g transform={`translate(${-(1 - cl) * 2300 + u * 0.7} 0)`}>
              {OVERCAST.map((c, i) => (
                <circle key={i} cx={c.x} cy={c.y} r={c.r} fill={mix("#7f8ba0", "#96a1b4", c.k)} />
              ))}
              {OVERCAST.map((c, i) => (
                <circle key={i} cx={c.x - c.r * 0.14} cy={c.y - c.r * 0.2} r={c.r * 0.72} fill={mix("#a3adbf", "#bcc5d4", c.k)} />
              ))}
            </g>
            <LightPlane x={cxp} y={cyp} rot={(th * 180) / Math.PI + 90} s={1.7} o={ramp(u, 0, 10)} shadow={[34, 48]} />
            {/* its track */}
            <path d={Array.from({ length: 24 }, (_, k) => {
              const uu = Math.max(0, Math.min(u, 48) - k * 1.6);
              const a = 0.33 + w * uu;
              return `${k ? "L" : "M"} ${1010 + R * Math.cos(a)} ${510 + R * Math.sin(a)}`;
            }).join(" ")} fill="none" stroke="#fff" strokeWidth={5} strokeDasharray="4 16" strokeLinecap="round" opacity={0.7 * ramp(u, 4, 14)} />
          </g>
        ) : null}
      </Svg>
      <DayBar day={1} a={4} />
      <CapR text="CLEAR DAY: OPEN" a={at(86, "S128:clear") - 4} color={OK} out={b - 8} />
      <CapR text="CLOUDY DAY: CLOSED" a={at(86, "S129:cloudy") - 2} color={WARN} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 87 · ships at sea
// =====================================================================

const BOXC = ["#a34a35", "#3f6c94", "#4f7f5a", "#8c9096", "#c2953e", "#d9d6cc"];
const SHIP_H = [3, 4, 4, 3, 4, 2, 3, 4, 3, 2];

const ShipSide: React.FC<{ x: number; y: number; s?: number; rot?: number }> = ({ x, y, s = 1, rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} stroke={OUT} strokeWidth={5} strokeLinejoin="round">
    {/* cargo */}
    {SHIP_H.map((h, i) =>
      Array.from({ length: h }, (_, k) => <rect key={`${i}${k}`} x={-226 + i * 54} y={-66 - (k + 1) * 28} width={50} height={28} fill={BOXC[(i * 3 + k * 2) % BOXC.length]} strokeWidth={3.5} />),
    )}
    {/* bridge and funnel at the stern */}
    <rect x={-322} y={-236} width={30} height={44} fill="#3a4658" />
    <rect x={-322} y={-224} width={30} height={12} fill="#b4543c" strokeWidth={3} />
    <path d="M -276 -196 V -262 M -288 -244 H -264" strokeWidth={4} />
    <rect x={-344} y={-196} width={96} height={132} fill="#e4e1d6" />
    <rect x={-354} y={-200} width={116} height={34} fill="#e4e1d6" />
    <rect x={-346} y={-192} width={100} height={16} fill="#ffd98a" strokeWidth={3} />
    {[-150, -124, -98].map((yy) => (
      <path key={yy} d={`M -332 ${yy} H -262`} stroke="#22303f" strokeWidth={7} strokeDasharray="12 10" />
    ))}
    {/* hull */}
    <path d="M -392 -66 H 300 L 404 -92 L 346 26 H -364 Q -392 26 -392 -8 Z" fill="#27364a" />
    <path d="M -391 -14 H 364 L 346 26 H -364 Q -390 26 -391 -14 Z" fill="#8a3b30" stroke="none" />
    <path d="M 330 -70 V -120" strokeWidth={4} />
  </g>
);

/** A round instrument panel with a label under it. */
const Dial: React.FC<{ x: number; y: number; p: number; label: string; children: React.ReactNode; face?: string }> = ({ x, y, p, label, children, face = "#0b1226" }) =>
  p < 0.002 ? null : (
    <g opacity={p} transform={`translate(${x} ${y + (1 - p) * 20})`}>
      <g transform={`scale(${0.85 + 0.15 * p})`}>
        <clipPath id={`dial-${label.replace(/ /g, "")}`}>
          <circle r={108} />
        </clipPath>
        <circle r={116} fill="#27304a" stroke={OUT} strokeWidth={6} />
        <circle r={108} fill={face} />
        <g clipPath={`url(#dial-${label.replace(/ /g, "")})`}>{children}</g>
        <circle r={108} fill="none" stroke={OUT} strokeWidth={4} />
      </g>
      <T x={0} y={164} size={30}>
        {label}
      </T>
    </g>
  );

const Shot87: React.FC = () => {
  const f = useCurrentFrame();
  const nav = at(87, "S131:Navigators");
  const bob = 5 * Math.sin(f / 16);
  const sx = 600 + f * 0.5;
  const sy = 742 + bob;
  const wave = (y: number, amp: number, ph: number, len: number) => {
    let d = `M -40 ${y}`;
    for (let x = -40; x <= 1960; x += 40) d += ` L ${x} ${y + amp * Math.sin(x / len + ph)}`;
    return d;
  };
  const sweep = (f * 5) % 360;
  const p1 = ramp(f, nav - 2, nav + 8);
  const p2 = ramp(f, nav + 9, nav + 19);
  const p3 = ramp(f, nav + 20, nav + 30);
  const step = (f - nav) / 26;
  const leg = 0.5 + 0.5 * Math.sin(step * Math.PI * 2);
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #0b1533 0%, #1b2d5c 40%, #3a5a8e 62%, #5d7fae 66%)" }}>
      <Svg>
        <circle cx={1650} cy={590} r={70} fill="#f3d9a0" opacity={0.85} />
        <rect x={0} y={660} width={1920} height={420} fill="#163258" />
        <path d={`${wave(672, 4, f / 20, 90)} V 690 H -40 Z`} fill="#1f416e" />
        <ShipSide x={sx} y={sy} rot={0.6 * Math.sin(f / 16 + 1)} />
        {/* bow wave and wake */}
        <path d={`M ${sx + 352} ${sy + 4} q 30 -22 62 -2 q 20 12 44 2`} fill="none" stroke="#dbe7f5" strokeWidth={6} strokeLinecap="round" opacity={0.8} />
        <path d={`${wave(758, 7, -f / 12, 70)} V 1090 H -40 Z`} fill="#12284a" />
        <path d={wave(758, 7, -f / 12, 70)} fill="none" stroke="#2c4f82" strokeWidth={5} />
        <path d={`${wave(830, 9, -f / 9 + 2, 95)} V 1090 H -40 Z`} fill="#0e2040" />
        <path d={wave(830, 9, -f / 9 + 2, 95)} fill="none" stroke="#244470" strokeWidth={5} />
        {/* from the bridge to its instruments */}
        <path d={`M ${sx - 296} ${sy - 204} L 740 470`} stroke={INK} strokeWidth={4} strokeDasharray="6 12" strokeLinecap="round" opacity={0.7 * p1} />
        <Dial x={820} y={360} p={p1} label="RADAR" face="#06140f">
          <g fill="none" stroke="#2f8f5a" strokeWidth={3}>
            <circle r={36} />
            <circle r={72} />
            <path d="M -108 0 H 108 M 0 -108 V 108" />
          </g>
          <g transform={`rotate(${sweep})`}>
            <path d="M 0 0 L 108 0 A 108 108 0 0 0 76 -76 Z" fill="#4be38a" opacity={0.28} />
            <path d="M 0 0 H 108" stroke="#7dffb0" strokeWidth={5} />
          </g>
          {[[40, -50], [-62, 20], [18, 70]].map(([bx, by], i) => {
            const a = ((Math.atan2(by, bx) * 180) / Math.PI + 360) % 360;
            const age = (sweep - a + 360) % 360;
            return <circle key={i} cx={bx} cy={by} r={7} fill="#7dffb0" opacity={Math.max(0.15, 1 - age / 300)} />;
          })}
        </Dial>
        <Dial x={1150} y={360} p={p2} label="COMPASS" face="#e9e4d2">
          <g stroke="#3a3324" strokeLinecap="round">
            {Array.from({ length: 24 }, (_, i) => {
              const a = (i / 24) * Math.PI * 2;
              return <path key={i} d={`M ${Math.sin(a) * (i % 6 ? 92 : 80)} ${-Math.cos(a) * (i % 6 ? 92 : 80)} L ${Math.sin(a) * 102} ${-Math.cos(a) * 102}`} strokeWidth={i % 6 ? 3 : 6} />;
            })}
          </g>
          <text x={0} y={-48} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={34} fill="#3a3324">
            N
          </text>
          <g transform={`rotate(${24 + 5 * Math.sin(f / 13) + 2 * Math.sin(f / 5)})`} stroke={OUT} strokeWidth={3} strokeLinejoin="round">
            <path d="M -13 0 L 0 -84 L 13 0 Z" fill="#c0392b" />
            <path d="M -13 0 L 0 84 L 13 0 Z" fill="#f3efe2" />
            <circle r={8} fill="#3a3324" />
          </g>
        </Dial>
        <Dial x={1480} y={360} p={p3} label="PAPER CHART" face="#e6dcc0">
          <path d="M -108 -36 H 108 M -108 36 H 108 M -36 -108 V 108 M 36 -108 V 108" stroke="#b8ab88" strokeWidth={2} />
          <path d="M -110 -64 C -70 -80 -56 -30 -20 -44 C 10 -56 30 -92 110 -84 V -110 H -110 Z" fill="#c9d6a8" stroke="#6a7a4a" strokeWidth={3} />
          <path d="M -80 70 L 70 -10" stroke="#3a3324" strokeWidth={4} strokeDasharray="10 8" />
          <circle cx={-80} cy={70} r={6} fill="#3a3324" />
          {/* dividers stepping along the course */}
          <g transform={`translate(${-50 + 6 * Math.sin(step * Math.PI)} ${54 - 3 * Math.sin(step * Math.PI)}) rotate(-28)`} stroke={OUT} strokeWidth={4} strokeLinecap="round">
            <path d={`M 26 -78 L ${26 - 22 - 8 * leg} 0`} stroke="#8a919a" strokeWidth={8} />
            <path d={`M 26 -78 L ${26 + 22 + 8 * leg} 0`} stroke="#8a919a" strokeWidth={8} />
            <circle cx={26} cy={-80} r={10} fill="#c2953e" />
          </g>
        </Dial>
      </Svg>
      <DayBar day={1} />
      <CapR text="SHIPS AT SEA: FINE" a={at(87, "S130:sea") - 6} color={OK} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 88, 89, 91 · the container terminal (3D)
// =====================================================================

/** Looking down on the yard from the land side (sea at the top of the frame, as in the wide view). */
const PORT_DOWN: CameraSpec = { position: [0, 440, -170], target: [0, 0, -84], fov: 40 };

const Shot88: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(88, 0);
  const wide: CameraSpec = { position: [240 - Math.min(f, b) * 0.2, 142 + Math.min(f, b) * 0.06, -335], target: [0, 0, -10], fov: 38 };
  const u = f - b;
  const down: CameraSpec = { position: [0, 440 - Math.max(0, u - 70) * 0.11, -170], target: PORT_DOWN.target, fov: 40 };
  const cam = f < b ? wide : camAt(wide, down, 84, u);
  const gps = at(88, "S133:GPS");
  const ticks = ramp(f, gps - 12, gps + 16);
  return (
    <AbsoluteFill>
      <Port camera={cam} t={f / 30} ticks={ticks} />
      <DayBar day={1} />
      <CapR text="THE PORTS ARE THE PROBLEM" a={at(88, "S132:ports") - 4} out={b + 20} />
      <CapR text="GPS KNOWS WHERE EVERY BOX IS" size={36} a={gps - 6} />
      <CapR2 text="AND WHERE EVERY CRANE IS" size={36} a={at(88, "S133:cranes") - 4} />
    </AbsoluteFill>
  );
};

const Shot89: React.FC = () => {
  const f = useCurrentFrame();
  const stop = at(89, "S134:stopped");
  const hob = at(89, "S134:hobbled");
  // cranes 1 and 2 stop; cranes 0 and 3 are degraded
  const sA = stop + 2;
  const sB = stop + 14;
  const dA = hob + 2;
  const dB = hob + 14;
  const T0 = 9;
  const craneT: [number, number, number, number] = [T0 + paceT(f, dA, 20, 0.5), T0 + paceT(f, sA, 22, 0), T0 + paceT(f, sB, 22, 0), T0 + paceT(f, dB, 20, 0.5)];
  const cranes: [CraneState, CraneState, CraneState, CraneState] = [f >= dA ? "slow" : "ok", f >= sA ? "stop" : "ok", f >= sB ? "stop" : "ok", f >= dB ? "slow" : "ok"];
  const k = ramp(f, 0, shotLen(89), 0, 1, (x) => x);
  const cam: CameraSpec = { position: [150 - 34 * k, 78 - 8 * k, -196 + 22 * k], target: [0, 36, -14], fov: 40 };
  const sev = at(89, "S134:seven");
  const hrs = 7 * ramp(f, sev - 8, at(89, "S134:hours") + 6, 0, 1, (x) => x);
  const hp = ramp(f, sev - 14, sev - 4);
  return (
    <AbsoluteFill>
      <Port camera={cam} t={T0 + f / 30} ticks={0} cranes={cranes} craneT={craneT} />
      <RealFrame />
      <RealTag year="REPORTED 2015" text="EAST COAST TERMINAL" />
      <CapR text="2 CRANES STOPPED" a={stop - 2} red />
      <CapR2 text="2 DEGRADED" a={hob - 2} color={WARN} />
      <CapR text={`FOR ${Math.round(hrs)} HOURS`} a={sev - 14} y={232} />
      <Svg opacity={hp}>
        <ClockFace x={1440} y={268} r={38} hm={hrs / 12} t={hrs * 34} face="#0f1830" ticks={false} />
      </Svg>
    </AbsoluteFill>
  );
};

const Shot91: React.FC = () => {
  const f = useCurrentFrame();
  const man = at(91, "S137:They");
  const t = 70 + paceT(f, man, 18, 0.5);
  const k = ramp(f, 0, shotLen(91), 0, 1, (x) => x);
  const cam: CameraSpec = { position: [74 - 6 * k, 56 + 1.5 * k, -262 + 12 * k], target: [22, 8, -118], fov: 38 };
  const st: CraneState = f >= man + 4 ? "slow" : "ok";
  return (
    <AbsoluteFill>
      <Port camera={cam} t={t} ticks={1 - ramp(f, man - 2, man + 12)} clipboard={ramp(f, man + 4, man + 20)} cranes={[st, st, st, st]} craneT={[t, t, t, t]} />
      <DayBar day={1} />
      <CapR text="THEY DON'T CLOSE" a={2} out={man - 4} />
      <CapR text="THEY GO MANUAL" a={man + 2} color={WARN} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 90 · every big port · 92 · half speed
// =====================================================================

const PORTS: { name: string; ll: [number, number]; anchor: "start" | "end" | "middle"; dx: number; dy: number }[] = [
  { name: "SEATTLE / TACOMA", ll: [-122.4, 47.4], anchor: "start", dx: 26, dy: 10 },
  { name: "OAKLAND", ll: [-122.3, 37.8], anchor: "start", dx: 26, dy: 10 },
  { name: "LA / LONG BEACH", ll: [-118.2, 33.75], anchor: "start", dx: 26, dy: 14 },
  { name: "HOUSTON", ll: [-95.0, 29.7], anchor: "middle", dx: 0, dy: -30 },
  { name: "SAVANNAH", ll: [-81.1, 32.1], anchor: "end", dx: -26, dy: 16 },
  { name: "CHARLESTON", ll: [-79.9, 32.8], anchor: "end", dx: -22, dy: -22 },
  { name: "NORFOLK", ll: [-76.3, 36.9], anchor: "end", dx: -26, dy: 12 },
  { name: "NY / NJ", ll: [-74.05, 40.67], anchor: "end", dx: -26, dy: 6 },
];

const Shot90: React.FC = () => {
  const f = useCurrentFrame();
  const ev = at(90, "S135:every") - 6;
  return (
    <AbsoluteFill>
      <USMap s={0.9} dy={60}>
        {PORTS.map((p, i) => {
          const [x, y] = usXY(p.ll[0], p.ll[1]);
          const a = ramp(f, 2 + i * 2, 10 + i * 2);
          const amb = ramp(f, ev + i * 3, ev + i * 3 + 5);
          const col = amb > 0.5 ? WARN : SIG;
          const u = (((f / 30 + i * 0.17) % 1) + 1) % 1;
          return (
            <g key={i} opacity={a}>
              <circle cx={x} cy={y} r={16 + u * 30} fill="none" stroke={col} strokeWidth={4} opacity={(1 - u) * 0.8} />
              <circle cx={x} cy={y} r={15 + 5 * amb * (1 - ramp(f, ev + i * 3 + 5, ev + i * 3 + 14))} fill={col} stroke={OUT} strokeWidth={4} />
              <TL x={x + p.dx} y={y + p.dy} size={31} anchor={p.anchor} color={amb > 0.5 ? "#ffd9a0" : INK}>
                {p.name}
              </TL>
            </g>
          );
        })}
      </USMap>
      <DayBar day={1} a={4} />
      <CapR text="EVERY BIG PORT" a={ev} color={WARN} />
      <CapR2 text="ALL WEEK" a={at(90, "S135:for") - 2} color={WARN} />
    </AbsoluteFill>
  );
};

const Shot92: React.FC = () => {
  const f = useCurrentFrame();
  const half = at(92, "S138:half") - 3;
  const u = Math.max(0, f - half) / 30;
  const v = f < half ? 100 - 0.8 * Math.abs(Math.sin(f / 3)) : 50 + 50 * Math.exp(-5.5 * u) * Math.cos(8 * u);
  const cx = 960;
  const cy = 640;
  const R = 350;
  const pt = (val: number, r: number): [number, number] => {
    const a = Math.PI + (val / 100) * Math.PI;
    return [cx + Math.cos(a) * r, cy + Math.sin(a) * r];
  };
  const arc = (v0: number, v1: number, r: number) => `M ${pt(v0, r).join(" ")} A ${r} ${r} 0 0 1 ${pt(v1, r).join(" ")}`;
  const p = ramp(f, 0, 10);
  const col = v > 75 ? OK : WARN;
  const [nx, ny] = pt(v, R - 70);
  return (
    <Navy>
      <Svg opacity={p}>
        <g transform={`translate(${cx} ${cy}) scale(${1 + 0.02 * ramp(f, 0, shotLen(92), 0, 1, (x) => x)}) translate(${-cx} ${-cy})`}>
          <path d={arc(0, 100, R)} fill="none" stroke="#1d2a4d" strokeWidth={52} />
          <path d={arc(0, Math.max(0.5, Math.min(100, v)), R)} fill="none" stroke={col} strokeWidth={52} />
          {[0, 25, 50, 75, 100].map((t) => {
            const [x0, y0] = pt(t, R - 40);
            const [x1, y1] = pt(t, R + 40);
            const [lx, ly] = pt(t, R + 84);
            return (
              <g key={t}>
                <path d={`M ${x0} ${y0} L ${x1} ${y1}`} stroke={INK} strokeWidth={6} strokeLinecap="round" />
                <T x={lx} y={ly + 12} size={34} color={t === 50 && f > half ? WARN : INK}>
                  {t === 100 ? "100%" : String(t)}
                </T>
              </g>
            );
          })}
          <path d={`M ${cx} ${cy} L ${nx} ${ny}`} stroke={INK} strokeWidth={14} strokeLinecap="round" />
          <circle cx={cx} cy={cy} r={30} fill="#27304a" stroke={INK} strokeWidth={7} />
        </g>
        <T x={cx} y={770} size={96} color={col}>
          {`${Math.round(v)}%`}
        </T>
        <T x={cx} y={818} size={32}>
          PORT EFFICIENCY
        </T>
        <T x={cx} y={860} size={26} opacity={0.7}>
          SOURCE: RTI INTERNATIONAL, 2019
        </T>
      </Svg>
      <DayBar day={1} />
      <CapR text="ONE EXPERT'S ESTIMATE" a={4} />
      <CapR2 text="HALF SPEED" a={half} color={WARN} />
    </Navy>
  );
};

// =====================================================================
// 93–96 · the farms
// =====================================================================

const SOIL = "#33261c";
const FURROW = "#6d5740";
const ROW_N = 8;
const ROW_GAP = 27.5;

/** Planted rows of one pass (center line y = fn(x)), from x0 to x1. */
const Rows: React.FC<{ x0: number; x1: number; fn: (x: number) => number; s?: number; color?: string; o?: number }> = ({ x0, x1, fn, s = 1, color = FURROW, o = 1 }) => {
  if (x1 <= x0) return null;
  const xs: number[] = [];
  for (let x = x0; x < x1; x += 24) xs.push(x);
  xs.push(x1);
  return (
    <g fill="none" stroke={color} strokeWidth={6 * s} strokeLinecap="round" opacity={o}>
      {Array.from({ length: ROW_N }, (_, k) => {
        const off = (k - (ROW_N - 1) / 2) * ROW_GAP * s;
        return <path key={k} d={xs.map((x, i) => `${i ? "L" : "M"} ${x.toFixed(1)} ${(fn(x) + off).toFixed(1)}`).join(" ")} />;
      })}
    </g>
  );
};

const SOIL_SPECKS = (() => {
  const r = rng(93);
  return Array.from({ length: 150 }, () => [r() * 1920, r() * 1080, 2 + r() * 4, r()] as const);
})();
const Soil: React.FC = () => (
  <>
    <rect width={1920} height={1080} fill={SOIL} />
    {SOIL_SPECKS.map(([x, y, r, k], i) => (
      <rect key={i} x={x} y={y} width={r * 3} height={r} fill={k > 0.5 ? "#3e2f23" : "#2a1f17"} />
    ))}
  </>
);

const Shot93: React.FC = () => {
  const f = useCurrentFrame();
  const tx = 560 + f * 5.4;
  const april = at(93, "S140:It's");
  return (
    <AbsoluteFill>
      <Svg>
        <Soil />
        <Rows x0={-20} x1={1940} fn={() => 120} />
        <Rows x0={-20} x1={1940} fn={() => 340} />
        <Rows x0={-20} x1={tx - 62} fn={() => 560} />
        {/* the guidance line */}
        <path d={`M ${tx + 60} 560 H 1940`} stroke={SIG} strokeWidth={5} strokeDasharray="22 16" strokeDashoffset={f * 2} opacity={0.9} />
        <TractorTop x={tx} y={560} />
        <g transform={`translate(${tx + 20} 398)`}>
          <rect x={-150} y={-36} width={300} height={50} rx={6} fill="rgba(3,8,20,0.88)" stroke={SIG} strokeWidth={3} />
          <T x={0} y={0} size={28} color={SIG}>
            AUTO-STEER: ON
          </T>
        </g>
        <TL x={1700} y={790} size={30} o={0.8 * ramp(f, 10, 22)}>
          NOT PLANTED YET
        </TL>
      </Svg>
      <DayBar day={1} />
      <CapR text="THEN THE FARMS" a={4} out={april - 8} />
      <CapR text="IT'S APRIL" a={april - 2} />
    </AbsoluteFill>
  );
};

const Shot94: React.FC = () => {
  const f = useCurrentFrame();
  const fill = ramp(f, at(94, "S141:More"), at(94, "S141:corn") + 10, 0, 1, (x) => 1 - (1 - x) ** 2);
  const v = 58 * fill;
  const x0 = 260;
  const w = 1400;
  const sat = ramp(f, at(94, "S141:steer") - 6, at(94, "S141:steer") + 8);
  const pl = ramp(f, at(94, "S141:planted") - 4, at(94, "S141:planted") + 10);
  return (
    <RealBg>
      <Svg>
        <T x={x0} y={318} size={38} anchor="start" opacity={ramp(f, 2, 12)}>
          U.S. CORN ACRES PLANTED WITH
        </T>
        <T x={x0} y={368} size={38} anchor="start" color={REAL} opacity={ramp(f, 2, 12)}>
          AUTO-STEER OR GUIDANCE
        </T>
        <rect x={x0} y={410} width={w} height={130} fill="#14110b" stroke="#8a7d5c" strokeWidth={5} />
        <rect x={x0 + 4} y={414} width={Math.max(2, (w - 8) * (v / 100))} height={122} fill={REAL} />
        {/* the half mark */}
        <path d={`M ${x0 + w / 2} 396 V 554`} stroke={INK} strokeWidth={5} strokeDasharray="10 8" />
        <T x={x0 + w / 2} y={596} size={30}>
          HALF
        </T>
        <T x={x0 + 4 + (w - 8) * (v / 100) + 24} y={510} size={104} anchor="start" color={REAL}>
          {`${Math.round(v)}%`}
        </T>
        {/* ten tractors: six steer themselves */}
        {Array.from({ length: 10 }, (_, i) => {
          const on = i < 6;
          const x = 330 + i * 140 + (on ? 14 * Math.sin(f / 20 + i) * pl : 0);
          return (
            <g key={i} opacity={pl * (on ? 1 : 0.4)}>
              <TractorTop x={x} y={736} s={0.5} />
              {on ? <circle cx={x + 5} cy={736} r={9} fill={SIG} stroke={OUT} strokeWidth={3} opacity={sat} /> : null}
            </g>
          );
        })}
        {/* steering by satellite */}
        <g opacity={sat}>
          <Sat2D x={1560} y={236} s={0.62} />
          <SigArcs x={1560} y={272} t={f / 30} reach={84} n={3} spread={1.1} />
        </g>
        <T x={960} y={858} size={26} opacity={0.75 * ramp(f, 20, 34)}>
          SOURCE: USDA ECONOMIC RESEARCH SERVICE · 2016 SURVEY
        </T>
      </Svg>
      <RealFrame />
      <RealTag year="58%" text="OF U.S. CORN ACRES · USDA" />
    </RealBg>
  );
};

const Shot95: React.FC = () => {
  const f = useCurrentFrame();
  const rest = at(95, "S143:The");
  const tx = 520 + f * 6.2;
  const xh = 520 + rest * 6.2 + 20;
  const yA = 310;
  const yB = 744;
  const s = 0.72;
  const sw = ROW_N * ROW_GAP * s; // one pass is this wide
  const wob = (x: number) => (x < xh ? 0 : clamp01((x - xh) / 130) * (24 + 20 * Math.sin((x - xh) / 85)));
  const fnB = (x: number) => yB - wob(x);
  const hand = ramp(f, rest, rest + 10);
  const slope = (fnB(tx + 8) - fnB(tx - 8)) / 16;
  const other = ramp(f, at(95, "S142:other") - 4, at(95, "S142:other") + 8);
  return (
    <AbsoluteFill>
      <Svg>
        <Soil />
        {/* tractor A: another satellite system keeps the rows straight */}
        <Rows x0={-20} x1={1940} fn={() => yA - sw} s={s} />
        <Rows x0={-20} x1={tx - 46} fn={() => yA} s={s} />
        <path d={`M ${tx + 46} ${yA} H 1940`} stroke={SYS[2].c} strokeWidth={5} strokeDasharray="22 16" strokeDashoffset={f * 2} opacity={0.4 + 0.6 * other} />
        <TractorTop x={tx} y={yA} s={s} />
        <path d="M 0 478 H 1920" stroke="#1d150f" strokeWidth={22} />
        {/* tractor B: by hand */}
        <Rows x0={-20} x1={1940} fn={() => yB - sw} s={s} />
        {/* where the passes overlap */}
        {(() => {
          const xs: number[] = [];
          for (let x = xh; x < tx - 46; x += 16) xs.push(x);
          if (xs.length < 2) return null;
          const edge = yB - sw / 2;
          return <path d={`M ${xs[0]} ${edge} ${xs.map((x) => `L ${x} ${fnB(x) - sw / 2}`).join(" ")} L ${xs[xs.length - 1]} ${edge} Z`} fill={WARN} opacity={0.55} />;
        })()}
        <Rows x0={-20} x1={tx - 46} fn={fnB} s={s} color={mix(FURROW, "#9a7a52", hand)} />
        <path d={`M ${tx + 46} ${yB} H 1940`} stroke={SIG} strokeWidth={5} strokeDasharray="22 16" opacity={0.9 * (1 - hand)} />
        <g transform={`translate(${tx} ${fnB(tx)}) rotate(${(Math.atan(slope) * 180) / Math.PI})`}>
          <TractorTop x={0} y={0} s={s} />
        </g>
        {/* labels */}
        <g transform={`translate(${tx + 290} ${yA})`} opacity={other}>
          <rect x={-215} y={-34} width={430} height={50} rx={6} fill="rgba(3,8,20,0.88)" stroke={OK} strokeWidth={3} />
          <T x={0} y={2} size={28} color={OK}>
            AUTO-STEER: STILL ON
          </T>
        </g>
        <g transform={`translate(${tx + 250} ${yB - 4})`} opacity={hand}>
          <rect x={-175} y={-34} width={350} height={50} rx={6} fill="rgba(3,8,20,0.88)" stroke={WARN} strokeWidth={3} />
          <T x={0} y={2} size={28} color={WARN}>
            AUTO-STEER: OFF
          </T>
        </g>
        {/* the steering wheel */}
        <g transform={`translate(${tx - 6} ${fnB(tx) - 118}) rotate(${hand * 26 * Math.sin(f / 4)}) scale(${0.6 + 0.4 * hand})`} opacity={hand} fill="none" stroke={colors.gold} strokeWidth={8} strokeLinecap="round">
          <circle r={34} fill="rgba(3,8,20,0.85)" />
          <path d="M -34 0 H 34 M 0 0 V 34" />
          <circle r={7} fill={colors.gold} />
        </g>
        <TL x={xh + 30} y={yB - sw / 2 - 30} size={28} color={WARN} o={ramp(f, rest + 26, rest + 36)}>
          ROWS OVERLAP
        </TL>
      </Svg>
      <DayBar day={1} a={4} />
      <CapR text="SOME SWITCH SYSTEMS" a={at(95, "S142:can") - 4} />
      <CapR2 text="THE REST: BY HAND" a={rest + 2} color={WARN} />
    </AbsoluteFill>
  );
};

const Shot96: React.FC = () => {
  const f = useCurrentFrame();
  const k = ramp(f, 0, shotLen(96), 0, 1, (x) => x);
  const x0 = 260;
  const ww = 175;
  const wx = (w: number) => x0 + w * ww;
  const today = wx(2.35 + 1.0 * k);
  const end = wx(6.4);
  const start = wx(1.6);
  const slow = at(96, "S144:planting") - 6;
  const sp = ramp(f, slow, slow + 12);
  const base = 0.2;
  const normal = base + 0.26 * k;
  const actual = base + 0.26 * Math.min(k, slow / shotLen(96)) + 0.11 * Math.max(0, k - slow / shotLen(96));
  const bx = 260;
  const bw = 1400;
  const p = ramp(f, 0, 10);
  return (
    <Navy>
      <Svg opacity={p}>
        <T x={wx(0)} y={296} size={34} anchor="start">
          APRIL
        </T>
        <T x={wx(4)} y={296} size={34} anchor="start">
          MAY
        </T>
        {Array.from({ length: 8 }, (_, i) => (
          <rect key={i} x={wx(i) + 4} y={316} width={ww - 8} height={150} rx={8} fill="#0f1830" stroke={i === 2 || i === 3 ? INK : "#4b5a80"} strokeWidth={4} />
        ))}
        {/* the planting window: what is gone, what is left */}
        <rect x={start} y={346} width={today - start} height={90} fill="#2c3a34" />
        <rect x={today} y={346} width={end - today} height={90} fill={OK} />
        <text x={(Math.max(today, wx(3.3)) + end) / 2} y={404} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={34} letterSpacing={4} fill="#06140c">
          PLANTING WINDOW
        </text>
        <path d={`M ${today} 300 V 486`} stroke="#fff" strokeWidth={7} strokeLinecap="round" />
        <path d={`M ${today - 16} 486 L ${today} 466 L ${today + 16} 486 Z`} fill="#fff" />
        <T x={today} y={522} size={28}>
          TODAY
        </T>
        {/* acres planted */}
        <T x={bx} y={620} size={32} anchor="start">
          ACRES PLANTED
        </T>
        <rect x={bx} y={640} width={bw} height={76} fill="#0f1830" stroke="#4b5a80" strokeWidth={4} />
        <rect x={bx + 4} y={644} width={(bw - 8) * actual} height={68} fill={sp > 0.5 ? WARN : OK} />
        <g opacity={sp}>
          <path d={`M ${bx + bw * normal} 628 V 728`} stroke={INK} strokeWidth={5} strokeDasharray="10 8" />
          <T x={bx + bw * normal + 16} y={770} size={28} anchor="start">
            NORMAL PACE
          </T>
          <T x={bx + (bw - 8) * actual - 8} y={770} size={28} anchor="end" color={WARN}>
            BY HAND
          </T>
        </g>
      </Svg>
      <DayBar day={1} />
      <CapR text="PLANTING SLOWS" a={slow} color={WARN} />
      <CapR2 text="IN THE WEEKS THAT MATTER" size={34} a={at(96, "S144:in") - 2} />
    </Navy>
  );
};

// =====================================================================
// 97–99 · 9-1-1
// =====================================================================

const UNITS = [
  { hz: true, c: 250, a: 520, b: 980, v: 0.011, ph: 0.1 },
  { hz: false, c: 660, a: 180, b: 520, v: 0.013, ph: 1.7 },
  { hz: true, c: 450, a: 900, b: 1500, v: 0.009, ph: 2.9 },
  { hz: false, c: 1260, a: 170, b: 480, v: 0.012, ph: 4.2 },
  { hz: true, c: 350, a: 420, b: 800, v: 0.014, ph: 5.1 },
  { hz: false, c: 960, a: 220, b: 540, v: 0.01, ph: 0.8 },
  { hz: true, c: 500, a: 480, b: 1100, v: 0.008, ph: 3.6 },
  { hz: false, c: 1410, a: 200, b: 520, v: 0.015, ph: 2.2 },
];
const CALLER: [number, number] = [1110, 390];

/**
 * The dispatch room (shots 97 and 98): the kit's desk with an empty chair, a wall map with moving unit dots, and
 * the call card. g = frames since shot 97 began. `rough` 0..1 widens the caller's circle; `gone(i)` 0..1 fades unit i.
 */
const Dispatch: React.FC<{ g: number; z?: number; dy?: number; call: number; caller: number; rough?: number; gone?: (i: number) => number; freeze?: number }> = ({ g, z = 1, dy = 80, call, caller, rough = 0, gone = () => 0, freeze }) => {
  const tm = freeze === undefined ? g : Math.min(g, freeze) + Math.max(0, g - freeze) * 0;
  return (
    <AbsoluteFill style={{ background: "#0c1224" }}>
      <AbsoluteFill style={{ transform: `translate(0px, ${dy}px) scale(${z})`, transformOrigin: "960px 355px" }}>
        <Console frame={g} headset>
          <clipPath id="d-wall">
            <rect x={346} y={136} width={1228} height={438} rx={6} />
          </clipPath>
          <g clipPath="url(#d-wall)">
            <rect x={340} y={130} width={1240} height={450} fill="#081022" />
            {/* a river and the street grid */}
            <path d="M 340 470 C 600 430 760 540 1000 500 S 1400 430 1580 500 V 580 H 340 Z" fill="#12305a" opacity={0.8} />
            <g stroke="#22305a" strokeWidth={9} fill="none">
              {[420, 540, 780, 900, 1140, 1380, 1500].map((x) => (
                <path key={x} d={`M ${x} 130 V 580`} />
              ))}
              {[190, 300, 400, 520].map((y) => (
                <path key={y} d={`M 340 ${y} H 1580`} />
              ))}
            </g>
            <g stroke="#31457a" strokeWidth={14} fill="none">
              <path d="M 340 250 H 1580 M 340 350 H 1580 M 340 450 H 1580 M 660 130 V 580 M 960 130 V 580 M 1260 130 V 580 M 1410 130 V 580" />
              <path d="M 340 560 L 900 130" />
            </g>
            {/* stations */}
            {[[660, 250], [1260, 450]].map(([x, y]) => (
              <g key={x} transform={`translate(${x} ${y})`}>
                <rect x={-17} y={-17} width={34} height={34} fill="#0f1830" stroke={INK} strokeWidth={4} />
                <path d="M -8 0 H 8 M 0 -8 V 8" stroke={INK} strokeWidth={5} />
              </g>
            ))}
            {/* the caller */}
            {caller > 0.01 ? (
              <g opacity={caller}>
                <circle cx={CALLER[0]} cy={CALLER[1]} r={lerp(20, 190, rough)} fill={rough > 0.3 ? WARN : SIG} opacity={0.2} />
                <circle cx={CALLER[0]} cy={CALLER[1]} r={lerp(20, 190, rough)} fill="none" stroke={rough > 0.3 ? WARN : SIG} strokeWidth={5} strokeDasharray={rough > 0.3 ? "16 12" : undefined} strokeDashoffset={g * 0.6} />
                <circle cx={CALLER[0]} cy={CALLER[1]} r={9} fill="#fff" stroke={OUT} strokeWidth={3} opacity={1 - 0.85 * rough} />
                <TL x={CALLER[0]} y={CALLER[1] - lerp(34, 60, rough)} size={28} color={rough > 0.3 ? WARN : INK}>
                  {rough > 0.3 ? "CALLER: SOMEWHERE HERE" : "CALLER"}
                </TL>
              </g>
            ) : null}
            {/* the units */}
            {UNITS.map((u, i) => {
              const gn = gone(i);
              const tri = (t: number) => Math.abs((((t % 2) + 2) % 2) - 1);
              const pos = (t: number) => lerp(u.a, u.b, tri(t * u.v + u.ph));
              const q = pos(tm);
              const x = u.hz ? q : u.c;
              const y = u.hz ? u.c : q;
              const col = i % 3 === 0 ? OK : SIG;
              return (
                <g key={i}>
                  {[1, 2, 3].map((k) => {
                    const qq = pos(tm - k * 5);
                    return <circle key={k} cx={u.hz ? qq : u.c} cy={u.hz ? u.c : qq} r={7 - k} fill={col} opacity={(0.5 - k * 0.12) * (1 - gn)} />;
                  })}
                  <circle cx={x} cy={y} r={12} fill={col} stroke="#fff" strokeWidth={4} opacity={1 - gn} />
                  <circle cx={x} cy={y} r={12} fill="none" stroke="#6b7388" strokeWidth={4} strokeDasharray="5 5" opacity={gn * 0.9} />
                </g>
              );
            })}
          </g>
        </Console>
        {/* the call card on the desk screen */}
        {call > 0.002 ? (
          <Svg>
            <g transform={`translate(960 ${682 + (1 - call) * 30}) scale(${0.85 + 0.15 * call})`} opacity={call}>
              <rect x={-280} y={-72} width={560} height={144} rx={10} fill="#07140d" stroke={OK} strokeWidth={6} />
              <circle cx={-236} cy={-34} r={9} fill={OK} opacity={0.5 + 0.5 * Math.sin(g / 4)} />
              <text x={-214} y={-24} fontFamily={MONO} fontWeight={600} fontSize={28} letterSpacing={4} fill={INK}>
                9-1-1 · LINE 1
              </text>
              <text x={0} y={40} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={46} letterSpacing={4} fill={OK}>
                CALL CONNECTED
              </text>
            </g>
          </Svg>
        ) : null}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Shot97: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(97, 0);
  return (
    <AbsoluteFill>
      <Dispatch g={f} call={ramp(f, b, b + 8)} caller={ramp(f, b + 12, b + 22)} />
      <DayBar day={1} />
      <CapR text="9-1-1" size={52} a={at(97, "S145:nine-one-one") - 4} out={b - 4} />
      <CapR text="THE CALL STILL CONNECTS" a={b + 4} color={OK} />
    </AbsoluteFill>
  );
};

const Shot98: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + shotLen(97);
  const zk = ramp(f, 0, 50);
  const rg = at(98, "S147:rougher") - 6;
  const lose = at(98, "S147:loses") - 4;
  const order = [3, 0, 6, 1, 7, 4, 2, 5];
  return (
    <AbsoluteFill>
      <Dispatch g={g} z={1 + 0.1 * zk + 0.02 * ramp(f, 50, shotLen(98), 0, 1, (x) => x)} dy={80 + 38 * zk} call={1} caller={1} rough={ramp(f, rg, rg + 30)} gone={(i) => ramp(f, lose + order[i] * 5, lose + order[i] * 5 + 8)} freeze={shotLen(97) + lose - 6} />
      <DayBar day={1} />
      <CapR text="THE CALL STILL CONNECTS" a={-20} color={OK} out={rg - 10} />
      <CapR text="LOCATION: ROUGHER" a={rg} color={WARN} />
      <CapR2 text="NO MOVING DOTS" a={lose} color={WARN} />
    </AbsoluteFill>
  );
};

const Shot99: React.FC = () => {
  const f = useCurrentFrame();
  const k = ramp(f, 0, shotLen(99), 0, 1, (x) => x);
  const q = at(99, "S148:question") - 4;
  const w1 = at(99, "S149:Where");
  const w2 = at(99, "S149:are");
  const w3 = at(99, "S149:you");
  const words = [
    ["“WHERE", w1],
    ["ARE", w2],
    ["YOU?”", w3],
  ] as const;
  const blink = Math.floor(f / 12) % 2 === 0;
  return (
    <AbsoluteFill style={{ background: "#0c1224" }}>
      <AbsoluteFill style={{ scale: String(1 + 0.035 * k), transformOrigin: "60% 55%" }}>
        <Svg>
          {/* the desk */}
          <path d="M 0 700 H 1920 V 1080 H 0 Z" fill="#27304a" stroke={OUT} strokeWidth={5} />
          <path d="M 0 712 H 1920" stroke="#39456a" strokeWidth={5} />
          {/* the screen */}
          <rect x={1130} y={640} width={100} height={64} fill="#1a2136" stroke={OUT} strokeWidth={5} />
          <rect x={1010} y={696} width={340} height={22} rx={8} fill="#1a2136" stroke={OUT} strokeWidth={5} />
          <rect x={640} y={200} width={1080} height={450} rx={12} fill="#060b18" stroke="#3d4a6b" strokeWidth={8} />
          <rect x={668} y={226} width={1024} height={66} fill="#07140d" stroke={OK} strokeWidth={4} />
          <circle cx={704} cy={259} r={10} fill={OK} opacity={0.5 + 0.5 * Math.sin(f / 4)} />
          <T x={728} y={270} size={32} anchor="start">
            9-1-1 · LINE 1
          </T>
          <T x={1672} y={270} size={32} anchor="end" color={OK}>
            CALL CONNECTED
          </T>
          <T x={668} y={352} size={28} anchor="start" opacity={0.75}>
            CALLER LOCATION
          </T>
          <rect x={668} y={368} width={1024} height={84} fill="#0f1830" stroke={WARN} strokeWidth={4} />
          <circle cx={724} cy={410} r={26} fill={WARN} opacity={0.22} />
          <circle cx={724} cy={410} r={26} fill="none" stroke={WARN} strokeWidth={4} strokeDasharray="9 7" strokeDashoffset={f * 0.5} />
          <T x={772} y={422} size={34} anchor="start" color={WARN}>
            ROUGH AREA ONLY
          </T>
          <T x={668} y={510} size={28} anchor="start" opacity={0.75}>
            ADDRESS?
          </T>
          <rect x={668} y={526} width={1024} height={84} fill="#0f1830" stroke={INK} strokeWidth={5} />
          {blink ? <rect x={690} y={544} width={5} height={48} fill={INK} /> : null}
          {/* the headset on the desk */}
          <g transform="translate(360 640)" fill="none" stroke="#9fb0c8" strokeLinecap="round" strokeLinejoin="round">
            <ellipse cx={10} cy={186} rx={210} ry={22} fill="#000" stroke="none" opacity={0.3} />
            <path d="M -150 110 Q -160 -110 0 -110 Q 160 -110 150 110" strokeWidth={20} />
            <path d="M -150 110 Q -160 -110 0 -110 Q 160 -110 150 110" strokeWidth={6} stroke="#27304a" />
            <rect x={-186} y={70} width={58} height={110} rx={22} fill="#39456a" stroke={OUT} strokeWidth={6} />
            <rect x={128} y={70} width={58} height={110} rx={22} fill="#39456a" stroke={OUT} strokeWidth={6} />
            <path d="M -160 160 Q -150 226 -50 212" strokeWidth={9} />
            <rect x={-56} y={198} width={50} height={24} rx={11} fill="#14161c" stroke="#9fb0c8" strokeWidth={5} />
          </g>
        </Svg>
        <div style={{ position: "absolute", left: 1180, top: 730, translate: "-50% 0", whiteSpace: "nowrap", ...mono, fontSize: 104, letterSpacing: 6, color: "#fff", textShadow: "0 6px 0 rgba(0,0,0,0.55)" }}>
          {words.map(([w, a]) => {
            const p = ramp(f, a - 2, a + 5);
            return (
              <span key={w} style={{ display: "inline-block", marginRight: 34, opacity: p, translate: `0 ${(1 - p) * 20}px`, color: w.includes("YOU") ? colors.gold : "#fff" }}>
                {w}
              </span>
            );
          })}
        </div>
      </AbsoluteFill>
      <DayBar day={1} />
      <CapR text="THE OLDEST QUESTION IN THE BUSINESS" size={34} a={q} />
    </AbsoluteFill>
  );
};

export const SHOTS_D: Record<number, React.FC> = {
  74: Shot74,
  75: Shot75,
  76: Shot76,
  77: Shot77,
  78: Shot78,
  79: Shot79,
  80: Shot80,
  81: Shot81,
  82: Shot82,
  83: Shot83,
  84: Shot84,
  85: Shot85,
  86: Shot86,
  87: Shot87,
  88: Shot88,
  89: Shot89,
  90: Shot90,
  91: Shot91,
  92: Shot92,
  93: Shot93,
  94: Shot94,
  95: Shot95,
  96: Shot96,
  97: Shot97,
  98: Shot98,
  99: Shot99,
};
