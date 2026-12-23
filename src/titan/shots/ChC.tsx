import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { shotByNumber } from "../data";
import { COMMENT_MID_FROM, REMIND_FROM, remindClicks } from "../remind";
import { Hull, LayeredCylinder } from "../three/Sub";
import { orbit, Studio } from "../three/scenes";
import { colors, fonts } from "../theme";
import { Big, CommentCard } from "./bits";
import { Pinned } from "./ChB";
import { at, beatAt, ramp, shotLen } from "./common";
import { Badge, C, Cap, Cover, DepthColumn, DMark, dX, dY, FadeIn, GOLD, Hdr, HullSide, INK, mono, Navy, OK, OUT, QDoc, RED, Row, Seats, serif, Stamp, SubSil, Svg, T, TagAt } from "./kit";
import type { DV } from "./kit";

/*
 * Chapters 5–6: shots 50–78 ("The second hull", the mid-video reminder, "Passengers, renamed").
 * The scale-model failures are markers that stop on a depth scale. The paying guests are five empty seats.
 */

const SRC = "NTSB · MIR-25-36";

/** 50: 2020: a new material, with the resin already in the fiber. */
const Shot50: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(50, "S66:new");
  const r = at(50, "S66:resin");
  const un = ramp(f, a, a + 60);
  return (
    <Navy>
      <Svg>
        <g opacity={ramp(f, a - 10, a)}>
          <rect x={560} y={540} width={900 * un} height={110} fill="#262a32" stroke={INK} strokeWidth={5} />
          {Array.from({ length: 13 }, (_, i) => (
            <line key={i} x1={560} x2={560 + 900 * un} y1={548 + i * 8} y2={548 + i * 8} stroke="#4a5262" strokeWidth={2} />
          ))}
          {Array.from({ length: 26 }, (_, i) => {
            const x = 600 + ((i * 97) % 840);
            return x < 560 + 900 * un ? <circle key={i} cx={x} cy={556 + ((i * 37) % 80)} r={7} fill={colors.glue} opacity={0.9 * ramp(f, r - 4 + (i % 6), r + 8 + (i % 6))} /> : null;
          })}
          <g transform={`translate(520 500) rotate(${-un * 200})`}>
            <circle r={150} fill="#1c1f26" stroke={INK} strokeWidth={6} />
            {[120, 92, 64].map((q) => (
              <circle key={q} r={q} fill="none" stroke="#4a5262" strokeWidth={3} />
            ))}
            <circle r={36} fill="#3a4050" stroke={INK} strokeWidth={5} />
            <line x1={-30} x2={30} y1={0} y2={0} stroke={INK} strokeWidth={5} />
          </g>
          <g opacity={ramp(f, r, r + 10)}>
            <T x={1060} y={710} size={32} color={colors.glue}>
              RESIN, ALREADY IN THE TAPE
            </T>
          </g>
        </g>
      </Svg>
      <TagAt a={2} text="2020" size={72} />
      <Cap a={a} text="NEW MATERIAL: RESIN ALREADY IN THE FIBER" />
    </Navy>
  );
};

/** 51: two scale models. */
const Shot51: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        {[0, 1].map((i) => (
          <g key={i} opacity={ramp(f, 4 + i * 8, 14 + i * 8)}>
            <HullSide x={560 + i * 800} y={500} s={1.25} />
            <T x={560 + i * 800} y={700} size={40} color={GOLD}>
              MODEL {i + 1}
            </T>
          </g>
        ))}
      </Svg>
      <Cap a={4} text="TWO SCALE MODELS" />
    </Navy>
  );
};

