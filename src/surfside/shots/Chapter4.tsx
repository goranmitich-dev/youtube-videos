import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { shotByNumber } from "../data";
import { REMIND_FROM, remindClicks } from "../remind";
import { BeachScene, camAt } from "../three/Beach";
import { colors, fonts } from "../theme";
import { Doc, Stamp } from "./cards";
import { at, beatAt, Blueprint, ramp, shotLen, TopTag } from "./common";
import { MarginBars, mix, PlanView, SL, SlabSection } from "./diagrams";
import { ChapterOpen } from "./kit";

const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const OUT = "#14161c";

/** Year counter, top-right. */
const Year: React.FC<{ year: string; p?: number }> = ({ year, p = 1 }) => (
  <div style={{ position: "absolute", top: 70, right: 80, opacity: p, background: "rgba(0,0,0,0.75)", border: "2px solid rgba(255,255,255,0.3)", padding: "8px 24px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 52, color: colors.gold, letterSpacing: 3 }}>{year}</div>
);

/** 38: chapter card; then the load creeps up as the years go by. */
const Shot38: React.FC = () => {
  const f = useCurrentFrame();
  const until = 50;
  const b = beatAt(38, 0);
  const yr = Math.round(interpolate(f, [until, shotLen(38)], [1981, 1993], C));
  return (
    <ChapterOpen title="FORTY YEARS OF SMALL ADDITIONS" sub="1981 → 2021" until={until}>
      <Blueprint>
        <MarginBars demand={ramp(f, b, shotLen(38), 0.8, 0.815)} capacity={0.84} base={860} height={620} />
        <Year year={String(yr)} />
        <TopTag from={b} size={46}>
          WEIGHT ADDED OVER TIME
        </TopTag>
      </Blueprint>
    </ChapterOpen>
  );
};

/** 39: big planters with palm trees appear on the deck. */
const Shot39: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [20, 26, 80], target: [-12, 0, 36], fov: 42 }, { position: [14, 22, 74], target: [-12, 0, 36], fov: 42 }, shotLen(39), f);
  return (
    <AbsoluteFill>
      <BeachScene camera={cam} deck={{ planters: ramp(f, 6, 70) }} />
      <TopTag from={20} size={50}>
        PLANTERS + PALM TREES
      </TopTag>
    </AbsoluteFill>
  );
};

/** 40: not on the drawings. */
const Shot40: React.FC = () => (
  <Blueprint>
    <PlanView labels={0.6} oy={40} />
    <Stamp text="NOT ON THE DRAWINGS" at={8} x={900} y={620} size={64} rot={-7} />
  </Blueprint>
);

/** 41: fifteen years in: cracks, leaks and rust. */
const Shot41: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <SlabSection aged={ramp(f, 0, 60)} rust={ramp(f, 20, 140)} planter={1} />
      <Year year="~1996" p={ramp(f, 0, 10)} />
      <TopTag from={10} size={44}>
        ~15 YEARS IN: CRACKS, LEAKS, RUST
      </TopTag>
    </Blueprint>
  );
};

/** 42: the repair: waterproofing, a sand bed and pavers stack on the slab. */
const Shot42: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <SlabSection aged={0.6} rust={0.3} planter={1} layers={ramp(f, 4, 90, 0, 3)} />
      <TopTag from={8} size={42}>
        NEW WATERPROOFING · SAND · PAVERS
      </TopTag>
    </Blueprint>
  );
};

/** 43: more weight, same strength. */
const Shot43: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <MarginBars demand={ramp(f, 10, 90, 0.815, 0.835)} capacity={0.84} base={860} height={620} gapLabel="MARGIN" gapP={1 - ramp(f, 60, 90)} />
      <TopTag from={8} size={46}>
        MORE WEIGHT · SAME STRENGTH
      </TopTag>
    </Blueprint>
  );
};

/** 44: a drop of water falls onto the section. */
const Shot44: React.FC = () => {
  const f = useCurrentFrame();
  const y = interpolate(f, [4, 28], [80, SL.top - 60], { ...C });
  const splash = ramp(f, 28, 40);
  return (
    <Blueprint>
      <SlabSection aged={0.6} rust={0.3} layers={3} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {f < 30 ? <path d={`M 960 ${y - 40} Q 990 ${y} 960 ${y + 14} Q 930 ${y} 960 ${y - 40} Z`} fill={colors.water} /> : null}
        {splash > 0 ? <ellipse cx={960} cy={SL.top - 58} rx={60 * splash} ry={10 * splash} fill={colors.water} opacity={1 - splash * 0.5} /> : null}
      </svg>
      <TopTag from={20} size={50}>
        THE WATER
      </TopTag>
    </Blueprint>
  );
};

