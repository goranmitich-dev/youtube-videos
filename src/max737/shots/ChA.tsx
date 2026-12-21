import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { ParchmentCard } from "../../grid/ui";
import { MAXPTS } from "../three/Max737";
import { camAt, fanAt, ON_GROUND, PlaneAt, World } from "../three/scenes";
import { toScreen } from "../../gimli/three/World";
import { colors, fonts } from "../theme";
import { at, beatAt, ramp, shotLen, Typewriter } from "./common";
import {
  Arrow,
  BlackTag,
  C,
  Checklist,
  FadeIn,
  FlightLine,
  GeoMap,
  GRAY,
  HandOutline,
  INKC,
  Layer,
  Line,
  mixView,
  mono,
  Navy,
  OUTC,
  Paper,
  PilotCap,
  PLACES,
  PlaneSide,
  PostMortem,
  PriceTag,
  serif,
  Simulator,
  Svg,
  Town,
  VaneIcon,
  VIEWS,
  Zoom,
} from "./kit";
import { Stamp } from "../../orbit/ui";

/*
 * Chapter group A: shots 1–22 ("Two new airplanes", the title card, "The race with Airbus").
 * Sensitivity: flights end as map lines that stop and turn dashed; no aircraft, no impact.
 */

export const LNI_PATH: [number, number][] = [PLACES.jakarta, [106.8, -5.97], [106.97, -5.86], PLACES.lni610End];
export const ET_PATH: [number, number][] = [PLACES.addis, [38.92, 8.87], [39.08, 8.83], PLACES.et302End];

/** Date typed in a black box, top-left. */
export const DateType: React.FC<{ text: string; from?: number; y?: number }> = ({ text, from = 4, y = 80 }) => {
  const f = useCurrentFrame();
  const p = ramp(f, from - 4, from + 4);
  return (
    <div style={{ position: "absolute", top: y, left: 80, opacity: p, background: "rgba(0,0,0,0.75)", border: "1px solid rgba(255,255,255,0.25)", padding: "12px 26px", color: colors.white }}>
      <Typewriter text={text} from={from} perChar={2} style={{ fontSize: 44, letterSpacing: 4 }} />
    </div>
  );
};

/** Tag that eases in at frame a. */
export const TagAt: React.FC<{ a: number; text: React.ReactNode; sub?: string; x?: number; y?: number; red?: boolean; color?: string; size?: number; anchor?: "left" | "center" | "right" }> = ({ a, ...r }) => {
  const f = useCurrentFrame();
  return <BlackTag p={ramp(f, a, a + 10)} {...r} />;
};

// =====================================================================
// Two new airplanes
// =====================================================================

/** 1: dawn over a calm sea; a white MAX climbs out from the right, small in frame. */
const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(1);
  const t = f / L;
  const cam = camAt({ position: [0, 14, 230], target: [30, 40, 0], fov: 36 }, { position: [-6, 15, 226], target: [22, 44, 0], fov: 35 }, L, f);
  return (
    <FadeIn n={14}>
      <World mood="dawn" ground="sea" camera={cam} frame={f}>
        <PlaneAt position={[150 - 70 * t, 34 + 14 * t, -40]} yaw={Math.PI} pitch={0.14} gear={0} fan={fanAt(f)} />
      </World>
      <DateType text="OCTOBER 29, 2018" from={6} />
    </FadeIn>
  );
};

/** 2: Java; a pin on Jakarta; clock tag. */
const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  const v = mixView(VIEWS.java, { ...VIEWS.java, scale: 140, lon: 108.6 }, ramp(f, 0, shotLen(2)));
  return (
    <FadeIn n={8}>
      <GeoMap view={v}>
        {(vv) => (
          <>
            <Town v={vv} at={PLACES.jakarta} text="JAKARTA" p={ramp(f, 8, 20)} dy={-24} />
            <text x={proj2(vv, 108.6, -4.6)[0]} y={proj2(vv, 108.6, -4.6)[1]} fontFamily="EB Garamond" fontStyle="italic" fontSize={42} fill={INKC} opacity={0.55 * ramp(f, 10, 30)} textAnchor="middle">
              Java Sea
            </text>
          </>
        )}
      </GeoMap>
      <TagAt a={at(2, "S2:twenty")} text="JAKARTA · 06:20" />
    </FadeIn>
  );
};
const proj2 = (v: { lon: number; lat: number; scale: number }, lon: number, lat: number) => [960 + (lon - v.lon) * v.scale, 540 - (lat - v.lat) * v.scale];