const MV: DV = { m0: -330, m1: 4250, x: 520, w: 420 };
/** 52–53: both models on the depth scale: model 1 fails at 2,800 m; model 2's test stops at 2,500 m. */
const Models: React.FC<{ stage: 0 | 1 }> = ({ stage }) => {
  const f = useCurrentFrame();
  const a1 = stage === 0 ? at(52, "S68:twenty-eight") : -99;
  const m1 = stage === 0 ? interpolate(f, [4, a1 + 12], [0, 2800], C) : 2800;
  const red = stage === 0 ? ramp(f, a1 + 12, a1 + 18) : 1;
  const a2 = stage === 1 ? at(53, "S69:twenty-five") : 0;
  const stop = stage === 1 ? at(53, "S69:stopped") : 0;
  const m2 = stage === 1 ? interpolate(f, [4, a2 + 12], [0, 2500], C) : 0;
  const b = stage === 1 ? beatAt(53, 0) : 9999;
  return (
    <Navy>
      <Svg>
        <DepthColumn v={MV} id="mod" titanic={stage === 1 ? 0.3 + 0.7 * ramp(f, b, b + 12) : 0.3}>
          <HullSide x={dX(MV, 0.28)} y={dY(MV, m1) - 34} s={0.36} red={red} fill={red > 0.5 ? "#3a1a1a" : "#262a32"} />
          {red > 0.5
            ? [-18, 0, 18].map((k) => <path key={k} d={`M ${dX(MV, 0.28) + k - 6} ${dY(MV, m1) - 60} q 8 13 0 26 t 0 26`} fill="none" stroke={RED} strokeWidth={3} />)
            : null}
          <DMark v={MV} m={2800} label="MODEL 1 · 2,800 m" sub="WRINKLED, FAILED" color={RED} p={red} dy={28} />
          {stage === 1 ? (
            <>
              <HullSide x={dX(MV, 0.72)} y={dY(MV, m2) - 34} s={0.36} />
              <DMark v={MV} m={2500} label="MODEL 2 · 2,500 m" sub="TEST STOPPED" color={GOLD} p={ramp(f, a2 + 10, a2 + 18)} dy={-46} />
              <g transform={`translate(${dX(MV, 0.72)} ${dY(MV, 2500) + 40})`} opacity={ramp(f, stop - 2, stop + 6)}>
                <path d="M -15 -36 L 15 -36 L 36 -15 L 36 15 L 15 36 L -15 36 L -36 15 L -36 -15 Z" fill={colors.redBright} stroke="#fff" strokeWidth={4} />
                <text x={0} y={8} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={22} fill="#fff">
                  STOP
                </text>
              </g>
              <DMark v={MV} m={3840} label="TITANIC · 3,840 m" color={INK} p={ramp(f, b, b + 10)} dy={-40} />
            </>
          ) : null}
        </DepthColumn>
      </Svg>
      {stage === 0 ? <TagAt a={4} x={1000} y={70} text="MODEL 1: WRINKLED, FAILED AT 2,800 m" size={32} red /> : null}
      {stage === 1 ? <TagAt a={a2} x={1040} y={70} text="MODEL 2: TEST STOPPED AT 2,500 m" size={34} out={b - 4} /> : null}
      {stage === 1 ? <TagAt a={b + 2} x={1040} y={70} text="BOTH WELL SHORT OF THE TITANIC" size={34} red /> : null}
    </Navy>
  );
};

/** 54: a new method, to stop the wrinkles. */
const Shot54: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(54, "S71:new");
  const flip = ramp(f, a - 6, a + 14);
  const back = flip > 0.5;
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 480, translate: "-50% -50%", transform: `scaleX(${Math.abs(1 - 2 * flip)})` }}>
        <div style={{ width: 1000, background: back ? colors.parchment : "#2b3d5c", color: back ? colors.ink : colors.white, border: `3px solid ${OUT}`, boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "60px 40px", boxSizing: "border-box", textAlign: "center" }}>
          <div style={{ ...serif, fontSize: 110, lineHeight: 1.05 }}>{back ? "A NEW METHOD" : "THE OLD METHOD"}</div>
          <div style={{ ...mono, fontSize: 36, letterSpacing: 5, marginTop: 14, color: back ? "#5a4a30" : "#c8d2e4", opacity: back ? ramp(f, at(54, "S71:stop") - 4, at(54, "S71:stop") + 6) : 1 }}>{back ? "TO STOP THE WRINKLES" : "WRINKLES"}</div>
        </div>
      </div>
    </Navy>
  );
};

/** 55: five layers, each cured separately, then glued to the next. */
const Shot55: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(55);
  const step = (L - 14) / 5;
  const layers = Array.from({ length: 5 }, (_, i) => {
    const t0 = 4 + i * step;
    if (f < t0) return undefined;
    return { slide: 3.2 * (1 - ramp(f, t0, t0 + step * 0.45)), glow: interpolate(f, [t0 + step * 0.45, t0 + step * 0.65, t0 + step * 0.95], [0, 1, 0], C) };
  });
  const glue = Array.from({ length: 4 }, (_, i) => ramp(f, 4 + (i + 1) * step - 4, 4 + (i + 1) * step + 2));
  const n = layers.filter(Boolean).length;
  const cam = orbit([0.2, 0, 0], 8.4, 1.5, 0.95, 0.8, L, f, 34);
  return (
    <FadeIn n={8}>
      <Studio camera={cam}>
        <LayeredCylinder layers={layers} glue={glue} />
      </Studio>
      <Cap a={4} text="5 LAYERS · CURED ONE AT A TIME · GLUED TOGETHER" />
      <TagAt a={4} x={80} y={170} text={`LAYER ${Math.max(1, n)} OF 5`} color={INK} size={40} />
    </FadeIn>
  );
};

