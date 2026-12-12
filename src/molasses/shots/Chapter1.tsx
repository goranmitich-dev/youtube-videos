import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { ArchivePhoto } from "../../vasa/shots/Chapter7";
import { Label, useEnter } from "../../grid/ui";
import { toScreen } from "../../gimli/three/World";
import { camAt, FIREHOUSE, StreetLife, TANK, TANK_TOP, Waterfront } from "../three/Waterfront";
import { colors, fonts } from "../theme";
import { Doc, Stamp } from "./cards";
import { at, beatAt, Blueprint, ramp, shotLen, Statement, TopTag, Typewriter } from "./common";
import { Arrow, Elevation, HarborMap, Svg, T, TankSection, TitleBlock, WordDrops } from "./diagrams";
import { ChapterOpen, Dark } from "./kit";

const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const CREDIT_PANORAMA = "Globe Newspaper Co. / Boston Public Library · Public domain";
export const CREDIT_TANK = "The Bostonian Society · Public domain";

/** Date and place, typed top-left. */
export const PlaceDate: React.FC<{ date: string; place?: string; placeFrom?: number }> = ({ date, place, placeFrom = 30 }) => {
  const p = useEnter(2);
  const q = useEnter(placeFrom);
  return (
    <div style={{ position: "absolute", top: 80, left: 80, opacity: p, background: "rgba(0,0,0,0.72)", border: "1px solid rgba(255,255,255,0.25)", padding: "12px 26px", color: colors.white }}>
      <Typewriter text={date} from={6} perChar={2} style={{ fontSize: 40, letterSpacing: 4 }} />
      {place ? <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 4, opacity: q, marginTop: 4, color: colors.gold }}>{place}</div> : null}
    </div>
  );
};

/** 1: high drift over the waterfront at midday. */
const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-150, 80, -95], target: [10, 6, 20], fov: 40 }, { position: [-105, 62, -80], target: [5, 6, 24], fov: 38 }, shotLen(1) + 90, f);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ opacity: ramp(f, 0, 24) }}>
        <Waterfront camera={cam} el={{ train: -60 + f * 0.25 }}>
          <StreetLife frame={f} />
        </Waterfront>
      </AbsoluteFill>
      <PlaceDate date="JANUARY 15, 1919" place="BOSTON'S NORTH END" placeFrom={beatAt(1, 0)} />
    </AbsoluteFill>
  );
};

/** 2: street level under the El. */
const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-46, 2.6, -8.6], target: [10, 7, 18], fov: 46 }, { position: [-40, 2.6, -8.6], target: [12, 7, 18], fov: 46 }, shotLen(2), f);
  return (
    <AbsoluteFill>
      <Waterfront camera={cam} el={{ train: 40 - f * 0.4 }}>
        <StreetLife frame={f + 140} kids={false} />
      </Waterfront>
      <TopTag from={4}>A MILD WINTER DAY · JUST AFTER LUNCH</TopTag>
    </AbsoluteFill>
  );
};

/** 3: elevation drawing: a five-story tenement beside the tank; a crack runs up from the base. */
const Shot3: React.FC = () => {
  const f = useCurrentFrame();
  const crack = ramp(f, at(3, "S4:splits") - 4, at(3, "S4:splits") + 14);
  return (
    <Blueprint>
      <Svg>
        <Elevation p={ramp(f, 0, 12)} crack={crack} dims={ramp(f, 14, 26)} />
      </Svg>
      <TopTag from={8}>A STEEL TANK · FIVE STORIES TALL</TopTag>
    </Blueprint>
  );
};

/** 4: the wave rolls out of the drawing. */
const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  const wave = ramp(f, at(4, "S5:wave") - 20, at(4, "S5:wave") + 40);
  return (
    <Blueprint>
      <Svg>
        <Elevation crack={1} wave={wave} />
      </Svg>
      <TopTag from={4}>2.3 MILLION GALLONS OF MOLASSES</TopTag>
    </Blueprint>
  );
};

/** 5: the number. */
const Shot5: React.FC = () => (
  <Dark>
    <Statement text="21" size={260} from={0} />
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 300 }}>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 46, letterSpacing: 10, color: colors.white, opacity: 0.85 }}>LIVES LOST</div>
    </AbsoluteFill>
  </Dark>
);