/** 3: tracking shot, side-on, climbing; data box. */
const Shot3: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(3);
  const x = f * 2.2;
  const y = 300 + f * 0.35;
  const cam = camAt({ position: [x - 6, y + 3, 62], target: [x + 2, y + 1, 0], fov: 38 }, { position: [x + 4, y + 2, 56], target: [x + 1, y + 1.5, 0], fov: 37 }, L, f);
  return (
    <FadeIn n={6}>
      <World mood="dawn" ground="sea" camera={cam} frame={f}>
        <PlaneAt position={[x, y, 0]} pitch={0.12} gear={0} fan={fanAt(f)} />
      </World>
      <TagAt a={6} text="BRAND-NEW 737 MAX" />
      <TagAt a={at(3, "S3:hundred")} text="189 ON BOARD" y={180} color={INKC} />
    </FadeIn>
  );
};

/** 4: the flight line over the Java Sea stops and turns dashed. No aircraft, no impact. */
const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  const v = VIEWS.javaClose;
  return (
    <FadeIn n={6}>
      <GeoMap view={v}>
        {(vv) => (
          <>
            <FlightLine id="lni4" v={vv} pts={LNI_PATH} p={ramp(f, 0, 40)} dash={ramp(f, 48, 70)} />
            <Town v={vv} at={PLACES.jakarta} text="JAKARTA" dy={44} dx={-20} anchor="end" />
          </>
        )}
      </GeoMap>
      <TagAt a={4} text="11 MINUTES LATER" />
    </FadeIn>
  );
};

/** 5: the map slides from Java to Ethiopia; a second line near Addis Ababa; beat: 6 MINUTES. */
const Shot5: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(5, 0);
  const t1 = ramp(f, 0, 60);
  const t2 = ramp(f, 60, 120);
  const v = f < 60 ? mixView(VIEWS.javaClose, VIEWS.wide, t1) : mixView(VIEWS.wide, VIEWS.addisClose, t2);
  return (
    <FadeIn n={4}>
      <GeoMap view={v}>
        {(vv) => (
          <>
            <FlightLine id="lni5" v={vv} pts={LNI_PATH} p={1} dash={1} w={vv.scale > 100 ? 7 : 4} />
            <FlightLine id="et5" v={vv} pts={ET_PATH} p={ramp(f, 130, 175)} dash={ramp(f, 182, 205)} />
            <Town v={vv} at={PLACES.addis} text="ADDIS ABABA" p={ramp(f, 112, 126)} dy={-26} dx={-20} anchor="end" />
          </>
        )}
      </GeoMap>
      <TagAt a={at(5, "S5:four")} text="4½ MONTHS LATER · ETHIOPIA" />
      <TagAt a={b} text="6 MINUTES" y={180} color={INKC} />
    </FadeIn>
  );
};

/** The MAX's nose as a line drawing with a glowing code block inside (6) */
const CodeBlock: React.FC<{ x: number; y: number; glow: number; label: number }> = ({ x, y, glow, label }) => {
  const f = useCurrentFrame();
  return (
    <g transform={`translate(${x} ${y})`}>
      <rect x={-150} y={-70} width={300} height={140} rx={10} fill="#0a1020" stroke={colors.gold} strokeWidth={5} />
      <rect x={-170} y={-90} width={340} height={180} rx={18} fill={colors.gold} opacity={0.15 * glow * (0.8 + 0.2 * Math.sin(f / 6))} />
      {[0, 1, 2, 3].map((i) => (
        <rect key={i} x={-120 + (i % 2) * 30} y={-48 + i * 26} width={[180, 120, 200, 90][i]} height={10} rx={4} fill={colors.gold} opacity={0.4 + 0.6 * glow} />
      ))}
      <text x={0} y={-110} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={64} fill={colors.gold} letterSpacing={8} opacity={label}>
        MCAS
      </text>
    </g>
  );
};
const Shot6: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(6, 0);
  return (
    <Navy>
      <Zoom s={1 + 0.06 * ramp(f, 0, shotLen(6))} ox={1400} oy={600}>
        <Svg>
          <PlaneSide x={980} y={600} s={1.5} p={ramp(f, 0, 14)} />
          <g opacity={ramp(f, 30, 50)}>
            <CodeBlock x={1300} y={570} glow={ramp(f, 30, 70)} label={ramp(f, b, b + 12)} />
          </g>
        </Svg>
      </Zoom>
      <TagAt a={at(6, "S7:software")} text="A PIECE OF SOFTWARE" />
      <TagAt a={at(6, "S7:never")} text="NEVER TOLD ABOUT" y={180} red />
    </Navy>
  );
};

