import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { useEnter } from "../../grid/ui";
import { OrbitScene, orbit, SoyuzFlying } from "../three/scenes";
import { colors, fonts } from "../theme";
import { at, beatAt, ramp, shotLen, TopTag } from "./common";
import { CAP, CapsuleCut, INK, Mark, Navy, OUT, SpecSheet } from "./parts";
import { StampBox } from "./Chapter2";

const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;

/** Swap the top tag at a beat (re-animates on change). */
export const BeatTag: React.FC<{ items: { at: number; text: string; color?: string }[]; size?: number; top?: number }> = ({ items, size, top }) => {
  const f = useCurrentFrame();
  const cur = [...items].reverse().find((x) => f >= x.at) ?? items[0];
  return (
    <TopTag key={cur.text} from={cur.at + 2} size={size} top={top} color={cur.color}>
      {cur.text}
    </TopTag>
  );
};

// ---------- 3D: the spacecraft ----------

/** Shared camera for the hero shots 36–39: a slow orbit continuing across the shots. */
const heroCam = (n: number, f: number, a0: number, a1: number, r = 17) => orbit([1.2, 0.3, 0], r, 3.5, a0, a1, shotLen(n), f, 36);

/** 36: the Soyuz in orbit; beat: the three modules pull apart; beat: the orbital module glows gold. */
const Shot36: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(36, 0);
  const b2 = beatAt(36, 1);
  return (
    <AbsoluteFill>
      <OrbitScene camera={heroCam(36, f, 1.05, 1.35)} spin={1.2}>
        <SoyuzFlying position={[0, 0, 0]} roll={0.25} explode={ramp(f, b1, b1 + 30)} hiOrbital={ramp(f, b2, b2 + 12)} />
      </OrbitScene>
      <BeatTag
        items={[
          { at: 2, text: "SOYUZ 7K-OKS" },
          { at: b1, text: "3 MODULES" },
          { at: b2, text: "ORBITAL MODULE · LIVING ROOM IN ORBIT", color: colors.gold },
        ]}
        size={44}
      />
    </AbsoluteFill>
  );
};

/** 37: the descent module glows; beat: the only part that comes home. */
const Shot37: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(37, 0);
  return (
    <AbsoluteFill>
      <OrbitScene camera={heroCam(37, f, 1.35, 1.6)} spin={1.21}>
        <SoyuzFlying position={[0, 0, 0]} roll={0.25} explode={1} hiOrbital={ramp(f, 0, 10, 1, 0)} hiDescent={ramp(f, 4, 16)} />
      </OrbitScene>
      <BeatTag
        items={[
          { at: 0, text: "DESCENT MODULE · 3 SEATS", color: colors.gold },
          { at: b, text: "THE ONLY PART THAT COMES HOME", color: colors.gold },
        ]}
        size={44}
      />
    </AbsoluteFill>
  );
};

/** 38: the service module glows. */
const Shot38: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <OrbitScene camera={heroCam(38, f, 1.6, 1.8)} spin={1.22}>
        <SoyuzFlying position={[0, 0, 0]} roll={0.25} explode={1} hiDescent={ramp(f, 0, 10, 1, 0)} hiService={ramp(f, 4, 16)} />
      </OrbitScene>
      <TopTag from={2} size={44} color={colors.gold}>
        SERVICE MODULE · ENGINE, FUEL, POWER
      </TopTag>
    </AbsoluteFill>
  );
};

/** 39: front and back drift away; only the bell remains. */
const Shot39: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(39);
  const s = ramp(f, 6, d, 0, 1, (x) => x * x);
  return (
    <AbsoluteFill>
      <OrbitScene camera={heroCam(39, f, 1.8, 1.9, 17 + 6 * s)} spin={1.23}>
        <SoyuzFlying position={[0, 0, 0]} roll={0.25} explode={1} hiService={ramp(f, 0, 10, 1, 0)} sepFront={s * 14} sepBack={s * 14} />
      </OrbitScene>
    </AbsoluteFill>
  );
};