/** Title block of the tank's plans. */
export const TankTitleBlock: React.FC<{ engineer?: React.ReactNode; engineerP?: number; color?: string; y?: number }> = ({ engineer = "—", engineerP = 1, color, y = 420 }) => (
  <TitleBlock
    y={y}
    rows={[
      { k: "STRUCTURE", v: "MOLASSES STORAGE TANK" },
      { k: "CAPACITY", v: "≈ 2,300,000 GAL" },
      { k: "ENGINEER", v: engineer, p: engineerP, color },
    ]}
  />
);

/** 6: the ENGINEER field is empty; then TREASURER is stamped in it. */
const Shot6: React.FC = () => {
  const b = beatAt(6, 0);
  return (
    <Blueprint>
      <TankTitleBlock />
      <Stamp text="TREASURER" at={b} x={1180} y={560} size={70} rot={-6} />
    </Blueprint>
  );
};

/** 7: the panorama of the site, January 15, 1919. */
const Shot7: React.FC = () => {
  const f = useCurrentFrame();
  return <ArchivePhoto src="molasses/photos/BostonMolassesDisaster.jpg" f={f} dur={shotLen(7)} zoom={[1.04, 1.14]} pan={[[0, 2], [-2, 0]]} credit={CREDIT_PANORAMA} tag="BOSTON, JANUARY 15, 1919" />;
};

/** 8: the post-mortem form. */
const Shot8: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <Doc
        title="Project post-mortem"
        sub="ENGINEERED TO FAIL · CASE FILE"
        w={1200}
        p={ramp(f, 0, 12)}
        rows={[
          { text: "PROJECT: molasses storage tank", at: 10 },
          { text: "BUILT: 1915 · FAILED: JAN 15, 1919", at: 24 },
          { text: "CAUSE: ________________", at: 38, mark: "blank" },
          { text: "LESSONS: ______________", at: 50, mark: "blank" },
        ]}
      />
    </Blueprint>
  );
};

/** 9 (music only): the title over the waterfront. */
const Shot9: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [60, 20, 118], target: [0, 9, TANK.z], fov: 40 }, { position: [48, 18, 112], target: [0, 9, TANK.z], fov: 38 }, shotLen(9), f);
  return (
    <AbsoluteFill>
      <Waterfront camera={cam} />
      <AbsoluteFill style={{ background: "rgba(8,12,26,0.45)" }} />
      <Statement text={<>THE GREAT<br />MOLASSES FLOOD</>} size={140} from={2} style={{ textShadow: "0 6px 30px rgba(0,0,0,0.7)" }} />
    </AbsoluteFill>
  );
};

/** Sugarcane → sugar + molasses. */
const CaneSplit: React.FC<{ p: number }> = ({ p }) => (
  <Svg>
    <rect x={760} y={210} width={400} height={110} rx={10} fill="#2f6b3a" stroke="#14161c" strokeWidth={4} />
    <T x={960} y={280} size={44}>
      SUGARCANE
    </T>
    <Arrow x1={900} y1={340} x2={640} y2={480} color={colors.white} o={p} />
    <Arrow x1={1020} y1={340} x2={1280} y2={480} color={colors.white} o={p} />
    <g opacity={p}>
      <rect x={420} y={500} width={420} height={120} rx={10} fill="#eee6d2" stroke="#14161c" strokeWidth={4} />
      <T x={630} y={575} size={46} color={colors.ink}>
        SUGAR
      </T>
      <rect x={1080} y={500} width={420} height={120} rx={10} fill={colors.molasses} stroke={colors.amber} strokeWidth={4} />
      <T x={1290} y={575} size={46} color={colors.amber}>
        MOLASSES
      </T>
      <T x={1290} y={680} size={28} o={0.85}>
        WHAT'S LEFT OVER
      </T>
    </g>
  </Svg>
);

/** 10: chapter card; then sugarcane splits into sugar and molasses. */
const Shot10: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <ChapterOpen title="A SWEET BUSINESS" until={34}>
      <Blueprint>
        <CaneSplit p={ramp(f, 40, 56)} />
      </Blueprint>
    </ChapterOpen>
  );
};

