import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { toScreen } from "../../gimli/three/World";
import { NightLights, USMap } from "../../grid/shots/common";
import { project } from "../../grid/map";
import { ParchmentCard } from "../../grid/ui";
import { Checklist, Stamp } from "../../surfside/shots/cards";
import { cueFrame, shotByNumber } from "../data";
import { camAt, orbit, TANK, WaterfrontScene } from "../three/Waterfront";
import { colors, fonts } from "../theme";
import { at, beatAt, Blueprint, ramp, shotLen, TopTag } from "./common";
import { FactorBars, PaintCan, TankIcon } from "./diagrams";
import { ChapterOpen, Dark, PinLabel } from "./kit";

const OUT = "#14161c";
const INK = "#e9f1fb";
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

const SYMPTOMS = ["UNQUALIFIED DECISION-MAKER", "A TEST DESIGNED TO PASS", "NO MARGIN FROM DAY ONE", "WARNINGS TREATED AS COSMETIC", "NOBODY SIGNED"];

/** Diagnosis header: the current symptom on a parchment strip, with five progress dots. */
const Symptom: React.FC<{ n: number; p?: number }> = ({ n, p = 1 }) => (
  <>
    <div style={{ position: "absolute", left: 960, top: 150, translate: "-50% -50%", opacity: p, background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", padding: "18px 50px", whiteSpace: "nowrap", fontFamily: fonts.serif, fontWeight: 700, fontSize: 64, color: colors.ink }}>
      <span style={{ color: colors.redBright }}>{n}.</span> {SYMPTOMS[n - 1]}
    </div>
    <div style={{ position: "absolute", left: 960, top: 250, translate: "-50% 0", display: "flex", gap: 18, opacity: p }}>
      {SYMPTOMS.map((_, i) => (
        <div key={i} style={{ width: 18, height: 18, borderRadius: 9, background: i < n ? colors.gold : "rgba(255,255,255,0.25)" }} />
      ))}
    </div>
  </>
);

/** The diagnosis list, flashed at the start of each symptom: earlier items checked, item n checks in, the rest blank. */
const LIST_HOLD = 50;
const ListFlash: React.FC<{ n: number }> = ({ n }) => {
  const f = useCurrentFrame();
  const o = 1 - ramp(f, LIST_HOLD - 8, LIST_HOLD);
  if (o <= 0) return null;
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <Dark>
        <Checklist
          title="DIAGNOSIS: NO-ENGINEER SYNDROME"
          y={470}
          w={1300}
          size={42}
          rows={SYMPTOMS.map((t, i) =>
            i < n - 1
              ? { text: `${i + 1}.  ${t}`, at: -20, mark: "check" as const }
              : i === n - 1
                ? { text: `${i + 1}.  ${t}`, at: 6, mark: "check" as const, color: colors.redBright }
                : { text: `${i + 1}.  ______________________`, at: -20, mark: "none" as const, color: "#8a7f62" },
          )}
        />
      </Dark>
    </AbsoluteFill>
  );
};

/** 88: chapter card; the diagnosis chart with five blank lines. */
const Shot88: React.FC = () => {
  const f = useCurrentFrame();
  const until = 40;
  return (
    <ChapterOpen title="THE NO-ENGINEER SYNDROME" until={until}>
      <Dark>
        <Checklist
          title="DIAGNOSIS: NO-ENGINEER SYNDROME"
          p={ramp(f, until - 6, until + 8)}
          y={470}
          w={1300}
          size={42}
          rows={[1, 2, 3, 4, 5].map((i) => ({ text: `${i}.  ______________________`, at: until + i * 6, mark: "none" as const, color: "#8a7f62" }))}
        />
      </Dark>
    </ChapterOpen>
  );
};

/** 89: 1. the person making technical decisions wasn't qualified. */
const Shot89: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(89, 0);
  const w = ramp(f, b, b + 40);
  return (
    <Dark>
      <Symptom n={1} p={ramp(f, 0, 10)} />
      <div style={{ position: "absolute", left: 960, top: 520, translate: "-50% -50%", opacity: ramp(f, 14, 24), background: colors.parchment, border: `4px solid ${OUT}`, padding: "24px 60px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 52, color: colors.ink, letterSpacing: 4 }}>
        TECHNICAL DECISIONS: <span style={{ color: colors.redBright }}>TREASURER</span>
      </div>
      <div style={{ position: "absolute", left: 960, top: 700, translate: "-50% 0", fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 600, fontSize: 62, color: colors.gold, clipPath: `inset(0 ${(1 - w) * 100}% 0 0)`, whiteSpace: "nowrap" }}>didn’t know what he didn’t know</div>
      <ListFlash n={1} />
    </Dark>
  );
};

/** Ribbon-cutting across the tank drawing: satin ribbon with a bow; scissors slide in, snip, the halves drop. f = frames since the cue. */
const RibbonCut: React.FC<{ f: number; p: number; cutAt: number }> = ({ f, p, cutAt }) => {
  if (p <= 0) return null;
  const Y = 600, XA = 640, XB = 1280, CUT = 1130;
  const RED = "#c8202f", DARK = "#7d0f1a", HI = "#e8545f";
  const k = cutAt - 27;
  const slide = interpolate(f, [k + 4, k + 20], [1, 0], { ...C, easing: (t) => 1 - (1 - t) ** 3 });
  const open = f < k + 22 ? 26 : interpolate(f, [k + 22, k + 27], [26, 0], C);
  const cut = f >= cutAt;
  const droop = interpolate(f, [cutAt, cutAt + 16], [0, 1], { ...C, easing: (t) => 1 - (1 - t) ** 2 });
  const band = (x0: number, x1: number) => (
    <g>
      <rect x={x0} y={Y - 16} width={x1 - x0} height={32} fill={RED} stroke={DARK} strokeWidth={3} />
      <rect x={x0} y={Y - 9} width={x1 - x0} height={5} fill={HI} opacity={0.7} />
    </g>
  );
  const sx = CUT + 40 + slide * 520;
  const blade = (sgn: number) => (
    <g transform={`rotate(${sgn * open})`}>
      <path d={`M 14 0 L 14 ${-16 * sgn} L -190 ${-2 * sgn} L -190 0 Z`} fill="#dfe3e8" stroke={OUT} strokeWidth={3} strokeLinejoin="round" />
      <path d={`M 10 ${-6 * sgn} L 70 ${-34 * sgn}`} stroke={OUT} strokeWidth={14} strokeLinecap="round" />
      <ellipse cx={104} cy={-46 * sgn} rx={40} ry={26} fill="none" stroke={colors.gold} strokeWidth={13} />
    </g>
  );
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
      {/* brass posts the ribbon is tied to */}
      {[XA, XB].map((x) => (
        <g key={x}>
          <rect x={x - 9} y={Y - 30} width={18} height={250} fill={colors.gold} stroke={OUT} strokeWidth={3} />
          <rect x={x - 30} y={Y + 214} width={60} height={14} rx={4} fill={colors.gold} stroke={OUT} strokeWidth={3} />
          <circle cx={x} cy={Y - 36} r={16} fill={colors.gold} stroke={OUT} strokeWidth={3} />
        </g>
      ))}
      {/* left half, with the bow, pivots on its left end */}
      <g transform={`rotate(${droop * 16} ${XA} ${Y})`}>
        {band(XA, cut ? CUT - 4 : XB)}
        {/* bow */}
        <path d={`M 960 ${Y} C 890 ${Y - 80} 830 ${Y - 40} 860 ${Y} C 830 ${Y + 40} 890 ${Y + 80} 960 ${Y} Z`} fill={RED} stroke={DARK} strokeWidth={4} />
        <path d={`M 960 ${Y} C 1030 ${Y - 80} 1090 ${Y - 40} 1060 ${Y} C 1090 ${Y + 40} 1030 ${Y + 80} 960 ${Y} Z`} fill={RED} stroke={DARK} strokeWidth={4} />
        <path d={`M 950 ${Y + 8} L 910 ${Y + 110} L 932 ${Y + 98} L 946 ${Y + 122} L 968 ${Y + 12} Z`} fill={RED} stroke={DARK} strokeWidth={3} />
        <path d={`M 970 ${Y + 8} L 1010 ${Y + 110} L 988 ${Y + 98} L 974 ${Y + 122} L 952 ${Y + 12} Z`} fill={RED} stroke={DARK} strokeWidth={3} />
        <rect x={944} y={Y - 20} width={32} height={40} rx={6} fill={DARK} />
      </g>
      {/* right half pivots on its right end once cut */}
      {cut ? <g transform={`rotate(${-droop * 55} ${XB} ${Y})`}>{band(CUT + 4, XB)}</g> : null}
      {/* scissors, pivot just right of the cut point, blades pointing left */}
      <g transform={`translate(${sx + 150} ${Y}) `} opacity={1 - ramp(f, cutAt + 18, cutAt + 30)}>
        {blade(1)}
        {blade(-1)}
        <circle cx={0} cy={0} r={7} fill={OUT} />
      </g>
    </svg>
  );
};

/** 90: 2. a test designed to pass; 6 in. can't fail a 50 ft tank; it's a ceremony. */
const Shot90: React.FC = () => {
  const f = useCurrentFrame();
  const [b1, b2] = [beatAt(90, 0), beatAt(90, 1)];
  const cer = ramp(f, b2, b2 + 10);
  return (
    <Dark>
      <Symptom n={2} p={ramp(f, 0, 10)} />
      <div style={{ position: "absolute", left: 960, top: 560, translate: "-50% -50%", opacity: ramp(f, 12, 22) * (1 - ramp(f, b1 - 8, b1)), background: colors.parchment, border: `4px solid ${OUT}`, padding: "24px 60px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 48, color: colors.ink, letterSpacing: 3, whiteSpace: "nowrap" }}>
        TEST: 6 IN. OF WATER → <span style={{ color: "#1f7a4a" }}>PASS</span>
      </div>
      <div style={{ opacity: ramp(f, b1, b1 + 10) }}>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          <rect x={760} y={420} width={400} height={400} fill="none" stroke={INK} strokeWidth={8} />
          <rect x={764} y={808} width={392} height={8} fill="#4aa3df" />
        </svg>
        <div style={{ position: "absolute", left: 1320, top: 790, fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: INK }}>6 IN. OF WATER</div>
        <div style={{ position: "absolute", left: 600, top: 420, fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: INK, translate: "-100% 0" }}>50 FT</div>
      </div>
      <RibbonCut f={f - b2} p={cer} cutAt={at(90, "S156:ceremony") - b2} />
      <TopTag from={b2} size={48} top={900 - 40}>
        IT’S A CEREMONY
      </TopTag>
      <ListFlash n={2} />
    </Dark>
  );
};

/** 91: 3. no margin from day one; four things squeeze it. */
const Shot91: React.FC = () => {
  const f = useCurrentFrame();
  const chips = [
    { t: "THIN PLATES", cue: "S159:plates" },
    { t: "BRITTLE STEEL", cue: "S159:brittle" },
    { t: "A HOLE", cue: "S159:hole" },
    { t: "A WARM DAY", cue: "S159:warm" },
  ];
  return (
    <Dark>
      <Symptom n={3} p={ramp(f, 0, 10)} />
      <FactorBars factor={1.8} red={1} x={300} y={380} unit={300} text="≈ 1.8" p={ramp(f, 10, 20)} />
      <div style={{ position: "absolute", left: 960, top: 780, translate: "-50% 0", display: "flex", gap: 26 }}>
        {chips.map((c) => {
          const p = ramp(f, at(91, c.cue) - 2, at(91, c.cue) + 8);
          return (
            <div key={c.t} style={{ opacity: p, scale: String(0.8 + 0.2 * p), background: colors.redBright, color: "#fff", fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, letterSpacing: 2, padding: "10px 22px", border: `3px solid ${OUT}`, whiteSpace: "nowrap" }}>
              {c.t}
            </div>
          );
        })}
      </div>
      <ListFlash n={3} />
    </Dark>
  );
};

/** 92: 4. warnings treated as cosmetic; the paint can covers them. */
const Shot92: React.FC = () => {
  const f = useCurrentFrame();
  const [b1, b2] = [beatAt(92, 0), beatAt(92, 1)];
  const swipe = ramp(f, b2 + 10, b2 + 40);
  const pulse = (f % 40) / 40;
  return (
    <Dark>
      <Symptom n={4} p={ramp(f, 0, 10)} />
      <div style={{ opacity: ramp(f, b1, b1 + 10) }}>
        <TankIcon x={960} y={570} s={2.4} fill={0.9} />
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          {[0, 1].map((k) => {
            const t = (pulse + k * 0.5) % 1;
            return (
              <g key={k} opacity={(1 - t) * (1 - swipe)} fill="none" stroke={INK} strokeWidth={6}>
                <path d={`M ${720 - t * 90} 450 Q ${690 - t * 100} 570 ${720 - t * 90} 690`} />
                <path d={`M ${1200 + t * 90} 450 Q ${1230 + t * 100} 570 ${1200 + t * 90} 690`} />
              </g>
            );
          })}
          {[820, 940, 1080].map((x, i) => (
            <path key={x} d={`M ${x} ${700 + (((f + i * 15) % 45) / 45) * 120} q -10 16 0 24 q 10 -8 0 -24 Z`} fill={colors.molassesWarm} opacity={1 - swipe} />
          ))}
          <rect x={740} y={440} width={440 * swipe} height={270} fill={colors.paintBrown} />
        </svg>
      </div>
      <PaintCan x={1420} y={600} s={1.1} tip={ramp(f, b2, b2 + 12)} p={ramp(f, 6, 16)} />
      <TopTag from={b1} size={40} top={860}>
        FOR YEARS, OUT LOUD
      </TopTag>
      <ListFlash n={4} />
    </Dark>
  );
};

/** 93: 5. nobody signed: an empty signature line, slow push-in. */
const Shot93: React.FC = () => {
  const f = useCurrentFrame();
  const z = interpolate(f, [beatAt(93, 0), shotLen(93)], [1, 1.12], C);
  return (
    <Dark>
      <Symptom n={5} p={ramp(f, 0, 10)} />
      <AbsoluteFill style={{ transform: `scale(${z})`, transformOrigin: "960px 600px" }}>
        <SignSheet sign={0} />
      </AbsoluteFill>
      <ListFlash n={5} />
    </Dark>
  );
};

/** The design sheet with a signature line (and optional signature + seal). */
const SignSheet: React.FC<{ sign: number; seal?: number; y?: number }> = ({ sign, seal = 0, y = 600 }) => (
  <div style={{ position: "absolute", left: 960, top: y, translate: "-50% -50%", width: 1150, background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "36px 60px 50px" }}>
    <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 50, color: colors.ink }}>STORAGE TANK · DESIGN</div>
    <div style={{ fontFamily: fonts.mono, fontSize: 26, color: "#5a4a30", letterSpacing: 3, marginTop: 6 }}>CALCULATIONS · DRAWINGS</div>
    <div style={{ position: "relative", marginTop: 70, height: 90 }}>
      <div style={{ position: "absolute", left: 0, right: 300, bottom: 0, borderBottom: `4px solid ${colors.ink}` }} />
      <div style={{ position: "absolute", left: 20, bottom: 6, fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 600, fontSize: 70, color: "#1c3d8a", clipPath: `inset(0 ${(1 - sign) * 100}% 0 0)`, whiteSpace: "nowrap" }}>Signed · P.E.</div>
      <div style={{ position: "absolute", right: 40, bottom: -50, width: 200, height: 200, borderRadius: 100, border: `8px solid ${colors.redBright}`, color: colors.redBright, display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 24, letterSpacing: 2, opacity: seal, scale: String(1.5 - 0.5 * seal), rotate: "-12deg" }}>
        LICENSED
        <br />
        ENGINEER
      </div>
    </div>
    <div style={{ fontFamily: fonts.mono, fontSize: 26, color: "#5a4a30", letterSpacing: 3, marginTop: 14 }}>SIGNED (RESPONSIBLE ENGINEER)</div>
  </div>
);

/** 94: what changed: the line gets a signature and a seal. */
const Shot94: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Dark>
      <SignSheet sign={ramp(f, 8, 40)} seal={ramp(f, 42, 48)} y={540} />
      <TopTag from={0} size={48} top={110}>
        WHAT CHANGED
      </TopTag>
    </Dark>
  );
};

