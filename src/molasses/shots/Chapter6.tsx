import React from "react";
import { useCurrentFrame } from "remotion";
import { Checklist, Doc } from "../../surfside/shots/cards";
import { colors, fonts } from "../theme";
import { at, Blueprint, ramp, TopTag } from "./common";
import { Arrow, FactorBars, TankSection } from "./diagrams";
import { ChapterOpen } from "./kit";

const OUT = "#14161c";
const INK = "#e9f1fb";

/** Title block in the drawing-sheet corner. */
const TitleBlock: React.FC<{ p: number }> = ({ p }) => (
  <div style={{ position: "absolute", right: 60, bottom: 150, opacity: p, border: `3px solid ${INK}`, fontFamily: fonts.mono, fontWeight: 600, color: INK, fontSize: 22, letterSpacing: 2 }}>
    <div style={{ padding: "8px 18px", borderBottom: `2px solid ${INK}` }}>STORAGE TANK · COMMERCIAL ST.</div>
    <div style={{ display: "flex" }}>
      <div style={{ padding: "8px 18px", borderRight: `2px solid ${INK}` }}>REVIEW</div>
      <div style={{ padding: "8px 18px", borderRight: `2px solid ${INK}` }}>SHEET 1</div>
      <div style={{ padding: "8px 18px", color: colors.gold }}>ENGINEER: —</div>
    </div>
  </div>
);

/** 45: chapter card; the drawing sheet slides in. */
const Shot45: React.FC = () => {
  const f = useCurrentFrame();
  const until = 40;
  return (
    <ChapterOpen title="STEEL, RIVETS, AND A HOLE" until={until}>
      <Blueprint style={{ translate: `0px ${(1 - ramp(f, until - 10, until + 10)) * 120}px` }}>
        <TankSection fill={0} ruler={1} p={ramp(f, until, until + 16)} scale={0.75} dx={-120} dy={-80} />
        <TitleBlock p={ramp(f, until + 10, until + 24)} />
        <TopTag from={until + 6} size={52} top={90}>
          WHAT WAS WRONG?
        </TopTag>
      </Blueprint>
    </ChapterOpen>
  );
};

/** 46: a barrel with hoops turns into the tank's plan view. */
const Shot46: React.FC = () => {
  const f = useCurrentFrame();
  const m = ramp(f, 50, 80);
  return (
    <Blueprint>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g opacity={1 - m}>
          <path d="M 800 260 Q 760 520 800 780 L 1120 780 Q 1160 520 1120 260 Z" fill="#a0703c" stroke={OUT} strokeWidth={8} />
          {[300, 420, 620, 740].map((y) => (
            <path key={y} d={`M ${790 - (y > 300 && y < 740 ? 20 : 0)} ${y} L ${1130 + (y > 300 && y < 740 ? 20 : 0)} ${y}`} stroke="#4d545a" strokeWidth={22} />
          ))}
          {[860, 920, 990, 1060].map((x) => (
            <line key={x} x1={x} y1={265} x2={x} y2={775} stroke="#7a5228" strokeWidth={4} />
          ))}
        </g>
        <g opacity={m}>
          <circle cx={960} cy={520} r={300} fill={colors.molassesLight} stroke={INK} strokeWidth={14} />
          <text x={960} y={530} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={36} fill={INK}>
            TANK · FROM ABOVE
          </text>
        </g>
      </svg>
      <TopTag from={6} size={48} top={80}>
        LIKE HOOPS ON A BARREL
      </TopTag>
    </Blueprint>
  );
};