/** 11: thick, cheap, ferments. */
const Shot11: React.FC = () => (
  <Blueprint>
    <WordDrops
      words={[
        { text: "THICK", at: at(11, "S14:thick") },
        { text: "CHEAP", at: at(11, "S14:cheap") },
        { text: "FERMENTS", at: at(11, "S14:ferments"), color: colors.amber },
      ]}
    />
  </Blueprint>
);

/** A row of boxes joined by arrows; each box appears at its frame. */
export const Flow: React.FC<{ steps: { text: string; at: number; color?: string }[]; y?: number; w?: number }> = ({ steps, y = 420, w = 330 }) => {
  const f = useCurrentFrame();
  const gap = 90;
  const total = steps.length * w + (steps.length - 1) * gap;
  const x0 = 960 - total / 2;
  return (
    <Svg>
      {steps.map((s, i) => {
        const p = interpolate(f, [s.at, s.at + 10], [0, 1], C);
        const x = x0 + i * (w + gap);
        return (
          <g key={i} opacity={p}>
            {i > 0 ? <Arrow x1={x - gap + 10} y1={y} x2={x - 10} y2={y} color={colors.white} w={6} /> : null}
            <rect x={x} y={y - 60} width={w} height={120} rx={10} fill={s.color ?? "#1d2a4a"} stroke={colors.white} strokeWidth={4} />
            <T x={x + w / 2} y={y + 14} size={40}>
              {s.text}
            </T>
          </g>
        );
      })}
    </Svg>
  );
};

/** 12: ferment, distill, alcohol. */
const Shot12: React.FC = () => (
  <Blueprint>
    <Flow
      steps={[
        { text: "MOLASSES", at: 0, color: colors.molasses },
        { text: "FERMENT", at: at(12, "S15:ferment") },
        { text: "DISTILL", at: at(12, "S15:distill") },
        { text: "ALCOHOL", at: at(12, "S15:alcohol"), color: "#2f5d7a" },
      ]}
    />
  </Blueprint>
);

/** A drinking glass icon. */
const Glass: React.FC<{ x: number; y: number; cross: number }> = ({ x, y, cross }) => (
  <g transform={`translate(${x},${y})`}>
    <path d="M-60 -110 L60 -110 L44 90 L-44 90 Z" fill="rgba(244,239,226,0.12)" stroke={colors.white} strokeWidth={6} />
    <path d="M-52 -20 L52 -20 L44 90 L-44 90 Z" fill={colors.amber} opacity={0.7} />
    <line x1={-110} y1={-130} x2={110} y2={110} stroke={colors.redBright} strokeWidth={16} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - cross} />
  </g>
);

/** 13: not only for drinking; then chemicals, fuel, explosives. */
const Shot13: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(13, 0);
  const out = ramp(f, b - 8, b + 6);
  const items = [
    { t: "CHEMICALS", cue: "S17:chemicals" },
    { t: "FUEL", cue: "S17:fuel" },
    { t: "EXPLOSIVES", cue: "S17:explosives", sub: "FIRST WORLD WAR" },
  ];
  return (
    <Blueprint>
      <Svg opacity={1 - out}>
        <Glass x={960} y={420} cross={ramp(f, 14, 30)} />
      </Svg>
      <AbsoluteFill style={{ opacity: 1 - out }}>
        <TopTag from={6}>NOT ONLY FOR DRINKING</TopTag>
      </AbsoluteFill>
      <Svg opacity={out}>
        <rect x={810} y={170} width={300} height={100} rx={10} fill="#2f5d7a" stroke={colors.white} strokeWidth={4} />
        <T x={960} y={235} size={40}>
          ALCOHOL
        </T>
        {items.map((it, i) => {
          const p = ramp(f, at(13, it.cue) - 4, at(13, it.cue) + 8);
          const x = 480 + i * 480;
          return (
            <g key={i} opacity={p}>
              <Arrow x1={960} y1={280} x2={x} y2={450} color={colors.white} w={6} />
              <rect x={x - 190} y={460} width={380} height={120} rx={10} fill={i === 2 ? "#5a1f1a" : "#1d2a4a"} stroke={colors.white} strokeWidth={4} />
              <T x={x} y={535} size={42}>
                {it.t}
              </T>
              {it.sub ? (
                <T x={x} y={630} size={28} color={colors.gold}>
                  {it.sub}
                </T>
              ) : null}
            </g>
          );
        })}
      </Svg>
    </Blueprint>
  );
};

