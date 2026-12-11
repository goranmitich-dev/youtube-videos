import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { colors, fonts } from "../theme";
import { Corrosion } from "./Chapter4";
import { Ticket, TimelineBar } from "./cards";
import { at, beatAt, Blueprint, ramp, shotLen, TopTag } from "./common";
import { MarginBars, SlabSection } from "./diagrams";
import { ChapterOpen } from "./kit";

const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const OUT = "#14161c";

const SYMPTOMS = ["A MARGIN SPENT BEFORE MOVE-IN", "BUILT ≠ DRAWN", "WEIGHT, A LITTLE AT A TIME", "WATER AS A MAINTENANCE PROBLEM", "WARNINGS THAT LOOKED ORDINARY"];

/** The diagnosis clipboard: five numbered slots; `n` filled, the last one fills at `at`. */
const Clipboard: React.FC<{ n: number; at?: number; p?: number }> = ({ n, at: a = 0, p = 1 }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: "absolute", left: 960, top: 500, translate: `-50% ${-50 + (1 - p) * 8}%`, opacity: p, width: 1300 }}>
      <div style={{ position: "absolute", left: 560, top: -40, width: 180, height: 70, background: "#8e9399", border: `5px solid ${OUT}`, borderRadius: 14, zIndex: 2 }} />
      <div style={{ background: "#8a6a48", border: `6px solid ${OUT}`, borderRadius: 24, padding: 30, boxShadow: "16px 18px 0 rgba(0,0,0,0.45)" }}>
        <div style={{ background: colors.parchment, padding: "34px 50px" }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 50, whiteSpace: "nowrap", color: colors.ink, borderBottom: "3px solid #1a1a1a", paddingBottom: 10, marginBottom: 14 }}>DIAGNOSIS: THE THIN-MARGIN SYNDROME</div>
          {SYMPTOMS.map((t, i) => {
            const shown = i < n - 1 ? 1 : i === n - 1 ? ramp(f, a, a + 10) : 0;
            return (
              <div key={i} style={{ display: "flex", alignItems: "center", gap: 24, height: 78, fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: colors.ink, background: i === n - 1 ? `rgba(240,200,60,${0.5 * shown})` : undefined, padding: "0 10px" }}>
                <div style={{ width: 56, height: 56, border: `5px solid ${OUT}`, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 32 }}>{i + 1}</div>
                <div style={{ opacity: shown }}>{t}</div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

/** 106: chapter card; it turns into the empty clipboard. */
const Shot106: React.FC = () => {
  const f = useCurrentFrame();
  const b = at(106, "S143");
  return (
    <ChapterOpen title="THE THIN-MARGIN" sub="SYNDROME" until={b}>
      <Blueprint>
        <Clipboard n={0} p={ramp(f, b - 6, b + 8)} />
      </Blueprint>
    </ChapterOpen>
  );
};

const Slot: React.FC<{ n: number }> = ({ n }) => (
  <Blueprint>
    <Clipboard n={n} at={4} />
  </Blueprint>
);

/** 108: the margin used up on the drawings and on the site. */
const Shot108: React.FC = () => {
  const f = useCurrentFrame();
  const d = at(108, "S147:drawings");
  const s = at(108, "S147:site");
  const cap = 0.95 - ramp(f, d, d + 20) * 0.07 - ramp(f, s, s + 20) * 0.06;
  return (
    <Blueprint>
      <MarginBars demand={0.7} capacity={cap} gapLabel="MARGIN" base={790} height={560} />
      <div style={{ position: "absolute", left: 140, top: 300, fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, lineHeight: 1.8, color: colors.white }}>
        <div style={{ opacity: ramp(f, 4, 14) }}>FOR THE UNEXPECTED</div>
        <div style={{ opacity: ramp(f, d - 4, d + 8), color: colors.rust }}>− ON THE DRAWINGS</div>
        <div style={{ opacity: ramp(f, s - 4, s + 8), color: colors.rust }}>− ON THE SITE</div>
      </div>
    </Blueprint>
  );
};

const Icon: React.FC<{ x: number; p: number; big: string; small: string; color?: string }> = ({ x, p, big, small, color = colors.gold }) => (
  <div style={{ position: "absolute", left: x, top: 470, translate: `-50% ${-50 + (1 - p) * 20}%`, opacity: p, width: 460, textAlign: "center", padding: "40px 10px", background: "rgba(0,0,0,0.35)", border: `3px solid ${color}` }}>
    <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 110, color, lineHeight: 1 }}>{big}</div>
    <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: colors.white, marginTop: 20, letterSpacing: 2 }}>{small}</div>
  </div>
);