/** 47: plan view: the liquid pushes out; the ring of steel pulls around the circle. */
const Shot47: React.FC = () => {
  const f = useCurrentFrame();
  const push = ramp(f, 6, 40);
  const pull = ramp(f, at(47, "S82:steel") - 4, at(47, "S82:steel") + 26);
  return (
    <Blueprint>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <circle cx={960} cy={540} r={300} fill={colors.molassesLight} stroke={INK} strokeWidth={14} />
        {Array.from({ length: 8 }, (_, i) => {
          const a = (i / 8) * Math.PI * 2;
          return <Arrow key={i} x1={960 + Math.cos(a) * 140} y1={540 + Math.sin(a) * 140} x2={960 + Math.cos(a) * (140 + 130 * push)} y2={540 + Math.sin(a) * (140 + 130 * push)} color={colors.molassesWarm} />;
        })}
        {Array.from({ length: 6 }, (_, i) => {
          const a0 = (i / 6) * Math.PI * 2 + 0.25;
          const a1 = a0 + 0.6 * pull;
          const R = 340;
          return pull > 0.02 ? (
            <g key={`t${i}`}>
              <path d={`M ${960 + Math.cos(a0) * R} ${540 + Math.sin(a0) * R} A ${R} ${R} 0 0 1 ${960 + Math.cos(a1) * R} ${540 + Math.sin(a1) * R}`} fill="none" stroke={colors.gold} strokeWidth={8} />
              <Arrow x1={960 + Math.cos(a1 - 0.05) * R} y1={540 + Math.sin(a1 - 0.05) * R} x2={960 + Math.cos(a1) * R} y2={540 + Math.sin(a1) * R} color={colors.gold} />
            </g>
          ) : null;
        })}
      </svg>
      <TopTag from={10} size={40} top={60}>
        LIQUID PUSHES OUT
      </TopTag>
      <div style={{ position: "absolute", left: 1360, top: 820, opacity: pull, fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: colors.gold, background: "rgba(0,0,0,0.6)", padding: "6px 16px" }}>HOOP TENSION</div>
    </Blueprint>
  );
};

/** 48: the pull is strongest at the bottom. */
const Shot48: React.FC = () => {
  const f = useCurrentFrame();
  const br = at(48, "S84");
  return (
    <Blueprint>
      <TankSection fill={0.95} hoops={ramp(f, 6, 60)} bottomRing={ramp(f, br, br + 12)} dy={30} />
      <TopTag from={20} size={48} top={80}>
        STRONGEST AT THE BOTTOM
      </TopTag>
      <TopTag from={br + 4} size={36} top={180} color={colors.gold}>
        THE BOTTOM RING DOES THE MOST WORK
      </TopTag>
    </Blueprint>
  );
};

/** 49: and the bottom ring had a hole in it: the manhole. */
const Shot49: React.FC = () => {
  const f = useCurrentFrame();
  const mh = at(49, "S86");
  return (
    <Blueprint>
      <TankSection fill={0.95} bottomRing={1} manhole={ramp(f, 10, 22)} dy={30} />
      <TopTag from={10} size={48} top={80}>
        A HOLE IN THE BOTTOM RING
      </TopTag>
      <TopTag from={mh} size={40} top={180} color={colors.gold}>
        MANHOLE · ABOUT 20 IN. (51 cm)
      </TopTag>
    </Blueprint>
  );
};

/** 50: stress piles up around a hole's edges. */
const Shot50: React.FC = () => {
  const f = useCurrentFrame();
  const bend = ramp(f, 10, 50);
  const heat = ramp(f, 40, 80);
  const R = 120;
  const lines = Array.from({ length: 13 }, (_, i) => 540 + (i - 6) * 46);
  return (
    <Blueprint>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <defs>
          <radialGradient id="heat">
            <stop offset="0.45" stopColor={colors.redBright} stopOpacity={0.9} />
            <stop offset="0.7" stopColor={colors.orange} stopOpacity={0.5} />
            <stop offset="1" stopColor={colors.orange} stopOpacity={0} />
          </radialGradient>
        </defs>
        <rect x={360} y={220} width={1200} height={640} fill="#5d646b" stroke={INK} strokeWidth={6} />
        <circle cx={960} cy={540} r={R * 2.2} fill="url(#heat)" opacity={heat} />
        {lines.map((y, i) => {
          const d = y - 540;
          const off = Math.abs(d) < R + 30 ? Math.sign(d || 1) * (R + 30 - Math.abs(d)) * bend : 0;
          return <path key={i} d={`M 380 ${y} C 760 ${y} 820 ${y + off} 960 ${y + off} S 1160 ${y} 1540 ${y}`} fill="none" stroke={INK} strokeWidth={4} opacity={0.85} />;
        })}
        <circle cx={960} cy={540} r={R} fill={colors.navy} stroke={INK} strokeWidth={6} />
      </svg>
      <TopTag from={6} size={46} top={90}>
        STRESS PILES UP AT THE EDGES OF A HOLE
      </TopTag>
    </Blueprint>
  );
};

