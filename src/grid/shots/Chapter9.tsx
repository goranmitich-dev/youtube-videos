import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import { Svg } from "../interiors";
import { colors, fonts } from "../theme";
import { clamp, GridBackground, HappenedTag, lerp, SlowZoom, useEnter } from "../ui";
import { at, Center, shotLen } from "./common";
import { ramp } from "./Chapter3";
import { SensingLine } from "./Chapter4";
import { TopTag } from "./Chapter6";
import { Pipe } from "./Chapter7";

/* ---------------- the three reasons ---------------- */

const REASONS = ["PLANNING FOR THE AVERAGE DAY", "SYSTEMS THAT DEPEND ON EACH OTHER", "WARNINGS WITH NO OWNER"];

/**
 * Three slots, stacked. `show` 0..1 brings the empty slots in; `fill[i]` 0..1 fills slot i;
 * `active` is the slot being talked about (the others dim a little).
 */
const Slots: React.FC<{ show: number; fill: number[]; active: number }> = ({ show, fill, active }) => (
  <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", gap: 44, paddingBottom: 90 }}>
    {REASONS.map((r, i) => {
      const p = clamp(show * 3 - i);
      const fl = fill[i] ?? 0;
      const dim = active >= 0 && active !== i && fl > 0 ? 0.45 : 1;
      return (
        <div
          key={r}
          style={{
            width: 1440,
            height: 150,
            display: "flex",
            alignItems: "center",
            gap: 40,
            padding: "0 40px",
            boxSizing: "border-box",
            borderRadius: 16,
            border: `4px ${fl > 0 ? "solid" : "dashed"} ${fl > 0 ? colors.window : "rgba(244,239,226,0.35)"}`,
            background: fl > 0 ? `rgba(244,184,96,${0.12 * fl})` : "rgba(255,255,255,0.02)",
            opacity: p * dim,
            translate: `0px ${(1 - p) * 30}px`,
          }}
        >
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 96, color: colors.window, width: 70, textAlign: "center" }}>{i + 1}</div>
          <div
            style={{
              fontFamily: fonts.mono,
              fontWeight: 600,
              fontSize: 50,
              letterSpacing: 2,
              color: colors.white,
              clipPath: `inset(0 ${100 - fl * 100}% 0 0)`,
              whiteSpace: "nowrap",
            }}
          >
            {r}
          </div>
        </div>
      );
    })}
  </AbsoluteFill>
);

/** 121: a case-file card: WHY? */
export const Shot121: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(121);
  const p = useEnter(4, 16, 22);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.07}>
        <Center style={{ paddingBottom: 80 }}>
          <div style={{ position: "relative", width: 900, height: 560, opacity: p, translate: `0px ${(1 - p) * 40}px`, rotate: `${lerp(-4, -1.5, p)}deg` }}>
            {/* folder tab + body */}
            <div style={{ position: "absolute", left: 40, top: -50, width: 280, height: 70, background: "#d9c08a", borderRadius: "14px 14px 0 0", border: "4px solid #0b0f1c" }} />
            <div style={{ position: "absolute", inset: 0, background: "#e6cf98", borderRadius: 12, border: "4px solid #0b0f1c", boxShadow: "10px 12px 0 rgba(0,0,0,0.35)" }} />
            <div style={{ position: "absolute", left: 70, top: 50, fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: "#5b4520", letterSpacing: 4 }}>CASE FILE · THE COLDEST NIGHT</div>
            <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 220, color: colors.redBright, opacity: ramp(f, 22, 34), scale: String(lerp(1.25, 1, ramp(f, 22, 34, 0, 1, Easing.out(Easing.cubic)))) }}>
              WHY?
            </div>
          </div>
        </Center>
      </SlowZoom>
    </GridBackground>
  );
};

/** 122: three empty slots appear. */
export const Shot122: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <GridBackground>
      <SlowZoom durationInFrames={shotLen(122)} to={1.04}>
        <Slots show={ramp(f, 4, 40)} fill={[0, 0, 0]} active={-1} />
      </SlowZoom>
    </GridBackground>
  );
};

