import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { camAt, Figure, FIREHOUSE, StreetLife, TANK, useToon, Wave, Waterfront } from "../three/Waterfront";
import { colors, fonts } from "../theme";
import { Checklist, Clock, QuoteCard, Stamp, Ticket } from "./cards";
import { at, beatAt, Blueprint, ramp, shotLen, Statement, TopTag } from "./common";
import { Arrow, FloodPlan, HarborMap, Svg, T, TankSection, Thermometer } from "./diagrams";
import { ChapterOpen, Dark } from "./kit";

const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const W = colors.white;

/** 52: chapter card; then the gray tank, streaks start down the seams. */
const Shot52: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-22, 5, -4], target: [0, 7, TANK.z], fov: 40 }, { position: [-19, 5, -3], target: [0, 7, TANK.z], fov: 38 }, shotLen(52) + 60, f);
  return (
    <ChapterOpen title="THE TANK THAT TALKED" until={30}>
      <Waterfront camera={cam} tank={{ paint: 0, leaks: ramp(f, 34, shotLen(52) + 40) * 0.6 }} />
    </ChapterOpen>
  );
};

/** 53: close on the streaks. */
const Shot53: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-10, 4, 4], target: [-2, 6, TANK.z - TANK.r], fov: 38 }, { position: [-9, 4.5, 5.5], target: [-2, 5.5, TANK.z - TANK.r], fov: 36 }, shotLen(53), f);
  return (
    <AbsoluteFill>
      <Waterfront camera={cam} tank={{ paint: 0, leaks: 0.6 + 0.4 * ramp(f, 0, shotLen(53)) }} />
      <TopTag from={6}>BROWN STREAKS DOWN THE SEAMS</TopTag>
    </AbsoluteFill>
  );
};

/** Neighbors with buckets at the base (faceless). */
const Collectors: React.FC<{ frame: number }> = ({ frame }) => {
  const can = useToon("#9aa1a6");
  const people: [number, number][] = [
    [-5, TANK.z - TANK.r - 1.6],
    [-2.2, TANK.z - TANK.r - 2.2],
    [3.4, TANK.z - TANK.r - 1.8],
  ];
  return (
    <group>
      {people.map(([x, z], i) => (
        <group key={i}>
          <Figure p={[x + Math.sin((frame + i * 20) / 30) * 0.15, 0, z]} />
          <mesh position={[x + 0.5, 0.25, z + 0.6]} material={can}>
            <cylinderGeometry args={[0.22, 0.18, 0.5, 12]} />
          </mesh>
        </group>
      ))}
    </group>
  );
};

/** 54: neighbors collect it. */
const Shot54: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-6, 2.4, 2], target: [0, 1.5, TANK.z - TANK.r], fov: 44 }, { position: [-4.5, 2.4, 3], target: [0, 1.6, TANK.z - TANK.r], fov: 44 }, shotLen(54), f);
  return (
    <AbsoluteFill>
      <Waterfront camera={cam} tank={{ paint: 0, leaks: 1 }}>
        <Collectors frame={f} />
      </Waterfront>
      <TopTag from={at(54, "S75:collected") - 4}>NEIGHBORS COLLECTED IT</TopTag>
    </AbsoluteFill>
  );
};

/** 55: sound waves come off a tank outline. */
const Shot55: React.FC = () => {
  const f = useCurrentFrame();
  const s = ramp(f, at(55, "S77:groaning") - 10, at(55, "S77:groaning"));
  return (
    <Blueprint>
      <Svg>
        <TankSection cx={960} base={820} w={460} h={480} fill={0.9} />
        {[0, 1, 2].map((k) => {
          const ph = ((f / 24 + k / 3) % 1) * s;
          return (
            <g key={k} opacity={(1 - ph) * s}>
              <path d={`M ${1230 + ph * 160} ${420} Q ${1290 + ph * 200} ${580} ${1230 + ph * 160} ${740}`} fill="none" stroke={colors.gold} strokeWidth={8} />
              <path d={`M ${690 - ph * 160} ${420} Q ${630 - ph * 200} ${580} ${690 - ph * 160} ${740}`} fill="none" stroke={colors.gold} strokeWidth={8} />
            </g>
          );
        })}
      </Svg>
      <TopTag from={at(55, "S77:groaning") - 2}>GROANING · CREAKING</TopTag>
    </Blueprint>
  );
};

/** 56 */
const Shot56: React.FC = () => (
  <Blueprint>
    <Statement text="THE COMPANY'S RESPONSE?" size={100} from={0} />
  </Blueprint>
);

