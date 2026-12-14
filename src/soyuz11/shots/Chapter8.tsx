import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { ParchmentCard } from "../../grid/ui";
import { colors, fonts } from "../theme";
import { OrbitScene, SalyutFlying } from "../three/scenes";
import { at, beatAt, ramp, shotLen, TopTag } from "./common";
import { BeatTag } from "./Chapter3";
import { CAP, CapsuleCut, SEAT_DX3, CrewCard, INK, Navy, OUT } from "./parts";

const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// ---------- What changed ----------

/** A pressure suit (generic Sokol-type): white, blue fittings, soft hood with visor. Front view, empty. */
export const SokolSuit: React.FC<{ x: number; y: number; s?: number; p?: number; dim?: number }> = ({ x, y, s = 1, p = 1, dim = 0 }) => {
  const white = dim ? "#b9bdc6" : "#eef0f2";
  const blue = dim ? "#4a5a86" : "#2f5bd3";
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, opacity: p, overflow: "visible" }}>
      <g transform={`translate(${x} ${y}) scale(${s})`} stroke={OUT} strokeWidth={5} strokeLinejoin="round">
        {/* hood and visor */}
        <path d="M -62 -250 Q -66 -330 0 -334 Q 66 -330 62 -250 L 52 -214 L -52 -214 Z" fill={white} />
        <path d="M -40 -300 Q 0 -316 40 -300 L 36 -250 Q 0 -238 -36 -250 Z" fill="#1d2638" />
        {/* torso */}
        <path d="M -60 -214 L 60 -214 L 110 -190 L 96 40 L -96 40 L -110 -190 Z" fill={white} />
        {/* arms */}
        <path d="M -110 -190 L -150 -40 L -140 60 L -108 62 L -112 -30 L -92 -120 Z" fill={white} />
        <path d="M 110 -190 L 150 -40 L 140 60 L 108 62 L 112 -30 L 92 -120 Z" fill={white} />
        <path d="M -150 56 L -104 58 L -106 100 L -146 98 Z M 150 56 L 104 58 L 106 100 L 146 98 Z" fill={blue} />
        {/* legs */}
        <path d="M -96 40 L 96 40 L 88 300 L 24 300 L 4 110 L -4 110 L -24 300 L -88 300 Z" fill={white} />
        <path d="M -94 296 L -16 296 L -14 336 L -100 336 Z M 94 296 L 16 296 L 14 336 L 100 336 Z" fill={blue} />
        {/* blue fittings: chest connectors, belt, straps */}
        <path d="M -96 30 L 96 30 L 96 54 L -96 54 Z" fill={blue} />
        <path d="M -40 -200 L -60 30 M 40 -200 L 60 30" stroke={blue} strokeWidth={10} />
        <circle cx={-34} cy={-120} r={16} fill={blue} />
        <circle cx={34} cy={-120} r={16} fill={blue} />
        <path d="M 0 -200 L 0 -40" stroke="#8a90a0" strokeWidth={4} />
      </g>
    </svg>
  );
};

/** An oxygen bottle. */
const Bottle: React.FC<{ x: number; y: number; s?: number; p?: number }> = ({ x, y, s = 1, p = 1 }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, opacity: p }}>
    <g transform={`translate(${x} ${y}) scale(${s})`} stroke={OUT} strokeWidth={5}>
      <rect x={-34} y={-120} width={68} height={220} rx={30} fill="#5e8fd8" />
      <rect x={-12} y={-150} width={24} height={32} fill="#b8bcc4" />
      <rect x={-34} y={-40} width={68} height={22} fill="#e9f1fb" />
    </g>
  </svg>
);

/** 111: no crewed Soviet flights for more than two years. */
const Shot111: React.FC = () => {
  const f = useCurrentFrame();
  const g = ramp(f, 6, 50);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 360, top: 520, width: 1200 * g, height: 90, background: "repeating-linear-gradient(45deg, #3a4254 0 18px, #2c3344 18px 36px)", border: `3px solid #6e7891` }} />
      {[
        { x: 360, t: "SOYUZ 11", d: "JUNE 1971" },
        { x: 1560, t: "SOYUZ 12", d: "SEPT 1973" },
      ].map((m, i) => (
        <div key={m.t} style={{ position: "absolute", left: m.x, top: 380, translate: "-50% 0", opacity: ramp(f, i * 36, i * 36 + 12), textAlign: "center", ...mono }}>
          <div style={{ fontSize: 40, letterSpacing: 4, color: INK }}>{m.t}</div>
          <div style={{ fontSize: 26, letterSpacing: 4, color: "#9aa6ba", marginTop: 6 }}>{m.d}</div>
          <div style={{ width: 4, height: 50, background: INK, margin: "12px auto 0" }} />
        </div>
      ))}
      <div style={{ position: "absolute", left: 960, top: 660, translate: "-50% 0", opacity: ramp(f, 30, 42), ...mono, fontSize: 30, letterSpacing: 4, color: "#9aa6ba" }}>NO CREWED SOVIET FLIGHTS</div>
      <TopTag from={4}>NO CREWED FLIGHTS FOR 2+ YEARS</TopTag>
    </Navy>
  );
};