// ---------- 2D: the detail that matters ----------

/** 40: close-up cutaway of the descent module; beat: a plain flight suit on each couch. */
const Shot40: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(40, 0);
  return (
    <Navy>
      <CapsuleCut p={ramp(f, 0, 10)} scale={1.15} y={20} suits={ramp(f, b + 2, b + 18)} />
      <BeatTag
        items={[
          { at: 2, text: "THE DETAIL THAT MATTERS" },
          { at: b, text: "FLIGHT SUITS", color: colors.gold },
        ]}
      />
    </Navy>
  );
};

/** Row with a red cross (kinetic). */
const CrossRow: React.FC<{ text: string; y: number; p: number; x: number }> = ({ text, y, p, x }) => (
  <>
    <div style={{ position: "absolute", left: 700, top: y, translate: "0 -50%", opacity: Math.min(1, p * 3), ...mono, fontSize: 90, letterSpacing: 6, color: INK, whiteSpace: "nowrap" }}>{text}</div>
    <Mark kind="cross" x={600} y={y} s={1.1} p={x} />
  </>
);

/** 41: PRESSURE SUIT ✗; beat: HELMET ✗. */
const Shot41: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(41, 0);
  return (
    <Navy>
      <CrossRow text="PRESSURE SUIT" y={400} p={ramp(f, 0, 8)} x={ramp(f, 6, 16)} />
      <CrossRow text="HELMET" y={600} p={ramp(f, b - 4, b + 4)} x={ramp(f, b + 4, b + 14)} />
    </Navy>
  );
};

/** 42: the design spec: CREW 3, SUITS NONE; beat: AS DESIGNED stamp; beat: shirtsleeve line lights up. */
const Shot42: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(42, 0);
  const b2 = beatAt(42, 1);
  return (
    <Navy>
      <SpecSheet
        title="SOYUZ 7K-OKS · DESIGN SPECIFICATION"
        p={ramp(f, 0, 12)}
        y={500}
        rows={[
          { k: "CREW", v: "3" },
          { k: "PRESSURE SUITS", v: "NONE" },
          { k: "CABIN", v: "SHIRTSLEEVE ENVIRONMENT", hi: ramp(f, b2, b2 + 12) },
        ]}
      />
      <StampBox text="AS DESIGNED" x={1320} y={760} p={ramp(f, b1 - 14, b1 - 6)} rot={-8} size={64} />
      <BeatTag
        items={[
          { at: 2, text: "NOT AN OVERSIGHT" },
          { at: b1, text: "AS DESIGNED" },
          { at: b2, text: "BUILT FOR SHIRTSLEEVES", color: colors.gold },
        ]}
      />
    </Navy>
  );
};

const SEPIA = "#2a2116";
const SEPIA_INK = "#e8d5b0";
const Sepia: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 42%, #4a3a26 0%, ${SEPIA} 78%)` }}>
    <AbsoluteFill style={{ backgroundImage: "linear-gradient(rgba(232,213,176,0.05) 1px, transparent 1px), linear-gradient(90deg, rgba(232,213,176,0.05) 1px, transparent 1px)", backgroundSize: "60px 60px" }} />
    {children}
  </AbsoluteFill>
);