/** 110: two inches, two bars, no records. */
const Shot110: React.FC = () => {
  const f = useCurrentFrame();
  const b = at(110, "S151");
  const r = at(110, "S152");
  return (
    <Blueprint>
      <Icon x={420} p={ramp(f, 4, 14)} big="2 IN" small="STEEL OFF ITS SPOT" />
      <Icon x={960} p={ramp(f, b - 2, b + 10)} big="2 BARS" small="INSTEAD OF 4" />
      <Icon x={1500} p={ramp(f, r - 2, r + 10)} big="—" small="NO RECORDS" color={colors.redBright} />
    </Blueprint>
  );
};

/** A balance scale; `items` drop onto the pan. */
const Scale: React.FC<{ items: { p: number; label: string; kind: "planter" | "palm" | "pavers" }[]; total?: number }> = ({ items, total = 0 }) => {
  const sink = items.reduce((a, it) => a + it.p, 0) * 18;
  const py = 640 + sink;
  return (
    <AbsoluteFill style={{ scale: "1.3", transformOrigin: "960px 880px" }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={660} y={py} width={600} height={30} fill="#5b6270" stroke={OUT} strokeWidth={5} />
        <rect x={940} y={py + 30} width={40} height={860 - py - 30} fill="#3a3f48" stroke={OUT} strokeWidth={4} />
        <rect x={780} y={860} width={360} height={40} fill="#3a3f48" stroke={OUT} strokeWidth={4} />
        {items.map((it, i) => {
          const x = 760 + i * 200;
          const y = py - 20 - (1 - it.p) * 500;
          return (
            <g key={i} opacity={Math.min(1, it.p * 3)}>
              {it.kind === "planter" ? (
                <>
                  <rect x={x - 70} y={y - 80} width={140} height={100} fill={colors.concrete} stroke={OUT} strokeWidth={5} />
                  <rect x={x - 62} y={y - 84} width={124} height={16} fill="#6b4a2e" />
                </>
              ) : it.kind === "palm" ? (
                <>
                  <path d={`M ${x - 6} ${y + 20} Q ${x - 14} ${y - 80} ${x} ${y - 160} L ${x + 10} ${y - 160} Q ${x} ${y - 80} ${x + 8} ${y + 20} Z`} fill="#8a6a48" stroke={OUT} strokeWidth={3} />
                  {[-1, 1, -0.4, 0.4].map((s, k) => (
                    <path key={k} d={`M ${x + 4} ${y - 160} Q ${x + s * 70} ${y - 200} ${x + s * 110} ${y - 140}`} stroke={colors.palm} strokeWidth={16} fill="none" strokeLinecap="round" />
                  ))}
                </>
              ) : (
                <>
                  <rect x={x - 80} y={y - 14} width={160} height={34} fill={colors.sand} stroke={OUT} strokeWidth={4} />
                  {[0, 1, 2].map((k) => (
                    <rect key={k} x={x - 76 + k * 52} y={y - 46} width={48} height={30} fill="#c9b48a" stroke={OUT} strokeWidth={3} />
                  ))}
                </>
              )}
              <text x={x} y={py + 80} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={30} fill={colors.white} opacity={it.p}>
                {it.label}
              </text>
            </g>
          );
        })}
      </svg>
      <div style={{ position: "absolute", left: 1250, top: 430, opacity: total, background: "#101830", border: "3px solid rgba(255,255,255,0.4)", padding: "16px 30px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: colors.white }}>
        TOTAL: <span style={{ display: "inline-block", width: 160, borderBottom: `4px solid ${colors.white}` }}>&nbsp;</span>
      </div>
    </AbsoluteFill>
  );
};

const ITEMS = [
  { label: "PLANTERS", kind: "planter" as const },
  { label: "PALMS", kind: "palm" as const },
  { label: "PAVERS + SAND", kind: "pavers" as const },
];

/** 112: planters, palm trees, pavers and sand drop onto the scale. */
const Shot112: React.FC = () => {
  const f = useCurrentFrame();
  const t = [0, at(112, "S156"), at(112, "S157")];
  return (
    <Blueprint>
      <Scale items={ITEMS.map((it, i) => ({ ...it, p: ramp(f, t[i] - 2, t[i] + 12) }))} />
      <TopTag from={2} size={44} top={60}>
        WEIGHT, A LITTLE AT A TIME
      </TopTag>
    </Blueprint>
  );
};

/** 113: none of it looked dangerous; nobody added it up. */
const Shot113: React.FC = () => {
  const f = useCurrentFrame();
  const n = at(113, "S159");
  return (
    <Blueprint>
      <Scale items={ITEMS.map((it) => ({ ...it, p: 1 }))} total={ramp(f, n - 4, n + 8)} />
      <TopTag from={n} size={50} top={60} color={colors.gold}>
        NOBODY ADDED IT UP
      </TopTag>
    </Blueprint>
  );
};

/** 115: a stain on the ceiling; in concrete, it is the steel rusting. */
const Shot115: React.FC = () => {
  const f = useCurrentFrame();
  const x = at(115, "S163");
  const xr = ramp(f, x - 6, x + 14);
  const g = Math.max(0, f - x);
  return (
    <Blueprint>
      {/* ceiling with a stain */}
      <AbsoluteFill style={{ opacity: 1 - xr }}>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          <rect x={180} y={300} width={1560} height={420} fill="#d9d4c8" stroke={OUT} strokeWidth={6} />
          <ellipse cx={960} cy={500} rx={180 * (0.6 + 0.4 * ramp(f, 0, 40))} ry={110 * (0.6 + 0.4 * ramp(f, 0, 40))} fill="#b49b6a" opacity={0.6} />
          <ellipse cx={980} cy={510} rx={90} ry={60} fill="#9a7d4c" opacity={0.5} />
        </svg>
        <div style={{ position: "absolute", left: 960, top: 780, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.white, opacity: ramp(f, 6, 18) }}>A STAIN ON THE CEILING</div>
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: xr }}>
        <Corrosion water={1} rust={interpolate(g, [0, 60], [0.4, 1], C)} crack={interpolate(g, [20, 80], [0, 1], C)} />
        <div style={{ position: "absolute", left: 980, top: 500, fontFamily: fonts.mono, fontWeight: 600, fontSize: 52, color: colors.gold, lineHeight: 1.3 }}>
          A STAIN
          <br />= STEEL RUSTING
        </div>
      </AbsoluteFill>
    </Blueprint>
  );
};

/** 117: warnings that looked ordinary, on a timeline. */
const Shot117: React.FC = () => {
  const f = useCurrentFrame();
  const r = at(117, "S167");
  const g = at(117, "S168:gate");
  const p = at(117, "S168:planter");
  const l = at(117, "S168:leak");
  return (
    <Blueprint>
      <TimelineBar
        x0={220}
        x1={1700}
        y={300}
        p={ramp(f, 0, 14)}
        ticks={[
          { at: 0.12, label: "2018 · REPORT", color: colors.gold, p: ramp(f, 4, 14), above: true },
          { at: 0.82, label: "2021 · REPAIRS NOT STARTED", color: colors.redBright, p: ramp(f, r, r + 12), above: true },
        ]}
      />
      <Ticket title="GATE JAMMED" no="0412" x={380} y={620} rot={-3} p={ramp(f, g - 2, g + 10)} />
      <Ticket title="PLANTER CRACKED" no="0418" x={960} y={720} rot={2} p={ramp(f, p - 2, p + 10)} />
      <Ticket title="LEAK GETTING WORSE" no="0421" x={1540} y={620} rot={-1} p={ramp(f, l - 2, l + 10)} />
    </Blueprint>
  );
};

/** 118: back to the joint; it was built with less to spare than the code required. */
const Shot118: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(118, 0);
  const sw = ramp(f, b - 10, b + 6);
  return (
    <Blueprint>
      <AbsoluteFill style={{ opacity: 1 - sw }}>
        <SlabSection ring={ramp(f, 10, 30)} />
        <TopTag from={4} size={44} top={60}>
          WHERE THE SLAB MEETS THE COLUMN
        </TopTag>
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: sw }}>
        <MarginBars demand={0.7} capacity={0.82} code={0.9} codeP={ramp(f, b, b + 10)} base={790} height={560} />
        <TopTag from={b + 6} size={44} top={60} color={colors.gold}>
          LESS THAN THE CODE REQUIRED
        </TopTag>
      </AbsoluteFill>
    </Blueprint>
  );
};

