import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { camAt, fanAt, ON_GROUND, PlaneAt, World } from "../three/scenes";
import { colors } from "../theme";
import { at, beatAt, ramp, shotLen } from "./common";
import { LNI_PATH, TagAt } from "./ChA";
import { Box, Column, FadeIn, FlightLine, ForceBar, GeoMap, GRAY, INKC, Layer, Line, mono, Navy, OUTC, PilotCap, PLACES, Pulse, Svg, Town, TraceChart, TrimGauge, VIEWS } from "./kit";

/*
 * Chapter group E: shots 72–87: Lion Air Flight 610, October 29, 2018.
 * The trace is a shape, not data: the captain answers each MCAS push (more than twenty),
 * then after the handover the first officer's shorter bursts lose a little each time.
 * The flight ends as a map line that stops and turns dashed. No aircraft in that shot, no impact.
 */

/** Captain's phase: 21 push/answer pairs that cancel; first officer's phase: shorter answers. */
const CAPT_END = 0.7;
const P610: Pulse[] = [
  ...Array.from({ length: 21 }, (_, i) => [
    { t: 0.03 + i * 0.032, kind: "mcas" as const, len: 0.012, amt: 1 },
    { t: 0.046 + i * 0.032, kind: "pilot" as const, len: 0.012, amt: 1 },
  ]).flat(),
  ...Array.from({ length: 5 }, (_, i) => [
    { t: 0.72 + i * 0.045, kind: "mcas" as const, len: 0.014, amt: 1 },
    { t: 0.74 + i * 0.045, kind: "pilot" as const, len: 0.006, amt: 0.4 },
  ]).flat(),
];
const K = 1.2;

const Trace: React.FC<{ u: number; p?: number; counter?: boolean; pitch?: boolean; x?: number; w?: number; marks?: { t: number; text: string; color?: string; p?: number }[] }> = ({ u, p = 1, counter, pitch, x = 960, w = 1500, marks }) => (
  <TraceChart pulses={P610} u={u} k={K} y={640} h={490} x={x} w={w} p={p} counter={counter} pitchLine={pitch} title="STABILIZER TRIM · FLIGHT 610" marks={marks} />
);

/** 72: dawn at Jakarta; the MAX rolls down the runway. */
const Shot72: React.FC = () => {
  const f = useCurrentFrame();
  const x = -40 + f * 0.55 + f * f * 0.0015;
  const cam = camAt({ position: [x - 34, 3.2, 52], target: [x + 2, 2.4, 0], fov: 36 }, { position: [x - 30, 3.0, 50], target: [x + 4, 2.4, 0], fov: 36 }, shotLen(72), f);
  return (
    <FadeIn n={10}>
      <World mood="dawn" ground="runway" camera={cam} frame={f}>
        <PlaneAt position={[x, ON_GROUND, 0]} livery="red" fan={fanAt(f)} flaps={1} />
      </World>
      <TagAt a={8} text="LION AIR FLIGHT 610 · JAKARTA" />
      <TagAt a={30} text="OCT 29, 2018 · 6:20 A.M." y={180} color={INKC} />
    </FadeIn>
  );
};

/** 73: the control column shakes (the stick shaker). No sound. */
const Shot73: React.FC = () => {
  const f = useCurrentFrame();
  const s = ramp(f, 6, 12);
  return (
    <Navy>
      <Svg>
        <Column x={960} y={560} s={1.25} shake={s} frame={f} p={ramp(f, 0, 6)} />
        <PilotCap x={520} y={700} s={1.1} p={ramp(f, 4, 12)} />
        <text x={520} y={790} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} fill={INKC} letterSpacing={3} opacity={ramp(f, 4, 12)}>CAPTAIN</text>
      </Svg>
      <TagAt a={6} text="STICK SHAKER" color={colors.amber} />
      <TagAt a={20} text="FROM THE MOMENT OF LIFTOFF" y={180} color={INKC} />
    </Navy>
  );
};