/** 95: Boston: signed calculations before a permit. */
const Shot95: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <Checklist
        title="CITY OF BOSTON · BUILDING PERMIT"
        p={ramp(f, 0, 12)}
        y={450}
        w={1300}
        size={48}
        rows={[
          { text: "ENGINEER'S OR ARCHITECT'S CALCULATIONS", at: at(95, "S168:calculations") },
          { text: "SIGNED", at: at(95, "S168:signed") },
          { text: "FILED WITH THE CITY", at: at(95, "S168:filed") },
        ]}
      />
      <Stamp text="THEN: PERMIT" at={at(95, "S168:permit")} x={1320} y={760} size={64} rot={-6} color={colors.ok} />
      <TopTag from={4} size={40} top={90}>
        AFTER THE FLOOD · A NEW RULE IN BOSTON
      </TopTag>
    </Blueprint>
  );
};

/** 96: rules like that spread across the country (no exact dates). */
const Shot96: React.FC = () => {
  const f = useCurrentFrame();
  const [bx, by] = project(-71.06, 42.36);
  const r = ramp(f, 0, shotLen(96), 0, 1700);
  return (
    <AbsoluteFill style={{ background: "#070b18" }}>
      <USMap>
        <NightLights on={(l) => interpolate(Math.hypot(l.x - bx, l.y - by) - r, [-60, 0], [1, 0], C)} />
      </USMap>
      <TopTag from={4} size={46} top={90}>
        RULES LIKE IT SPREAD
      </TopTag>
    </AbsoluteFill>
  );
};

