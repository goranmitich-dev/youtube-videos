import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Stamp } from "../../aiteam/ui";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { Bubble, Caption, Doc, Gauge, Mark, Navy, NumberBox, Plot, SriBox, Term } from "../parts";
import { REMIND_FROM, remindClicks } from "../remind";
import { shotByNumber } from "../data";
import { colors, fonts } from "../theme";
import { Ariane5, camAt, flight, FlyingA5, KourouScene, Puffs, trailPuffs, V3 } from "../three/Kourou";
import { ChapterOpen } from "./kit";
import { at, beatAt, ramp, shotLen, TopTag } from "./common";

const OUT = "#0c0f18";

/** 31: chapter card. */
const Shot31: React.FC = () => <ChapterOpen title="THE NUMBER" sub="THAT DIDN'T FIT" until={9999} />;

const BIG = ["3,141,592,653,589.79", "0.000000000271828", "6,022,140,760,000,000,000,000", "299,792,458.0"];

/** 32: the 64-bit box holds almost anything. */
const Shot32: React.FC = () => {
  const f = useCurrentFrame();
  const v = BIG[Math.min(BIG.length - 1, Math.floor(Math.max(0, f - 14) / 26))];
  return (
    <Navy>
      <TopTag from={4} size={46}>
        64-BIT FLOATING POINT
      </TopTag>
      <NumberBox x={960} y={520} w={1500} h={170} label="" value={f >= 14 ? v : ""} p={ramp(f, 0, 12)} size={70} />
    </Navy>
  );
};

/** The two boxes side by side: 64-bit up top, 16-bit below. */
const TwoSizes: React.FC<{ small: number; lid?: number; value?: string; overflow?: number }> = ({ small, lid = 0, value = "", overflow = 0 }) => (
  <>
    <NumberBox x={960} y={300} w={1500} h={110} label="64-BIT" value="299,792,458.0" size={50} />
    {small > 0 ? (
      <div style={{ position: "absolute", left: 0, top: interpolate(small, [0, 1], [-300, 0]), width: 1920, height: 1080 }}>
        <NumberBox x={960} y={640} w={330} h={170} label="16-BIT" value={value} overflow={overflow} lid={lid > 0.5 ? "MAX 32,767" : undefined} size={76} />
      </div>
    ) : null}
  </>
);

/** 33: the 16-bit box drops in; its lid reads the maximum. */
const Shot33: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(33, 0);
  const n = at(33, "S45:thirtytwo");
  return (
    <Navy>
      <TopTag from={4} size={46}>
        16-BIT SIGNED INTEGER
      </TopTag>
      <TwoSizes small={ramp(f, 4, 18)} lid={ramp(f, b, b + 2)} value={f >= n ? "32767" : ""} />
    </Navy>
  );
};

/** 34: a bigger value bulges the box; an error pops. */
const Shot34: React.FC = () => {
  const f = useCurrentFrame();
  const err = at(34, "S46:error");
  const v = Math.round(32767 + ramp(f, 16, 60, 0, 1) * 17233);
  const ov = ramp(f, 40, 60);
  return (
    <Navy>
      <TwoSizes small={1} lid={1} value={String(v)} overflow={ov} />
      <Bubble x={1320} y={560} p={ramp(f, err - 4, err + 6)} size={60} tail="left">
        <span style={{ color: colors.redBright }}>ERROR!</span>
      </Bubble>
    </Navy>
  );
};

/** 35: Operand Error in red monospace. */
const Shot35: React.FC = () => (
  <Navy>
    <Term lines={[{ text: "!! OPERAND ERROR", at: 4, color: colors.termRed }]} y={500} w={1100} size={80} perChar={0.8} title="inertial reference · error" />
  </Navy>
);