/** 7: push in to the small vane on the nose skin; a hand outline beside it for scale. */
const Shot7: React.FC = () => {
  const f = useCurrentFrame();
  const z = interpolate(ramp(f, 0, 50), [0, 1], [1, 3.2]);
  return (
    <Navy>
      <Zoom s={z} ox={1660} oy={512}>
        <Svg>
          <PlaneSide x={900} y={520} s={1.6} vane vaneColor={colors.gold} />
        </Svg>
      </Zoom>
      <Layer o={ramp(f, 46, 60)}>
        <AbsoluteFill style={{ background: "rgba(7,11,24,0.82)" }} />
        <Svg>
          <path d="M 300 720 C 700 600 1300 600 1700 720" fill="none" stroke={INKC} strokeWidth={6} />
          <VaneIcon x={820} y={650} s={1.3} deg={10} color={colors.gold} glow={ramp(f, 50, 70)} />
          <HandOutline x={1260} y={560} s={1.05} p={ramp(f, at(7, "S9:size") - 6, at(7, "S9:size") + 6)} />
        </Svg>
      </Layer>
      <TagAt a={at(7, "S9:one")} text="ONE SENSOR" />
      <TagAt a={at(7, "S9:size")} text="ABOUT THE SIZE OF YOUR HAND" y={180} color={INKC} />
    </Navy>
  );
};

/** 8–9: the checklist of what it takes (8: the sensor; 9: deadline, promise, analysis). */
const STORY_ROWS = (a: number, b: number, c: number, d: number) => [
  { text: "A BAD SENSOR", at: a, mark: "check" as const },
  { text: "A DEADLINE", at: b, mark: "check" as const },
  { text: "A PROMISE TO THE CUSTOMER", at: c, mark: "check" as const },
  { text: "AN ANALYSIS THAT STOPPED MATCHING", at: d, mark: "check" as const },
];
const Shot8: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Checklist title="What it takes" rows={STORY_ROWS(8, 9999, 9999, 9999)} y={520} w={1300} p={ramp(f, 0, 10)} />
      <TagAt a={at(8, "S10:never")} text="NEVER THE WHOLE STORY" />
    </Navy>
  );
};
const Shot9: React.FC = () => (
  <Navy>
    <Checklist title="What it takes" rows={STORY_ROWS(-30, at(9, "S11:deadline"), at(9, "S11:promise"), at(9, "S11:safety"))} y={520} w={1300} />
  </Navy>
);

/** 10: the post-mortem form; PROJECT: 737 MAX writes in. */
const Shot10: React.FC = () => {
  const f = useCurrentFrame();
  const w = at(10, "S12:post-mortem");
  return (
    <Navy>
      <PostMortem
        p={ramp(f, 0, 12)}
        underline={ramp(f, w, w + 16)}
        y={500}
        fields={[
          { label: "PROJECT", value: "Boeing 737 MAX", p: ramp(f, 14, 40) },
          { label: "SYSTEM", value: "MCAS", p: ramp(f, 34, 54) },
          { label: "OUTCOME", value: "" },
          { label: "ROOT CAUSE", value: "" },
        ]}
      />
    </Navy>
  );
};