/** 57: the new method was never tried on a scale model. */
const Shot57: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(57, "S74:never");
  return (
    <Navy>
      <Svg>
        <g opacity={ramp(f, 2, 12)} fill="none" stroke="#9fb0c8" strokeWidth={5} strokeDasharray="14 12">
          <rect x={720} y={380} width={480} height={280} />
          <path d="M 720 396 A 130 130 0 0 0 720 644 M 1200 396 A 130 130 0 0 1 1200 644" />
        </g>
        <T x={960} y={340} size={34} opacity={0.85}>
          SCALE MODEL · NEW METHOD
        </T>
      </Svg>
      <Stamp text="NEVER BUILT" at={a} x={960} y={520} size={90} rot={-6} color={colors.redBright} />
      <Cap a={4} text="NEW METHOD ON A SCALE MODEL: NEVER TRIED" />
    </Navy>
  );
};

/** 58: the first and only hull built that way was the one that carried people. */
const Shot58: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(58);
  const cam = orbit([0, 0, 0], 9.8, 1.7, 0.9, 0.5, L, f, 34);
  return (
    <FadeIn n={8}>
      <Studio camera={cam}>
        <Hull ringOff={1.3 * (1 - ramp(f, 8, 40))} domeOff={6 * (1 - ramp(f, 30, 74))} />
      </Studio>
      <Cap a={at(58, "S75:first")} text="THE FIRST AND ONLY ONE" sub={f > at(58, "S75:carried") ? "THE HULL THAT CARRIED PEOPLE" : undefined} size={48} />
    </FadeIn>
  );
};

const TV: DV = { m0: -330, m1: 4900, x: 420, w: 340, y0: 180, y1: 910 };
const BX = 900;
/** 59–60: pressure-tested once, to 4,200 m: about 10% deeper than the wreck. Never pushed to failure. */
const Test: React.FC<{ stage: 0 | 1 }> = ({ stage }) => {
  const f = useCurrentFrame();
  const a = stage === 0 ? at(59, "S76:forty-two") : -99;
  const b = stage === 0 ? beatAt(59, 0) : -99;
  const m = stage === 0 ? interpolate(f, [10, a + 14], [0, 4200], C) : 4200;
  const q = stage === 1 ? ramp(f, 4, 20) : 0;
  const y0 = dY(TV, 0);
  const yT = dY(TV, 3840);
  const y42 = dY(TV, 4200);
  return (
    <Navy>
      <Svg>
        <DepthColumn v={TV} id="tst" />
        {/* the test, as a bar on the same scale */}
        <T x={BX + 60} y={y0 - 26} size={28}>
          PRESSURE TEST
        </T>
        <rect x={BX} y={y0} width={120} height={dY(TV, 4900) - y0} fill="#0c1530" stroke={INK} strokeWidth={4} />
        <rect x={BX + 5} y={y0 + 4} width={110} height={Math.max(0, dY(TV, m) - y0 - 4)} fill="#2f77a6" />
        <line x1={dX(TV, 1)} x2={BX + 420} y1={yT} y2={yT} stroke={INK} strokeWidth={4} strokeDasharray="12 8" opacity={0.9} />
        <T x={BX + 150} y={yT - 14} size={30} anchor="start">
          TITANIC · 3,840 m
        </T>
        <g opacity={ramp(f, a + 10, a + 18)}>
          <line x1={BX - 16} x2={BX + 420} y1={y42} y2={y42} stroke={GOLD} strokeWidth={5} />
          <T x={BX + 150} y={y42 + 38} size={34} anchor="start" color={GOLD}>
            TESTED TO 4,200 m
          </T>
        </g>
        <g opacity={ramp(f, b, b + 10)} stroke={RED} strokeWidth={6} fill="none">
          <path d={`M ${BX + 560} ${yT} L ${BX + 590} ${yT} L ${BX + 590} ${y42} L ${BX + 560} ${y42}`} />
        </g>
        <g opacity={ramp(f, b + 4, b + 14)}>
          <T x={BX + 612} y={(yT + y42) / 2 + 12} size={40} anchor="start" color={RED}>
            ≈ 10% DEEPER
          </T>
        </g>
        {stage === 1 ? (
          <g opacity={q}>
            <rect x={BX + 5} y={y42 + 4} width={110} height={dY(TV, 4900) - y42 - 8} fill="none" stroke={RED} strokeWidth={4} strokeDasharray="10 8" />
            <text x={BX + 60} y={y42 + 78} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={80} fill={RED}>
              ?
            </text>
          </g>
        ) : null}
      </Svg>
      {stage === 0 ? <TagAt a={4} x={840} y={40} text="2021 · PRESSURE-TESTED ONCE · TO 4,200 m" size={32} out={b - 4} /> : null}
      {stage === 0 ? <TagAt a={b + 2} x={840} y={40} text="ABOUT 10% DEEPER THAN THE WRECK" size={38} /> : null}
      {stage === 1 ? <TagAt a={2} x={840} y={40} text="WHERE WOULD IT FAIL? NEVER TESTED" size={38} red /> : null}
    </Navy>
  );
};