/** Close-up of one bar in concrete: water seeps in, the bar rusts and swells, the concrete cracks. */
export const Corrosion: React.FC<{ water: number; rust: number; crack: number }> = ({ water, rust, crack }) => {
  const bx = 520;
  const by = 560;
  const r = 34 + rust * 14;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      <rect x={180} y={300} width={680} height={520} fill={mix(colors.concrete, colors.concreteOld, water)} stroke={OUT} strokeWidth={6} />
      <text x={200} y={290} fontFamily={fonts.mono} fontWeight={600} fontSize={28} fill={colors.white} letterSpacing={3} opacity={0.75}>
        CONCRETE · STEEL BAR (CLOSE-UP)
      </text>
      {/* water seeping down from the top surface */}
      {Array.from({ length: 14 }, (_, i) => {
        const x = 210 + ((i * 47) % 620);
        const d = Math.min(1, water * 1.3 - (i % 4) * 0.08);
        return d > 0 ? <circle key={i} cx={x} cy={310 + d * (by - 330) * (0.6 + ((i * 7) % 5) * 0.1)} r={7} fill={colors.water} opacity={0.85} /> : null;
      })}
      {/* rust halo */}
      {rust > 0 ? <circle cx={bx} cy={by} r={r + 18} fill={colors.rust} opacity={0.45 * rust} /> : null}
      <circle cx={bx} cy={by} r={r} fill={mix(colors.rebar, "#b5652e", rust)} stroke={OUT} strokeWidth={5} />
      {/* cracks from the bar toward the surface */}
      {crack > 0 ? (
        <g stroke={OUT} strokeWidth={5} fill="none" strokeLinecap="round">
          <path d={`M ${bx} ${by - r} l -30 ${-(by - r - 300) * crack * 0.5} l 18 ${-(by - r - 300) * crack * 0.5}`} />
          <path d={`M ${bx + r} ${by} l ${160 * crack} -40`} />
          <path d={`M ${bx - r} ${by + 10} l ${-140 * crack} 50`} />
        </g>
      ) : null}
    </svg>
  );
};

const STEPS = ["DRY CONCRETE PROTECTS THE STEEL", "SALT WATER SOAKS IN → RUST", "RUST SWELLS → CONCRETE CRACKS", "CRACKS LET IN MORE WATER"];

/** The cycle: four steps on the right, the active one lit; `turn` spins the loop arrow. */
const Cycle: React.FC<{ step: number; turn?: number }> = ({ step, turn = 0 }) => (
  <AbsoluteFill>
    {STEPS.map((s, i) => {
      const on = Math.min(1, Math.max(0, step - i));
      return (
        <div key={s} style={{ position: "absolute", left: 960, top: 330 + i * 120, width: 740, fontFamily: fonts.mono, fontWeight: 600, fontSize: 29, letterSpacing: 1, padding: "14px 22px", color: on > 0.5 ? colors.ink : "rgba(244,239,226,0.45)", background: on > 0.5 ? colors.parchment : "rgba(255,255,255,0.05)", border: `3px solid ${on > 0.5 ? colors.gold : "rgba(255,255,255,0.2)"}`, opacity: 0.4 + 0.6 * on }}>
          {i + 1} · {s}
        </div>
      );
    })}
    <svg width={1920} height={1080} style={{ position: "absolute", opacity: Math.min(1, Math.max(0, step - 3)) }}>
      {/* loop arrow: from step 4 back up to step 1 */}
      <path d="M 1720 742 C 1840 742, 1840 372, 1730 372" fill="none" stroke={colors.water} strokeWidth={10} strokeDasharray="30 16" strokeDashoffset={-turn * 460} />
      <path d="M 1748 350 L 1716 372 L 1748 394 Z" fill={colors.water} />
    </svg>
  </AbsoluteFill>
);

/** 45–48: the corrosion cycle, step by step (global frames since shot 45). */
const corrosionAt = (g: number) => {
  const s46 = shotByNumber(46).from - shotByNumber(45).from;
  const s47 = shotByNumber(47).from - shotByNumber(45).from;
  return {
    water: ramp(g, s46 - 10, s46 + 40),
    rust: ramp(g, s46 + 30, s47 + 30),
    crack: ramp(g, s47 + 20, s47 + 70),
    step: g < s46 ? 1 : g < s47 ? 2 : g < s47 + 80 ? 3 : 4,
  };
};

const CycleShot: React.FC<{ n: number; tag: string; turn?: boolean }> = ({ n, tag, turn }) => {
  const f = useCurrentFrame();
  const g = f + shotByNumber(n).from - shotByNumber(45).from;
  const c = corrosionAt(g);
  return (
    <Blueprint>
      <Corrosion water={c.water} rust={c.rust} crack={c.crack} />
      <Cycle step={turn ? 4 : c.step} turn={turn ? f / 90 : 0} />
      <TopTag from={6} size={44}>
        {tag}
      </TopTag>
    </Blueprint>
  );
};

