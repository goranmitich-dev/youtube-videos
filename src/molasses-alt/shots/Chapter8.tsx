import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Checklist, Doc, Stamp } from "../../surfside/shots/cards";
import { camAt, SHORE_X, WaterfrontScene } from "../three/Waterfront";
import { colors, fonts } from "../theme";
import { at, beatAt, Blueprint, ramp, shotLen, TopTag } from "./common";
import { Bomb, Gauge, HarborMap, interpolateColor, Ledger, NameCard, Thermometer } from "./diagrams";
import { ChapterOpen, Dark } from "./kit";

const OUT = "#14161c";
const INK = "#e9f1fb";

// ---------------------------------------------------------------- Why molasses

/** 71: chapter card; the 2016 study (summary). */
const Shot71: React.FC = () => {
  const f = useCurrentFrame();
  const until = 40;
  return (
    <ChapterOpen title="WHY MOLASSES" until={until}>
      <Blueprint>
        <Doc title="HARVARD · 2016" sub="FLUID DYNAMICS STUDY OF THE FLOOD · SUMMARY" p={ramp(f, until - 6, until + 8)} w={1200} y={450} size={42} rows={[{ text: "How fast? Why so deadly?", at: until + 20 }]} />
      </Blueprint>
    </ChapterOpen>
  );
};

/** 72: a tabletop scale model of the neighborhood, flooded with corn syrup (stylized). */
const Shot72: React.FC = () => {
  const f = useCurrentFrame();
  const s = ramp(f, at(72, "S121:flooded") - 4, at(72, "S121:flooded") + 80, 0, 1);
  const believe = at(72, "S122");
  return (
    <Dark>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {/* table top in perspective */}
        <path d="M 260 880 L 1660 880 L 1440 360 L 480 360 Z" fill="#9c7a52" stroke={OUT} strokeWidth={6} />
        <path d="M 260 880 L 1660 880 L 1660 930 L 260 930 Z" fill="#7a5c3a" stroke={OUT} strokeWidth={6} />
        {/* syrup */}
        <path d={`M ${1250} ${470} C ${1250 - 500 * s} ${470 - 40 * s} ${1250 - 700 * s} ${560 + 200 * s} ${1250 - 300 * s} ${620 + 220 * s} C ${1300} ${700 + 100 * s} ${1350} ${560} ${1250} ${470} Z`} fill="#e0a040" opacity={0.85} />
        {/* little blocks */}
        {Array.from({ length: 18 }, (_, i) => {
          const r = Math.floor(i / 6);
          const c = i % 6;
          const y = 430 + r * 130;
          const w = 90 + r * 12;
          const x = 560 + c * (120 + r * 26) - r * 60;
          return (
            <g key={i}>
              <rect x={x} y={y - 40} width={w} height={60} fill="#d9cfb3" stroke={OUT} strokeWidth={4} />
              <rect x={x} y={y - 60} width={w} height={20} fill="#efe8d2" stroke={OUT} strokeWidth={4} />
            </g>
          );
        })}
        <circle cx={1280} cy={460} r={36} fill="#8d949b" stroke={OUT} strokeWidth={5} />
      </svg>
      <TopTag from={6} size={46} top={90}>
        SCALE MODEL · COLD CORN SYRUP
      </TopTag>
      <TopTag from={believe} size={38} top={190} color={colors.gold}>
        THE OLD SPEED REPORTS: BELIEVABLE
      </TopTag>
    </Dark>
  );
};

/** 73: warm = runny. */
const Shot73: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Dark>
      <Gauge x={960} y={500} v={ramp(f, 0, 30, 0.5, 0.12)} color={colors.molassesWarm} />
      <TopTag from={4} size={52} top={110}>
        WARM = FAST
      </TopTag>
    </Dark>
  );
};