/** 36: conversion lines (pseudo-code); then big boxes squeezed into small ones. */
const Shot36: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(36, 0);
  const out = ramp(f, b - 8, b + 4);
  const lines = [
    { text: "-- pseudo-code, not the real source", at: 4, color: "#8d97ab" },
    { text: "a16 := to_int16(a64)", at: 20 },
    { text: "b16 := to_int16(b64)", at: 38 },
    { text: "c16 := to_int16(c64)", at: 56 },
    { text: "...", at: 74 },
  ];
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: 1 - out }}>
        <Term lines={lines} y={500} w={1200} size={50} perChar={0.7} title="SRI software" />
        <TopTag from={4} size={46}>
          CONVERT 64 → 16
        </TopTag>
      </AbsoluteFill>
      {f >= b - 8 ? (
        <AbsoluteFill style={{ opacity: out }}>
          {[0, 1, 2].map((i) => {
            const p = ramp(f, b + i * 10, b + 20 + i * 10);
            return (
              <React.Fragment key={i}>
                <div style={{ position: "absolute", left: 360 + i * 600, top: 330, translate: "-50% -50%", width: 380 - 220 * p, height: 90, background: "rgba(10,14,26,0.9)", border: `7px solid ${colors.gold}` }} />
                <div style={{ position: "absolute", left: 360 + i * 600, top: 330 + 260 * p, translate: "-50% -50%", width: 380 - 220 * p, height: 90, background: "rgba(10,14,26,0.9)", border: `7px solid ${p > 0.9 ? colors.alert : colors.gold}`, opacity: p > 0 ? 1 : 0 }} />
                <div style={{ position: "absolute", left: 360 + i * 600, top: 620, translate: "-50% -50%", width: 160, height: 90, border: "7px dashed #cfd6e4" }} />
              </React.Fragment>
            );
          })}
        </AbsoluteFill>
      ) : null}
    </Navy>
  );
};

/** Seven variable cards: 4 protected, 3 not. */
const VarRow: React.FC<{ guard?: number; bare?: number; q?: number; f: number; names?: number }> = ({ guard = 0, bare = 0, q = 0, f, names = 0 }) => {
  const isBare = (i: number) => i >= 4;
  return (
    <>
      {Array.from({ length: 7 }, (_, i) => {
        const x = 260 + i * 233;
        const g = isBare(i) ? 0 : guard;
        const red = isBare(i) ? bare * (0.6 + 0.4 * Math.sin(f / 4)) : 0;
        const name = i === 4 ? names : 0;
        return (
          <div key={i} style={{ position: "absolute", left: x, top: 540, translate: "-50% -50%" }}>
            <div style={{ width: 180, height: 220, background: "#1b2236", border: `7px solid ${red > 0 ? colors.alert : g > 0.5 ? colors.ok : "#cfd6e4"}`, boxShadow: `10px 12px 0 rgba(0,0,0,0.45)${red > 0 ? `, 0 0 ${30 * red}px ${colors.alert}` : ""}${g > 0 ? `, 0 0 0 ${12 * g}px rgba(60,207,110,0.45)` : ""}`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: name > 0.5 ? 70 : 44, color: colors.white, rotate: `y ${180 * Math.min(1, name * 2) * (name < 0.5 ? 1 : 0)}deg` }}>
              {name > 0.5 ? "BH" : `V${i + 1}`}
            </div>
            {!isBare(i) && guard > 0 ? <Mark x={90} y={-60} kind="check" p={guard} size={90} /> : null}
          </div>
        );
      })}
      {q > 0 ? (
        <div style={{ position: "absolute", left: 260 + 5 * 233, top: 280, translate: "-50% -50%", fontFamily: fonts.serif, fontWeight: 700, fontSize: 220, color: colors.gold, opacity: q, scale: String(0.7 + 0.3 * q) }}>?</div>
      ) : null}
    </>
  );
};

/** 37: seven variables at risk. */
const Shot37: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <TopTag from={4} size={46}>
        7 VARIABLES AT RISK
      </TopTag>
      <AbsoluteFill style={{ opacity: ramp(f, 4, 16) }}>
        <VarRow f={f} />
      </AbsoluteFill>
    </Navy>
  );
};