/** 61: nobody worked out how many dives it could take. */
const Shot61: React.FC = () => {
  const f = useCurrentFrame();
  const sw = Math.sin(f / 9) * 22;
  return (
    <Navy>
      <Svg>
        <path d="M 600 720 A 360 360 0 0 1 1320 720" fill="#0c1530" stroke={INK} strokeWidth={8} />
        <line x1={600} x2={1320} y1={720} y2={720} stroke={INK} strokeWidth={8} />
        <g transform={`rotate(${-20 + sw} 960 720)`}>
          <line x1={960} y1={720} x2={960} y2={420} stroke={GOLD} strokeWidth={12} strokeLinecap="round" />
        </g>
        <circle cx={960} cy={720} r={22} fill={GOLD} stroke={OUT} strokeWidth={4} />
        <text x={960} y={620} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={150} fill={RED} opacity={ramp(f, 8, 18)}>
          ?
        </text>
        <T x={960} y={790} size={32} opacity={0.85}>
          DIVES THE HULL CAN TAKE
        </T>
      </Svg>
      <Cap a={4} text="HOW MANY DIVES? NEVER WORKED OUT" />
    </Navy>
  );
};

/** 62: remember that design goal? The pinned tag comes back from the corner. */
const Shot62: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(62, "S81");
  return (
    <Navy>
      <Pinned t={1 - ramp(f, 6, 30)} />
      <Cap a={a} text="DESIGN GOAL: 2.25" y={760} size={52} />
    </Navy>
  );
};

/** The two bars: the goal, and what was demonstrated. */
const Bars: React.FC<{ f: number; a: number }> = ({ f, a }) => {
  const g = ramp(f, 2, 14);
  const d = ramp(f, a, a + 12);
  const W = 500; // px per 1.0
  return (
    <>
      <Svg>
        <T x={316} y={330} size={36} anchor="start">
          DESIGN GOAL
        </T>
        <rect x={300} y={350} width={2.25 * W * g} height={90} fill={OK} stroke={OUT} strokeWidth={4} />
        <text x={300 + 2.25 * W * g + 24} y={418} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={72} fill={OK} opacity={g}>
          2.25
        </text>
        <g opacity={ramp(f, a - 6, a)}>
          <T x={316} y={560} size={36} anchor="start">
            DEMONSTRATED
          </T>
          <rect x={300} y={580} width={1.094 * W * d} height={90} fill={RED} stroke={OUT} strokeWidth={4} />
          <text x={300 + 1.094 * W * d + 24} y={648} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={72} fill={RED}>
            ABOUT 1.1
          </text>
          <T x={316} y={720} size={32} anchor="start" opacity={0.9}>
            TESTED 4,200 m · NEEDED 3,840 m
          </T>
        </g>
        <line x1={300} x2={300} y1={300} y2={740} stroke={INK} strokeWidth={5} />
      </Svg>
      <Cap a={2} text="SAFETY FACTOR" />
    </>
  );
};

/** 63: what they had demonstrated was about 1.1. */
const Shot63: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Bars f={f} a={at(63, "S82:about")} />
    </Navy>
  );
};

/** 64: the bars hold while "one point one" finishes, then like and subscribe, then the comment card (remind.mp3 and comment.mp3 are placed by TitanVideo). */
const Shot64: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + shotByNumber(64).from - REMIND_FROM;
  const d = shotLen(64);
  const hold = 20;
  const cm = COMMENT_MID_FROM - shotByNumber(64).from;
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: 1 - ramp(f, hold - 6, hold) }}>
        <Bars f={999} a={0} />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: ramp(f, hold - 2, hold + 6) * (1 - ramp(f, cm - 12, cm - 4)) }}>
        <LikeSubscribe g={g} clicks={remindClicks()} title="LIKING THIS VIDEO?" />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: ramp(f, cm - 6, cm) * interpolate(f, [d - 10, d], [1, 0], C) }}>
        <CommentCard g={f - cm} />
      </AbsoluteFill>
    </Navy>
  );
};

// =====================================================================
// Passengers, renamed
// =====================================================================

/** A ticket. */
const Ticket: React.FC<{ x: number; y: number; p?: number }> = ({ x, y, p = 1 }) => (
  <g transform={`translate(${x} ${y}) rotate(-8)`} opacity={p}>
    <rect x={-110} y={-56} width={220} height={112} rx={10} fill={colors.parchment} stroke={OUT} strokeWidth={5} />
    <line x1={50} x2={50} y1={-56} y2={56} stroke={OUT} strokeWidth={3} strokeDasharray="8 8" />
    <text x={-28} y={12} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={32} fill={colors.ink}>
      TICKET
    </text>
    <text x={80} y={12} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34} fill={colors.redBright}>
      $
    </text>
  </g>
);