/** One pilot's airspeed and altitude readout. */
const Readout: React.FC<{ x: number; who: string; spd: number; alt: number; p: number }> = ({ x, who, spd, alt, p }) => (
  <g opacity={p} transform={`translate(${x} 600)`}>
    <rect x={-320} y={-230} width={640} height={420} rx={18} fill={colors.display} stroke={INKC} strokeWidth={4} />
    <text x={0} y={-170} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={32} fill={INKC} letterSpacing={4}>{who}</text>
    <text x={-150} y={-90} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} fill={colors.amber}>IAS (KT)</text>
    <text x={150} y={-90} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} fill={colors.amber}>ALT (FT)</text>
    <text x={-150} y={30} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={96} fill="#fff">{Math.round(spd)}</text>
    <text x={150} y={30} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={84} fill="#fff">{Math.round(alt / 10) * 10}</text>
  </g>
);

/** 74: the two pilots' readouts disagree; beat: the numbers flicker apart. */
const Shot74: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(74, 0);
  const d = ramp(f, b - 10, b + 20);
  const jit = f > b - 10 ? Math.sin(f * 1.7) * 3 : 0;
  return (
    <Navy>
      <Svg>
        <Readout x={560} who="CAPTAIN" spd={200 - 18 * d + jit} alt={900 - 120 * d} p={ramp(f, 2, 10)} />
        <Readout x={1360} who="FIRST OFFICER" spd={200 + 6 * d} alt={900 + 80 * d} p={ramp(f, 6, 14)} />
        <text x={960} y={620} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={110} fill={colors.amber} opacity={d}>≠</text>
      </Svg>
      <TagAt a={6} text="IAS DISAGREE · ALT DISAGREE" color={colors.amber} />
      <TagAt a={b} text="DIFFERENT NUMBERS" y={180} color={INKC} />
    </Navy>
  );
};

/** 75: climbing; camera over the wing; the flaps retract; beat: MCAS lights and the trace begins. */
const Shot75: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(75, 0);
  const cam = camAt({ position: [-16, 7, 17], target: [-1, -0.5, 4], fov: 44 }, { position: [-15, 7.5, 16], target: [-1, -0.5, 4.2], fov: 44 }, shotLen(75), f);
  return (
    <AbsoluteFill>
      <World mood="dawn" ground="none" camera={cam} frame={f}>
        <PlaneAt pitch={0.12} gear={0} fan={fanAt(f)} flaps={1 - ramp(f, 4, 30)} livery="red" />
      </World>
      <Svg>
        <Box x={1600} y={420} w={340} h={140} text="MCAS" color={colors.mcas} fill={b <= f ? "rgba(120,20,20,0.85)" : "#121a33"} size={60} p={ramp(f, b - 4, b + 2)} />
      </Svg>
      <TagAt a={6} text="FLAPS UP" />
      <TagAt a={b} text="MCAS WAKES UP" y={180} red />
    </AbsoluteFill>
  );
};

/** 76: the first red push; the trim gauge goes nose-down. */
const Shot76: React.FC = () => {
  const f = useCurrentFrame();
  const u = ramp(f, 0, 40, 0.02, 0.044);
  return (
    <Navy>
      <Svg>
        <Trace u={u} p={ramp(f, 0, 6)} x={820} w={1300} />
        <TrimGauge x={1680} y={500} s={0.5} nd={0.5 * ramp(f, 14, 40)} />
      </Svg>
      <TagAt a={14} text="NOSE DOWN" red />
    </Navy>
  );
};

/** The captain's trim switch on the control wheel (a thumb switch). */
const ThumbSwitch: React.FC<{ x: number; y: number; on: number; p: number }> = ({ x, y, on, p }) => (
  <g transform={`translate(${x} ${y})`} opacity={p}>
    <path d="M -150 -30 L 150 -30 L 170 40 L 90 40 L 70 0 L -70 0 L -90 40 L -170 40 Z" fill="#2a2f38" stroke={INKC} strokeWidth={5} strokeLinejoin="round" />
    <rect x={-150} y={-60} width={40} height={36} rx={6} fill={on > 0.5 ? colors.pilot : GRAY} stroke={OUTC} strokeWidth={3} />
    <text x={-130} y={-80} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={22} fill={colors.pilot}>TRIM ▲</text>
  </g>
);