/** 11: title card (music only). */
const Shot11: React.FC = () => (
  <Navy>
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 60 }}>
      <ParchmentCard from={2} style={{ padding: "34px 80px", textAlign: "center" }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 92, color: colors.ink, letterSpacing: 3, lineHeight: 1.05 }}>ONE SENSOR, TWO CRASHES</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: "#5a4a30", letterSpacing: 6, marginTop: 10 }}>THE BOEING 737 MAX</div>
      </ParchmentCard>
    </AbsoluteFill>
  </Navy>
);

// =====================================================================
// The race with Airbus
// =====================================================================

const BOEING_FILL = "#1d3a6e";
const RIVAL_FILL = "#2f5a4f";

/** 12: 2011; a generic jet silhouette. */
const Shot12: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <PlaneSide x={960} y={560} s={1.05} fill={BOEING_FILL} p={ramp(f, 0, 12)} old />
      </Svg>
      <DateType text="2011" from={2} />
      <TagAt a={at(12, "S14:problem")} text="BOEING HAS A PROBLEM" y={180} color={INKC} />
    </Navy>
  );
};

/** 13: the rival rolls in, with a new-engine badge and a fuel gauge dropping. */
const Shot13: React.FC = () => {
  const f = useCurrentFrame();
  const roll = ramp(f, 0, 50);
  const eng = at(13, "S15:engines");
  const fuel = ramp(f, at(13, "S15:fifteen") - 6, at(13, "S15:fifteen") + 30);
  return (
    <Navy>
      <Svg>
        <PlaneSide x={interpolate(roll, [0, 1], [2400, 900])} y={560} s={0.95} fill={RIVAL_FILL} />
        <g opacity={ramp(f, eng, eng + 10)}>
          <circle cx={1010} cy={640} r={88} fill="none" stroke={colors.gold} strokeWidth={6} strokeDasharray="10 8" />
          <text x={1010} y={780} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={32} fill={colors.gold} letterSpacing={3}>
            NEW ENGINES
          </text>
        </g>
        <g opacity={ramp(f, at(13, "S15:fifteen") - 10, at(13, "S15:fifteen"))}>
          <rect x={1560} y={300} width={90} height={400} fill="#0c1326" stroke={INKC} strokeWidth={4} />
          <rect x={1568} y={308 + 392 * 0.15 * fuel} width={74} height={392 * (1 - 0.15 * fuel)} fill={colors.ok} />
          <text x={1605} y={750} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={INKC} letterSpacing={2}>
            FUEL
          </text>
          <text x={1680} y={330} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={44} fill={colors.ok}>
            −15%
          </text>
        </g>
      </Svg>
      <TagAt a={at(13, "S15:airbus")} text="AIRBUS A320neo" />
      <TagAt a={at(13, "S15:fifteen")} text="~15% LESS FUEL" y={180} color={INKC} />
    </Navy>
  );
};

/** 14: an order book: AMERICAN AIRLINES; jet icons slide toward the rival. */
const Shot14: React.FC = () => {
  const f = useCurrentFrame();
  const h = at(14, "S16:hundreds");
  const slide = ramp(f, h, h + 40);
  return (
    <Navy>
      <Paper x={520} y={520} w={600} h={700} title="ORDER BOOK" sub="AMERICAN AIRLINES · 2011" lines={8} p={ramp(f, 0, 12)} rot={-2} />
      <Svg>
        {Array.from({ length: 40 }, (_, i) => {
          const r = Math.floor(i / 8);
          const c = i % 8;
          const x0 = 900 + c * 52;
          const y0 = 360 + r * 70;
          const x = x0 + slide * (560 + r * 8);
          const q = ramp(f, 20 + i * 1.2, 30 + i * 1.2);
          return <g key={i} transform={`translate(${x} ${y0}) rotate(90)`} opacity={q}>
            <path d="M 0 -20 L 3 -8 L 18 4 L 18 7 L 3 3 L 2 14 L 7 18 L 7 20 L 0 18 L -7 20 L -7 18 L -2 14 L -3 3 L -18 7 L -18 4 L -3 -8 Z" fill={INKC} />
          </g>;
        })}
        <g opacity={ramp(f, h, h + 10)}>
          <PlaneSide x={1700} y={900} s={0.32} fill={RIVAL_FILL} />
        </g>
      </Svg>
      <TagAt a={h} text="HUNDREDS OF JETS AT STAKE" x={1840} anchor="right" />
    </Navy>
  );
};