/** 38: four protected; three not. */
const Shot38: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(38, 0);
  return (
    <Navy>
      <TopTag from={4} size={46} color={colors.ok}>
        4 PROTECTED
      </TopTag>
      {f >= b - 4 ? (
        <TopTag from={b} size={46} color={colors.alert} top={190}>
          3 NOT
        </TopTag>
      ) : null}
      <VarRow f={f} guard={ramp(f, at(38, "S51:protection") - 6, at(38, "S51:protection") + 8)} bare={ramp(f, b, b + 6)} />
    </Navy>
  );
};

/** 39: why not? two reasons. */
const Shot39: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(39, 0);
  return (
    <Navy>
      <VarRow f={f} guard={1} bare={1} q={ramp(f, 2, 10)} />
      {f >= b - 2 ? (
        <>
          {[0, 1].map((i) => (
            <div key={i} style={{ position: "absolute", left: 760 + i * 400, top: 880, translate: "-50% -50%", width: 300, height: 90, border: "6px dashed #cfd6e4", fontFamily: fonts.mono, fontWeight: 600, fontSize: 48, color: colors.white, display: "flex", alignItems: "center", justifyContent: "center", opacity: ramp(f, b + i * 5, b + 8 + i * 5) }}>
              {i + 1}
            </div>
          ))}
        </>
      ) : null}
      <TopTag from={2} size={46}>
        WHY NOT?
      </TopTag>
    </Navy>
  );
};

/** 40: reason 1: the 80% workload limit. */
const Shot40: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(40, 0);
  const checks = Math.floor(ramp(f, at(40, "S56:every") - 4, shotLen(40) - 20, 0, 1) * 4);
  const v = 62 + checks * 7 * ramp(f, b, b + 10) + Math.sin(f / 7) * 1.5;
  return (
    <Navy>
      <TopTag from={4} size={46}>
        1 · WORKLOAD LIMIT
      </TopTag>
      <Gauge x={820} y={560} value={f < b ? 62 + Math.sin(f / 7) * 1.5 : v} red={80} size={760} p={ramp(f, 0, 10)} />
      {f >= b - 4 ? (
        <Caption x={820} y={200} from={b} size={44} color={colors.alert}>
          MAX 80%
        </Caption>
      ) : null}
      {Array.from({ length: checks }, (_, i) => (
        <div key={i} style={{ position: "absolute", left: 1420, top: 330 + i * 110, padding: "10px 24px", background: "#1b2236", border: `4px solid ${colors.gold}`, fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: colors.gold }}>
          + CHECK
        </div>
      ))}
    </Navy>
  );
};

/** 41: reason 2: "never big enough", true on Ariane 4's path. */
const Shot41: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(41, 0);
  const out = ramp(f, b - 8, b + 4);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: 1 - out }}>
        <TopTag from={4} size={46}>
          2 · "NEVER BIG ENOUGH"
        </TopTag>
        <Doc y={520} w={980} p={ramp(f, 4, 16)} title="DESIGN NOTE" rows={[{ text: "Three values: no protection.", at: 14 }, { text: "They can't get that big.", at: 26, mark: "hl" }]} />
      </AbsoluteFill>
      {f >= b - 8 ? (
        <AbsoluteFill style={{ opacity: out }}>
          <Plot
            y={540}
            p={ramp(f, b, b + 60)}
            xLabel="FLIGHT TIME"
            yLabel="VALUE"
            limit={{ v: 0.85, label: "32,767" }}
            series={[
              { color: colors.a4, fn: (t) => 0.5 * t + 0.06 * Math.sin(t * 9), label: "ARIANE 4" },
              { color: colors.a4, fn: (t) => 0.42 * t * t + 0.03, width: 6 },
              { color: colors.a4, fn: (t) => 0.7 * t - 0.3 * t * t, width: 6 },
            ]}
          />
          <TopTag from={b + 10} size={44} color={colors.ok}>
            TRUE ON ARIANE 4
          </TopTag>
        </AbsoluteFill>
      ) : null}
    </Navy>
  );
};

