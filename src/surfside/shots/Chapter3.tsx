import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Label } from "../../grid/ui";
import { BeachScene, camAt } from "../three/Beach";
import { colors, fonts } from "../theme";
import { Doc, Mark, QuoteCard, Stamp } from "./cards";
import { at, beatAt, Blueprint, ramp, shotLen, TopTag } from "./common";
import { BarsTop, MarginBars, PlanView, SL, SlabSection } from "./diagrams";
import { Dark } from "./kit";

const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** 19: load arrows funnel into the column top. */
const Shot19: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <SlabSection loads={ramp(f, 16, shotLen(19) - 20)} ring={ramp(f, shotLen(19) - 40, shotLen(19) - 10)} />
      <TopTag from={10} size={46}>
        LOAD FUNNELS INTO THE COLUMN
      </TopTag>
    </Blueprint>
  );
};

/** 20: cracks open in a cone; the slab breaks free. */
const Shot20: React.FC = () => {
  const f = useCurrentFrame();
  const c = at(20, "S30:cracks");
  return (
    <Blueprint>
      <SlabSection crack={ramp(f, c - 4, c + 30)} drop={ramp(f, at(20, "S30:breaks"), at(20, "S30:breaks") + 14, 0, 8)} />
      <TopTag from={c} size={46}>
        CRACKS IN A CONE
      </TopTag>
    </Blueprint>
  );
};

/** 21: the slab slides down the column; then the name. */
const Shot21: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(21, 0);
  const drop = ramp(f, 0, 70, 8, 130);
  return (
    <Blueprint>
      <SlabSection crack={1} drop={drop} />
      {f > b - 6 ? <Label text="PUNCHING SHEAR FAILURE" x={1420} y={260} pinX={SL.colX1 + 90} pinY={SL.top + 70 + drop * 0.5} from={b} fontSize={40} /> : null}
    </Blueprint>
  );
};

/** 22: the safety margin: strength well above load. */
const Shot22: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <MarginBars demand={0.36} capacity={ramp(f, 20, 90, 0.36, 0.86)} p={ramp(f, 0, 18)} gapLabel="SAFETY MARGIN" gapP={ramp(f, 80, 96)} base={860} height={620} />
    </Blueprint>
  );
};

/** 23: not +10%; much more. */
const Shot23: React.FC = () => {
  const f = useCurrentFrame();
  const m = at(23, "S36");
  const cap = interpolate(f, [m - 4, m + 16], [0.4, 0.86], { ...C });
  return (
    <Blueprint>
      <MarginBars demand={0.36} capacity={cap} base={860} height={620} />
      <div style={{ position: "absolute", left: 1290, top: 860 - 0.4 * 620 - 40, fontFamily: fonts.mono, fontWeight: 600, fontSize: 54, color: colors.white, opacity: ramp(f, 4, 12) * (1 - ramp(f, m + 6, m + 14)) }}>
        +10%
        <div style={{ position: "absolute", left: -10, right: -10, top: "50%", height: 8, background: colors.redBright, scale: `${ramp(f, 14, 24)} 1`, transformOrigin: "left" }} />
      </div>
      <TopTag from={m} size={50}>
        NOT +10%. MUCH MORE.
      </TopTag>
    </Blueprint>
  );
};

/** A chip that drops into place at `t`. */
const Chip: React.FC<{ text: string; x: number; y: number; t: number; color?: string }> = ({ text, x, y, t, color = colors.gold }) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [t, t + 12], [0, 1], C);
  return (
    <div style={{ position: "absolute", left: x, top: y - (1 - p) * 120, translate: "-50% -50%", opacity: p, background: "rgba(8,12,24,0.9)", border: `3px solid ${color}`, color, fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, letterSpacing: 2, padding: "8px 18px", whiteSpace: "nowrap" }}>
      {text}
    </div>
  );
};