/** 65: U.S. law: one paying passenger makes it a small passenger vessel. */
const Shot65: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(65, "S84:submersible");
  const b = at(65, "S84:one");
  const c = at(65, "S84:small");
  return (
    <Navy>
      <Svg>
        <SubSil x={360} y={500} s={1.6} p={ramp(f, at(65, "S84") - 2, at(65, "S84") + 8)} />
        <text x={600} y={530} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={110} fill={INK} opacity={ramp(f, b - 4, b + 4)}>
          +
        </text>
        <Ticket x={800} y={500} p={ramp(f, b - 2, b + 8)} />
        <text x={1010} y={530} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={110} fill={INK} opacity={ramp(f, c - 6, c + 2)}>
          =
        </text>
        <g opacity={ramp(f, c - 2, c + 8)}>
          <rect x={1090} y={400} width={720} height={200} rx={14} fill="#121a33" stroke={GOLD} strokeWidth={6} />
          <T x={1450} y={486} size={50} color={GOLD}>
            SMALL PASSENGER
          </T>
          <T x={1450} y={552} size={50} color={GOLD}>
            VESSEL
          </T>
        </g>
      </Svg>
      <Cap a={a} text="U.S. LAW: ONE PAYING PASSENGER = A PASSENGER VESSEL" size={38} />
      <Hdr text="THE PAPERWORK" until={at(65, "S84") - 2} />
    </Navy>
  );
};

/** A generic clipboard. */
const Clipboard: React.FC<{ x: number; y: number; p?: number; f: number }> = ({ x, y, p = 1, f }) => (
  <g transform={`translate(${x} ${y})`} opacity={p}>
    <rect x={-190} y={-250} width={380} height={500} rx={14} fill="#8a6a3c" stroke={OUT} strokeWidth={6} />
    <rect x={-160} y={-210} width={320} height={430} fill={colors.parchment} stroke={OUT} strokeWidth={3} />
    <rect x={-70} y={-276} width={140} height={56} rx={10} fill="#9aa3ad" stroke={OUT} strokeWidth={5} />
    <text x={0} y={-160} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={colors.ink} letterSpacing={3}>
      INSPECTION
    </text>
    {[0, 1, 2, 3].map((i) => (
      <g key={i} transform={`translate(-120 ${-90 + i * 74})`}>
        <rect x={0} y={-20} width={40} height={40} fill="none" stroke={colors.ink} strokeWidth={4} />
        <path d="M 6 0 L 16 12 L 36 -14" fill="none" stroke="#1f7a43" strokeWidth={7} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, 14 + i * 8, 24 + i * 8)} />
        <rect x={62} y={-7} width={170 - i * 16} height={13} fill="rgba(26,26,26,0.28)" />
      </g>
    ))}
  </g>
);

/** 66: that means Coast Guard inspection and rules. */
const Shot66: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(66, "S85:rules");
  return (
    <Navy>
      <Svg>
        <Clipboard x={640} y={520} p={ramp(f, 2, 12)} f={f} />
      </Svg>
      <Cover x={1300} y={520} top="U.S. COAST GUARD" title={"RULES FOR\nSMALL\nPASSENGER\nVESSELS"} p={ramp(f, a - 8, a + 4)} rot={3} />
      <Cap a={4} text="COAST GUARD INSPECTION AND RULES" />
    </Navy>
  );
};

/** 67–68: not registered, not documented, not inspected. */
const Reg: React.FC<{ stage: 0 | 1 }> = ({ stage }) => {
  const f = useCurrentFrame();
  const rows: [string, number][] = [
    ["REGISTERED IN A STATE", stage === 0 ? at(67, "S86:wasn't") : -99],
    ["DOCUMENTED BY THE COAST GUARD", stage === 0 ? 9999 : at(68, "S87:wasn't")],
    ["INSPECTED BY ANY COUNTRY", stage === 0 ? 9999 : at(68, "S87:wasn't#2")],
  ];
  return (
    <Navy>
      <Svg>
        <T x={300} y={300} size={34} anchor="start" color={GOLD}>
          SUBMERSIBLE TITAN
        </T>
        <line x1={300} x2={1620} y1={324} y2={324} stroke={INK} strokeWidth={4} opacity={0.6} />
        {rows.map(([t, a], i) => (
          <Row key={i} x={330} y={420 + i * 130} text={t} kind="none" size={46} value="NO" valueP={ramp(f, a, a + 6)} />
        ))}
      </Svg>
      {stage === 0 ? <Cap a={4} text="REGISTERED IN A STATE: NO" /> : <Cap a={4} text="DOCUMENTED: NO · INSPECTED BY ANY COUNTRY: NO" size={40} />}
    </Navy>
  );
};