/** 77: the captain answers; beat: the needle returns; beat: MCAS resets. */
const Shot77: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(77, 0);
  const b2 = beatAt(77, 1);
  const u = ramp(f, 0, b1, 0.044, 0.06);
  return (
    <Navy>
      <Svg>
        <Trace u={u} x={820} w={1300} />
        <TrimGauge x={1680} y={500} s={0.5} nd={0.5 * (1 - ramp(f, b1 - 20, b1 + 4))} />
        <ThumbSwitch x={1680} y={760} on={f > 20 && f < b1 + 10 ? 1 : 0} p={ramp(f, 10, 20)} />
        <Box x={1680} y={330} w={280} h={100} text={f >= b2 ? "MCAS ↺" : "MCAS"} color={f >= b2 ? INKC : colors.mcas} size={44} p={ramp(f, b2 - 6, b2 + 2)} />
      </Svg>
      <TagAt a={10} text="CAPTAIN: TRIM BACK UP" color={colors.pilot} />
      <TagAt a={b1} text="IT WORKED" y={180} color={colors.ok} />
      <TagAt a={b2} text="IT ALSO RESET MCAS" y={280} red />
    </Navy>
  );
};

/** 78: five seconds, then the next push. */
const Shot78: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.max(0, 5 - Math.floor(f / 10));
  const u = ramp(f, 46, 64, 0.06, 0.076);
  return (
    <Navy>
      <Svg>
        <Trace u={u} x={820} w={1300} />
        <text x={1680} y={420} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={180} fill={n ? INKC : colors.mcas}>
          {n ? `${n}` : "!"}
        </text>
        <text x={1680} y={500} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={GRAY} letterSpacing={3}>SECONDS</text>
      </Svg>
      <TagAt a={4} text="5 S LATER: AGAIN" red />
    </Navy>
  );
};

/** 79: the trace runs; the counter climbs past 20. */
const Shot79: React.FC = () => {
  const f = useCurrentFrame();
  const u = ramp(f, 0, shotLen(79) - 6, 0.076, CAPT_END);
  return (
    <Navy>
      <Svg>
        <Trace u={u} counter />
      </Svg>
      <TagAt a={30} text="MORE THAN 20 TIMES" red />
    </Navy>
  );
};

/** 80: the pitch line holds level; a checklist booklet flips beside it. */
const Shot80: React.FC = () => {
  const f = useCurrentFrame();
  const flip = (f / 14) % 1;
  return (
    <Navy>
      <Svg>
        <Trace u={CAPT_END} pitch x={800} w={1240} />
        <g transform="translate(1660 600)" opacity={ramp(f, at(80, "S110:first") - 6, at(80, "S110:first") + 4)}>
          <rect x={-130} y={-170} width={260} height={340} rx={8} fill={colors.parchment} stroke={OUTC} strokeWidth={4} />
          <g transform={`scale(${Math.abs(Math.cos(flip * Math.PI))} 1)`} style={{ transformOrigin: "-130px 0px" }}>
            <rect x={-130} y={-170} width={260} height={340} rx={8} fill="#f6f1e3" stroke="#b8ab84" strokeWidth={3} />
          </g>
          <text x={0} y={-110} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={26} fill={colors.ink}>CHECKLISTS</text>
          <text x={0} y={220} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={24} fill={INKC} letterSpacing={2}>FIRST OFFICER</text>
        </g>
      </Svg>
      <TagAt a={6} text="THE CAPTAIN HELD IT LEVEL" color={colors.ok} />
    </Navy>
  );
};

/** 81: the word MCAS, a crossed-out speech bubble. */
const Shot81: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <g opacity={ramp(f, 2, 12)} transform="translate(960 470)">
          <path d="M -420 -170 L 420 -170 Q 460 -170 460 -130 L 460 110 Q 460 150 420 150 L -160 150 L -260 240 L -240 150 L -420 150 Q -460 150 -460 110 L -460 -130 Q -460 -170 -420 -170 Z" fill="#121a33" stroke={INKC} strokeWidth={6} />
          <text x={0} y={50} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={170} fill={colors.gold} letterSpacing={10}>MCAS</text>
          <line x1={-480} y1={190} x2={480} y2={-200} stroke={colors.redBright} strokeWidth={16} strokeLinecap="round" opacity={ramp(f, 30, 40)} />
        </g>
      </Svg>
      <TagAt a={20} text="NOBODY IN THE COCKPIT HAD HEARD OF IT" red />
    </Navy>
  );
};