/** 97: the engineer's stamp presses onto a drawing; then into the file. */
const Shot97: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(97, 0);
  const st = at(97, "S170:stamps");
  const into = ramp(f, b, b + 20);
  return (
    <Blueprint>
      <div style={{ position: "absolute", left: 960, top: 480 + into * 120, translate: "-50% -50%", scale: String(1 - 0.35 * into), width: 1000, height: 620, background: "#f4f1e8", border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", opacity: 1 - ramp(f, b + 14, b + 22) }}>
        <svg width={1000} height={620}>
          <rect x={60} y={60} width={560} height={360} fill="none" stroke="#2f4a7a" strokeWidth={4} />
          <line x1={60} y1={240} x2={620} y2={240} stroke="#2f4a7a" strokeWidth={2} strokeDasharray="10 6" />
          <circle cx={340} cy={240} r={120} fill="none" stroke="#2f4a7a" strokeWidth={4} />
          <rect x={660} y={440} width={300} height={140} fill="none" stroke="#2f4a7a" strokeWidth={3} />
        </svg>
        <div style={{ position: "absolute", left: 800, top: 260, width: 220, height: 220, translate: "-50% -50%", borderRadius: 110, border: `8px solid ${colors.redBright}`, color: colors.redBright, display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 24, letterSpacing: 2, opacity: ramp(f, st, st + 5), scale: String(1.6 - 0.6 * ramp(f, st, st + 5)), rotate: "-10deg" }}>
          PROFESSIONAL
          <br />
          ENGINEER
          <br />
          NAME · LICENSE
        </div>
      </div>
      {f >= b ? (
        <div style={{ position: "absolute", left: 960, top: 700, translate: "-50% -50%", width: 760, height: 380, opacity: ramp(f, b, b + 10) }}>
          <div style={{ position: "absolute", left: 0, top: 0, width: 280, height: 60, background: "#c99a3c", border: `4px solid ${OUT}`, borderBottom: "none", borderRadius: "10px 10px 0 0" }} />
          <div style={{ position: "absolute", left: 0, top: 56, width: 760, height: 324, background: "#e5b84c", border: `4px solid ${OUT}`, boxShadow: "14px 16px 0 rgba(0,0,0,0.45)" }} />
        </div>
      ) : null}
      <TopTag from={st} size={40} top={80}>
        THEIR NAME AND LICENSE ON THE LINE
      </TopTag>
      <TopTag from={b} size={48} top={180} color={colors.gold}>
        IT’S PAPERWORK
      </TopTag>
    </Blueprint>
  );
};

/** 98: the tank, a freshly stamped drawing pinned beside it. */
const Shot98: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [TANK.x + 30, 5, 28], target: [TANK.x, 7, 0], fov: 42 }, { position: [TANK.x + 32, 5.5, 31], target: [TANK.x, 7, 0], fov: 42 }, shotLen(98), f);
  return (
    <AbsoluteFill>
      <WaterfrontScene camera={cam} tank={{ paint: 0 }} />
      <div style={{ position: "absolute", left: 400, top: 560, translate: "-50% -50%", rotate: "-3deg", width: 440, height: 300, background: "#f4f1e8", border: "2px solid #b8ab84", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", opacity: ramp(f, 10, 22) }}>
        <svg width={440} height={300}>
          <circle cx={160} cy={150} r={90} fill="none" stroke="#2f4a7a" strokeWidth={4} />
          <line x1={40} y1={150} x2={280} y2={150} stroke="#2f4a7a" strokeWidth={2} strokeDasharray="8 5" />
        </svg>
        <div style={{ position: "absolute", left: 300, top: 70, width: 120, height: 120, borderRadius: 60, border: `6px solid ${colors.redBright}`, color: colors.redBright, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 18, textAlign: "center", rotate: "-10deg", opacity: ramp(f, 24, 28) }}>
          P.E.
          <br />
          STAMP
        </div>
      </div>
      <TopTag from={20} size={44}>
        SOMEONE TRAINED LOOKS AT THE STEEL FIRST
      </TopTag>
    </AbsoluteFill>
  );
};

/** 99: recap: the tank in the sun, slow orbit; three labels pin to it. */
const Shot99: React.FC = () => {
  const f = useCurrentFrame();
  const cam = orbit([TANK.x, 6, TANK.z], 68, 14, -0.3, 0.1, shotLen(99), f, 40);
  const [b1, b2] = [beatAt(99, 0), beatAt(99, 1)];
  return (
    <AbsoluteFill>
      <WaterfrontScene camera={cam} tank={{ paint: 1 }} />
      <PinLabel at={toScreen(cam, [TANK.x, TANK.h + 1.5, TANK.z])} text="A STEEL CAN HOLDING A LAKE" p={ramp(f, 4, 14)} dy={-110} />
      <PinLabel at={toScreen(cam, [TANK.x + TANK.r * 0.8, 0.3, TANK.z + TANK.r * 0.5])} text="SIX INCHES OF WATER" p={ramp(f, b1, b1 + 10)} dx={-240} dy={-40} />
      <PinLabel at={toScreen(cam, [TANK.x + TANK.r * 0.7, 8, TANK.z - TANK.r * 0.6])} text="A CAN OF BROWN PAINT" p={ramp(f, b2, b2 + 10)} dx={240} dy={-60} />
    </AbsoluteFill>
  );
};

/** 100: like and subscribe. */
const Shot100: React.FC = () => {
  const f = useCurrentFrame();
  const from = shotByNumber(100).from;
  const c = (cue: string) => cueFrame(cue) - from;
  return (
    <Blueprint>
      <LikeSubscribe g={f} clicks={[c("S176:like"), c("S176:subscribe"), c("S177:helps")]} title="ENJOYED THIS POST-MORTEM?" />
    </Blueprint>
  );
};

/** 101: end card over the waterfront; thanks; then quiet end-screen space. */
const Shot101: React.FC = () => {
  const f = useCurrentFrame();
  const end = shotLen(101);
  const thanks = at(101, "S180");
  const out = ramp(f, thanks + 100, thanks + 130);
  const cam = camAt({ position: [125, 12, 60], target: [TANK.x, 10, 0], fov: 40 }, { position: [112, 14, 52], target: [TANK.x, 10, 0], fov: 40 }, end, f);
  return (
    <AbsoluteFill style={{ opacity: interpolate(f, [end - 60, end - 10], [1, 0], C) }}>
      <WaterfrontScene camera={cam} tank={{ paint: 1 }} />
      <AbsoluteFill style={{ background: "rgba(5,8,20,0.35)", opacity: out }} />
      <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 140, opacity: 1 - out }}>
        <ParchmentCard from={2} style={{ padding: "30px 70px", textAlign: "center" }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 96, color: colors.ink, letterSpacing: 3, whiteSpace: "nowrap" }}>THE GREAT MOLASSES FLOOD</div>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: "#5a4a30", letterSpacing: 8, marginTop: 10, opacity: ramp(f, at(101, "S179"), at(101, "S179") + 10) }}>BOSTON, 1919</div>
        </ParchmentCard>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 64, color: colors.white, marginTop: 50, textShadow: "0 4px 18px rgba(0,0,0,0.6)", opacity: ramp(f, thanks, thanks + 12) }}>THANKS FOR WATCHING</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const CH9: Record<number, React.FC> = { 88: Shot88, 89: Shot89, 90: Shot90, 91: Shot91, 92: Shot92, 93: Shot93, 94: Shot94, 95: Shot95, 96: Shot96, 97: Shot97, 98: Shot98, 99: Shot99, 100: Shot100, 101: Shot101 };