/** 14: map: the distillery in Cambridge. */
const Shot14: React.FC = () => {
  const f = useCurrentFrame();
  return <HarborMap pins={[{ x: 260, y: 330, label: "USIA DISTILLERY", p: ramp(f, at(14, "S18:distillery") - 6, at(14, "S18:distillery") + 8), dx: 150 }]} />;
};

/** 15: map: a ship from the Caribbean; Purity's tank on the North End waterfront. */
const Shot15: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <HarborMap
      ship={ramp(f, at(15, "S19:ship") - 30, shotLen(15) - 6)}
      pins={[
        { x: 260, y: 330, label: "USIA DISTILLERY", p: 1, dx: 150 },
        { x: 1040, y: 500, label: "PURITY DISTILLING", p: ramp(f, at(15, "S19:purity") - 4, at(15, "S19:purity") + 10), dx: 60, dy: -30, color: colors.amber },
      ]}
    />
  );
};

/** 16: 1915: the tank goes up course by course on Commercial Street. */
const Shot16: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-70, 30, -42], target: [0, 7, TANK.z], fov: 40 }, { position: [-58, 26, -46], target: [0, 8, TANK.z], fov: 40 }, shotLen(16), f);
  return (
    <AbsoluteFill>
      <Waterfront camera={cam} tank={{ paint: 0, built: ramp(f, 6, shotLen(16) - 30) }} />
      <PlaceDate date="1915" place="COMMERCIAL STREET" placeFrom={at(16, "S20:commercial")} />
    </AbsoluteFill>
  );
};

/** 17: the crowded neighborhood. */
const Shot17: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [70, 62, 150], target: [0, 4, 0], fov: 42 }, { position: [58, 58, 148], target: [-2, 4, 0], fov: 42 }, shotLen(17), f);
  return (
    <AbsoluteFill>
      <Waterfront camera={cam} tank={{ paint: 0 }} el={{ train: -40 + f * 0.3 }}>
        <StreetLife frame={f} />
      </Waterfront>
      <TopTag from={2}>A CROWDED NEIGHBORHOOD</TopTag>
    </AbsoluteFill>
  );
};

/** 18: labels on the neighborhood as they're named. */
const Shot18: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [58, 58, 148], target: [-2, 4, 0], fov: 42 }, { position: [40, 52, 140], target: [-4, 4, 0], fov: 42 }, shotLen(18) + 60, f);
  const pin = (p: [number, number, number]) => toScreen(cam, p);
  const labels = [
    { text: "TENEMENTS", cue: "S22:tenements", p: [-30, 16, -24] as [number, number, number], dx: -140, dy: -110 },
    { text: "FIREHOUSE", cue: "S22:firehouse", p: [FIREHOUSE[0], 10, FIREHOUSE[2]] as [number, number, number], dx: 160, dy: -150 },
    { text: "FREIGHT YARD", cue: "S22:freight", p: [-62, 6, 32] as [number, number, number], dx: -100, dy: -160 },
    { text: "ELEVATED RAILWAY", cue: "S22:elevated", p: [40, 7, -1.5] as [number, number, number], dx: 220, dy: 80 },
  ];
  return (
    <AbsoluteFill>
      <Waterfront camera={cam} tank={{ paint: 0 }} el={{ train: -20 + f * 0.3 }}>
        <StreetLife frame={f + 45} />
      </Waterfront>
      {labels.map((l, i) => {
        const [px, py] = pin(l.p);
        const x = Math.min(1700, Math.max(220, px + l.dx));
        const y = Math.min(700, Math.max(140, py + l.dy));
        return <Label key={i} text={l.text} x={x} y={y} pinX={px} pinY={py} from={at(18, l.cue) - 4} fontSize={32} />;
      })}
    </AbsoluteFill>
  );
};