/** 74: the molasses was warmer than the winter air. */
const Shot74: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Dark>
      <Thermometer x={640} y={520} temp={41} p={ramp(f, 0, 10)} color={colors.ice} h={440} />
      <Thermometer x={1260} y={520} temp={ramp(f, 20, 60, 41, 56)} p={ramp(f, 14, 24)} color={colors.molassesWarm} h={440} />
      <div style={{ position: "absolute", left: 640, top: 850, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: INK }}>AIR · 41 °F</div>
      <div style={{ position: "absolute", left: 1260, top: 850, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.molassesWarm, opacity: ramp(f, 20, 30) }}>MOLASSES · WARMER</div>
      <TopTag from={at(74, "S125") - 4} size={44} top={100}>
        AS IT SPREAD, IT COOLED
      </TopTag>
    </Dark>
  );
};

/** 75: cold = very thick, very quickly. */
const Shot75: React.FC = () => {
  const f = useCurrentFrame();
  const t = ramp(f, 4, 40);
  return (
    <Dark>
      <Gauge x={960} y={500} v={0.12 + 0.82 * t} color={interpolateColor(colors.molassesWarm, "#3b1d0b", t)} />
      <TopTag from={4} size={52} top={110}>
        COLD = VERY THICK
      </TopTag>
    </Dark>
  );
};

/** 76: the spread stops and darkens; then the map dims: rescue was slow and hard. */
const Shot76: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(76, 0);
  return (
    <AbsoluteFill>
      <HarborMap spread={0.65} support={1} hit={1} dark={ramp(f, 20, 140)} dim={ramp(f, b - 4, b + 20)} />
      <TopTag from={30} size={48}>
        FROM A WAVE TO A TRAP
      </TopTag>
      <TopTag from={b + 4} size={40} top={460}>
        RESCUE WAS SLOW AND HARD
      </TopTag>
    </AbsoluteFill>
  );
};