/** 51: the rivet holes around the manhole glow red. */
const Shot51: React.FC = () => {
  const f = useCurrentFrame();
  const glow = ramp(f, at(51, "S88:rivet") - 4, at(51, "S88:rivet") + 14);
  const pulse = 0.75 + 0.25 * Math.sin(f / 6);
  return (
    <Blueprint>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={260} y={200} width={1400} height={680} fill="#7b828a" stroke={INK} strokeWidth={6} />
        <circle cx={960} cy={540} r={190} fill={colors.navy} stroke={OUT} strokeWidth={8} />
        <circle cx={960} cy={540} r={250} fill="none" stroke="#5d646b" strokeWidth={60} />
        {Array.from({ length: 24 }, (_, i) => {
          const a = (i / 24) * Math.PI * 2;
          const x = 960 + Math.cos(a) * 250;
          const y = 540 + Math.sin(a) * 250;
          return (
            <g key={i}>
              <circle cx={x} cy={y} r={26 * glow * pulse} fill={colors.redBright} opacity={0.45 * glow} />
              <circle cx={x} cy={y} r={11} fill="#2a2e33" stroke={OUT} strokeWidth={3} />
            </g>
          );
        })}
      </svg>
      <TopTag from={10} size={46} top={90}>
        RIVET HOLES AROUND THE MANHOLE
      </TopTag>
    </Blueprint>
  );
};

/** 52: load vs strength; the gap is the margin: the factor of safety. */
const Shot52: React.FC = () => {
  const f = useCurrentFrame();
  const fs = at(52, "S91:factor");
  return (
    <Blueprint>
      <FactorBars factor={ramp(f, 10, 50, 1, 2.4)} p={ramp(f, 0, 10)} label={false} x={200} y={380} unit={360} />
      <TopTag from={4} size={40} top={90}>
        NOT RIGHT UP TO THE LIMIT
      </TopTag>
      <TopTag from={fs} size={52} top={190} color={colors.gold}>
        FACTOR OF SAFETY
      </TopTag>
    </Blueprint>
  );
};

/** 53: ordinary practice: strength 3 to 4 times the load. */
const Shot53: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <FactorBars factor={ramp(f, 10, 70, 2.4, 3.5)} x={140} y={380} unit={250} text="× 3–4" />
      <TopTag from={10} size={48} top={110}>
        USUAL PRACTICE: 3 TO 4
      </TopTag>
    </Blueprint>
  );
};

/** 54: this tank: about 1.8; the margin turns red. */
const Shot54: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <FactorBars factor={ramp(f, 6, 50, 3.5, 1.8)} red={ramp(f, 40, 60)} x={140} y={380} unit={250} text={f > 40 ? "≈ 1.8" : undefined} />
      <TopTag from={10} size={48} top={110}>
        THIS TANK: ≈ 1.8 (FIGURE AT THE TRIAL)
      </TopTag>
    </Blueprint>
  );
};

/** 55: a modern analysis, 2014 (summary). */
const Shot55: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <Doc title="MODERN ANALYSIS · 2014" sub="RONALD MAYVILLE, STRUCTURAL ENGINEER · SUMMARY" p={ramp(f, 0, 12)} w={1250} y={440} size={42} rows={[{ text: "Wall thickness · steel · design", at: 20 }]} />
    </Blueprint>
  );
};