/** 112: the cabin redrawn: three couches become two. */
const Shot112: React.FC = () => {
  const f = useCurrentFrame();
  const t = at(112, "S167:two");
  const x = ramp(f, t - 6, t + 8);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: 1 - x }}>
        <CapsuleCut seats={3} />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: x }}>
        <CapsuleCut seats={2} />
      </AbsoluteFill>
      <TopTag from={4}>3 SEATS → 2</TopTag>
    </Navy>
  );
};

/** 113: the freed space: a suit and an oxygen supply for each cosmonaut. */
const Shot113: React.FC = () => {
  const f = useCurrentFrame();
  const s = at(113, "S168:suits");
  const o = at(113, "S168:oxygen");
  return (
    <Navy>
      <CapsuleCut seats={2} />
      <div style={{ position: "absolute", left: CAP.cx, top: 470, translate: "-50% 0", opacity: ramp(f, 2, 14), ...mono, fontSize: 24, letterSpacing: 3, color: colors.gold, textAlign: "center" }}>
        FREED SPACE
        <div style={{ fontSize: 40 }}>↓</div>
      </div>
      <SokolSuit x={1520} y={560} s={0.62} p={ramp(f, s - 4, s + 10)} />
      <Bottle x={1730} y={640} s={0.9} p={ramp(f, o - 4, o + 10)} />
      <div style={{ position: "absolute", left: 1610, top: 860, translate: "-50% 0", opacity: ramp(f, o, o + 12), ...mono, fontSize: 26, letterSpacing: 3, color: INK, whiteSpace: "nowrap" }}>SUIT + OWN OXYGEN</div>
      <TopTag from={4}>ROOM FOR SUITS + OXYGEN</TopTag>
    </Navy>
  );
};

const SPEC = [
  { t: "~10 KG", x: 1100, y: 330 },
  { t: "FIRST FLOWN: SOYUZ 12", x: 1100, y: 470 },
  { t: "SEPTEMBER 1973", x: 1100, y: 610 },
];

/** 114: the Sokol suit, clean; beat: spec tags. */
const Shot114: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(114, 0);
  const cues = [at(114, "S170:kilograms"), at(114, "S170:twelve"), at(114, "S170:september")];
  return (
    <Navy>
      <SokolSuit x={620} y={560} s={1.05} p={ramp(f, 0, 14)} />
      {SPEC.map((r, i) => {
        const p = ramp(f, cues[i] - 4, cues[i] + 8);
        return (
          <div key={r.t} style={{ position: "absolute", left: r.x, top: r.y, opacity: p, translate: `${(1 - p) * 30}px -50%`, ...mono, fontSize: 42, letterSpacing: 4, color: i === 0 ? colors.gold : INK, borderLeft: `6px solid ${colors.gold}`, paddingLeft: 24, whiteSpace: "nowrap" }}>
            {r.t}
          </div>
        );
      })}
      <BeatTag items={[{ at: 0, text: "SOKOL" }, { at: b, text: "~10 KG · SOYUZ 12 · 1973" }]} />
    </Navy>
  );
};

/** A suit tag over a couch. */
const SuitTag: React.FC<{ x: number; y: number; p: number }> = ({ x, y, p }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: `-50% ${-50 + (1 - p) * 30}%`, opacity: p, ...mono, fontSize: 24, letterSpacing: 3, color: OUT, background: "#eef0f2", border: `3px solid #2f5bd3`, padding: "4px 12px" }}>SUIT</div>
);