/** 24: what the margin is for. */
const Shot24: React.FC = () => {
  const base = 860;
  const h = 620;
  return (
    <Blueprint>
      <MarginBars demand={0.36} capacity={0.86} base={base} height={h} gapLabel="" />
      <Chip text="EXTRA WEIGHT" x={1480} y={base - 0.42 * h} t={at(24, "S37:weight") - 4} />
      <Chip text="A MISTAKE ON SITE" x={1480} y={base - 0.58 * h} t={at(24, "S37:mistake") - 4} />
      <Chip text="40 YEARS OF SALT AIR" x={1480} y={base - 0.74 * h} t={at(24, "S37:salt") - 4} />
      <TopTag from={6} size={44}>
        THE MARGIN IS FOR THE UNPLANNED
      </TopTag>
    </Blueprint>
  );
};

const DOT_COLORS = (() => {
  // 7 × 5 column positions on the deck: mostly yellow and red, a few green.
  const r = colors.redBright;
  const y = "#e8b923";
  const g = colors.ok;
  return [y, r, r, y, r, y, g, r, y, r, r, r, y, r, y, r, r, y, r, r, y, g, y, r, r, r, y, r, y, r, y, r, y, g, y];
})();

/** 25: the independent design check of the pool deck. */
const Shot25: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <PlanView labels={ramp(f, 0, 16)} oy={40} />
      <Stamp text="DESIGN CHECK" at={40} x={1200} y={700} size={60} rot={-8} color={colors.gold} />
      <TopTag from={10} size={42} top={40}>
        INDEPENDENT DESIGN CHECK (FOR NIST)
      </TopTag>
    </Blueprint>
  );
};

/** 26: shortfalls at almost every deck column. */
const Shot26: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <PlanView labels={0.4} dots={DOT_COLORS} dotsP={ramp(f, 4, 80)} oy={40} />
      <TopTag from={20} size={44} top={40}>
        SHORTFALLS ALMOST EVERYWHERE
      </TopTag>
    </Blueprint>
  );
};

/** Strength meter against the code requirement (100%). */
const Meter: React.FC<{ value: number; p?: number; y?: number; label?: string }> = ({ value, p = 1, y = 560, label = "STRENGTH vs. CODE" }) => {
  const x0 = 360;
  const w = 1200;
  return (
    <AbsoluteFill style={{ opacity: p }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={x0} y={y - 50} width={w} height={100} fill="rgba(255,255,255,0.06)" stroke={colors.white} strokeWidth={4} />
        <rect x={x0} y={y - 50} width={w * value} height={100} fill={value < 0.6 ? colors.redBright : colors.capacity} />
        <line x1={x0 + w} y1={y - 90} x2={x0 + w} y2={y + 90} stroke={colors.white} strokeWidth={6} strokeDasharray="14 10" />
        <text x={x0 + w} y={y - 110} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={32} fill={colors.white}>
          CODE 100%
        </text>
        <text x={x0} y={y + 100} fontFamily={fonts.mono} fontWeight={600} fontSize={32} fill={colors.white} letterSpacing={3}>
          {label}
        </text>
        <text x={x0 + w * value - 20} y={y + 14} textAnchor="end" fontFamily={fonts.mono} fontWeight={600} fontSize={40} fill="#fff">
          {Math.round(value * 100)}%
        </text>
      </svg>
    </AbsoluteFill>
  );
};

/** 27: in some places, less than half the code's strength. */
const Shot27: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <Meter value={ramp(f, 10, 60, 0.02, 0.47)} p={ramp(f, 0, 10)} />
      <TopTag from={30} size={44}>
        {"< 50% OF CODE STRENGTH (SOME PLACES)"}
      </TopTag>
    </Blueprint>
  );
};