/** 69: on the website it became an "experimental submersible"; there is no such category. */
const Shot69: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(69, "S88:experimental");
  const b = beatAt(69, 0);
  const txt = "experimental submersible";
  const n = Math.round(interpolate(f, [a - 4, a + 22], [0, txt.length], C));
  const sw = ramp(f, b - 6, b + 6);
  const cats = ["PASSENGER VESSEL", "CARGO VESSEL", "RESEARCH VESSEL", "FISHING VESSEL"];
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: 1 - sw }}>
        <div style={{ position: "absolute", left: 960, top: 500, width: 1200, height: 560, translate: "-50% -50%", background: "#f4f5f7", border: `4px solid ${OUT}`, boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", overflow: "hidden" }}>
          <div style={{ height: 60, background: "#c9ced6", borderBottom: `3px solid ${OUT}`, display: "flex", alignItems: "center", gap: 12, paddingLeft: 20 }}>
            {[0, 1, 2].map((i) => (
              <div key={i} style={{ width: 20, height: 20, borderRadius: 10, background: "#8d95a1" }} />
            ))}
            <div style={{ marginLeft: 20, flex: 1, marginRight: 24, height: 32, background: "#fff", border: "2px solid #8d95a1", borderRadius: 16 }} />
          </div>
          <div style={{ padding: "50px 70px", color: colors.ink }}>
            <div style={{ ...mono, fontSize: 28, letterSpacing: 5, color: "#5a6475" }}>OCEANGATE · TITAN</div>
            <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 86, marginTop: 26, minHeight: 110 }}>
              <span style={{ background: "rgba(242,194,48,0.6)" }}>{txt.slice(0, n)}</span>
              <span style={{ opacity: Math.floor(f / 8) % 2 ? 1 : 0, color: colors.redBright }}>|</span>
            </div>
            {[0, 1, 2].map((i) => (
              <div key={i} style={{ height: 16, margin: "24px 0", background: "rgba(26,26,26,0.16)", width: `${80 - i * 14}%` }} />
            ))}
          </div>
        </div>
      </AbsoluteFill>
      <Svg opacity={sw}>
        <rect x={500} y={230} width={620} height={610} rx={10} fill="#3a4152" stroke={INK} strokeWidth={6} />
        {cats.map((c, i) => (
          <g key={c}>
            <rect x={530} y={256 + i * 116} width={560} height={98} rx={6} fill="#4a5570" stroke={OUT} strokeWidth={4} />
            <rect x={640} y={280 + i * 116} width={340} height={46} fill={colors.parchment} stroke={OUT} strokeWidth={3} />
            <text x={810} y={312 + i * 116} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={24} fill={colors.ink} letterSpacing={2}>
              {c}
            </text>
          </g>
        ))}
        <rect x={530} y={256 + 4 * 116} width={560} height={98} rx={6} fill="none" stroke={RED} strokeWidth={5} strokeDasharray="14 10" />
        <text x={810} y={316 + 4 * 116} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={RED} letterSpacing={2}>
          EXPERIMENTAL ?
        </text>
        <T x={1180} y={316 + 4 * 116} size={40} anchor="start" color={RED}>
          ← NO SUCH DRAWER
        </T>
      </Svg>
      <Cap a={a} out={b - 6} text="“EXPERIMENTAL SUBMERSIBLE”" />
      <Cap a={b + 2} text="NO SUCH CATEGORY" red />
    </Navy>
  );
};

/** 70: neither rule book has an "experimental" stamp for vessels that carry passengers. */
const Shot70: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(70, "S90:coast");
  const b = at(70, "S90:classification");
  const e = at(70, "S90:experimental");
  const fade = ramp(f, e + 14, e + 44);
  return (
    <Navy>
      <Cover x={440} y={540} w={380} h={500} top="U.S. COAST GUARD" title={"RULES FOR\nPASSENGER\nVESSELS"} p={ramp(f, a - 6, a + 6)} rot={-3} />
      <Cover x={1480} y={540} w={380} h={500} top="CLASSIFICATION SOCIETY" title={"RULES FOR\nSUBMERSIBLES"} p={ramp(f, b - 6, b + 6)} rot={3} color="#3d2f4f" />
      <div style={{ position: "absolute", left: 960, top: 520, translate: "-50% -50%", rotate: "-7deg", opacity: ramp(f, e - 4, e + 4), border: `10px ${fade > 0.5 ? "dashed" : "solid"} ${fade > 0.5 ? "#7d8aa5" : colors.redBright}`, color: fade > 0.5 ? "#7d8aa5" : colors.redBright, ...mono, fontSize: 72, letterSpacing: 6, padding: "14px 30px", whiteSpace: "nowrap", filter: `opacity(${1 - 0.45 * fade})` }}>EXPERIMENTAL</div>
      <Cap a={4} text="NO “EXPERIMENTAL” STAMP FOR VESSELS WITH PASSENGERS" size={38} />
    </Navy>
  );
};