/** A door with a letter. */
const Door: React.FC<{ x: number; label: string; open?: number; p?: number; hi?: number }> = ({ x, label, open = 0, p = 1, hi = 0 }) => (
  <g opacity={p}>
    <rect x={x - 170} y={330} width={340} height={560} fill="none" stroke={hi ? colors.gold : INKC} strokeWidth={hi ? 8 : 6} />
    <path d={`M ${x - 170} 330 L ${x - 170 + 340 * (1 - 0.6 * open)} ${330 + 30 * open} L ${x - 170 + 340 * (1 - 0.6 * open)} ${890 - 30 * open} L ${x - 170} 890 Z`} fill="#1b2440" stroke={INKC} strokeWidth={5} />
    <circle cx={x - 170 + 340 * (1 - 0.6 * open) - 30} cy={620} r={12} fill={colors.gold} />
    <text x={x + 230} y={400} textAnchor="middle" fontFamily="EB Garamond" fontWeight={700} fontSize={80} fill={hi ? colors.gold : INKC}>
      {label}
    </text>
  </g>
);

/** 15: two doors; beat: door A opens on a clean-sheet blueprint and a spinning calendar. */
const Shot15: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(15, 0);
  const o = ramp(f, b, b + 18);
  const yrs = Math.min(10, Math.floor(ramp(f, b + 10, b + 70) * 10));
  return (
    <Navy>
      <Svg>
        <rect x={380} y={330} width={340} height={560} fill="#070b18" />
        <rect x={1200} y={330} width={340} height={560} fill="#070b18" />
        <g opacity={o}>
          <rect x={420} y={370} width={260} height={480} fill="#173a6e" />
          {Array.from({ length: 8 }, (_, i) => (
            <line key={i} x1={420} y1={370 + i * 60} x2={680} y2={370 + i * 60} stroke="rgba(233,241,251,0.2)" strokeWidth={2} />
          ))}
          <path d="M 450 630 L 650 610 L 650 590 L 450 610 Z" fill="none" stroke={INKC} strokeWidth={3} />
          <text x={610} y={730} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={44} fill={colors.gold}>
            +{yrs} YRS
          </text>
        </g>
        <Door x={550} label="A" open={o} p={ramp(f, 0, 12)} />
        <Door x={1370} label="B" p={ramp(f, 6, 18)} />
      </Svg>
      <TagAt a={at(15, "S17:two")} text="TWO CHOICES" x={960} anchor="center" />
      <TagAt a={b} text="A: NEW PLANE · ~10 YEARS" x={960} y={180} anchor="center" color={INKC} />
    </Navy>
  );
};

/** 16: the old 737 shape on a slow turntable; beat 1: CHOSEN stamp; beat 2: card. */
const Shot16: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(16, 0);
  const b2 = beatAt(16, 1);
  const a = -0.5 + f * 0.004;
  const cam = { position: [Math.cos(a) * 62, 12, Math.sin(a) * 62] as [number, number, number], target: [0, 1.5, 0] as [number, number, number], fov: 38 };
  return (
    <AbsoluteFill>
      <World mood="studio" ground="apron" camera={cam} frame={f}>
        <PlaneAt position={[0, ON_GROUND, 0]} oldEngines livery="white" />
      </World>
      <TagAt a={4} text="B: RE-ENGINE THE 737" />
      <TagAt a={at(16, "S19:first")} text="FIRST FLEW 1967" y={180} color={INKC} />
      <Stamp text="CHOSEN" at={b1 + 4} x={1400} y={300} size={90} rot={-8} color={colors.redBright} />
      <Layer o={ramp(f, b2 - 6, b2 + 4)}>
        <Navy>
          <Line text="A SECOND REASON" p={ramp(f, b2, b2 + 10)} />
        </Navy>
      </Layer>
    </AbsoluteFill>
  );
};