/** 77: a training ship at the pier (no people); a four-day search. */
const Shot77: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(77, 0);
  const cam = camAt({ position: [SHORE_X + 80, 16, -2], target: [SHORE_X + 30, 4, -40], fov: 40 }, { position: [SHORE_X + 74, 15, -6], target: [SHORE_X + 30, 4, -40], fov: 40 }, shotLen(77), f);
  return (
    <AbsoluteFill>
      <WaterfrontScene camera={cam} />
      <TopTag from={8} size={42}>
        CADETS FROM THE TRAINING SHIP NANTUCKET
      </TopTag>
      <div style={{ position: "absolute", left: 960, top: 520, translate: "-50% -50%", display: "flex", gap: 24, opacity: ramp(f, b, b + 10) }}>
        {[1, 2, 3, 4].map((d) => (
          <div key={d} style={{ width: 150, height: 150, background: colors.parchment, border: `4px solid ${OUT}`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", fontFamily: fonts.mono, fontWeight: 600, color: colors.ink, opacity: ramp(f, b + d * 8, b + d * 8 + 6) }}>
            <div style={{ fontSize: 24, letterSpacing: 3 }}>DAY</div>
            <div style={{ fontSize: 64 }}>{d}</div>
          </div>
        ))}
      </div>
      <TopTag from={b + 40} size={40} top={680}>
        THE SEARCH WENT ON FOR FOUR DAYS
      </TopTag>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- The anarchist defense

/** 78: chapter card; the lawsuit. */
const Shot78: React.FC = () => {
  const f = useCurrentFrame();
  const until = 40;
  return (
    <ChapterOpen title="THE ANARCHIST DEFENSE" until={until}>
      <Blueprint>
        <Doc
          title="THE LAWSUIT"
          sub="SUPERIOR COURT · BOSTON"
          p={ramp(f, until - 6, until + 8)}
          w={1300}
          y={450}
          size={42}
          rows={[
            { text: "FAMILIES AND BUSINESSES", at: until + 10 },
            { text: "            v.", at: until + 20 },
            { text: "UNITED STATES INDUSTRIAL ALCOHOL CO.", at: at(78, "S131:united") - 4, mark: "hl" },
          ]}
        />
      </Blueprint>
    </ChapterOpen>
  );
};

/** 79: many claims slide into one case. */
const Shot79: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(79, 0);
  const pull = ramp(f, 20, 80);
  return (
    <Blueprint>
      {Array.from({ length: 24 }, (_, i) => {
        const a = (i / 24) * Math.PI * 2;
        const r = 520 * (1 - pull) + 10;
        return (
          <div key={i} style={{ position: "absolute", left: 960 + Math.cos(a) * r * 1.4, top: 500 + Math.sin(a) * r * 0.7, translate: "-50% -50%", width: 120, height: 86, background: "#e5c06a", border: `3px solid ${OUT}`, rotate: `${(i * 37) % 30 - 15}deg`, opacity: 1 - ramp(f, 70, 84) }} />
        );
      })}
      <div style={{ position: "absolute", left: 960, top: 500, translate: "-50% -50%", width: 420, height: 300, background: "#2f4a7a", border: `6px solid ${OUT}`, boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", opacity: ramp(f, 70, 84), display: "flex", alignItems: "center", justifyContent: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: INK, letterSpacing: 4 }}>ONE CASE</div>
      <TopTag from={10} size={48} top={90}>
        119 CLAIMS · ONE CASE
      </TopTag>
      <Stamp text="ONE OF THE FIRST CLASS ACTIONS IN MASSACHUSETTS" at={b} y={820} size={38} rot={-3} />
    </Blueprint>
  );
};

/** 80: the company's defense: anarchists. */
const Shot80: React.FC = () => {
  const f = useCurrentFrame();
  const t = at(80, "S135");
  return (
    <Dark>
      <Bomb x={960} y={470} s={1.6} p={ramp(f, 0, 10)} f={f} />
      <TopTag from={6} size={50} top={100}>
        DEFENSE: “ANARCHISTS BLEW IT UP”
      </TopTag>
      <TopTag from={t} size={38} top={760} color={colors.gold}>
        ITS ALCOHOL WENT INTO MUNITIONS: A TARGET
      </TopTag>
    </Dark>
  );
};

/** 81: 1919: anarchist bombs were real (text only). */
const Shot81: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Dark>
      <div style={{ position: "absolute", left: 960, top: 470, translate: "-50% -50%", width: 1200, background: "#efe8d2", border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "30px 50px", opacity: ramp(f, 0, 12), textAlign: "center", rotate: "-1deg" }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 40, color: colors.ink, borderBottom: "3px solid #1a1a1a", paddingBottom: 8 }}>1919</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 92, color: colors.ink, marginTop: 20, lineHeight: 1.05 }}>ANARCHIST BOMBS WERE REAL</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 28, color: "#5a4a30", marginTop: 16, letterSpacing: 3, opacity: ramp(f, 30, 40) }}>NOT A CRAZY THING TO SAY · AT THE TIME</div>
      </div>
    </Dark>
  );
};