/** 71: the paying guests weren't called passengers: they were "mission specialists". */
const Shot71: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(71, "S91:passengers");
  const b = beatAt(71, 0);
  const drop = ramp(f, b + 6, b + 18);
  return (
    <Navy>
      <Svg>
        <Seats x={960} y={700} s={1.15} gap={190} p={ramp(f, 2, 12)} />
      </Svg>
      <div style={{ position: "absolute", left: 960, top: 300, translate: "-50% -50%", ...mono, fontSize: 84, letterSpacing: 8, color: INK, opacity: (1 - 0.6 * drop) * ramp(f, 4, 12), whiteSpace: "nowrap" }}>
        PASSENGERS
        <div style={{ position: "absolute", left: -14, top: "50%", height: 10, width: `calc(${ramp(f, a - 4, a + 10) * 100}% + 28px)`, background: colors.redBright, rotate: "-2deg" }} />
      </div>
      <div style={{ position: "absolute", left: 960, top: 420 - (1 - drop) * 120, translate: "-50% -50%", rotate: "-3deg", opacity: Math.min(1, drop * 2), background: colors.gold, color: colors.ink, border: `4px solid ${OUT}`, boxShadow: "8px 10px 0 rgba(0,0,0,0.45)", padding: "8px 34px", ...mono, fontSize: 72, letterSpacing: 5, whiteSpace: "nowrap" }}>“MISSION SPECIALISTS”</div>
      <Cap a={a} text="NOT “PASSENGERS”" y={150} out={b} />
    </Navy>
  );
};

/** 72: tasks like cleaning the sub and charging batteries. */
const Shot72: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(72, "S93:cleaning");
  const b = at(72, "S93:charging");
  return (
    <Navy>
      <Svg>
        <T x={520} y={330} size={36} anchor="start" color={GOLD}>
          “MISSION SPECIALIST” TASKS
        </T>
        <line x1={520} x2={1400} y1={354} y2={354} stroke={INK} strokeWidth={4} opacity={0.6} />
        <Row x={550} y={460} text="CLEAN THE SUB" kind="check" p={ramp(f, a - 4, a + 6)} mark={ramp(f, a + 4, a + 14)} size={52} />
        <Row x={550} y={600} text="CHARGE THE BATTERIES" kind="check" p={ramp(f, b - 4, b + 6)} mark={ramp(f, b + 4, b + 14)} size={52} />
        <g opacity={ramp(f, b - 2, b + 8)} transform="translate(1420 600)" stroke={INK} strokeWidth={6} fill="#121a33">
          <rect x={-70} y={-36} width={140} height={72} rx={8} />
          <rect x={70} y={-14} width={14} height={28} />
          <rect x={-58} y={-24} width={84 * ramp(f, b, b + 40)} height={48} fill={OK} stroke="none" />
        </g>
      </Svg>
      <Cap a={4} text="TASKS: CLEANING · CHARGING BATTERIES" />
    </Navy>
  );
};

/** 73: one of the company's own technicians, years earlier. */
const Shot73: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(73, "S94:you");
  const t = at(73, "S94:technicians");
  return (
    <Navy>
      <Badge x={330} y={250} s={0.72} title={"OPERATIONS\nTECHNICIAN"} p={ramp(f, t - 6, t + 6)} />
      <QDoc
        title="To the CEO"
        sub="YEARS EARLIER"
        quote="“you can’t just change the title of a person when you’re receiving compensation”"
        source={`A FORMER OPERATIONS TECHNICIAN · QUOTED IN ${SRC}`}
        p={ramp(f, a - 14, a - 2)}
        hi={ramp(f, a, at(73, "S94:compensation") + 14)}
        size={56}
        x={1040}
        y={560}
        w={1240}
        before={0}
        after={1}
        rot={0.6}
      />
    </Navy>
  );
};

/** The NTSB report as a plain cover: type only, no seal. */
export const NtsbCover: React.FC<{ x: number; y: number; p?: number; rot?: number; s?: number }> = ({ x, y, p = 1, rot = -2, s = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", scale: String(s) }}>
    <Cover x={0} y={0} w={460} h={600} top="NTSB · MIR-25-36" title={"Hull Failure\nand Implosion\nof Submersible\nTitan"} sub={"MARINE\nINVESTIGATION REPORT"} p={p} rot={rot} color="#1f3550" />
  </div>
);

/** 74: the NTSB was less polite. */
const Shot74: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <NtsbCover x={960} y={560} p={ramp(f, 0, 10)} s={1.15} />
      <Cap a={4} text="THE NTSB WAS LESS POLITE" y={40} />
    </Navy>
  );
};