const Shot45: React.FC = () => <CycleShot n={45} tag="DRY CONCRETE PROTECTS STEEL" />;
const Shot46: React.FC = () => <CycleShot n={46} tag="SALT WATER → RUST" />;
const Shot47: React.FC = () => <CycleShot n={47} tag="RUST SWELLS → CRACKS → MORE WATER" />;
const Shot48: React.FC = () => <CycleShot n={48} tag="WATER IS PATIENT" turn />;

/** 49: the 2018 inspection; then the waterproofing, flat, with rain pooling on it. */
const Shot49: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(49, 0);
  const sw = ramp(f, b - 6, b + 8);
  return (
    <Blueprint>
      {sw < 1 ? (
        <AbsoluteFill style={{ opacity: 1 - sw }}>
          <Doc
            title="Structural Field Survey Report"
            sub="2018 · ENGINEERING INSPECTION (EXCERPT)"
            p={ramp(f, 0, 14)}
            w={1300}
            size={34}
            rows={[
              { text: "Pool deck waterproofing: laid flat, not sloped", at: 40, mark: "hl" },
              { text: "Water does not drain from the slab", at: 90 },
              { text: "Concrete deterioration below the deck", at: 130 },
              { text: "Error from the original construction", at: 160 },
            ]}
          />
          <TopTag from={10} size={46}>
            2018 INSPECTION
          </TopTag>
        </AbsoluteFill>
      ) : null}
      {sw > 0 ? (
        <AbsoluteFill style={{ opacity: sw }}>
          <SlabSection aged={0.7} rust={0.4} layers={1} puddle={ramp(f, b + 20, b + 90)} />
          <Rain p={1 - ramp(f, b + 80, b + 110)} f={f} />
          <TopTag from={b + 4} size={44}>
            WATERPROOFING: FLAT, NOT SLOPED
          </TopTag>
        </AbsoluteFill>
      ) : null}
    </Blueprint>
  );
};

const Rain: React.FC<{ p: number; f: number }> = ({ p, f }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
    {Array.from({ length: 40 }, (_, i) => {
      const x = 220 + ((i * 97) % 1480);
      const y = 120 + ((f * 14 + i * 53) % 240);
      return <line key={i} x1={x} y1={y} x2={x - 6} y2={y + 26} stroke={colors.water} strokeWidth={4} opacity={0.8} />;
    })}
  </svg>
);

/** 50: the water sits on the slab; the sun dries it slowly. */
const Shot50: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <SlabSection aged={0.75} rust={ramp(f, 0, shotLen(50), 0.4, 0.6)} layers={1} puddle={ramp(f, 40, shotLen(50), 1, 0.35)} />
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: ramp(f, 20, 40) }}>
        <circle cx={1600} cy={190} r={60} fill="#f2c230" />
        {Array.from({ length: 10 }, (_, i) => {
          const a = (i / 10) * Math.PI * 2 + f / 60;
          return <line key={i} x1={1600 + Math.cos(a) * 80} y1={190 + Math.sin(a) * 80} x2={1600 + Math.cos(a) * 110} y2={190 + Math.sin(a) * 110} stroke="#f2c230" strokeWidth={8} strokeLinecap="round" />;
        })}
      </svg>
      <TopTag from={10} size={44}>
        IT SAT THERE UNTIL IT EVAPORATED
      </TopTag>
    </Blueprint>
  );
};

/** 51: the excerpt highlights "exponentially"; then the like-and-subscribe card in the hold. */
const Shot51: React.FC = () => {
  const f = useCurrentFrame();
  const remind = REMIND_FROM - shotByNumber(51).from;
  const away = ramp(f, remind + 30, remind + 42);
  const w = at(51, "S71:exponentially");
  return (
    <AbsoluteFill>
      <Blueprint>
        <Doc
          title="Structural Field Survey Report"
          sub="2018 · ENGINEERING INSPECTION (EXCERPT)"
          w={1300}
          size={36}
          rows={[
            { text: "Failure to replace waterproofing in", at: 0 },
            { text: "the near future will cause the extent", at: 0 },
            { text: "of the concrete deterioration to expand", at: 0 },
            { text: "exponentially.", at: w - 4, mark: "hl" },
          ]}
        />
      </Blueprint>
      {f >= remind + 30 ? (
        <AbsoluteFill style={{ opacity: away }}>
          <Blueprint>
            <LikeSubscribe g={f - remind} clicks={remindClicks()} title="FINDING THIS USEFUL?" />
          </Blueprint>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** 52: the like-and-subscribe card (music only). */
const Shot52: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + shotByNumber(52).from - REMIND_FROM;
  return (
    <Blueprint>
      <LikeSubscribe g={g} clicks={remindClicks()} title="FINDING THIS USEFUL?" />
    </Blueprint>
  );
};

export const CH4: Record<number, React.FC> = {
  38: Shot38, 39: Shot39, 40: Shot40, 41: Shot41, 42: Shot42, 43: Shot43, 44: Shot44, 45: Shot45, 46: Shot46, 47: Shot47,
  48: Shot48, 49: Shot49, 50: Shot50, 51: Shot51, 52: Shot52,
};