/** 17: a grid of pilot-cap icons labeled 737. */
const Shot17: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        {Array.from({ length: 7 * 14 }, (_, i) => {
          const r = Math.floor(i / 14);
          const c = i % 14;
          return <PilotCap key={i} x={170 + c * 120} y={290 + r * 100} s={0.6} p={ramp(f, 4 + (r + c) * 1.2, 14 + (r + c) * 1.2)} />;
        })}
      </Svg>
      <TagAt a={at(17, "S22:thousands")} text="THOUSANDS OF 737 PILOTS" x={960} anchor="center" />
    </Navy>
  );
};

/** A laptop with a course progress bar. */
const Laptop: React.FC<{ x: number; y: number; prog: number; p?: number }> = ({ x, y, prog, p = 1 }) => (
  <g transform={`translate(${x} ${y})`} opacity={p}>
    <rect x={-260} y={-190} width={520} height={330} rx={16} fill="#1b2440" stroke={INKC} strokeWidth={6} />
    <rect x={-230} y={-160} width={460} height={270} fill="#0a1020" />
    <path d="M -320 150 L 320 150 L 290 190 L -290 190 Z" fill="#1b2440" stroke={INKC} strokeWidth={6} strokeLinejoin="round" />
    <text x={0} y={-80} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={INKC} letterSpacing={2}>
      DIFFERENCES COURSE
    </text>
    <rect x={-180} y={-20} width={360} height={44} fill="none" stroke={INKC} strokeWidth={4} />
    <rect x={-174} y={-14} width={348 * prog} height={32} fill={colors.ok} />
    <text x={0} y={76} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={colors.ok} opacity={prog > 0.99 ? 1 : 0}>
      COMPLETE ✓
    </text>
  </g>
);

/** 18: a laptop course fills quickly; beat: simulator crossed out. */
const Shot18: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(18, 0);
  const c = at(18, "S23:short");
  return (
    <Navy>
      <Svg>
        <Laptop x={b > f ? 960 : interpolate(ramp(f, b, b + 16), [0, 1], [960, 560])} y={560} prog={ramp(f, c, c + 40)} p={ramp(f, 0, 12)} />
        <Simulator x={1400} y={560} s={1.1} p={ramp(f, b, b + 12)} cross={ramp(f, b + 14, b + 24)} />
      </Svg>
      <TagAt a={at(18, "S23:same")} text="SAME PLANE → A SHORT COMPUTER COURSE" />
      <TagAt a={b + 10} text="NO SIMULATOR" y={180} red />
    </Navy>
  );
};

/** 19: the simulator with a price tag and a calendar: pilots off the line for days. */
const Shot19: React.FC = () => {
  const f = useCurrentFrame();
  const d = at(19, "S25:days");
  const m = at(19, "S25:millions");
  return (
    <Navy>
      <Svg>
        <Simulator x={720} y={580} s={1.3} />
        <g opacity={ramp(f, d, d + 10)} transform="translate(1340 420)">
          <rect x={-160} y={-120} width={320} height={260} rx={10} fill={colors.parchment} stroke={OUTC} strokeWidth={4} />
          <rect x={-160} y={-120} width={320} height={60} fill={colors.redBright} />
          {Array.from({ length: 12 }, (_, i) => (
            <g key={i}>
              <rect x={-140 + (i % 4) * 72} y={-40 + Math.floor(i / 4) * 56} width={60} height={46} fill="none" stroke={GRAY} strokeWidth={2} />
              {i < Math.floor(ramp(f, d, d + 40) * 9) ? <path d={`M ${-134 + (i % 4) * 72} ${-34 + Math.floor(i / 4) * 56} l 48 34 M ${-86 + (i % 4) * 72} ${-34 + Math.floor(i / 4) * 56} l -48 34`} stroke={colors.redBright} strokeWidth={4} /> : null}
            </g>
          ))}
        </g>
        <PriceTag x={1000} y={300} text="$ MILLIONS" p={ramp(f, m, m + 10)} />
      </Svg>
      <TagAt a={d} text="DAYS OFF THE LINE" />
      <TagAt a={m} text="$ MILLIONS PER SIMULATOR" y={180} color={INKC} />
    </Navy>
  );
};

