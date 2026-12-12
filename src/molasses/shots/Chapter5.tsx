import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { orbit, TANK_MID, Waterfront } from "../three/Waterfront";
import { colors, fonts } from "../theme";
import { Silhouette } from "./Chapter2";
import { Calendar } from "./cards";
import { at, beatAt, Blueprint, ramp, shotLen, TopTag } from "./common";
import { Bars, Svg, T, Thermometer } from "./diagrams";
import { ChapterOpen } from "./kit";

const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const W = colors.white;

const SYMPTOMS = ["THE WRONG PERSON SIGNING OFF", "SKIPPING THE CHEAP TEST", "A DEADLINE SET BY A SHIP", "TREATING SYMPTOMS AS COSMETICS", "NO MARGIN"];
const ROW_CUE = ["S135:one", "S140:two", "S144:three", "S147:four", "S153:five"];
const ROW_SHOT = [100, 102, 104, 106, 108];

/** The diagnosis list: rows up to `upto` written, row `upto` highlighted. */
const Diagnosis: React.FC<{ upto: number; writeAt?: number; p?: number }> = ({ upto, writeAt = 0, p = 1 }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: "absolute", left: 960, top: 480, width: 1360, translate: "-50% -50%", opacity: p, background: colors.parchment, color: colors.ink, padding: "30px 54px 40px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84" }}>
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 60, borderBottom: "3px solid #1a1a1a", paddingBottom: 10, marginBottom: 14 }}>Diagnosis: the brown-paint syndrome</div>
      {SYMPTOMS.map((s, i) => {
        const shown = i < upto ? 1 : i === upto ? interpolate(f, [writeAt, writeAt + 10], [0, 1], C) : 0;
        const cur = i === upto;
        return (
          <div key={i} style={{ display: "flex", gap: 30, fontFamily: fonts.mono, fontWeight: 600, fontSize: 42, lineHeight: 1.7, background: cur && shown > 0 ? "rgba(255,176,0,0.35)" : undefined, padding: "0 12px" }}>
            <span style={{ width: 40 }}>{i + 1}</span>
            <span style={{ opacity: shown }}>{s}</span>
          </div>
        );
      })}
    </div>
  );
};

/** 99: chapter card; then the empty list. */
const Shot99: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <ChapterOpen title="THE BROWN-PAINT SYNDROME" until={34}>
      <Blueprint>
        <Diagnosis upto={-1} p={ramp(f, 40, 52)} />
      </Blueprint>
    </ChapterOpen>
  );
};

const row = (k: number): React.FC => () => (
  <Blueprint>
    <Diagnosis upto={k} writeAt={at(ROW_SHOT[k], ROW_CUE[k]) + 6} />
  </Blueprint>
);

/** 101: a treasurer signs off a structure; then a NO button nobody presses. */
const Shot101: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(101, 0);
  const sign = ramp(f, at(101, "S137:treasurer") - 4, at(101, "S137:structure") + 10);
  const q = ramp(f, b - 4, b + 8);
  return (
    <Blueprint>
      <div style={{ position: "absolute", left: 960, top: 360, width: 1100, translate: "-50% -50%", background: colors.parchment, padding: "34px 50px", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", fontFamily: fonts.mono, fontWeight: 600, color: colors.ink, fontSize: 36 }}>
        <div>STRUCTURE: MOLASSES TANK, 2.3M GAL</div>
        <div style={{ marginTop: 40, display: "flex", alignItems: "flex-end", gap: 24 }}>
          APPROVED BY:
          <svg width={460} height={90}>
            <path d="M10 70 C 60 10, 90 90, 140 40 S 220 20, 260 60 S 360 30, 440 50" fill="none" stroke="#1d2c6b" strokeWidth={5} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - sign} />
            <line x1={0} y1={84} x2={460} y2={84} stroke={colors.ink} strokeWidth={3} />
          </svg>
        </div>
        <div style={{ fontSize: 28, letterSpacing: 4, color: "#5a4a30", marginTop: 6, marginLeft: 290 }}>TREASURER</div>
      </div>
      <AbsoluteFill style={{ opacity: q }}>
        <div style={{ position: "absolute", left: 960, top: 660, translate: "-50% -50%", width: 240, height: 240, borderRadius: "50%", background: colors.redBright, border: "10px solid #14161c", boxShadow: "0 14px 0 #6b120c", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 90, color: W }}>NO</div>
        <div style={{ position: "absolute", top: 820, width: "100%", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.gold, letterSpacing: 4 }}>NOBODY WAS ASKED TO SAY NO</div>
      </AbsoluteFill>
    </Blueprint>
  );
};