/** 115: three couches again, each with a suit. */
const Shot115: React.FC = () => {
  const f = useCurrentFrame();
  const t = at(115, "S171:suits");
  return (
    <Navy>
      <CapsuleCut seats={3} />
      {SEAT_DX3.map((dx, i) => (
        <SuitTag key={dx} x={CAP.cx + dx + 20} y={560} p={ramp(f, t + i * 4, t + i * 4 + 10)} />
      ))}
      <TopTag from={4}>3 SEATS RETURN, WITH SUITS</TopTag>
    </Navy>
  );
};

/** 116: a row of suits stretching to today. */
const Shot116: React.FC = () => {
  const f = useCurrentFrame();
  const N = 9;
  return (
    <Navy>
      {Array.from({ length: N }, (_, i) => (
        <SokolSuit key={i} x={200 + i * 190} y={520} s={0.42} p={ramp(f, 6 + i * 8, 16 + i * 8)} />
      ))}
      <div style={{ position: "absolute", left: 200, top: 700, translate: "-50% 0", opacity: ramp(f, 6, 16), ...mono, fontSize: 30, letterSpacing: 4, color: "#9aa6ba" }}>1973</div>
      <div style={{ position: "absolute", left: 200 + (N - 1) * 190, top: 700, translate: "-50% 0", opacity: ramp(f, 6 + (N - 1) * 8, 18 + (N - 1) * 8), ...mono, fontSize: 30, letterSpacing: 4, color: colors.gold }}>TODAY</div>
      <div style={{ position: "absolute", left: 960, top: 780, translate: "-50% 0", opacity: ramp(f, at(116, "S172:launch") - 4, at(116, "S172:launch") + 8), ...mono, fontSize: 30, letterSpacing: 4, color: INK }}>FOR LAUNCH · FOR THE RIDE HOME</div>
      <TopTag from={4}>EVERY SOYUZ CREW SINCE</TopTag>
    </Navy>
  );
};

/** 117: Salyut 1 alone, its docking port empty. */
const Shot117: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <OrbitScene camera={{ position: [-16, 5, 20], target: [-1, 0, 0], fov: 40 }} spin={0.4}>
        <SalyutFlying position={[1, 0, 0]} />
      </OrbitScene>
      <div style={{ position: "absolute", left: 560, top: 470, translate: "-50% -50%", opacity: ramp(f, 14, 26), ...mono, fontSize: 26, letterSpacing: 3, color: INK, whiteSpace: "nowrap" }}>DOCKING PORT · EMPTY</div>
      <TopTag from={4}>SALYUT 1 · NO OTHER CREW</TopTag>
    </AbsoluteFill>
  );
};

/** 118: Salyut 1 brought down into the Pacific: a faint streak, seen from far away. */
const Shot118: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(118);
  const t = ramp(f, 10, L - 6, 0, 1, (x) => x);
  // streak path across the limb, ending low over the ocean
  const pt = (u: number): [number, number] => [560 + u * 760, 300 + u * u * 420];
  const head = pt(t);
  const tail = pt(Math.max(0, t - 0.22));
  return (
    <Navy>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <defs>
          <radialGradient id="pac" cx="50%" cy="0%" r="90%">
            <stop offset="0%" stopColor="#2a5b8f" />
            <stop offset="100%" stopColor="#0d2240" />
          </radialGradient>
          <linearGradient id="streak" x1={tail[0]} y1={tail[1]} x2={head[0]} y2={head[1]} gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#ffb15c" stopOpacity={0} />
            <stop offset="100%" stopColor="#ffe0a0" stopOpacity={1} />
          </linearGradient>
        </defs>
        <ellipse cx={960} cy={1700} rx={1600} ry={1000} fill="url(#pac)" stroke="#6fa3d8" strokeWidth={4} />
        <text x={1180} y={900} fontFamily={fonts.mono} fontWeight={600} fontSize={30} letterSpacing={6} fill="#9fc3e8" opacity={0.8}>
          PACIFIC OCEAN
        </text>
        {t > 0 ? <path d={`M ${tail[0]} ${tail[1]} L ${head[0]} ${head[1]}`} stroke="url(#streak)" strokeWidth={8} strokeLinecap="round" opacity={1 - ramp(f, L - 14, L - 2)} /> : null}
        {t > 0 ? <circle cx={head[0]} cy={head[1]} r={8} fill="#fff2cc" opacity={1 - ramp(f, L - 14, L - 2)} /> : null}
      </svg>
      <TopTag from={4}>OCTOBER 11, 1971 · DEORBITED</TopTag>
    </Navy>
  );
};