/** 123, 127, 130: slot i fills. */
const FillSlot: React.FC<{ n: number; slot: number; cue: string }> = ({ n, slot, cue }) => {
  const f = useCurrentFrame();
  const t = at(n, cue);
  const fill = [0, 1, 2].map((i) => (i < slot ? 1 : i === slot ? ramp(f, t - 4, t + 22, 0, 1, Easing.inOut(Easing.quad)) : 0));
  return (
    <GridBackground>
      <SlowZoom durationInFrames={shotLen(n)} from={1.0} to={1.05}>
        <Slots show={1} fill={fill} active={slot} />
      </SlowZoom>
    </GridBackground>
  );
};
export const Shot123: React.FC = () => <FillSlot n={123} slot={0} cue="S168" />;
export const Shot127: React.FC = () => <FillSlot n={127} slot={1} cue="S173" />;
export const Shot130: React.FC = () => <FillSlot n={130} slot={2} cue="S180" />;

/** 124: a few dollars of insulation wrapped on a sensing line. */
export const Shot124: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(124);
  const wrap = ramp(f, 10, 56, 0, 1, Easing.inOut(Easing.quad));
  const tag = ramp(f, 50, 62);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.15} to={1.22} origin="40% 45%">
        <SensingLine ice={0} haywire={0} trip={0} />
        <Svg>
          {/* foam insulation sleeve wraps along the tube */}
          <path d="M520,600 L520,380 L1180,380" stroke="#e9a23b" strokeWidth={46} fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - wrap} strokeLinecap="round" opacity={0.95} />
          <path d="M520,600 L520,380 L1180,380" stroke="#0b0f1c" strokeWidth={4} fill="none" pathLength={1} strokeDasharray="0.012 0.018" opacity={0.35 * wrap} />
        </Svg>
      </SlowZoom>
      {/* price tag */}
      <div style={{ position: "absolute", left: 300, top: 160, opacity: tag, rotate: "-6deg", scale: String(lerp(1.2, 1, tag)) }}>
        <div style={{ background: colors.parchment, border: `4px solid ${colors.ink}`, borderRadius: 12, padding: "14px 34px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 64, color: colors.ink, boxShadow: "6px 8px 0 rgba(0,0,0,0.35)" }}>
          $
        </div>
      </div>
    </GridBackground>
  );
};

/** 125: the plant-wide checklist with growing cost bars; a red pen strikes winterization. */
export const Shot125: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(125);
  const rows: [string, number][] = [
    ["Wrap every sensing line", 0.35],
    ["Heat tracing", 0.55],
    ["Wind walls", 0.7],
    ["Spare parts for −20°F", 0.45],
  ];
  const every = at(125, "S170:every#2");
  const cut = at(125, "S170:cut");
  const grow = ramp(f, every - 6, every + 50, 0, 1, Easing.out(Easing.cubic));
  const strike = ramp(f, cut - 10, cut + 12, 0, 1, Easing.inOut(Easing.quad));
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06} origin="50% 40%">
        <Center style={{ paddingBottom: 90 }}>
          <div style={{ width: 1280, background: colors.parchment, border: `5px solid ${colors.ink}`, borderRadius: 14, padding: "40px 56px 50px", boxShadow: "10px 12px 0 rgba(0,0,0,0.35)", position: "relative" }}>
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, letterSpacing: 4, color: colors.ink, display: "flex", justifyContent: "space-between" }}>
              <span>WINTERIZATION</span>
              <span style={{ color: colors.redBright, opacity: ramp(f, every - 4, every + 8) }}>× EVERY PLANT</span>
            </div>
            <div style={{ height: 4, background: colors.ink, margin: "18px 0 26px" }} />
            {rows.map(([label, cost], i) => (
              <div key={label} style={{ display: "flex", alignItems: "center", gap: 30, height: 84, opacity: ramp(f, 4 + i * 8, 14 + i * 8) }}>
                <div style={{ width: 600, fontFamily: fonts.sans, fontSize: 42, color: colors.ink }}>{label}</div>
                <div style={{ height: 40, width: lerp(40, 520, grow) * cost, background: colors.redBright, borderRadius: 6, opacity: 0.85 }} />
                <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, color: colors.redBright, opacity: grow }}>{"$".repeat(1 + Math.round(cost * 4 * grow))}</div>
              </div>
            ))}
            {/* the red pen strike */}
            <svg width={1280} height={500} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
              <path d="M40,64 Q500,40 1240,58" stroke={colors.redBright} strokeWidth={12} fill="none" strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - strike} />
              <path d="M70,140 L1200,470" stroke={colors.redBright} strokeWidth={10} fill="none" strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, cut + 4, cut + 20)} opacity={0.9} />
            </svg>
          </div>
        </Center>
      </SlowZoom>
    </GridBackground>
  );
};