/** 57: paint sweeps the tank from gray to brown; the streaks vanish. */
const Shot57: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(57, 0);
  const cam = camAt({ position: [-24, 6, -6], target: [0, 7, TANK.z], fov: 40 }, { position: [-21, 6, -5], target: [0, 7, TANK.z], fov: 40 }, shotLen(57), f);
  const p = ramp(f, at(57, "S79:painted") - 4, b + 4);
  return (
    <AbsoluteFill>
      <Waterfront camera={cam} tank={{ paint: p, leaks: 1 }} />
      <TopTag from={at(57, "S79:painted")}>PAINTED BROWN</TopTag>
      <AbsoluteFill style={{ opacity: ramp(f, b, b + 10) }}>
        <div style={{ position: "absolute", top: 190, width: "100%", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.gold, letterSpacing: 4, textShadow: "0 3px 12px rgba(0,0,0,0.8)" }}>SAME COLOR AS THE LEAKS</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** 58: cheap, fast, on schedule. */
const Shot58: React.FC = () => (
  <Blueprint>
    <Checklist
      title="The fix"
      w={900}
      rows={[
        { text: "CHEAP", at: at(58, "S81:cheap") },
        { text: "FAST", at: at(58, "S81:fast") },
        { text: "ON SCHEDULE", at: at(58, "S81:schedule") },
      ]}
    />
  </Blueprint>
);

/** 59: ACCIDENT crossed out, CHOICE written. */
const Shot59: React.FC = () => {
  const f = useCurrentFrame();
  const x = ramp(f, at(59, "S82:became") - 6, at(59, "S82:became") + 6);
  const c = ramp(f, at(59, "S82:choice") - 4, at(59, "S82:choice") + 8);
  return (
    <Blueprint>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 120 }}>
        <div style={{ position: "relative", fontFamily: fonts.serif, fontWeight: 700, fontSize: 120, color: W, opacity: 1 - 0.5 * c }}>
          AN ACCIDENT WAITING
          <div style={{ position: "absolute", left: -20, right: -20, top: "52%", height: 14, background: colors.redBright, transformOrigin: "left", scale: `${x} 1` }} />
        </div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 150, color: colors.gold, opacity: c, marginTop: 30 }}>A CHOICE</div>
      </AbsoluteFill>
    </Blueprint>
  );
};

/** 60: report slips pile up. */
const Shot60: React.FC = () => {
  const f = useCurrentFrame();
  const slips = [
    { t: "LEAKS AT THE SEAMS", x: 760, y: 420, r: -5 },
    { t: "NOISES WHEN FILLING", x: 1160, y: 470, r: 4 },
    { t: "LEAKS AGAIN", x: 900, y: 560, r: -2 },
    { t: "GROANING", x: 1080, y: 620, r: 6 },
  ];
  return (
    <Blueprint>
      {slips.map((s, i) => (
        <Ticket key={i} title={s.t} no={`REPORT ${i + 1}`} x={s.x} y={s.y} rot={s.r} p={ramp(f, 4 + i * 14, 14 + i * 14)} />
      ))}
    </Blueprint>
  );
};

/** 61: stamp on the pile; then the quote. */
const Shot61: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(61, 0);
  const q = ramp(f, b - 6, b + 4);
  const slips = [
    { t: "LEAKS AT THE SEAMS", x: 760, y: 420, r: -5 },
    { t: "NOISES WHEN FILLING", x: 1160, y: 470, r: 4 },
    { t: "LEAKS AGAIN", x: 900, y: 560, r: -2 },
    { t: "GROANING", x: 1080, y: 620, r: 6 },
  ];
  return (
    <Blueprint>
      <AbsoluteFill style={{ opacity: 1 - q }}>
        {slips.map((s, i) => (
          <Ticket key={i} title={s.t} no={`REPORT ${i + 1}`} x={s.x} y={s.y} rot={s.r} />
        ))}
        <Stamp text="TANK IS FINE" at={at(61, "S84:fine") - 4} x={960} y={520} size={100} rot={-8} />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: q }}>{f >= b - 6 ? <QuoteCard quote={<>“It had been fine yesterday.”</>} from={b - 6} /> : null}</AbsoluteFill>
    </Blueprint>
  );
};

/** 62: chapter card; then the thermometer at 2°F. */
const Shot62: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <ChapterOpen title="JANUARY 15, 1919" until={34}>
      <Blueprint>
        <Thermometer tempF={2} p={ramp(f, 40, 54)} y={470} />
        <div style={{ position: "absolute", left: 1220, top: 420, fontFamily: fonts.mono, fontWeight: 600, fontSize: 90, color: colors.cold, opacity: ramp(f, at(62, "S86:two") - 4, at(62, "S86:two") + 8) }}>≈ 2°F</div>
      </Blueprint>
    </ChapterOpen>
  );
};