/** 119: the Kremlin Wall, in plain line art (no figures). */
const Shot119: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 30, 0, 1, (x) => x);
  const merlons = Array.from({ length: 22 }, (_, i) => {
    const x = 140 + i * 58;
    return `L ${x} 520 L ${x} 470 L ${x + 14} 490 L ${x + 28} 470 L ${x + 28} 520 L ${x + 58} 520`;
  }).join(" ");
  return (
    <Navy>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g fill="none" stroke={INK} strokeWidth={5} strokeLinejoin="round" pathLength={1}>
          <path d={`M 100 820 L 100 520 L 140 520 ${merlons} L 1420 520 L 1420 820`} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
          <path d="M 1420 820 L 1420 400 L 1460 340 L 1620 340 L 1660 400 L 1660 820 M 1440 400 L 1640 400 M 1480 340 L 1540 200 L 1600 340" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
          <path d="M 60 820 L 1760 820" strokeWidth={4} opacity={0.6} />
        </g>
        {Array.from({ length: 5 }, (_, i) => (
          <path key={i} d={`M 100 ${580 + i * 50} L 1420 ${580 + i * 50}`} stroke="rgba(233,241,251,0.12)" strokeWidth={3} opacity={p} />
        ))}
      </svg>
      <div style={{ position: "absolute", left: 760, top: 870, translate: "-50% 0", opacity: ramp(f, 20, 32), ...mono, fontSize: 28, letterSpacing: 4, color: "#9aa6ba" }}>MOSCOW</div>
      <TopTag from={4}>KREMLIN WALL NECROPOLIS</TopTag>
    </Navy>
  );
};

/** 120: an American pallbearer. */
const Shot120: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <CrewCard name="Tom Stafford" role="NASA ASTRONAUT" x={960} y={500} w={560} p={ramp(f, 0, 14)} />
      <TopTag from={4}>PALLBEARER: TOM STAFFORD, NASA</TopTag>
    </Navy>
  );
};

/** 121: a small plaque on gray lunar ground. */
const Shot121: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 6, 20);
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #05070d 0%, #05070d 46%, #8d8d8a 46%, #5c5c5a 100%)" }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {[
          [300, 640, 120, 22],
          [1500, 720, 180, 30],
          [700, 900, 220, 34],
          [1240, 560, 70, 12],
          [1700, 960, 140, 24],
        ].map(([x, y, rx, ry], i) => (
          <ellipse key={i} cx={x} cy={y} rx={rx} ry={ry} fill="rgba(0,0,0,0.18)" stroke="rgba(255,255,255,0.12)" strokeWidth={3} />
        ))}
        <g transform={`translate(960 740) skewX(-18) scale(1 ${0.55 + 0.45 * p})`} opacity={p}>
          <rect x={-170} y={-70} width={340} height={140} fill="#c9c4b4" stroke={OUT} strokeWidth={6} />
          {Array.from({ length: 7 }, (_, i) => (
            <rect key={i} x={-140 + (i % 2) * 150} y={-50 + Math.floor(i / 2) * 30} width={120} height={9} fill="rgba(30,30,30,0.45)" />
          ))}
        </g>
      </svg>
      <div style={{ position: "absolute", left: 960, top: 818, translate: "-50% 0", opacity: ramp(f, 20, 32), ...mono, fontSize: 28, letterSpacing: 4, color: "#1b1d22" }}>A PLAQUE WITH THEIR NAMES</div>
      <TopTag from={4}>APOLLO 15 · AUGUST 1971 · NAMES ON THE MOON</TopTag>
    </AbsoluteFill>
  );
};

/** 122: the suit again, with its weight. */
const Shot122: React.FC = () => {
  const f = useCurrentFrame();
  const t = at(122, "S178:canvas");
  return (
    <Navy>
      <SokolSuit x={820} y={560} s={1.05} p={ramp(f, 0, 12)} />
      <div style={{ position: "absolute", left: 1320, top: 480, opacity: ramp(f, 6, 16), ...mono, fontSize: 120, color: colors.gold }}>10 KG</div>
      <div style={{ position: "absolute", left: 1326, top: 640, opacity: ramp(f, t - 2, t + 10), ...mono, fontSize: 34, letterSpacing: 4, color: INK }}>CANVAS + RUBBER</div>
      <TopTag from={4}>10 KG OF CANVAS AND RUBBER</TopTag>
    </Navy>
  );
};