/** 42: one of the three is called BH: horizontal bias. */
const Shot42: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(42, 0);
  return (
    <Navy>
      <VarRow f={f} guard={1} bare={0.3} names={ramp(f, at(42, "S59:bh") - 8, at(42, "S59:bh") + 4)} />
      <TopTag from={at(42, "S59:bh") - 2} size={54} color={colors.gold}>
        BH
      </TopTag>
      {f >= b - 4 ? (
        <TopTag from={b} size={44} top={190}>
          HORIZONTAL BIAS
        </TopTag>
      ) : null}
    </Navy>
  );
};

/** 43: the rocket climbing with a sideways speed arrow. */
const Shot43: React.FC = () => {
  const f = useCurrentFrame();
  const t = 14 + f / 30;
  const { p } = flight(t);
  const cam = { position: [p[0] + 30, p[1] + 10, 170] as V3, target: [p[0] + 10, p[1] + 28, 0] as V3, fov: 40 };
  const a = ramp(f, 8, 26);
  return (
    <AbsoluteFill>
      <KourouScene mood="morning" camera={cam} ground={false} pad={false}>
        <FlyingA5 t={t} main={1} boosters={1} />
        <Puffs puffs={trailPuffs(t)} />
      </KourouScene>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={1000} y1={520} x2={1000 + 420 * a} y2={520} stroke={colors.gold} strokeWidth={14} strokeLinecap="round" />
        {a > 0.9 ? <path d="M 1440 520 l -40 -26 l 0 52 Z" fill={colors.gold} /> : null}
      </svg>
      <Caption x={1230} y={440} from={14} size={40} color={colors.gold}>
        BH ≈ SIDEWAYS SPEED
      </Caption>
    </AbsoluteFill>
  );
};

/** A small software module box. */
const Module: React.FC<{ x: number; y: number; p?: number; led?: "green" | "off"; blink?: boolean; f: number; text?: string }> = ({ x, y, p = 1, led = "green", blink, f, text = "ALIGNMENT FUNCTION" }) => {
  const on = led === "green" && (!blink || Math.floor(f / 10) % 2 === 0);
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p, width: 640, height: 200, background: "#1b2236", border: `7px solid #cfd6e4`, boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", display: "flex", alignItems: "center", justifyContent: "center", gap: 30 }}>
      <div style={{ width: 44, height: 44, borderRadius: 22, background: on ? colors.ok : "#30343c", border: `5px solid ${OUT}`, boxShadow: on ? `0 0 26px ${colors.ok}` : undefined }} />
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.white, letterSpacing: 2 }}>{text}</div>
    </div>
  );
};

/** 44: BH connected to the alignment function. */
const Shot44: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(44, "S62:alignment");
  return (
    <Navy>
      <div style={{ position: "absolute", left: 420, top: 520, translate: "-50% -50%", width: 220, height: 260, background: "#1b2236", border: `7px solid ${colors.gold}`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 80, color: colors.gold }}>BH</div>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={540} y1={520} x2={540 + 380 * ramp(f, a - 14, a)} y2={520} stroke="#cfd6e4" strokeWidth={8} strokeDasharray="16 12" />
      </svg>
      <Module x={1240} y={520} f={f} p={ramp(f, a - 4, a + 8)} />
      <TopTag from={a} size={46}>
        ALIGNMENT FUNCTION
      </TopTag>
    </Navy>
  );
};

