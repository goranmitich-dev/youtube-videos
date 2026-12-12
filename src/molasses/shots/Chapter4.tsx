import React from "react";
import { useCurrentFrame } from "remotion";
import { Checklist, Doc, Stamp } from "../../surfside/shots/cards";
import { colors, fonts } from "../theme";
import { at, beatAt, Blueprint, ramp, TopTag } from "./common";
import { Arrow, TankSection, TS } from "./diagrams";
import { ChapterOpen, StatBox } from "./kit";

const OUT = "#14161c";
const WATER = "#4aa3df";
/** 6 in. of a 50 ft tank. */
const SIX_IN = 0.5 / 50;

/** 30: chapter card; the standard test, as a procedure card. */
const Shot30: React.FC = () => {
  const f = useCurrentFrame();
  const until = 40;
  return (
    <ChapterOpen title="SIX INCHES OF WATER" until={until}>
      <Blueprint>
        <Checklist
          title="THE STANDARD TEST"
          y={470}
          w={1250}
          size={46}
          p={ramp(f, until - 6, until + 8)}
          rows={[
            { text: "1. FILL WITH WATER", at: at(30, "S49") + 10, mark: "none" },
            { text: "2. CHECK FOR LEAKS", at: at(30, "S49") + 30, mark: "none" },
            { text: "3. THEN FILL WITH PRODUCT", at: at(30, "S49") + 50, mark: "none" },
          ]}
        />
      </Blueprint>
    </ChapterOpen>
  );
};

/** 31: water to the top; a drop at a seam: LEAK? */
const Shot31: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(31, 0);
  return (
    <Blueprint>
      <TankSection fill={ramp(f, 4, 60, 0, 0.97)} fillColor={WATER} ruler={1} drops={f > b ? ((f - b) / 90) % 1 : 0} dy={40} />
      <TopTag from={6} size={50} top={80}>
        FILL TO THE TOP
      </TopTag>
      <TopTag from={at(31, "S51")} size={36} top={180} color={colors.gold}>
        WATER IS CHEAP
      </TopTag>
      <div style={{ position: "absolute", left: TS.cx + TS.w / 2 + 40, top: TS.base + 40 - (TS.h / 7) * 2 - 40, opacity: ramp(f, b, b + 10), fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: OUT, background: colors.gold, padding: "4px 14px" }}>LEAK?</div>
      <TopTag from={b + 10} size={34} top={280}>
        FIND LEAKS WITH WATER, NOT WITH PRODUCT
      </TopTag>
    </Blueprint>
  );
};

/** 32: the same section, a thin blue line at the very bottom. */
const Shot32: React.FC = () => {
  const f = useCurrentFrame();
  const y = TS.base + 40;
  return (
    <Blueprint>
      <TankSection fill={ramp(f, 6, 24, 0, SIX_IN)} fillColor={WATER} ruler={1} dy={40} />
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: ramp(f, 24, 34) }}>
        <Arrow x1={TS.cx + 200} y1={y - 150} x2={TS.cx + 120} y2={y - 10} color={colors.gold} />
      </svg>
      <div style={{ position: "absolute", left: TS.cx + 220, top: y - 210, opacity: ramp(f, 24, 34), fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: colors.white, background: "rgba(0,0,0,0.5)", padding: "4px 14px" }}>6 INCHES (15 cm)</div>
      <TopTag from={6} size={48} top={80}>
        TESTED WITH 6 INCHES OF WATER
      </TopTag>
    </Blueprint>
  );
};

/** 33: 6 in. vs 50 ft on a ruler; ≈ 1% of the height. */
const Shot33: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(33, 0);
  const H = 700;
  const x = 760;
  return (
    <Blueprint>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={x} y={130} width={200} height={H} fill="none" stroke="#e9f1fb" strokeWidth={8} />
        <rect x={x} y={130 + H * (1 - SIX_IN)} width={200} height={H * SIX_IN} fill={WATER} />
        {Array.from({ length: 11 }, (_, i) => (
          <g key={i}>
            <line x1={x - 40} y1={130 + (H * i) / 10} x2={x} y2={130 + (H * i) / 10} stroke="#e9f1fb" strokeWidth={4} />
            <text x={x - 56} y={140 + (H * i) / 10} textAnchor="end" fontFamily={fonts.mono} fontWeight={600} fontSize={28} fill="#e9f1fb">
              {50 - i * 5} FT
            </text>
          </g>
        ))}
        <Arrow x1={x + 420} y1={130 + H - 60} x2={x + 220} y2={130 + H - 6} color={colors.gold} />
      </svg>
      <div style={{ position: "absolute", left: x + 430, top: 130 + H - 110, fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.white }}>6 IN.</div>
      <StatBox x={1440} y={420} value="≈ 1%" label="TESTED" sub="OF THE HEIGHT" p={ramp(f, b, b + 10)} />
    </Blueprint>
  );
};