/** Voskhod ball (side view): sphere with the retro pack on top; inner seats optional. */
const VoskhodBall: React.FC<{ x: number; y: number; r: number; p?: number; cut?: number; third?: number }> = ({ x, y, r, p = 1, cut = 0, third = 0 }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
    <g transform={`translate(${x} ${y})`} stroke={SEPIA_INK} strokeWidth={6} strokeLinejoin="round">
      <rect x={-r * 0.32} y={-r - r * 0.5} width={r * 0.64} height={r * 0.5} rx={10} fill="rgba(232,213,176,0.12)" />
      <circle r={r} fill={cut ? "rgba(232,213,176,0.06)" : "rgba(232,213,176,0.16)"} />
      {!cut ? <circle cx={r * 0.45} cy={-r * 0.2} r={r * 0.14} fill="#1a140c" /> : null}
      {cut ? (
        <g opacity={cut} strokeWidth={5}>
          {[-r * 0.42, r * 0.02].map((sx, i) => (
            <path key={i} transform={`translate(${sx} ${r * 0.35})`} d="M -60 30 L 30 30 L 54 -8 L 70 -96 L 46 -100 L 30 -16 L -50 -16 Z" fill="rgba(212,162,58,0.55)" />
          ))}
          <path transform={`translate(${r * 0.5} ${r * 0.05}) rotate(-62)`} d="M -60 30 L 30 30 L 54 -8 L 70 -96 L 46 -100 L 30 -16 L -50 -16 Z" fill="rgba(192,57,43,0.6)" opacity={third} />
        </g>
      ) : null}
    </g>
  </svg>
);

/** 43: flashback, sepia: Voskhod 1, October 1964. */
const Shot43: React.FC = () => {
  const f = useCurrentFrame();
  const p = useEnter(4);
  return (
    <Sepia>
      <VoskhodBall x={960} y={520} r={190} p={p} />
      <div style={{ position: "absolute", left: 960, top: 800, translate: "-50% 0", opacity: ramp(f, 14, 26), ...mono, fontSize: 40, letterSpacing: 5, color: SEPIA_INK, whiteSpace: "nowrap" }}>3 PEOPLE · BEFORE THE AMERICANS</div>
      <TopTag from={4}>VOSKHOD 1 · OCTOBER 1964</TopTag>
    </Sepia>
  );
};

/** 44: the ball in cutaway: two seats, a third squeezed in sideways. */
const Shot44: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Sepia>
      <VoskhodBall x={960} y={540} r={230} cut={ramp(f, 0, 10)} third={ramp(f, 24, 40)} />
      <TopTag from={2}>BUILT FOR 2</TopTag>
    </Sepia>
  );
};

/** A small pressure-suit silhouette (white, helmet). */
const SuitIcon: React.FC<{ x: number; y: number; s?: number; color?: string }> = ({ x, y, s = 1, color = "#f1f1ec" }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} stroke={OUT} strokeWidth={4} strokeLinejoin="round">
    <circle cx={0} cy={-120} r={34} fill={color} />
    <circle cx={4} cy={-120} r={18} fill="#2b3a55" />
    <path d="M -46 -84 L 46 -84 L 70 10 L 50 16 L 36 -40 L 40 60 L 46 150 L 10 150 L 0 70 L -10 150 L -46 150 L -40 60 L -36 -40 L -50 16 L -70 10 Z" fill={color} />
  </g>
);

/** 45: three suits left on the ground beside the rocket; beat: IT WORKED (returned safely). */
const Shot45: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(45, 0);
  const p = useEnter(2);
  return (
    <Sepia>
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
        <line x1={0} y1={820} x2={1920} y2={820} stroke={SEPIA_INK} strokeWidth={4} opacity={0.6} />
        {/* rocket */}
        <g transform="translate(560 820)" fill="rgba(232,213,176,0.12)" stroke={SEPIA_INK} strokeWidth={6} strokeLinejoin="round">
          <path d="M -40 0 L -40 -520 L 0 -600 L 40 -520 L 40 0 Z" />
          <path d="M -40 0 L -110 0 L -70 -300 L -40 -320 M 40 0 L 110 0 L 70 -300 L 40 -320" />
        </g>
        {[0, 1, 2].map((i) => (
          <g key={i} opacity={ramp(f, 14 + i * 8, 26 + i * 8)}>
            <SuitIcon x={1060 + i * 190} y={660} s={0.95} />
          </g>
        ))}
      </svg>
      <div style={{ position: "absolute", left: 1250, top: 860, translate: "-50% 0", opacity: ramp(f, 30, 42), ...mono, fontSize: 34, letterSpacing: 4, color: SEPIA_INK, whiteSpace: "nowrap" }}>LEFT ON THE GROUND</div>
      <Mark kind="check" x={1640} y={330} s={1.4} p={ramp(f, b + 2, b + 16)} />
      <BeatTag
        items={[
          { at: 2, text: "SUITS LEFT ON THE GROUND" },
          { at: b, text: "IT WORKED · VOSKHOD 1 CAME BACK SAFELY", color: colors.ok },
        ]}
        size={42}
      />
    </Sepia>
  );
};