/** Compass rose overlay. */
const Compass: React.FC<{ x: number; y: number; settle: number; gray: number; f: number }> = ({ x, y, settle, gray, f }) => {
  const rot = (1 - settle) * (Math.sin(f / 6) * 50 + f * 3);
  const c = gray > 0.5 ? "#7a8090" : colors.gold;
  return (
    <svg width={420} height={420} viewBox="-210 -210 420 420" style={{ position: "absolute", left: x - 210, top: y - 210, opacity: 1 - gray * 0.6 }}>
      <circle r={180} fill="rgba(8,12,24,0.55)" stroke={c} strokeWidth={8} />
      {Array.from({ length: 12 }, (_, i) => (
        <line key={i} x1={0} y1={-180} x2={0} y2={-158} stroke={c} strokeWidth={6} transform={`rotate(${i * 30})`} />
      ))}
      <g transform={`rotate(${rot})`}>
        <path d="M 0 -150 L 22 0 L 0 20 L -22 0 Z" fill={colors.alert} stroke={OUT} strokeWidth={4} />
        <path d="M 0 150 L 22 0 L 0 -20 L -22 0 Z" fill="#cfd6e4" stroke={OUT} strokeWidth={4} />
      </g>
      <text x={0} y={-188} fill={c} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34} textAnchor="middle">
        N
      </text>
    </svg>
  );
};

/** 45: on the pad, the compass settles: where am I pointing? */
const Shot45: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [120, 26, 150], target: [0, 30, 0], fov: 38 }, { position: [110, 28, 138], target: [0, 30, 0], fov: 38 }, shotLen(45), f);
  return (
    <AbsoluteFill>
      <KourouScene mood="morning" camera={cam}>
        <group position={[0, 7.5, 0]}>
          <Ariane5 />
        </group>
      </KourouScene>
      <Compass x={1420} y={520} settle={ramp(f, 10, 80)} gray={0} f={f} />
      <TopTag from={4} size={42}>
        BEFORE LAUNCH: WHERE AM I POINTING?
      </TopTag>
    </AbsoluteFill>
  );
};

/** 46: liftoff; the compass goes gray. */
const Shot46: React.FC = () => {
  const f = useCurrentFrame();
  const t = Math.max(0, (f - 6) / 30);
  const { p } = flight(t);
  const cam = { position: [120, 26, 150] as V3, target: [0, Math.max(30, p[1] + 25), 0] as V3, fov: 40 };
  return (
    <AbsoluteFill>
      <KourouScene mood="morning" camera={cam}>
        <FlyingA5 t={t} main={1} boosters={1} />
        <Puffs puffs={trailPuffs(Math.max(0.01, t + 0.4))} />
      </KourouScene>
      <Compass x={1420} y={520} settle={1} gray={ramp(f, 14, 26)} f={f} />
      <TopTag from={at(46, "S64:nothing") - 6} size={42}>
        AFTER LIFTOFF: NOTHING USEFUL
      </TopTag>
    </AbsoluteFill>
  );
};

/** 47: the inquiry quote. */
const Shot47: React.FC = () => {
  const f = useCurrentFrame();
  const q = at(47, "S65:serves");
  const p = ramp(f, 0, 14);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 480, translate: `-50% ${-50 + (1 - p) * 6}%`, rotate: "-1deg", width: 1300, opacity: p, background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "50px 70px" }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 70, color: colors.ink, lineHeight: 1.2 }}>
          After liftoff, the function "
          <span style={{ background: `linear-gradient(transparent 55%, rgba(240,200,60,${0.7 * ramp(f, q, q + 12)}) 55%)` }}>serves no purpose</span>."
        </div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 28, color: "#5a4a30", letterSpacing: 3, marginTop: 26 }}>ARIANE 501 INQUIRY BOARD, 1996</div>
      </div>
    </Navy>
  );
};

/** 48: the alignment function still running. */
const Shot48: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Module x={960} y={500} f={f} blink />
      <TopTag from={4} size={48} color={colors.gold}>
        STILL RUNNING?
      </TopTag>
    </Navy>
  );
};