/** 119: forty years, the margin shrinks to nothing. */
const Shot119: React.FC = () => {
  const f = useCurrentFrame();
  const end = shotLen(119);
  const q = interpolate(f, [10, end - 25], [0, 1], C);
  const yr = Math.round(1981 + q * 40);
  return (
    <Blueprint>
      <MarginBars demand={0.7 + q * 0.12} capacity={0.82} code={0.9} base={790} height={560} gapLabel="MARGIN" gapP={1 - ramp(f, end - 40, end - 25)} />
      <div style={{ position: "absolute", top: 70, right: 80, background: "rgba(0,0,0,0.75)", border: "2px solid rgba(255,255,255,0.3)", padding: "8px 24px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 52, color: colors.gold }}>{yr}</div>
      <TopTag from={4} size={44} top={60}>
        40 YEARS
      </TopTag>
      <div style={{ position: "absolute", left: 1380, top: 380, fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: colors.redBright, opacity: ramp(f, end - 30, end - 18) }}>NOTHING LEFT</div>
    </Blueprint>
  );
};

export const CH9: Record<number, React.FC> = {
  106: Shot106,
  107: () => <Slot n={1} />,
  108: Shot108,
  109: () => <Slot n={2} />,
  110: Shot110,
  111: () => <Slot n={3} />,
  112: Shot112,
  113: Shot113,
  114: () => <Slot n={4} />,
  115: Shot115,
  116: () => <Slot n={5} />,
  117: Shot117,
  118: Shot118,
  119: Shot119,
};