/** 34: pressure grows with depth; the tested sliver barely registers. */
const Shot34: React.FC = () => {
  const f = useCurrentFrame();
  const sliver = at(34, "S57:tested");
  return (
    <Blueprint>
      <TankSection fill={0.97} fillColor={colors.molassesLight} pressure={ramp(f, 10, 70)} dy={40} />
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: ramp(f, sliver, sliver + 10) }}>
        <path d={`M ${TS.cx + TS.w / 2 + 14} ${TS.base + 40 - 8} L ${TS.cx + TS.w / 2 + 14 + 6} ${TS.base + 40} L ${TS.cx + TS.w / 2 + 14} ${TS.base + 40} Z`} fill={WATER} stroke={WATER} strokeWidth={6} />
        <circle cx={TS.cx + TS.w / 2 + 18} cy={TS.base + 36} r={36} fill="none" stroke={colors.gold} strokeWidth={5} />
      </svg>
      <div style={{ position: "absolute", left: TS.cx + TS.w / 2 + 70, top: TS.base - 40, opacity: ramp(f, sliver + 6, sliver + 16), fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: colors.white, background: "rgba(0,0,0,0.5)", padding: "4px 12px" }}>THE TEST</div>
      <TopTag from={10} size={48} top={80}>
        PRESSURE GROWS WITH DEPTH
      </TopTag>
      <TopTag from={sliver + 10} size={36} top={180} color={colors.gold}>
        BOTTOM TESTED TO WELL UNDER 1% OF ITS LOAD
      </TopTag>
    </Blueprint>
  );
};

/** 35: a balance: molasses outweighs the same volume of water. */
const Shot35: React.FC = () => {
  const f = useCurrentFrame();
  const tilt = ramp(f, 30, 60, 0, 9);
  const beaker = (x: number, y: number, color: string, label: string) => (
    <g transform={`translate(${x} ${y})`}>
      <path d="M -80 -160 L -80 0 L 80 0 L 80 -160" fill="none" stroke="#e9f1fb" strokeWidth={8} />
      <rect x={-76} y={-120} width={152} height={118} fill={color} />
      <text x={0} y={60} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={34} fill="#e9f1fb">
        {label}
      </text>
    </g>
  );
  const r = (tilt * Math.PI) / 180;
  const L = 420;
  return (
    <Blueprint>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <path d="M 960 520 L 900 860 L 1020 860 Z" fill="#8d949b" stroke={OUT} strokeWidth={5} />
        <g transform={`rotate(${-tilt} 960 520)`}>
          <line x1={960 - L} y1={520} x2={960 + L} y2={520} stroke="#e9f1fb" strokeWidth={12} strokeLinecap="round" />
        </g>
        {beaker(960 - L * Math.cos(r), 520 + L * Math.sin(r) - 4, colors.molassesLight, "MOLASSES")}
        {beaker(960 + L * Math.cos(r), 520 - L * Math.sin(r) - 4, WATER, "WATER")}
      </svg>
      <TopTag from={20} size={46} top={90}>
        MOLASSES ≈ 40% HEAVIER THAN WATER
      </TopTag>
      <TopTag from={at(35, "S60")} size={34} top={190} color={colors.gold}>
        A FULL WATER TEST: A LITTLE EASY ON IT
      </TopTag>
    </Blueprint>
  );
};

/** 36: PASSED? stamped on the test report; then a note in pen: (it has a floor). */
const Shot36: React.FC = () => {
  const f = useCurrentFrame();
  const n = at(36, "S62");
  const w = ramp(f, n + 4, n + 34);
  return (
    <Blueprint>
      <Doc
        title="TANK TEST REPORT"
        sub="WATER TEST"
        p={ramp(f, 0, 12)}
        w={1150}
        y={440}
        size={44}
        rows={[
          { text: "WATER DEPTH:  6 IN.", at: 6 },
          { text: "LEAKS FOUND:  NONE", at: 14 },
        ]}
      />
      <Stamp text="PASSED?" at={24} x={1180} y={560} size={84} />
      <div style={{ position: "absolute", left: 560, top: 680, fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 600, fontSize: 70, color: "#1c3d8a", clipPath: `inset(0 ${(1 - w) * 100}% 0 0)`, rotate: "-2deg", background: colors.parchment, padding: "0 18px" }}>(it has a floor)</div>
    </Blueprint>
  );
};

export const CH4: Record<number, React.FC> = { 30: Shot30, 31: Shot31, 32: Shot32, 33: Shot33, 34: Shot34, 35: Shot35, 36: Shot36 };