/** 63: the thermometer climbs above 40°F. */
const Shot63: React.FC = () => {
  const f = useCurrentFrame();
  const t = 2 + 41 * ramp(f, at(63, "S88:climbed") - 10, at(63, "S88:forty") + 6);
  return (
    <Blueprint>
      <Thermometer tempF={t} y={470} />
      <div style={{ position: "absolute", left: 1220, top: 420, fontFamily: fonts.mono, fontWeight: 600, fontSize: 90, color: t > 38 ? colors.warm : colors.cold }}>{t > 40 ? "ABOVE 40°F" : `${Math.round(t)}°F`}</div>
      <TopTag from={4}>THEN THE WEATHER TURNED</TopTag>
    </Blueprint>
  );
};

/** 64: a fresh load arrives days before. */
const Shot64: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <HarborMap ship={0.4 + 0.6 * ramp(f, 0, shotLen(64) - 10)} pins={[{ x: 1040, y: 500, label: "THE TANK", p: 1, color: colors.amber, dx: 60, dy: -30 }]}>
      <T x={960} y={110} size={44} o={ramp(f, at(64, "S89:fresh") - 4, at(64, "S89:fresh") + 8)}>
        A FRESH LOAD · DAYS BEFORE
      </T>
    </HarborMap>
  );
};

/** 65: warm molasses goes in on top of cold. */
const Shot65: React.FC = () => {
  const f = useCurrentFrame();
  const w = ramp(f, at(65, "S90:top") - 10, at(65, "S90:cold") + 10);
  return (
    <Blueprint>
      <Svg>
        <TankSection cx={700} base={820} w={460} h={480} fill={0.78 + 0.15 * w} warm={w} />
      </Svg>
      <div style={{ position: "absolute", left: 1060, top: 360, fontFamily: fonts.mono, fontWeight: 600, fontSize: 46, letterSpacing: 3, lineHeight: 1.7 }}>
        <div style={{ color: colors.warm, opacity: ramp(f, at(65, "S90:warmed") - 4, at(65, "S90:warmed") + 8) }}>WARM, TO PUMP EASILY</div>
        <div style={{ color: colors.cold, opacity: ramp(f, at(65, "S90:cold") - 4, at(65, "S90:cold") + 8) }}>ON TOP OF COLD</div>
      </div>
    </Blueprint>
  );
};

/** 66: nearly full. */
const Shot66: React.FC = () => (
  <Blueprint>
    <Svg>
      <TankSection cx={700} base={820} w={460} h={480} fill={0.93} warm={1} />
      <line x1={960} y1={820 - 480 * 0.93} x2={1060} y2={820 - 480 * 0.93} stroke={colors.gold} strokeWidth={5} />
    </Svg>
    <div style={{ position: "absolute", left: 1080, top: 340, fontFamily: fonts.mono, fontWeight: 600, fontSize: 70, color: colors.gold }}>NEARLY FULL</div>
  </Blueprint>
);

/** 67: the street at 12:30; walkers and a train; a rumble shakes the tank. */
const Shot67: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-46, 2.6, -8.6], target: [10, 7, 18], fov: 46 }, { position: [-43, 2.6, -8.6], target: [10, 7, 18], fov: 46 }, shotLen(67), f);
  const rumble = ramp(f, at(67, "S92:rumble") - 4, at(67, "S92:rumble") + 4);
  return (
    <AbsoluteFill>
      <Waterfront camera={cam} mood="noon" tank={{ shake: 0.06 * rumble, frame: f }} el={{ train: 20 - f * 0.45 }}>
        <StreetLife frame={f + 300} kids={false} />
      </Waterfront>
      <Clock text="12:30 P.M." sub="JANUARY 15, 1919" from={4} />
    </AbsoluteFill>
  );
};

/** Rivets popping off a seam near the base, one after another. */
const Rivets: React.FC<{ t: number; ring: number }> = ({ t, ring }) => {
  const mat = useToon("#2a2b2e");
  const n = 12;
  return (
    <group>
      {Array.from({ length: n }, (_, i) => {
        const a = -Math.PI / 2 - 0.25 + (i / (n - 1)) * 0.5;
        const t0 = i * 4;
        const k = Math.max(0, t - t0) / 30;
        const x0 = TANK.x + Math.cos(a) * (TANK.r + 0.05);
        const z0 = TANK.z + Math.sin(a) * (TANK.r + 0.05);
        const out = k * 9;
        const y = ring + k * 3 - 6 * k * k;
        if (y < 0.05 && k > 0) return null;
        return (
          <mesh key={i} position={[x0 + Math.cos(a) * out, y, z0 + Math.sin(a) * out]} material={mat}>
            <sphereGeometry args={[0.09, 8, 6]} />
          </mesh>
        );
      })}
    </group>
  );
};