/** 126: until the night it isn't: the bare line freezes. */
export const Shot126: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(126);
  const ice = ramp(f, 2, d - 14, 0, 1, Easing.inOut(Easing.quad));
  return (
    <GridBackground>
      <AbsoluteFill style={{ background: `rgba(120,180,230,${0.08 * ice})` }} />
      <SlowZoom durationInFrames={d} from={1.12} to={1.2} origin="40% 45%">
        <SensingLine ice={ice} haywire={0} trip={0} />
      </SlowZoom>
    </GridBackground>
  );
};

/** One "A → B" dependency row. */
const DepRow: React.FC<{ a: string; b: string; p: number }> = ({ a, b, p }) => (
  <div style={{ display: "flex", alignItems: "center", gap: 36, opacity: p, translate: `${(1 - p) * -40}px 0px` }}>
    <div style={{ width: 340, textAlign: "right", fontFamily: fonts.mono, fontWeight: 600, fontSize: 64, color: colors.white, letterSpacing: 4 }}>{a}</div>
    <svg width={220} height={60} viewBox="0 0 220 60">
      <line x1={10} y1={30} x2={10 + 180 * p} y2={30} stroke={colors.window} strokeWidth={10} strokeLinecap="round" />
      <path d={`M${170 * p + 20},10 L${170 * p + 50},30 L${170 * p + 20},50`} stroke={colors.window} strokeWidth={10} fill="none" strokeLinecap="round" strokeLinejoin="round" opacity={p} />
    </svg>
    <div style={{ width: 420, fontFamily: fonts.mono, fontWeight: 600, fontSize: 64, color: colors.window, letterSpacing: 4 }}>{b}</div>
  </div>
);

/** 128: gas needs power; power needs gas; water needs power; hospitals need fuel. */
export const Shot128: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(128);
  const rows: [string, string, string][] = [
    ["POWER", "GAS", "S174"],
    ["GAS", "POWER", "S175"],
    ["POWER", "WATER", "S176"],
    ["FUEL", "HOSPITALS", "S177"],
  ];
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06}>
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", gap: 40, paddingBottom: 110 }}>
          {rows.map(([a, b, cue]) => {
            const t = at(128, cue);
            return <DepRow key={cue} a={a} b={b} p={ramp(f, t - 6, t + 12, 0, 1, Easing.out(Easing.cubic))} />;
          })}
        </AbsoluteFill>
      </SlowZoom>
      <TopTag from={4} color={colors.window}>
        A NEEDS B
      </TopTag>
    </GridBackground>
  );
};

/** 129: a backup generator whose own fuel pump is plugged into the dead grid: red X. */
export const Shot129: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(129);
  const x = at(129, "S178:isnt");
  const px = ramp(f, x - 4, x + 10, 0, 1, Easing.out(Easing.back(1.6)));
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06}>
        <Svg>
          {/* dead grid: dark tower and slack lines */}
          <g opacity={0.9}>
            <path d="M1380,760 L1460,260 L1500,260 L1580,760" stroke="#4a5470" strokeWidth={10} fill="none" />
            <path d="M1360,320 L1600,320 M1390,420 L1570,420" stroke="#4a5470" strokeWidth={10} />
            <path d="M1360,320 Q1200,400 1040,330" stroke="#3a4766" strokeWidth={5} fill="none" />
            <text x={1480} y={220} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={40} fill="#6a7690">
              GRID: DOWN
            </text>
          </g>
          {/* backup generator */}
          <rect x={280} y={470} width={560} height={290} rx={16} fill={colors.gold} stroke="#0b0f1c" strokeWidth={6} />
          {Array.from({ length: 6 }, (_, i) => (
            <rect key={i} x={320 + i * 44} y={510} width={20} height={120} rx={6} fill="#9a7224" />
          ))}
          <text x={680} y={590} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={42} fill="#0b1329">
            BACKUP
          </text>
          {/* its cord runs to the dead grid */}
          <path d="M840,640 C980,640 1000,760 1180,760 S1380,700 1400,700" stroke="#8a93a6" strokeWidth={12} fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, 6, 40)} strokeLinecap="round" />
          <rect x={1384} y={680} width={50} height={44} rx={6} fill="#e9e2cf" stroke="#0b0f1c" strokeWidth={4} opacity={ramp(f, 36, 42)} />
          <rect y={760} width={1920} height={320} fill="#1a2236" />
          {/* red X */}
          <g transform={`translate(560,610) scale(${px})`} opacity={clamp(px)}>
            <path d="M-170,-170 L170,170 M170,-170 L-170,170" stroke={colors.hzRed} strokeWidth={40} strokeLinecap="round" />
          </g>
        </Svg>
      </SlowZoom>
    </GridBackground>
  );
};