/** Flight timeline bar from -10 s to +60 s with the alignment function running past liftoff. */
const AlignTimeline: React.FC<{ p: number; f: number; badge?: number }> = ({ p, f, badge = 0 }) => {
  const X = (s: number) => 260 + ((s + 10) / 70) * 1400;
  return (
    <>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={X(-10)} y1={600} x2={X(60)} y2={600} stroke="#cfd6e4" strokeWidth={6} />
        {[-10, 0, 10, 20, 30, 40, 50, 60].map((s) => (
          <g key={s}>
            <line x1={X(s)} y1={585} x2={X(s)} y2={615} stroke="#cfd6e4" strokeWidth={5} />
            <text x={X(s)} y={660} fill="#cfd6e4" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} textAnchor="middle">
              {s > 0 ? `+${s}` : s} s
            </text>
          </g>
        ))}
        <line x1={X(0)} y1={400} x2={X(0)} y2={620} stroke={colors.flame} strokeWidth={6} />
        <text x={X(0)} y={385} fill={colors.flame} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} textAnchor="middle">
          LIFTOFF
        </text>
        <rect x={X(-10)} y={500} width={(X(40) - X(-10)) * p} height={60} fill={colors.ok} stroke={OUT} strokeWidth={4} />
        <text x={X(-8)} y={541} fill={OUT} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} opacity={p > 0.3 ? 1 : 0}>
          ALIGNMENT FUNCTION
        </text>
      </svg>
      {badge > 0 ? (
        <div style={{ position: "absolute", left: X(30), top: 760, translate: "-50% -50%", opacity: badge, scale: String(0.7 + 0.3 * badge), padding: "14px 30px", background: colors.a4, border: `5px solid ${OUT}`, borderRadius: 40, fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: OUT }}>
          USEFUL ON ARIANE 4
        </div>
      ) : null}
      {void f}
    </>
  );
};

/** 49: on Ariane 4 it kept running about 40 s into flight. */
const Shot49: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <AlignTimeline p={ramp(f, 6, at(49, "S67:forty") + 6)} f={f} />
      <TopTag from={4} size={44}>
        ARIANE 4: RUNS ~40 S INTO FLIGHT
      </TopTag>
    </Navy>
  );
};

/** 50: countdown stops at T-5; quick restart vs. 45+ minutes. */
const Shot50: React.FC = () => {
  const f = useCurrentFrame();
  const stop = 30;
  const tm = f < stop ? 9 - Math.floor(f / 7.5) : 5;
  const quick = at(50, "S68:restart");
  const slow = at(50, "S68:fortyfive");
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 230, translate: "-50% -50%", padding: "14px 40px", background: "#000", border: `5px solid ${f >= stop ? colors.alert : "#cfd6e4"}`, fontFamily: fonts.mono, fontWeight: 600, fontSize: 90, color: f >= stop ? colors.alert : colors.white }}>
        T-{tm < 0 ? 0 : tm} S{f >= stop ? "  HOLD" : ""}
      </div>
      <div style={{ position: "absolute", left: 560, top: 620, translate: "-50% -50%", width: 620, padding: "36px 0", background: "#1b2236", border: `7px solid ${colors.ok}`, textAlign: "center", opacity: ramp(f, quick - 6, quick + 6) }}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 50, color: colors.ok }}>QUICK RESTART</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: colors.white, marginTop: 14 }}>ALIGNMENT KEEPS RUNNING</div>
      </div>
      <div style={{ position: "absolute", left: 960, top: 620, translate: "-50% -50%", fontFamily: fonts.serif, fontWeight: 700, fontSize: 70, color: colors.white, opacity: ramp(f, slow - 6, slow + 4) }}>vs.</div>
      <div style={{ position: "absolute", left: 1360, top: 620, translate: "-50% -50%", width: 620, padding: "36px 0", background: "#1b2236", border: `7px solid ${colors.alert}`, textAlign: "center", opacity: ramp(f, slow - 6, slow + 6) }}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 50, color: colors.alert }}>FULL ALIGNMENT</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: colors.white, marginTop: 14 }}>45+ MINUTES</div>
      </div>
    </Navy>
  );
};