/** 68: close on a seam near the base: rivets pop out one after another. */
const Shot68: React.FC = () => {
  const f = useCurrentFrame();
  const ring = TANK.h / 7;
  const cam = camAt({ position: [-1.2, ring + 0.4, TANK.z - TANK.r - 6], target: [0, ring, TANK.z - TANK.r], fov: 36 }, { position: [-0.8, ring + 0.3, TANK.z - TANK.r - 4.6], target: [0, ring, TANK.z - TANK.r], fov: 36 }, shotLen(68), f);
  return (
    <AbsoluteFill>
      <Waterfront camera={cam} mood="noon" tank={{ shake: 0.03, frame: f }}>
        <Rivets t={f - at(68, "S93:rivets") + 4} ring={ring} />
      </Waterfront>
      <TopTag from={at(68, "S93:shearing") - 4}>RIVETS SHEARING</TopTag>
    </AbsoluteFill>
  );
};

/** Wide from the street side, high enough to see over the El. */
const WIDE = { position: [-58, 26, -34] as [number, number, number], target: [0, 5, 18] as [number, number, number], fov: 42 };

/** 69: the tank splits from the bottom. */
const Shot69: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt(WIDE, { ...WIDE, position: [-55, 25, -32] }, shotLen(69), f);
  return <Waterfront camera={cam} mood="noon" tank={{ burst: 0.12 * ramp(f, at(69, "S94:split") - 4, shotLen(69)), shake: 0.08, frame: f }} />;
};

/** 70: panels swing outward and fly. */
const Shot70: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ ...WIDE, position: [-55, 25, -32] }, { ...WIDE, position: [-62, 28, -38] }, shotLen(70), f);
  const b = 0.12 + 0.5 * ramp(f, 0, shotLen(70));
  return (
    <Waterfront camera={cam} mood="noon" tank={{ burst: b }}>
      <Wave R={14 + 6 * ramp(f, 0, shotLen(70))} H={9} />
    </Waterfront>
  );
};

/** 71: along the El: a panel strikes it; the girders sag. */
const Shot71: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-38, 13, 12], target: [8, 6, -1], fov: 44 }, { position: [-35, 12, 11], target: [8, 5.5, -1], fov: 44 }, shotLen(71), f);
  return (
    <AbsoluteFill>
      <Waterfront camera={cam} mood="noon" tank={{ burst: 0.62 + 0.15 * ramp(f, 0, shotLen(71)) }} el={{ buckle: ramp(f, at(71, "S96:buckled") - 8, at(71, "S96:buckled") + 10) }}>
        <Wave R={20 + 3 * ramp(f, 0, shotLen(71))} H={9} />
      </Waterfront>
      <TopTag from={at(71, "S96:buckled")}>THE EL BUCKLES</TopTag>
    </AbsoluteFill>
  );
};

/** The wave front radius at a 0..1 progress from the tank to the far blocks. */
const waveAt = (u: number) => ({ R: 16 + 64 * u, H: 9 - 6.5 * u });

/** 72 (music only): the molasses rises out of the open tank. */
const Shot72: React.FC = () => {
  const f = useCurrentFrame();
  const u = 0.1 * ramp(f, 0, shotLen(72));
  const cam = camAt({ position: [-50, 22, -20], target: [0, 5, TANK.z], fov: 40 }, { position: [-44, 20, -16], target: [0, 5, TANK.z], fov: 40 }, shotLen(72), f);
  return (
    <Waterfront camera={cam} mood="noon" tank={{ burst: 0.8 + 0.2 * ramp(f, 0, shotLen(72)) }} el={{ buckle: 1 }}>
      <Wave {...waveAt(u)} />
    </Waterfront>
  );
};

/** 73: high wide: the wave spreads; tag. */
const Shot73: React.FC = () => {
  const f = useCurrentFrame();
  const u = 0.1 + 0.25 * ramp(f, 0, shotLen(73));
  const cam = camAt({ position: [-90, 60, -80], target: [0, 2, 16], fov: 42 }, { position: [-96, 64, -84], target: [0, 2, 16], fov: 42 }, shotLen(73), f);
  return (
    <AbsoluteFill>
      <Waterfront camera={cam} mood="noon" tank={{ burst: 1 }} el={{ buckle: 1 }} yard={{ flatten: ramp(f, shotLen(73) * 0.6, shotLen(73)) * 0.4 }}>
        <Wave {...waveAt(u)} />
      </Waterfront>
      <TopTag from={at(73, "S97:twentyfive") - 4}>UP TO 25 FT · ≈ 35 MPH</TopTag>
    </AbsoluteFill>
  );
};