/** 28: as drawn vs. as built. */
const Shot28: React.FC = () => {
  const f = useCurrentFrame();
  const a = ramp(f, 2, 18);
  const b = ramp(f, 16, 32);
  const panel = (x: number, p: number, title: string, color: string, blueprint: boolean) => (
    <div style={{ position: "absolute", left: x, top: 520, width: 700, height: 480, translate: `-50% ${-50 + (1 - p) * 10}%`, opacity: p, background: blueprint ? "#1d4f8a" : "#3a3f48", border: `4px solid ${color}`, boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", backgroundImage: blueprint ? "linear-gradient(rgba(255,255,255,0.12) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.12) 1px, transparent 1px)" : undefined, backgroundSize: "40px 40px" }}>
      <svg width={700} height={480} style={{ position: "absolute" }}>
        <rect x={80} y={170} width={540} height={70} fill={blueprint ? "none" : colors.concrete} stroke={blueprint ? "#e9f1fb" : "#14161c"} strokeWidth={4} />
        <rect x={300} y={240} width={100} height={180} fill={blueprint ? "none" : colors.concrete} stroke={blueprint ? "#e9f1fb" : "#14161c"} strokeWidth={4} />
        <line x1={100} y1={blueprint ? 182 : 196} x2={600} y2={blueprint ? 182 : 196} stroke={blueprint ? colors.drawn : colors.built} strokeWidth={6} strokeDasharray={blueprint ? "16 8" : undefined} />
      </svg>
      <div style={{ position: "absolute", top: 24, width: "100%", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, letterSpacing: 5, color }}>{title}</div>
    </div>
  );
  return (
    <Blueprint>
      {panel(560, a, "AS DRAWN", colors.drawn, true)}
      {panel(1360, b, "AS BUILT", colors.built, false)}
      <div style={{ position: "absolute", left: 960, top: 520, translate: "-50% -50%", fontFamily: fonts.serif, fontWeight: 700, fontSize: 80, color: colors.white, opacity: b }}>≠</div>
    </Blueprint>
  );
};

/** 29: the top steel, drawn at 3/4 in, built about 2 in down. */
const Shot29: React.FC = () => {
  const f = useCurrentFrame();
  const zs = ramp(f, 0, 60, 1, 2.3);
  const zoom = { s: zs, cx: ramp(f, 0, 60, 960, 1250), cy: ramp(f, 0, 60, 470, 360) };
  const t = at(29, "S42:about");
  return (
    <Blueprint>
      <SlabSection zoom={zoom} rebar={f < t ? "drawn" : "both"} cover={ramp(f, 70, 90)} />
      <TopTag from={20} size={40}>
        TOP STEEL: 3/4 IN → ~2 IN (2 CM → 5 CM)
      </TopTag>
      <div style={{ position: "absolute", left: 120, top: 190, fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, letterSpacing: 2, color: colors.drawn, opacity: ramp(f, 40, 52) }}>- - - AS DRAWN</div>
      <div style={{ position: "absolute", left: 120, top: 235, fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, letterSpacing: 2, color: colors.built, opacity: ramp(f, t, t + 12) }}>——— AS BUILT (NIST)</div>
    </Blueprint>
  );
};

/** 30: a difference you'd never see from the pool; then the strength drops. */
const Shot30: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(30, 0);
  const cam = camAt({ position: [10, 30, 52], target: [-8, 0, 30], fov: 40 }, { position: [6, 26, 48], target: [-8, 0, 30], fov: 40 }, shotLen(30), f);
  return (
    <AbsoluteFill>
      <BeachScene camera={cam} deck={{ sunbather: true }} />
      {f > b - 6 ? (
        <AbsoluteFill style={{ background: "rgba(8,14,32,0.72)", opacity: ramp(f, b - 6, b + 4) }}>
          <Meter value={ramp(f, b, b + 30, 1, 0.6)} label="SLAB STRENGTH OVER THE COLUMN" />
          <TopTag from={b + 10} size={50}>
            MUCH WEAKER
          </TopTag>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** 31: four bars over the column on the drawings; NIST found two. */
const Shot31: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(31, 0);
  return (
    <Blueprint>
      <BarsTop bars={f < b ? 4 : 2} fade={ramp(f, b, b + 20)} p={ramp(f, 0, 14)} />
      <TopTag from={10} size={42} top={40}>
        {f < b ? "DRAWINGS: 4 BARS OVER THE COLUMN" : "FOUND: 2"}
      </TopTag>
    </Blueprint>
  );
};

/** 32: the remaining bars spread wider. */
const Shot32: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <BarsTop bars={2} fade={1} spread={ramp(f, 10, 60)} dim={ramp(f, 50, 66)} />
      <TopTag from={20} size={44} top={40}>
        SPACING 20–40% WIDER THAN DRAWN
      </TopTag>
    </Blueprint>
  );
};

/** 33: approved? inspected? */
const Shot33: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(33, 0);
  return (
    <Blueprint>
      <Doc
        title="CHANGE TO THE DESIGN"
        sub="POOL DECK · TOP STEEL"
        p={ramp(f, 0, 12)}
        size={44}
        rows={[
          { text: "APPROVED BY ENGINEER:   ☐", at: 8 },
          { text: "INSPECTED BY:  ____________", at: b, mark: "blank" },
          { text: "DATE:  ____________", at: b + 6, mark: "blank" },
        ]}
      />
      <div style={{ position: "absolute", left: 1590, top: 230, fontFamily: fonts.serif, fontWeight: 700, fontSize: 130, color: colors.gold, opacity: ramp(f, 6, 14) }}>?</div>
    </Blueprint>
  );
};