/** 123: the margin: none in 1971, a suit after. */
const Shot123: React.FC = () => {
  const f = useCurrentFrame();
  const t = at(123, "S179:1971");
  const g = ramp(f, 10, 34);
  const row = (y: number, label: string, w: number, val: string, color: string, p: number) => (
    <div style={{ opacity: p }}>
      <div style={{ position: "absolute", left: 360, top: y + 14, translate: "-100% 0", paddingRight: 30, ...mono, fontSize: 44, letterSpacing: 4, color: INK }}>{label}</div>
      <div style={{ position: "absolute", left: 380, top: y, width: 1100, height: 80, border: `3px solid #6e7891`, background: "rgba(233,241,251,0.04)" }} />
      <div style={{ position: "absolute", left: 380, top: y, width: w, height: 80, background: color }} />
      <div style={{ position: "absolute", left: 400 + Math.max(w, 0), top: y + 16, ...mono, fontSize: 40, color }}>{val}</div>
    </div>
  );
  return (
    <Navy>
      {row(360, "1973 →", 1100 * g * 0.9, "", colors.ok, ramp(f, 4, 14))}
      <div style={{ position: "absolute", left: 420, top: 376, opacity: g, ...mono, fontSize: 36, letterSpacing: 4, color: OUT }}>SUIT · OWN OXYGEN</div>
      {row(560, "1971", 0, "0", colors.redBright, ramp(f, t - 4, t + 8))}
      <TopTag from={4}>THE MISSING MARGIN</TopTag>
    </Navy>
  );
};

// ---------- End ----------

/** 124: like and subscribe. */
const Shot124: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <LikeSubscribe g={f} clicks={[at(124, "S180:like"), at(124, "S180:subscribe"), at(124, "S181:helps")]} title="WORTH YOUR TIME?" />
    </Navy>
  );
};

const NAMES = [
  { n: "GEORGY DOBROVOLSKY", cue: "S183:georgy" },
  { n: "VLADISLAV VOLKOV", cue: "S183:vladislav" },
  { n: "VIKTOR PATSAYEV", cue: "S183:viktor" },
];

/** 125: end card: Earth at dawn, the names, thanks; then quiet end-screen space. */
const Shot125: React.FC = () => {
  const f = useCurrentFrame();
  const end = shotLen(125);
  const thanks = at(125, "S185");
  const out = ramp(f, thanks + 90, thanks + 130);
  return (
    <AbsoluteFill style={{ opacity: interpolate(f, [end - 70, end - 10], [1, 0], C) }}>
      <OrbitScene camera={{ position: [0, 3, 30], target: [0, -4, 0], fov: 40 }} spin={0.3} sun={[-0.9, 0.12, -0.4]} />
      <AbsoluteFill style={{ background: "rgba(5,8,20,0.35)", opacity: out }} />
      <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 130, opacity: 1 - out }}>
        <ParchmentCard from={2} style={{ padding: "26px 80px", textAlign: "center" }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 96, color: colors.ink, letterSpacing: 4, whiteSpace: "nowrap" }}>SOYUZ 11</div>
          <div style={{ ...mono, fontSize: 40, color: "#5a4a30", letterSpacing: 8, marginTop: 6, opacity: ramp(f, at(125, "S184"), at(125, "S184") + 10) }}>1971</div>
        </ParchmentCard>
        <div style={{ marginTop: 40, display: "flex", flexDirection: "column", alignItems: "center", gap: 14 }}>
          {NAMES.map((m) => {
            const a = at(125, m.cue);
            return (
              <div key={m.n} style={{ display: "flex", alignItems: "center", gap: 18, opacity: ramp(f, a - 2, a + 12), fontFamily: fonts.serif, fontWeight: 700, fontSize: 52, color: colors.white, letterSpacing: 3, textShadow: "0 4px 18px rgba(0,0,0,0.6)" }}>
                <span style={{ color: colors.gold, fontSize: 34 }}>★</span>
                {m.n}
              </div>
            );
          })}
        </div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 56, color: colors.white, marginTop: 50, textShadow: "0 4px 18px rgba(0,0,0,0.6)", opacity: ramp(f, thanks, thanks + 12) }}>THANKS FOR WATCHING</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const CH8: Record<number, React.FC> = {
  111: Shot111,
  112: Shot112,
  113: Shot113,
  114: Shot114,
  115: Shot115,
  116: Shot116,
  117: Shot117,
  118: Shot118,
  119: Shot119,
  120: Shot120,
  121: Shot121,
  122: Shot122,
  123: Shot123,
  124: Shot124,
  125: Shot125,
};