/** 103: a full water test: a few days. */
const Shot103: React.FC = () => {
  const f = useCurrentFrame();
  const d = ramp(f, at(103, "S142:few") - 6, at(103, "S142:days") + 8);
  const l = ramp(f, at(103, "S143:leaks") - 6, at(103, "S143:leaks") + 8);
  return (
    <Blueprint>
      <Calendar
        month="THE TEST THAT WAS SKIPPED"
        first={3}
        days={31}
        scale={0.72}
        x={760}
        y={500}
        marks={{ 9: { text: "TEST", p: d, color: "#7fc4ef" }, 10: { text: "TEST", p: d, color: "#7fc4ef" }, 11: { text: "TEST", p: d, color: "#7fc4ef" } }}
      />
      <div style={{ position: "absolute", left: 1350, top: 420, fontFamily: fonts.mono, fontWeight: 600, fontSize: 48, color: W, letterSpacing: 3, lineHeight: 1.6 }}>
        <div style={{ opacity: d }}>COST: A FEW DAYS</div>
        <div style={{ opacity: l, color: colors.gold }}>
          LEAKS SHOWN
          <br />
          WITH ONLY WATER
        </div>
      </div>
    </Blueprint>
  );
};

/** 105: schedule fixed, cost fixed, safety bends. */
const Shot105: React.FC = () => {
  const f = useCurrentFrame();
  const bend = ramp(f, at(105, "S146:bend") - 6, at(105, "S146:bend") + 14);
  const col = (x: number, label: string, color: string, k: number, p: number) => (
    <g opacity={p}>
      <g transform={`translate(${x},780) skewX(${-k * 30})`}>
        <rect x={-80} y={-420} width={160} height={420} fill={color} stroke="#14161c" strokeWidth={4} />
      </g>
      <T x={x} y={840} size={36}>
        {label}
      </T>
    </g>
  );
  return (
    <Blueprint>
      <Svg>
        <line x1={400} y1={780} x2={1520} y2={780} stroke={W} strokeWidth={4} opacity={0.6} />
        {col(600, "SCHEDULE", "#5a6a88", 0, ramp(f, 2, 12))}
        {col(960, "BUDGET", "#5a6a88", 0, ramp(f, 8, 18))}
        {col(1320, "SAFETY", colors.danger, bend, ramp(f, 14, 24))}
        <T x={600} y={330} size={30} color={colors.gold} o={ramp(f, at(105, "S146:fixed") - 4, at(105, "S146:fixed") + 8)}>
          FIXED BY A SHIP
        </T>
      </Svg>
      <TopTag from={at(105, "S146:bend") - 2} top={120} color={colors.gold}>
        SAFETY BENDS
      </TopTag>
    </Blueprint>
  );
};

/** 107: data chips; a paint roller covers them. */
const Shot107: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(107, 0);
  const roll = ramp(f, b - 4, b + 30);
  const chip = (x: number, y: number, t: string, p: number) => (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p, background: "#101830", border: `3px solid ${colors.safe}`, padding: "16px 30px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 46, color: colors.safe, letterSpacing: 3 }}>{t}</div>
  );
  const rx = 260 + roll * 1420;
  return (
    <Blueprint>
      {chip(680, 440, "LEAKS = DATA", ramp(f, 2, 12))}
      {chip(1240, 440, "GROANING = DATA", ramp(f, at(107, "S150:groaning") - 4, at(107, "S150:groaning") + 8))}
      <div style={{ position: "absolute", left: 200, top: 330, width: rx - 200, height: 230, background: colors.tankBrown, opacity: roll > 0 ? 1 : 0 }} />
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: roll > 0 && roll < 1 ? 1 : 0 }}>
        <rect x={rx - 24} y={320} width={48} height={250} rx={20} fill="#7a5638" stroke="#14161c" strokeWidth={4} />
        <line x1={rx} y1={570} x2={rx + 60} y2={760} stroke="#14161c" strokeWidth={14} />
      </svg>
      <div style={{ position: "absolute", top: 720, width: "100%", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 42, color: W, letterSpacing: 4, opacity: ramp(f, at(107, "S152:harder") - 4, at(107, "S152:harder") + 8) }}>IT'S STILL THERE · JUST HARDER TO SEE</div>
    </Blueprint>
  );
};