/** 19: kids played next to the tank (small silhouettes). */
const Shot19: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [0, 1.6, 2], target: [-9.5, 1.6, 10], fov: 40 }, { position: [-1.5, 1.6, 2.6], target: [-9.5, 1.7, 10], fov: 38 }, shotLen(19), f);
  return <Waterfront camera={cam} tank={{ paint: 0 }}><StreetLife frame={f + 80} /></Waterfront>;
};

/** 20: the real tank, photographed from Commercial Street. */
const Shot20: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <ArchivePhoto src="molasses/photos/North_End_molasses_tank.jpg" f={f} dur={shotLen(20) + 60} zoom={[1.02, 1.08]} pan={[[0, 0], [-1, 0]]} credit={CREDIT_TANK} tag="THE TANK, BEFORE 1919" />
      <TopTag from={at(20, "S24:fifty")} size={46} top={180}>
        50 FT TALL · 90 FT ACROSS
      </TopTag>
    </AbsoluteFill>
  );
};

/** 21: the cutaway fills; a counter runs up to 2.3 million gallons. */
const Shot21: React.FC = () => {
  const f = useCurrentFrame();
  const fill = ramp(f, 4, shotLen(21) - 10);
  const n = Math.round(fill * 2300) * 1000;
  return (
    <Blueprint>
      <Svg>
        <TankSection cx={700} base={780} w={520} h={460} fill={fill * 0.97} />
      </Svg>
      <div style={{ position: "absolute", left: 1080, top: 360, fontFamily: fonts.mono, fontWeight: 600, color: colors.white }}>
        <div style={{ fontSize: 96, letterSpacing: 2 }}>{n.toLocaleString("en-US")}</div>
        <div style={{ fontSize: 40, letterSpacing: 6, color: colors.amber }}>GALLONS</div>
      </div>
    </Blueprint>
  );
};

/** 22: the weight when full. */
const Shot22: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, at(22, "S26:thirteen") - 6, at(22, "S26:thirteen") + 8);
  return (
    <Blueprint>
      <Svg>
        <TankSection cx={700} base={780} w={520} h={460} fill={0.97} />
      </Svg>
      <div style={{ position: "absolute", left: 1080, top: 330, fontFamily: fonts.mono, fontWeight: 600, color: colors.white }}>
        <div style={{ fontSize: 64, letterSpacing: 2, opacity: 1 - p * 0.6 }}>2,300,000 GAL</div>
        <div style={{ fontSize: 96, letterSpacing: 2, opacity: p, color: colors.gold, whiteSpace: "nowrap" }}>≈ 13,000 TONS</div>
        <div style={{ fontSize: 34, letterSpacing: 5, opacity: p }}>OF MOLASSES, WHEN FULL</div>
      </div>
    </Blueprint>
  );
};

/** 23: low angle up the tank wall; then the title block asks for the engineer. */
const Shot23: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(23, 0);
  const cam = camAt({ position: [-10, 1.7, 4], target: [0, 13, TANK.z], fov: 50 }, { position: [-6, 1.7, 5], target: [0, 15, TANK.z], fov: 50 }, shotLen(23), f);
  const blk = ramp(f, b - 6, b + 8);
  void TANK_TOP;
  return (
    <AbsoluteFill>
      <Waterfront camera={cam} tank={{ paint: 0 }} />
      <AbsoluteFill style={{ opacity: 1 - blk }}>
        <TopTag from={4}>A SERIOUS STRUCTURE</TopTag>
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: blk }}>
        <Blueprint>
          <TankTitleBlock engineer="?" color={colors.gold} />
        </Blueprint>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const CH1: Record<number, React.FC> = {
  1: Shot1, 2: Shot2, 3: Shot3, 4: Shot4, 5: Shot5, 6: Shot6, 7: Shot7, 8: Shot8, 9: Shot9, 10: Shot10,
  11: Shot11, 12: Shot12, 13: Shot13, 14: Shot14, 15: Shot15, 16: Shot16, 17: Shot17, 18: Shot18, 19: Shot19, 20: Shot20,
  21: Shot21, 22: Shot22, 23: Shot23,
};