/** 82: the controls go from the left seat to the right; beat: the pull force grows. */
const Shot82: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(82, 0);
  const h = ramp(f, at(82, "S112:handed"), at(82, "S112:handed") + 24);
  const cx = 520 + 560 * h;
  return (
    <Navy>
      <Svg>
        <PilotCap x={520} y={520} s={1.3} p={ramp(f, 2, 10)} color={h < 0.5 ? colors.gold : INKC} />
        <PilotCap x={1080} y={520} s={1.3} p={ramp(f, 4, 12)} color={h > 0.5 ? colors.gold : INKC} />
        <text x={520} y={630} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={INKC} letterSpacing={3}>CAPTAIN</text>
        <text x={1080} y={630} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={INKC} letterSpacing={3}>FIRST OFFICER</text>
        <g transform={`translate(${cx} 800) scale(0.9)`}>
          <path d="M -120 -30 L 120 -30 L 140 40 L 70 40 L 50 0 L -50 0 L -70 40 L -140 40 Z" fill="#2a2f38" stroke={colors.gold} strokeWidth={6} strokeLinejoin="round" />
          <text x={0} y={100} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} fill={colors.gold} letterSpacing={3}>CONTROLS</text>
        </g>
        <ForceBar x={1600} y={880} h={520} lb={40 + 45 * ramp(f, b, b + 40)} p={ramp(f, b - 8, b)} />
      </Svg>
      <TagAt a={at(82, "S112:handed")} text="CONTROLS HANDED OVER" />
      <TagAt a={b} text="PULLING HARD" y={180} color={colors.gold} />
    </Navy>
  );
};

/** 83: the first officer's trim bursts are shorter. */
const Shot83: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <Trace u={ramp(f, 0, shotLen(83), CAPT_END, 0.81)} marks={[{ t: 0.705, text: "HANDOVER", color: colors.gold }]} />
      </Svg>
      <TagAt a={4} text="SHORTER TRIM BURSTS" color={colors.pilot} />
    </Navy>
  );
};

/** 84: the trim line steps down. */
const Shot84: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <Trace u={ramp(f, 0, shotLen(84) - 10, 0.81, 0.93)} marks={[{ t: 0.705, text: "HANDOVER", color: colors.gold }]} />
      </Svg>
      <TagAt a={4} text="MCAS TAKES A LITTLE MORE EACH TIME" red />
    </Navy>
  );
};

/** 85: the column force passes 100 lb; beat: the 75 lb limit. */
const Shot85: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(85, 0);
  return (
    <Navy>
      <Svg>
        <ForceBar x={960} y={800} h={560} w={200} lb={80 + 25 * ramp(f, 0, 60)} limitP={ramp(f, b, b + 10)} color={colors.redBright} />
      </Svg>
      <TagAt a={20} text="> 100 LB ON THE COLUMN" red />
      <TagAt a={b} text="RULE: 75 LB" y={180} color={INKC} />
    </Navy>
  );
};

/** 86: the flight line over the Java Sea stops and turns dashed. No aircraft, no impact. */
const Shot86: React.FC = () => {
  const f = useCurrentFrame();
  const s = at(86, "S118:six");
  return (
    <FadeIn n={8}>
      <GeoMap view={VIEWS.javaClose}>
        {(vv) => (
          <>
            <FlightLine id="lni86" v={vv} pts={LNI_PATH} p={ramp(f, 0, s + 20)} dash={ramp(f, s + 40, s + 80)} />
            <Town v={vv} at={PLACES.jakarta} text="JAKARTA" dy={44} dx={-20} anchor="end" />
          </>
        )}
      </GeoMap>
      <TagAt a={s} text="06:31 · 11 MINUTES AFTER TAKEOFF" />
    </FadeIn>
  );
};

/** 87: plain navy; one line. */
const Shot87: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Layer o={ramp(f, 4, 24)}>
        <Line text="189 PEOPLE" p={1} y={470} size={120} font="mono" color={INKC} />
      </Layer>
      <div style={{ position: "absolute", top: 580, width: "100%", textAlign: "center", ...mono, fontSize: 34, letterSpacing: 6, color: GRAY, opacity: ramp(f, 20, 40) }}>
        LION AIR FLIGHT 610
      </div>
    </Navy>
  );
};

export const CHE: Record<number, React.FC> = {
  72: Shot72,
  73: Shot73,
  74: Shot74,
  75: Shot75,
  76: Shot76,
  77: Shot77,
  78: Shot78,
  79: Shot79,
  80: Shot80,
  81: Shot81,
  82: Shot82,
  83: Shot83,
  84: Shot84,
  85: Shot85,
  86: Shot86,
  87: Shot87,
};