/** 131: report after report lands on the pile. */
export const Shot131: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(131);
  const years = ["2011", "2014", "2018", "2021", "2022"];
  const step = (d - 50) / years.length;
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06} origin="50% 60%">
        <AbsoluteFill>
          {years.map((y, i) => {
            const t = 8 + i * step;
            const p = ramp(f, t, t + 14, 0, 1, Easing.out(Easing.cubic));
            const rot = [-5, 3, -2, 6, -3][i];
            return (
              <div
                key={y}
                style={{
                  position: "absolute",
                  left: 960 - 280 + [0, 30, -20, 15, -10][i],
                  top: 640 - i * 66 - (1 - p) * 500,
                  width: 560,
                  height: 140,
                  background: i % 2 ? "#e8e2d2" : "#f4efe2",
                  border: `4px solid ${colors.ink}`,
                  borderRadius: 8,
                  rotate: `${rot}deg`,
                  opacity: clamp(p * 2),
                  boxShadow: "6px 8px 0 rgba(0,0,0,0.35)",
                  display: "flex",
                  alignItems: "center",
                  padding: "0 30px",
                  gap: 28,
                  boxSizing: "border-box",
                }}
              >
                <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 64, color: colors.ink }}>{y}</div>
                <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 24, color: "#5b4520", letterSpacing: 2, lineHeight: 1.3 }}>
                  COLD WEATHER REPORT
                  <br />
                  RECOMMENDATIONS
                </div>
              </div>
            );
          })}
        </AbsoluteFill>
      </SlowZoom>
      <div style={{ position: "absolute", top: 90, width: "100%", display: "flex", justifyContent: "center" }}>
        <HappenedTag text="THIS HAPPENED: REPORT AFTER REPORT" from={14} />
      </div>
    </GridBackground>
  );
};

/** 132: a report lying on a frozen pipe. */
export const Shot132: React.FC = () => {
  const d = shotLen(132);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.02} to={1.1}>
        <Pipe ice={1} burst={0} />
        <div style={{ position: "absolute", left: 700, top: 330, width: 520, height: 130, background: "#f4efe2", border: `4px solid ${colors.ink}`, borderRadius: 8, rotate: "-3deg", boxShadow: "6px 8px 0 rgba(0,0,0,0.35)", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, letterSpacing: 3, color: colors.ink }}>
          RECOMMENDATIONS
        </div>
      </SlowZoom>
    </GridBackground>
  );
};

/** 133: a budget line with no name; a name gets written in. */
export const Shot133: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(133);
  const w = at(133, "S183:budget");
  const write = ramp(f, w - 4, w + 26, 0, 1, Easing.inOut(Easing.quad));
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06}>
        <Center style={{ paddingBottom: 90 }}>
          <div style={{ width: 1300, background: colors.parchment, border: `5px solid ${colors.ink}`, borderRadius: 14, padding: "40px 56px", boxShadow: "10px 12px 0 rgba(0,0,0,0.35)", fontFamily: fonts.mono, color: colors.ink }}>
            <div style={{ display: "flex", fontWeight: 600, fontSize: 30, letterSpacing: 3, color: "#5b4520" }}>
              <div style={{ width: 560 }}>ITEM</div>
              <div style={{ width: 260 }}>BUDGET</div>
              <div>OWNER</div>
            </div>
            <div style={{ height: 3, background: colors.ink, margin: "14px 0 26px" }} />
            <div style={{ display: "flex", alignItems: "flex-end", fontSize: 44 }}>
              <div style={{ width: 560 }}>Winterize plants</div>
              <div style={{ width: 260 }}>$$$</div>
              <div style={{ position: "relative", width: 360, height: 70, borderBottom: `4px solid ${colors.ink}` }}>
                <div style={{ position: "absolute", left: 10, bottom: 2, fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 600, fontSize: 64, color: "#1d3f8a", clipPath: `inset(0 ${100 - write * 100}% 0 0)`, whiteSpace: "nowrap" }}>
                  Somebody
                </div>
              </div>
            </div>
          </div>
        </Center>
      </SlowZoom>
    </GridBackground>
  );
};