/** 56: the actual wall next to a ghost wall twice as thick. */
const Shot56: React.FC = () => {
  const f = useCurrentFrame();
  const g = ramp(f, 20, 50);
  return (
    <Blueprint>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={700} y={200} width={70} height={620} fill="#8d949b" stroke={OUT} strokeWidth={5} />
        <rect x={700} y={200} width={140} height={620} fill="none" stroke={colors.gold} strokeWidth={6} strokeDasharray="18 12" opacity={g} />
        <rect x={770} y={200} width={70} height={620} fill={colors.gold} opacity={0.15 * g} />
      </svg>
      <div style={{ position: "absolute", left: 735, top: 840, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: INK }}>AS BUILT</div>
      <div style={{ position: "absolute", left: 880, top: 500, opacity: g, fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, color: colors.gold }}>NEEDED (≈ 2×)</div>
      <TopTag from={10} size={44} top={80}>
        WALLS ≈ HALF AS THICK AS NEEDED
      </TopTag>
      <TopTag from={at(56, "S96:standards") - 6} size={34} top={170} color={colors.gold}>
        EVEN BY THE STANDARDS OF 1915
      </TopTag>
    </Blueprint>
  );
};

/** 57: low manganese, brittle in the cold. */
const Shot57: React.FC = () => {
  const f = useCurrentFrame();
  const cold = ramp(f, at(57, "S97:cold") - 4, at(57, "S97:cold") + 10);
  return (
    <Blueprint>
      <div style={{ position: "absolute", left: 560, top: 470, translate: "-50% -50%", width: 300, height: 300, background: colors.parchment, border: `6px solid ${OUT}`, opacity: ramp(f, 0, 10) }}>
        <div style={{ position: "absolute", left: 20, top: 10, fontFamily: fonts.mono, fontSize: 40, color: colors.ink }}>25</div>
        <div style={{ textAlign: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 150, color: colors.ink, marginTop: 40 }}>Mn</div>
        <div style={{ textAlign: "center", fontFamily: fonts.mono, fontSize: 26, color: colors.ink }}>MANGANESE</div>
      </div>
      <div style={{ position: "absolute", left: 560, top: 680, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 48, color: "#ff8a7a", opacity: ramp(f, 16, 26) }}>LOW</div>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={1060} y={340} width={460} height={260} fill="#8d949b" stroke={OUT} strokeWidth={6} />
        <path d="M 1290 340 L 1270 410 L 1310 460 L 1280 530 L 1300 600" fill="none" stroke={colors.redBright} strokeWidth={8} strokeDasharray={400} strokeDashoffset={400 * (1 - ramp(f, 30, 60))} />
        <g transform="translate(1560 300)" opacity={cold} stroke={colors.ice} strokeWidth={8} strokeLinecap="round">
          {[0, 1, 2].map((i) => (
            <line key={i} x1={Math.cos((i * Math.PI) / 3) * -50} y1={Math.sin((i * Math.PI) / 3) * -50} x2={Math.cos((i * Math.PI) / 3) * 50} y2={Math.sin((i * Math.PI) / 3) * 50} />
          ))}
        </g>
      </svg>
      <TopTag from={30} size={44} top={80}>
        LOW MANGANESE · BRITTLE IN THE COLD
      </TopTag>
    </Blueprint>
  );
};

/** 58: the list builds, one line per phrase. */
const Shot58: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <Checklist
        title="WHAT WAS WRONG"
        p={ramp(f, 0, 10)}
        y={450}
        w={1300}
        size={48}
        rows={[
          { text: "THIN WALLS", at: at(58, "S98"), mark: "cross" },
          { text: "BRITTLE STEEL", at: at(58, "S99"), mark: "cross" },
          { text: "A HOLE IN THE WORST PLACE", at: at(58, "S100"), mark: "cross" },
          { text: "NO TEST THAT COULD SHOW IT", at: at(58, "S101"), mark: "cross" },
        ]}
      />
    </Blueprint>
  );
};

export const CH6: Record<number, React.FC> = { 45: Shot45, 46: Shot46, 47: Shot47, 48: Shot48, 49: Shot49, 50: Shot50, 51: Shot51, 52: Shot52, 53: Shot53, 54: Shot54, 55: Shot55, 56: Shot56, 57: Shot57, 58: Shot58 };