/** 82: the theory's engineering problem: three years of warnings. */
const Shot82: React.FC = () => {
  const f = useCurrentFrame();
  const x0 = 260;
  const x1 = 1660;
  const X = (y: number) => x0 + ((y - 1916) / 3) * (x1 - x0);
  const items = [
    { y: 1916, t: "LEAKS", cue: "S139:leaks" },
    { y: 1917, t: "GROANING", cue: "S139:groaning" },
    { y: 1918, t: "BROWN PAINT", cue: "S139:paint" },
  ];
  return (
    <Blueprint>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={x0} y1={560} x2={x1} y2={560} stroke={INK} strokeWidth={6} />
        {[1916, 1917, 1918, 1919].map((y) => (
          <g key={y}>
            <line x1={X(y)} y1={540} x2={X(y)} y2={580} stroke={INK} strokeWidth={5} />
            <text x={X(y)} y={630} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={34} fill={INK}>
              {y}
            </text>
          </g>
        ))}
      </svg>
      {items.map((it, i) => {
        const p = ramp(f, at(82, it.cue) - 2, at(82, it.cue) + 8);
        return (
          <div key={i} style={{ position: "absolute", left: X(it.y) + 120, top: 440, translate: "-50% -50%", opacity: 0.25 + 0.75 * p, scale: String(0.9 + 0.1 * p), background: p > 0.5 ? colors.parchment : "transparent", border: `4px solid ${p > 0.5 ? OUT : INK}`, padding: "10px 22px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: p > 0.5 ? colors.ink : INK, whiteSpace: "nowrap" }}>
            ✓ {it.t}
          </div>
        );
      })}
      <Bomb x={X(1919) - 10} y={430} s={0.7} p={ramp(f, 20, 30)} f={f} />
      <div style={{ position: "absolute", left: X(1919) - 10, top: 300, translate: "-50% 0", fontFamily: fonts.serif, fontWeight: 700, fontSize: 90, color: colors.redBright, opacity: ramp(f, 50, 58) }}>?</div>
      <TopTag from={4} size={46} top={90}>
        ONE ENGINEERING PROBLEM
      </TopTag>
      <TopTag from={beatAt(82, 0)} size={38} top={740} color={colors.gold}>
        THREE YEARS OF WARNINGS
      </TopTag>
    </Blueprint>
  );
};

/** 83: the court's auditor, Hugh Ogden. */
const Shot83: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Dark>
      <NameCard name="HUGH OGDEN" role="COURT-APPOINTED AUDITOR" roleSize={34} p={ramp(f, 0, 12)} roleP={ramp(f, 16, 22)} />
      <TopTag from={at(83, "S141")} size={40} top={760} color={colors.gold}>
        IT TOOK HIM YEARS
      </TopTag>
    </Dark>
  );
};

/** 84: 1925: no evidence of a bomb. */
const Shot84: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <Checklist title="AUDITOR'S FINDINGS · 1925" p={ramp(f, 0, 10)} y={440} w={1150} size={52} rows={[{ text: "EVIDENCE OF A BOMB?", at: 24, mark: "cross" }]} />
    </Blueprint>
  );
};

/** 85: what he did find. */
const Shot85: React.FC = () => {
  return (
    <Blueprint>
      <Checklist
        title="AUDITOR'S FINDINGS · 1925"
        y={440}
        w={1250}
        size={48}
        p={1}
        rows={[
          { text: "EVIDENCE OF A BOMB?  ✗", at: -20, mark: "none", color: "#8a7f62" },
          { text: "TANK TOO WEAK FOR ITS LOAD", at: at(85, "S143:weak") - 4 },
          { text: "COMPANY WAS WARNED", at: at(85, "S143:warned") - 2 },
          { text: "DIDN'T LOOK INTO IT", at: at(85, "S143:looked") - 2 },
        ]}
      />
    </Blueprint>
  );
};

/** 86: the payout, with today's money. */
const Shot86: React.FC = () => {
  const f = useCurrentFrame();
  const t = at(86, "S145");
  return (
    <Dark>
      <Ledger title="SETTLEMENT" y={440} w={1300} size={52} rows={[{ text: "THE COMPANY PAID", amount: "≈ $628,000", p: ramp(f, 6, 16), sub: "" }]} p={ramp(f, 0, 10)} />
      <TopTag from={t} size={50} top={720} color={colors.gold}>
        ≈ $12 MILLION IN TODAY'S MONEY
      </TopTag>
    </Dark>
  );
};

/** 87: per life lost, with today's money. */
const Shot87: React.FC = () => {
  const f = useCurrentFrame();
  const t = at(87, "S147");
  return (
    <Dark>
      <Ledger title="SETTLEMENT" y={440} w={1300} size={46} rows={[{ text: "FOR EACH PERSON WHO DIED", amount: "≈ $7,000", p: ramp(f, 6, 16) }]} p={1} />
      <TopTag from={t} size={50} top={720} color={colors.gold}>
        ≈ $135,000 TODAY
      </TopTag>
    </Dark>
  );
};

export const CH8: Record<number, React.FC> = { 71: Shot71, 72: Shot72, 73: Shot73, 74: Shot74, 75: Shot75, 76: Shot76, 77: Shot77, 78: Shot78, 79: Shot79, 80: Shot80, 81: Shot81, 82: Shot82, 83: Shot83, 84: Shot84, 85: Shot85, 86: Shot86, 87: Shot87 };