/** 20: three lines stamp on a promise card. */
const Shot20: React.FC = () => {
  const f = useCurrentFrame();
  const cues = [at(20, "S26:same"), at(20, "S26:same#2"), at(20, "S26:no")];
  return (
    <Navy>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 120 }}>
        <ParchmentCard from={0} style={{ padding: "40px 90px", width: 1000, textAlign: "center" }}>
          <div style={{ ...serif, fontSize: 70, color: colors.ink, borderBottom: "3px solid #1a1a1a", paddingBottom: 10, marginBottom: 20 }}>THE PROMISE</div>
          {["SAME PLANE", "SAME PILOTS", "NO SIMULATOR"].map((t, i) => (
            <div key={t} style={{ ...mono, fontSize: 60, color: i === 2 ? colors.redBright : colors.ink, letterSpacing: 6, lineHeight: 1.5, opacity: ramp(f, cues[i], cues[i] + 4), scale: String(1.3 - 0.3 * ramp(f, cues[i], cues[i] + 6)) }}>
              {t}
            </div>
          ))}
        </ParchmentCard>
      </AbsoluteFill>
    </Navy>
  );
};

/** 21: a contract page; the clause highlights: $1M per plane; source line. */
const Shot21: React.FC = () => {
  const f = useCurrentFrame();
  const m = at(21, "S27:million");
  return (
    <Navy>
      <Zoom s={1 + 0.05 * ramp(f, m, shotLen(21))} ox={960} oy={560}>
        <Paper x={1080} y={560} w={1000} h={560} title="SALES AGREEMENT" sub="ONE AIRLINE · 737 MAX" lines={8} p={ramp(f, 0, 12)} hi={[{ row: 4, text: "IF SIMULATOR TRAINING IS REQUIRED: $1 MILLION PER PLANE BACK", p: ramp(f, m, m + 12) }]} />
      </Zoom>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 870, textAlign: "center", ...mono, fontSize: 26, color: INKC, opacity: 0.85 * ramp(f, m, m + 12), letterSpacing: 2 }}>
        SOURCE: U.S. HOUSE TRANSPORTATION COMMITTEE REPORT (2020)
      </div>
      <TagAt a={at(21, "S27:congressional")} text="PER A CONGRESSIONAL INVESTIGATION" />
      <TagAt a={m} text="$1M PER PLANE" y={180} red />
    </Navy>
  );
};

/** 22: the post-mortem form: REQUIREMENT fills; beat: arrows fan out to blank boxes below. */
const Shot22: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(22, 0);
  return (
    <Navy>
      <PostMortem
        y={330}
        w={1300}
        size={36}
        fields={[
          { label: "PROJECT", value: "Boeing 737 MAX" },
          { label: "REQUIREMENT", value: "Same plane, same pilots, no simulator", p: ramp(f, 6, 40), color: colors.redBright },
        ]}
      />
      <Svg>
        {[360, 760, 1160, 1560].map((x, i) => (
          <g key={x} opacity={ramp(f, b + i * 6, b + 12 + i * 6)}>
            <Arrow a={[960, 480]} b={[x, 700]} p={ramp(f, b + i * 6, b + 16 + i * 6)} color={colors.gold} />
            <rect x={x - 150} y={720} width={300} height={140} rx={10} fill="none" stroke={INKC} strokeWidth={4} strokeDasharray="12 10" />
            <text x={x} y={805} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={60} fill={INKC} opacity={0.5}>
              ?
            </text>
          </g>
        ))}
      </Svg>
      <TagAt a={b + 10} text="IT SHAPED EVERYTHING ELSE" x={960} y={50} anchor="center" />
    </Navy>
  );
};

/** Shots for this chapter group, by storyboard number. */
export const CHA: Record<number, React.FC> = {
  1: Shot1,
  2: Shot2,
  3: Shot3,
  4: Shot4,
  5: Shot5,
  6: Shot6,
  7: Shot7,
  8: Shot8,
  9: Shot9,
  10: Shot10,
  11: Shot11,
  12: Shot12,
  13: Shot13,
  14: Shot14,
  15: Shot15,
  16: Shot16,
  17: Shot17,
  18: Shot18,
  19: Shot19,
  20: Shot20,
  21: Shot21,
  22: Shot22,
};

export { C, mono, toScreen, MAXPTS };