/** 109: factor of safety 1.8, brittle steel, crowded street. */
const Shot109: React.FC = () => {
  const f = useCurrentFrame();
  const tags = [
    { t: "BRITTLE STEEL", cue: "S155:brittle" },
    { t: "CROWDED STREET", cue: "S155:crowded" },
  ];
  return (
    <Blueprint>
      <Svg>
        <Bars x0={560} gap={300} scale={150} base={800} unitLine={1} bars={[{ label: "THIS TANK", value: 1.8, color: colors.danger, p: ramp(f, 2, 16) }]} />
        {tags.map((x, i) => (
          <T key={i} x={1220} y={420 + i * 110} size={48} anchor="start" color={colors.gold} o={ramp(f, at(109, x.cue) - 4, at(109, x.cue) + 8)}>
            + {x.t}
          </T>
        ))}
      </Svg>
    </Blueprint>
  );
};

/** 110: not a bad day: a slightly warm one. */
const Shot110: React.FC = () => {
  const f = useCurrentFrame();
  const w = ramp(f, at(110, "S157:warm") - 6, at(110, "S157:warm") + 8);
  return (
    <Blueprint>
      <Thermometer tempF={43} y={470} x={640} />
      <div style={{ position: "absolute", left: 1000, top: 380, fontFamily: fonts.mono, fontWeight: 600, fontSize: 56, letterSpacing: 3, lineHeight: 1.7 }}>
        <div style={{ color: W, opacity: ramp(f, 2, 12), textDecoration: w > 0.5 ? "line-through" : undefined, textDecorationColor: colors.redBright, textDecorationThickness: 8 }}>NOT A BAD DAY</div>
        <div style={{ color: colors.warm, opacity: w }}>A SLIGHTLY WARM ONE</div>
      </div>
    </Blueprint>
  );
};

/** 111: the brown tank at midday, slow orbit; two tags. */
const Shot111: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(111, 0);
  const b2 = beatAt(111, 1);
  const cam = orbit(TANK_MID, 40, 12, -2.1, -1.5, shotLen(111), f, 42);
  const q1 = ramp(f, b1 - 2, b1 + 10);
  const q2 = ramp(f, b2 - 2, b2 + 10);
  return (
    <AbsoluteFill>
      <Waterfront camera={{ ...cam, target: [TANK_MID[0], 9, TANK_MID[2]] }} mood="noon" tank={{ paint: 1, leaks: 1 }} />
      <TopTag from={4}>A COAT OF BROWN PAINT</TopTag>
      <div style={{ position: "absolute", top: 200, width: "100%", display: "flex", flexDirection: "column", alignItems: "center", gap: 10, fontFamily: fonts.mono, fontWeight: 600, fontSize: 46, letterSpacing: 4 }}>
        <div style={{ color: W, opacity: q1, background: "rgba(0,0,0,0.72)", padding: "6px 22px" }}>THE CHEAPEST DECISION</div>
        <div style={{ color: "#ff8a7a", opacity: q2, background: "rgba(0,0,0,0.72)", padding: "6px 22px" }}>AND THE MOST EXPENSIVE</div>
      </div>
    </AbsoluteFill>
  );
};

void Silhouette;

export const CH5: Record<number, React.FC> = {
  99: Shot99, 100: row(0), 101: Shot101, 102: row(1), 103: Shot103, 104: row(2), 105: Shot105, 106: row(3), 107: Shot107, 108: row(4),
  109: Shot109, 110: Shot110, 111: Shot111,
};