/** 46: ONCE = STUNT; beat: TWICE = STANDARD (stamped). */
const Shot46: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(46, 0);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 380, translate: "-50% -50%", opacity: ramp(f, 0, 8), ...mono, fontSize: 100, letterSpacing: 8, color: INK, whiteSpace: "nowrap" }}>ONCE = STUNT</div>
      <StampBox text="TWICE = STANDARD" x={960} y={600} p={ramp(f, b + 5, b + 13)} color={colors.gold} rot={-3} size={86} />
    </Navy>
  );
};

/** 47: a pressure suit, exploded: helmet, gloves, hoses; beat: callouts on the words. */
const Shot47: React.FC = () => {
  const f = useCurrentFrame();
  const p = useEnter(2);
  const ex = ramp(f, 10, 40);
  const call = (cue: string) => ramp(f, at(47, cue) - 2, at(47, cue) + 8);
  const callouts: { t: string; x: number; y: number; lx: number; ly: number; q: number }[] = [
    { t: "AIR SUPPLY", x: 1480, y: 330, lx: 1250, ly: 440, q: call("S67:air") },
    { t: "HOSES", x: 1470, y: 640, lx: 1090, ly: 560, q: call("S67:hoses") },
    { t: "ROOM TO MOVE", x: 440, y: 330, lx: 850, ly: 420, q: call("S67:room") },
    { t: "WEIGHT", x: 460, y: 700, lx: 880, ly: 760, q: call("S67:weight") },
  ];
  return (
    <Navy>
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
        <g transform="translate(960 560)" stroke={OUT} strokeWidth={5} strokeLinejoin="round">
          {/* body */}
          <path d="M -90 -150 L 90 -150 L 110 60 L 80 260 L 20 260 L 0 120 L -20 260 L -80 260 L -110 60 Z" fill="#f1f1ec" />
          {/* helmet, lifted */}
          <g transform={`translate(0 ${-230 - ex * 70})`}>
            <circle r={70} fill="#f1f1ec" />
            <ellipse cx={6} cy={4} rx={46} ry={40} fill="#2b3a55" />
          </g>
          {/* arms and gloves, pulled out */}
          {[-1, 1].map((s) => (
            <g key={s}>
              <path d={`M ${s * 90} -140 L ${s * (170 + ex * 40)} 0 L ${s * (140 + ex * 40)} 20 L ${s * 80} -60`} fill="#f1f1ec" />
              <circle cx={s * (175 + ex * 90)} cy={30 + ex * 20} r={28} fill="#c9c9c0" />
            </g>
          ))}
          {/* hoses and air unit */}
          <path d={`M 40 -60 C 120 -40 ${140 + ex * 60} 40 ${160 + ex * 110} -${40 + ex * 40}`} fill="none" stroke="#3a6fd8" strokeWidth={14} strokeLinecap="round" />
          <path d={`M 20 -40 C 100 10 ${120 + ex * 60} 80 ${150 + ex * 110} ${10 - ex * 10}`} fill="none" stroke="#3a6fd8" strokeWidth={14} strokeLinecap="round" />
          <rect x={140 + ex * 110} y={-120 - ex * 40} width={70} height={110} rx={10} fill="#8b95a8" />
        </g>
        {callouts.map((c) => (
          <g key={c.t} opacity={c.q}>
            <line x1={c.lx} y1={c.ly} x2={c.x} y2={c.y} stroke={colors.gold} strokeWidth={4} />
            <circle cx={c.lx} cy={c.ly} r={9} fill={colors.gold} />
          </g>
        ))}
      </svg>
      {callouts.map((c) => (
        <div key={c.t} style={{ position: "absolute", left: c.x, top: c.y, translate: "-50% -110%", opacity: c.q, scale: String(0.85 + 0.15 * c.q), background: colors.parchment, border: `2px solid ${OUT}`, padding: "6px 16px", ...mono, fontSize: 32, letterSpacing: 3, color: colors.ink, whiteSpace: "nowrap", boxShadow: "6px 7px 0 rgba(0,0,0,0.4)" }}>
          {c.t}
        </div>
      ))}
      <TopTag from={4}>A PRESSURE SUIT</TopTag>
    </Navy>
  );
};