/** 51: useful on Ariane 4. */
const Shot51: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <AlignTimeline p={1} f={f} badge={ramp(f, 4, 14)} />
    </Navy>
  );
};

/** 52: used once, 1989; Ariane 5 didn't need it. */
const Shot52: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(52, 0);
  const once = at(52, "S70:once");
  return (
    <Navy>
      <div style={{ position: "absolute", left: 620, top: 470, translate: "-50% -50%", textAlign: "center" }}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: "#cfd6e4", letterSpacing: 3 }}>TIMES USED</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 260, color: colors.gold, lineHeight: 1 }}>{f >= once ? 1 : 0}</div>
      </div>
      <Caption x={620} y={720} from={at(52, "S70:1989") - 2} size={40}>
        FLIGHT 33 · 1989
      </Caption>
      {f >= b - 6 ? (
        <div style={{ position: "absolute", left: 1320, top: 470, translate: `-50% -50%`, opacity: ramp(f, b - 6, b + 6), width: 520, padding: "40px 0", background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", textAlign: "center" }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 64, color: colors.ink }}>ARIANE 5</div>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.redBright, marginTop: 16 }}>NOT NEEDED</div>
        </div>
      ) : null}
    </Navy>
  );
};

/** An ON switch with dust settling on it. */
const DustySwitch: React.FC<{ f: number }> = ({ f }) => (
  <>
    <div style={{ position: "absolute", left: 960, top: 500, translate: "-50% -50%", width: 300, height: 420, background: "#2b3344", border: `7px solid ${OUT}`, borderRadius: 30, boxShadow: "14px 16px 0 rgba(0,0,0,0.45)" }}>
      <div style={{ position: "absolute", left: 60, top: 40, width: 180, height: 200, background: colors.ok, border: `6px solid ${OUT}`, borderRadius: 20, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 64, color: OUT }}>ON</div>
      <div style={{ position: "absolute", left: 60, top: 260, width: 180, height: 110, background: "#1b2236", border: `6px solid ${OUT}`, borderRadius: 20, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: "#56607a" }}>OFF</div>
    </div>
    {Array.from({ length: 60 }, (_, i) => {
      const x = 960 + (((i * 73) % 100) / 100 - 0.5) * 520;
      const y0 = -40 - ((i * 37) % 300);
      const y = Math.min(280 + ((i * 13) % 20), y0 + f * 6);
      return <div key={i} style={{ position: "absolute", left: x, top: y, width: 8, height: 8, borderRadius: 4, background: "#a89f8a", opacity: 0.8 }} />;
    })}
  </>
);

/** 53: nobody turned it off; then the like-and-subscribe card. */
const Shot53: React.FC = () => {
  const f = useCurrentFrame();
  const remind = REMIND_FROM - shotByNumber(53).from;
  const away = ramp(f, remind + 30, remind + 42);
  return (
    <AbsoluteFill>
      <Navy>
        <DustySwitch f={f} />
        <TopTag from={4} size={48}>
          NOBODY TURNED IT OFF
        </TopTag>
      </Navy>
      {f >= remind + 30 ? (
        <AbsoluteFill style={{ opacity: away }}>
          <Navy>
            <LikeSubscribe g={f - remind} clicks={remindClicks()} title="LIKING THIS VIDEO?" />
          </Navy>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** 54: the like-and-subscribe card (music only). */
const Shot54: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + shotByNumber(54).from - REMIND_FROM;
  return (
    <Navy>
      <LikeSubscribe g={g} clicks={remindClicks()} title="LIKING THIS VIDEO?" />
    </Navy>
  );
};

export const CH3: Record<number, React.FC> = {
  31: Shot31,
  32: Shot32,
  33: Shot33,
  34: Shot34,
  35: Shot35,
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
  50: Shot50,
  51: Shot51,
  52: Shot52,
  53: Shot53,
  54: Shot54,
};

export const _u3 = [Stamp, SriBox];