/** 75: the report's own words. */
const Shot75: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(75, "S96:intent");
  return (
    <Navy>
      <QDoc title="Hull Failure and Implosion of Submersible Titan" sub={SRC} quote="“OceanGate’s intent to avoid safety oversight by assigning tasks to those paying to ride”" p={ramp(f, 0, 10)} hi={ramp(f, a - 10, at(75, "S96:ride") + 10)} size={58} y={480} before={1} after={1} w={1280} />
    </Navy>
  );
};

/** 76–77: the dusty rule book: passenger-submersible guidance from 1993. */
const RuleBook: React.FC<{ stage: 0 | 1 }> = ({ stage }) => {
  const f = useCurrentFrame();
  const slide = stage === 0 ? ramp(f, 2, 18) : 1;
  const yr = stage === 1 ? at(77, "S98:1993") : 9999;
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960 - (1 - slide) * 1400, top: 540, translate: "-50% -50%" }}>
        <Cover x={0} y={0} w={520} h={680} top="U.S. COAST GUARD · NVIC 05-93" title={"GUIDANCE FOR\nPASSENGER\nSUBMERSIBLES"} rot={-2 + (1 - slide) * -8} color="#4a4636" year="1993" yearP={ramp(f, yr - 4, yr + 6)} dust={1} />
      </div>
      {stage === 0 ? <Cap a={4} text="TO BE FAIR, THE RULE BOOK HELPED" y={40} /> : <Cap a={4} text="PASSENGER SUBMERSIBLE GUIDANCE · 1993" y={40} />}
    </Navy>
  );
};

/** 78: the law changed that same year; the guidance was never updated. */
const Shot78: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(78, "S99:congress");
  const b = at(78, "S99:never");
  const X0 = 260;
  const X1 = 1700;
  const line = ramp(f, a + 16, b + 16);
  return (
    <Navy>
      <Svg>
        <line x1={X0} x2={X0 + (X1 - X0) * (0.06 + 0.94 * line)} y1={560} y2={560} stroke={INK} strokeWidth={6} strokeLinecap="round" />
        <g opacity={ramp(f, 2, 10)}>
          <circle cx={X0} cy={560} r={16} fill={GOLD} stroke={OUT} strokeWidth={4} />
          <T x={X0} y={470} size={34} color={GOLD} anchor="start">
            1993 · GUIDANCE
          </T>
          <T x={X0} y={510} size={26} anchor="start" opacity={0.8}>
            NVIC 05-93
          </T>
        </g>
        <g opacity={ramp(f, a, a + 10)}>
          <circle cx={X0 + 70} cy={560} r={16} fill={RED} stroke={OUT} strokeWidth={4} />
          <T x={X0 + 70} y={680} size={34} color={RED} anchor="start">
            DECEMBER 1993 · LAW CHANGES
          </T>
        </g>
        {[2000, 2010, 2020].map((y) => {
          const x = X0 + ((y - 1993) / 30) * (X1 - X0);
          return (
            <g key={y} opacity={line > (y - 1993) / 30 ? 0.8 : 0}>
              <line x1={x} x2={x} y1={546} y2={574} stroke={INK} strokeWidth={4} />
              <T x={x} y={610} size={26}>
                {y}
              </T>
            </g>
          );
        })}
        <g opacity={ramp(f, b + 10, b + 20)}>
          <circle cx={X1} cy={560} r={16} fill={INK} stroke={OUT} strokeWidth={4} />
          <T x={X1} y={510} size={34}>
            2023
          </T>
        </g>
        <g opacity={ramp(f, b, b + 12)}>
          <T x={(X0 + X1) / 2 + 100} y={520} size={30} opacity={0.85}>
            NO UPDATE
          </T>
        </g>
      </Svg>
      <Cap a={a} text="LAW CHANGED THAT YEAR · GUIDANCE NEVER UPDATED" size={40} />
    </Navy>
  );
};

export const CHC: Record<number, React.FC> = {
  50: Shot50,
  51: Shot51,
  52: () => <Models stage={0} />,
  53: () => <Models stage={1} />,
  54: Shot54,
  55: Shot55,
  56: () => (
    <Navy>
      <Big text="THE KEY FACT" />
    </Navy>
  ),
  57: Shot57,
  58: Shot58,
  59: () => <Test stage={0} />,
  60: () => <Test stage={1} />,
  61: Shot61,
  62: Shot62,
  63: Shot63,
  64: Shot64,
  65: Shot65,
  66: Shot66,
  67: () => <Reg stage={0} />,
  68: () => <Reg stage={1} />,
  69: Shot69,
  70: Shot70,
  71: Shot71,
  72: Shot72,
  73: Shot73,
  74: Shot74,
  75: Shot75,
  76: () => <RuleBook stage={0} />,
  77: () => <RuleBook stage={1} />,
  78: Shot78,
};