/** 48: three couches; pressure suits try to fit; red NO ROOM. */
const Shot48: React.FC = () => {
  const f = useCurrentFrame();
  const press = ramp(f, 10, 30);
  const red = ramp(f, 36, 46);
  return (
    <Navy>
      <CapsuleCut y={30} pressure={press} hull={red > 0 ? "red" : null} hullP={red} />
      <StampBox text="NO ROOM" x={960} y={420} p={ramp(f, 38, 46)} size={84} />
    </Navy>
  );
};

/** 49: one barrier between crew and vacuum: the hull; beat: the hull glows green: sealed. */
const Shot49: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(49, 0);
  const h = at(49, "S69:hull");
  const hp = ramp(f, h, h + 14);
  const green = ramp(f, b + 2, b + 20);
  const lab = (t: string, x: number, y: number, q: number, color = INK, size = 36) => (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: q, ...mono, fontSize: size, letterSpacing: 5, color, whiteSpace: "nowrap" }}>{t}</div>
  );
  return (
    <Navy>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 55%, rgba(0,0,0,0) 30%, rgba(0,0,0,0.5) 70%)", opacity: ramp(f, 30, 60) }} />
      <CapsuleCut y={30} suits={1} hull={green > 0 ? "green" : null} hullP={green > 0 ? green : hp} />
      {lab("CREW", CAP.cx, 440, ramp(f, 10, 22))}
      {lab("FLIGHT SUITS ONLY", CAP.cx, 492, ramp(f, 16, 28), "#b9c8e6", 26)}
      {lab("VACUUM", 300, 420, ramp(f, at(49, "S69:vacuum") - 2, at(49, "S69:vacuum") + 10), "#8a8f99")}
      {lab("VACUUM", 1620, 420, ramp(f, at(49, "S69:vacuum") + 2, at(49, "S69:vacuum") + 14), "#8a8f99")}
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: hp }}>
        <line x1={1380} y1={640} x2={1215} y2={640} stroke={colors.gold} strokeWidth={4} />
        <circle cx={1215} cy={640} r={9} fill={colors.gold} />
      </svg>
      <div style={{ position: "absolute", left: 1390, top: 640, translate: "0 -50%", opacity: hp, background: colors.parchment, border: `2px solid ${OUT}`, padding: "6px 16px", ...mono, fontSize: 32, letterSpacing: 3, color: colors.ink }}>{green > 0.5 ? "HULL · SEALED" : "HULL"}</div>
      <BeatTag
        items={[
          { at: 2, text: "ONE BARRIER: THE HULL" },
          { at: b, text: "AS LONG AS IT STAYS SEALED", color: colors.ok },
        ]}
      />
    </Navy>
  );
};

export const CH3: Record<number, React.FC> = {
  36: Shot36,
  37: Shot37,
  38: Shot38,
  39: Shot39,
  40: Shot40,
  41: Shot41,
  42: Shot42,
  43: Shot43,
  44: Shot44,
  45: Shot45,
  46: Shot46,
  47: Shot47,
  48: Shot48,
  49: Shot49,
};