/** 34: the file drawer is empty. */
const Shot34: React.FC = () => {
  const f = useCurrentFrame();
  const o = ramp(f, 2, 16);
  return (
    <Dark>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={660} y={220} width={600} height={600} fill="#5b6270" stroke="#14161c" strokeWidth={6} />
        {[0, 1, 2].map((i) => (
          <rect key={i} x={690} y={230 + i * 200} width={540} height={170} fill="#6f7786" stroke="#14161c" strokeWidth={5} />
        ))}
        <g transform={`translate(0 ${o * 150})`}>
          <rect x={690} y={430} width={540} height={170} fill="#7e8695" stroke="#14161c" strokeWidth={5} />
          <rect x={710} y={440} width={500} height={60} fill="#2a2e36" />
          <rect x={900} y={500} width={120} height={22} rx={8} fill="#c9ccd3" stroke="#14161c" strokeWidth={4} />
        </g>
      </svg>
      <TopTag from={10} size={54} top={70}>
        NO RECORDS
      </TopTag>
    </Dark>
  );
};

/** 35: the engineering rule, and what happened here. */
const Shot35: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(35, 0);
  return (
    <Dark>
      <QuoteCard quote={<>If it isn't written down,<br />it didn't happen.</>} by="AN ENGINEERING RULE" />
      {f > b - 4 ? (
        <div style={{ position: "absolute", left: 960, top: 800, translate: "-50% 0", display: "flex", gap: 120, fontFamily: fonts.mono, fontWeight: 600, fontSize: 46, letterSpacing: 3, color: colors.white }}>
          <div style={{ position: "relative", paddingRight: 90, opacity: ramp(f, b, b + 10) }}>
            HAPPENED
            <div style={{ position: "absolute", right: 35, top: "50%" }}><Mark x={0} y={0} kind="check" p={ramp(f, b + 4, b + 14)} size={70} /></div>
          </div>
          <div style={{ position: "relative", paddingRight: 90, opacity: ramp(f, b + 24, b + 34) }}>
            WRITTEN DOWN
            <div style={{ position: "absolute", right: 35, top: "50%" }}><Mark x={0} y={0} kind="cross" p={ramp(f, b + 30, b + 40)} size={70} /></div>
          </div>
        </div>
      ) : null}
    </Dark>
  );
};

/** 36: on day one, very little to spare. */
const Shot36: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <MarginBars demand={0.8} capacity={ramp(f, 4, 40, 0.86, 0.84)} gapLabel="MARGIN" gapP={ramp(f, 30, 44)} base={860} height={620} />
      <TopTag from={10} size={46}>
        DAY ONE: VERY LITTLE TO SPARE
      </TopTag>
    </Blueprint>
  );
};

/** 37: NIST's words. */
const Shot37: React.FC = () => (
  <Dark>
    <QuoteCard quote={<>“The margins against failure were<br />too narrow from the start.”</>} by="NIST · JUNE 2026" size={68} />
  </Dark>
);

export const CH3: Record<number, React.FC> = {
  19: Shot19, 20: Shot20, 21: Shot21, 22: Shot22, 23: Shot23, 24: Shot24, 25: Shot25, 26: Shot26, 27: Shot27, 28: Shot28,
  29: Shot29, 30: Shot30, 31: Shot31, 32: Shot32, 33: Shot33, 34: Shot34, 35: Shot35, 36: Shot36, 37: Shot37,
};