/** 74: along Commercial Street: the wave crosses under the El. */
const Shot74: React.FC = () => {
  const f = useCurrentFrame();
  const u = 0.35 + 0.12 * ramp(f, 0, shotLen(74));
  const cam = camAt({ position: [-46, 2.6, -8.6], target: [10, 4, 12], fov: 46 }, { position: [-44, 2.6, -8.6], target: [10, 4, 10], fov: 46 }, shotLen(74), f);
  return (
    <Waterfront camera={cam} mood="noon" tank={{ burst: 1 }} el={{ buckle: 1 }} yard={{ flatten: 0.5 }}>
      <Wave {...waveAt(u)} />
    </Waterfront>
  );
};

/** 75: yard buildings flatten as the front passes. */
const Shot75: React.FC = () => {
  const f = useCurrentFrame();
  const u = 0.47 + 0.1 * ramp(f, 0, shotLen(75));
  const cam = camAt({ position: [-70, 22, 60], target: [-20, 2, 18], fov: 44 }, { position: [-68, 21, 58], target: [-20, 2, 18], fov: 44 }, shotLen(75), f);
  return (
    <Waterfront camera={cam} mood="noon" tank={{ burst: 1 }} el={{ buckle: 1 }} yard={{ flatten: 0.5 + 0.5 * ramp(f, 4, shotLen(75) - 6) }}>
      <Wave {...waveAt(u)} />
    </Waterfront>
  );
};

/** 76: the firehouse leans and gives way. */
const Shot76: React.FC = () => {
  const f = useCurrentFrame();
  const u = 0.57 + 0.08 * ramp(f, 0, shotLen(76));
  const cam = camAt({ position: [FIREHOUSE[0] + 26, 12, FIREHOUSE[2] - 30], target: [FIREHOUSE[0], 4, FIREHOUSE[2]], fov: 44 }, { position: [FIREHOUSE[0] + 24, 11, FIREHOUSE[2] - 28], target: [FIREHOUSE[0], 4, FIREHOUSE[2]], fov: 44 }, shotLen(76), f);
  return (
    <AbsoluteFill>
      <Waterfront camera={cam} mood="noon" tank={{ burst: 1 }} el={{ buckle: 1 }} yard={{ flatten: 1 }} firehouse={{ crush: ramp(f, at(76, "S100:crushed") - 4, at(76, "S100:crushed") + 16) }}>
        <Wave {...waveAt(u)} />
      </Waterfront>
      <TopTag from={at(76, "S100:firehouse") - 4}>THE FIREHOUSE</TopTag>
    </AbsoluteFill>
  );
};

/** 77: plan view: the flooded area. */
const Shot77: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <FloodPlan spread={ramp(f, 0, shotLen(77) * 0.6)} />
      <TopTag from={at(77, "S101:two") - 4}>2–3 FT DEEP · SEVERAL BLOCKS</TopTag>
    </AbsoluteFill>
  );
};

/** 78: memorial card, held. */
const Shot78: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(78, 0);
  const b2 = beatAt(78, 1);
  const line = (at0: number) => interpolate(f, [at0, at0 + 14], [0, 1], C);
  return (
    <Dark>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 100, textAlign: "center", color: W }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 120, opacity: line(2) }}>21 LIVES LOST</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 42, letterSpacing: 6, marginTop: 30, opacity: line(b1) * 0.9 }}>TWO OF THEM WERE 10 YEARS OLD</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 42, letterSpacing: 6, marginTop: 16, opacity: line(b2) * 0.9 }}>ABOUT 150 INJURED</div>
      </AbsoluteFill>
    </Dark>
  );
};

void Arrow;

export const CH3: Record<number, React.FC> = {
  52: Shot52, 53: Shot53, 54: Shot54, 55: Shot55, 56: Shot56, 57: Shot57, 58: Shot58, 59: Shot59, 60: Shot60, 61: Shot61,
  62: Shot62, 63: Shot63, 64: Shot64, 65: Shot65, 66: Shot66, 67: Shot67, 68: Shot68, 69: Shot69, 70: Shot70, 71: Shot71,
  72: Shot72, 73: Shot73, 74: Shot74, 75: Shot75, 76: Shot76, 77: Shot77, 78: Shot78,
};
