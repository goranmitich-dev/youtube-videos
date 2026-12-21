import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { camAt, fanAt, ON_GROUND, PlaneAt, World } from "../three/scenes";
import { colors } from "../theme";
import { at, beatAt, ramp, shotLen } from "./common";
import { ET_PATH, TagAt } from "./ChA";
import { Column, Cutout, ET_PULSES, FadeIn, FlightLine, ForceBar, GeoMap, GRAY, INKC, Layer, Line, mono, Navy, OUTC, Paper, PFD, PLACES, proj, serif, Svg, TailCutaway, Timer, Town, TraceChart, TrimGauge, TrimWheel, VaneDial, VIEWS } from "./kit";

/*
 * Chapter group F: shots 88–109: the bulletin after Lion Air, why the trim wheel jams at speed,
 * and Ethiopian Airlines Flight 302, March 10, 2019 (EAIB timeline). No people, no impact:
 * the flight ends as a map line that stops and turns dashed.
 */

/** Approximate hub cities of airlines flying the MAX in late 2018 (dots only, not a list). */
const OPERATORS: [number, number][] = [
  [-97, 32.9], [-87.9, 41.9], [-80.3, 25.8], [-122.4, 37.6], [-79.6, 43.7], [-114, 51.1], [-99.1, 19.4], [-46.6, -23.5], [-77, -12], [-70.7, -33.4], [-58.5, -34.6],
  [-0.4, 51.5], [2.5, 49], [13.4, 52.5], [10.6, 59.9], [18, 59.6], [12.6, 55.6], [-6.3, 53.4], [28.8, 41], [37.4, 55.9], [4.8, 52.3], [26.1, 44.6],
  [55.4, 25.3], [51.6, 25.3], [46.7, 24.7], [35, 32], [31.4, 30.1], [38.8, 9], [36.9, -1.3], [28.2, -26.1], [3.3, 6.6],
  [77.1, 28.6], [72.9, 19.1], [90.4, 23.8], [103.9, 1.4], [100.7, 13.7], [106.7, -6.1], [121, 14.5], [116.6, 40.1], [121.8, 31.1], [113.3, 23.4], [104, 30.6], [126.5, 37.5], [139.8, 35.6], [151.2, -33.9], [174.8, -37], [144.8, -37.7],
];

const BulletinDoc: React.FC<{ f: number; enter: number; hi: number; x?: number; y?: number; w?: number; h?: number; rot?: number }> = ({ f, enter, hi, x = 640, y = 620, w = 760, h = 700, rot = -2 }) => (
  <Paper
    x={x}
    y={y}
    w={w}
    h={h}
    rot={rot}
    title="BULLETIN · ALL 737 MAX PILOTS"
    sub="NOVEMBER 2018"
    lines={8}
    p={ramp(f, enter, enter + 10)}
    hi={[
      { row: 2, text: "UNCOMMANDED NOSE-DOWN TRIM (MCAS)", p: hi },
      { row: 5, text: "RUNAWAY STABILIZER PROCEDURE", color: colors.ink, p: 0.25 },
    ]}
  />
);

/** 88: the bulletin; dots for every MAX operator; beat: MCAS highlighted. */
const Shot88: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(88, 0);
  const v = VIEWS.world;
  return (
    <AbsoluteFill>
      <GeoMap view={v} world dim={0.2}>
        {(vv) =>
          OPERATORS.map(([lo, la], i) => {
            const [x, y] = proj(vv, lo, la);
            return <circle key={i} cx={x} cy={y} r={11} fill={colors.gold} stroke={OUTC} strokeWidth={3} opacity={ramp(f, 30 + i * 1.5, 38 + i * 1.5)} />;
          })
        }
      </GeoMap>
      <BulletinDoc f={f} enter={2} hi={ramp(f, b, b + 8)} x={560} y={640} w={720} h={640} />
      <TagAt a={6} text="NOV 2018 · BULLETIN TO EVERY MAX PILOT" />
      <TagAt a={b} text="MCAS NAMED" y={180} color={colors.gold} />
    </AbsoluteFill>
  );
};

/** 89: the procedure card. */
const Shot89: React.FC = () => {
  const f = useCurrentFrame();
  const c = at(89, "S122:flip");
  const t = at(89, "S122:trim#2");
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 600, translate: "-50% -50%", width: 1300, background: "#f6f1e3", color: colors.ink, boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84", opacity: ramp(f, 2, 12) }}>
        <div style={{ background: colors.amber, ...mono, fontSize: 46, padding: "16px 40px", letterSpacing: 3 }}>RUNAWAY STABILIZER</div>
        <div style={{ padding: "26px 40px 36px" }}>
          {[
            { n: "1", t: "STAB TRIM CUTOUT SWITCHES → CUTOUT", a: c },
            { n: "2", t: "TRIM BY HAND (TRIM WHEEL)", a: t },
          ].map((r) => (
            <div key={r.n} style={{ display: "flex", gap: 30, alignItems: "center", ...mono, fontSize: 50, padding: "14px 0", opacity: 0.25 + 0.75 * ramp(f, r.a - 6, r.a + 4) }}>
              <span style={{ ...serif, fontSize: 70, color: colors.redBright }}>{r.n}</span>
              <span>{r.t}</span>
            </div>
          ))}
        </div>
      </div>
      <TagAt a={4} text="RUNAWAY TRIM: CUT OUT, TRIM BY HAND" />
    </Navy>
  );
};

/** 90: a software-fix progress bar stuck at IN WORK; beat: MAX icons keep moving on the map. */
const Shot90: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(90, 0);
  const prog = 0.35 * ramp(f, 4, 40);
  return (
    <AbsoluteFill>
      <Navy />
      <Layer o={ramp(f, b - 10, b)}>
        <GeoMap view={VIEWS.world} world dim={0.2}>
          {(vv) =>
            OPERATORS.filter((_, i) => i % 2 === 0).map(([lo, la], i) => {
              const [x, y] = proj(vv, lo, la);
              const a = (i * 1.3) % (Math.PI * 2);
              const d = ((f * 0.9 + i * 17) % 80) - 40;
              return (
                <g key={i} transform={`translate(${x + Math.cos(a) * d} ${y + Math.sin(a) * d * 0.5}) rotate(${(a * 180) / Math.PI})`}>
                  <path d="M 14 0 L -10 -9 L -6 0 L -10 9 Z" fill={INKC} stroke={OUTC} strokeWidth={2} />
                </g>
              );
            })
          }
        </GeoMap>
      </Layer>
      <Svg>
        <g transform={`translate(960 ${560 - 220 * ramp(f, b - 10, b)})`} opacity={ramp(f, 2, 10)}>
          <rect x={-520} y={-60} width={1040} height={120} rx={14} fill="rgba(5,10,22,0.9)" stroke={INKC} strokeWidth={4} />
          <rect x={-500} y={-40} width={1000 * prog} height={80} rx={8} fill={colors.gold} />
          <text x={0} y={18} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={46} fill={INKC} stroke={OUTC} strokeWidth={6} paintOrder="stroke" letterSpacing={4}>
            SOFTWARE FIX · IN WORK{".".repeat(1 + (Math.floor(f / 10) % 3))}
          </text>
        </g>
      </Svg>
      <TagAt a={4} text="SOFTWARE FIX: IN WORK" />
      <TagAt a={b} text="THE PLANES KEPT FLYING" y={180} color={INKC} />
    </AbsoluteFill>
  );
};

/** 91: card. */
const Shot91: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Line text="The hard truth" p={ramp(f, 4, 16)} size={110} />
      <TagAt a={4} text="THE HARD TRUTH" />
    </Navy>
  );
};

/** 92: the tail cutaway draws: wheel → cable → screw → tail. */
const Shot92: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <TailCutaway draw={ramp(f, 4, 90)} frame={f} wheelRot={f * 3} />
        <text x={1500} y={700} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={INKC} opacity={ramp(f, 10, 20)}>TRIM WHEEL</text>
        <text x={437} y={700} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={INKC} opacity={ramp(f, 60, 70)}>SCREW</text>
        <text x={240} y={400} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={colors.mcas} opacity={ramp(f, 80, 90)}>TAIL</text>
      </Svg>
      <TagAt a={4} text="TRIM WHEEL → LONG SCREW → TAIL" />
    </Navy>
  );
};

/** 93: air load piles onto the tail; the screw load grows; speed rises. */
const Shot93: React.FC = () => {
  const f = useCurrentFrame();
  const load = ramp(f, 20, 160);
  const spd = Math.round(250 + 90 * ramp(f, 10, 140));
  return (
    <Navy>
      <Svg>
        <TailCutaway draw={1} frame={f} load={load} stab={-6 * ramp(f, 10, 40)} />
        <text x={1500} y={760} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={60} fill={colors.redBright}>{spd} KT</text>
        <text x={437} y={760} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={32} fill={colors.redBright} opacity={load}>HUGE LOAD</text>
      </Svg>
      <TagAt a={10} text="HIGH SPEED + NOSE-DOWN TRIM" />
      <TagAt a={at(93, "S127:enormous")} text="= HUGE LOAD ON THE SCREW" y={180} red />
    </Navy>
  );
};

/** 94: the trim wheel strains and stops; a lock. */
const Shot94: React.FC = () => {
  const f = useCurrentFrame();
  const stop = ramp(f, 20, 50);
  return (
    <Navy>
      <Svg>
        <TrimWheel x={960} y={560} r={260} rot={40 * (1 - Math.pow(1 - Math.min(1, f / 50), 2))} strain={stop} locked={ramp(f, 50, 60)} />
      </Svg>
      <TagAt a={30} text="ALMOST IMPOSSIBLE BY HAND" red />
    </Navy>
  );
};

/** 95: morning on the plateau; the MAX (striped livery) lines up; beat: Ethiopia map. */
const Shot95: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(95, 0);
  const cam = camAt({ position: [-30, 4, 46], target: [0, 3, 0], fov: 36 }, { position: [-26, 4, 44], target: [2, 3, 0], fov: 36 }, shotLen(95), f);
  return (
    <FadeIn n={8}>
      <World mood="plateau" ground="runway" camera={cam} frame={f}>
        <PlaneAt position={[-6 + f * 0.04, ON_GROUND, 0]} livery="stripe" fan={fanAt(f) * 0.3} flaps={1} />
      </World>
      <Layer o={ramp(f, b - 8, b)}>
        <GeoMap view={VIEWS.ethiopia}>
          {(vv) => (
            <>
              <Town v={vv} at={PLACES.addis} text="ADDIS ABABA" dy={-26} dx={0} anchor="middle" size={40} />
              <text x={960} y={760} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={40} fill={INKC} opacity={0.7} letterSpacing={10}>ETHIOPIA</text>
            </>
          )}
        </GeoMap>
      </Layer>
      <TagAt a={6} text="MARCH 10, 2019" />
      <TagAt a={b} text="ADDIS ABABA" y={180} color={INKC} />
    </FadeIn>
  );
};

/** 96: takeoff roll and liftoff; data box. */
const Shot96: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(96);
  const x = -30 + f * 0.5 + f * f * 0.002;
  const lift = ramp(f, L * 0.6, L, 0, 1);
  const y = ON_GROUND + lift * lift * 14;
  const cam = camAt({ position: [x - 36, 4, 56], target: [x + 2, y + 2, 0], fov: 36 }, { position: [x - 40, 4.4, 60], target: [x + 4, y + 2.6, 0], fov: 36 }, L, f);
  return (
    <FadeIn n={4}>
      <World mood="plateau" ground="runway" camera={cam} frame={f}>
        <PlaneAt position={[x, y, 0]} livery="stripe" fan={fanAt(f)} flaps={1} pitch={0.14 * ramp(f, L * 0.5, L * 0.65)} gear={1 - ramp(f, L * 0.85, L)} />
      </World>
      <TagAt a={8} text="ETHIOPIAN 302 · TO NAIROBI" />
      <TagAt a={at(96, "S131:four")} text="4 MONTHS OLD · 157 ON BOARD" y={180} color={INKC} />
    </FadeIn>
  );
};

/** 97: the left vane needle spins up to 74.5°. */
const Shot97: React.FC = () => {
  const f = useCurrentFrame();
  const j = at(97, "S132:jumps");
  const truth = 6 + Math.sin(f / 16);
  const d = truth + (74.5 - truth) * ramp(f, j, j + 6);
  return (
    <Navy>
      <Svg>
        <VaneDial x={900} y={800} r={520} deg={d} truth={truth} red label="LEFT VANE" />
      </Svg>
      <TagAt a={j} text="LEFT VANE: 74.5°" red />
    </Navy>
  );
};

/** A tiny fridge falling off a flatbed truck (deadpan doodle). */
const Fridge: React.FC<{ f: number; p: number }> = ({ f, p }) => {
  const t = Math.min(1, f / 30);
  return (
    <g opacity={p} transform="translate(960 760)">
      <line x1={-500} y1={80} x2={500} y2={80} stroke={GRAY} strokeWidth={4} />
      <g transform={`translate(${-f * 3} 0)`}>
        <rect x={-120} y={-20} width={260} height={60} fill="#1b2440" stroke={INKC} strokeWidth={5} />
        <path d="M 140 -60 L 220 -60 L 240 -10 L 240 40 L 140 40 Z" fill="#1b2440" stroke={INKC} strokeWidth={5} strokeLinejoin="round" />
        {[-70, 60, 200].map((x) => (
          <circle key={x} cx={x} cy={56} r={24} fill={OUTC} stroke={INKC} strokeWidth={5} />
        ))}
      </g>
      <g transform={`translate(${-180 - 60 * t} ${-60 + 110 * t * t}) rotate(${-95 * t})`}>
        <rect x={-40} y={-80} width={80} height={140} rx={8} fill={INKC} stroke={OUTC} strokeWidth={4} />
        <line x1={-40} y1={-30} x2={40} y2={-30} stroke={OUTC} strokeWidth={4} />
        <line x1={28} y1={-66} x2={28} y2={-42} stroke={OUTC} strokeWidth={5} />
      </g>
    </g>
  );
};

/** 98: card; beat: the fridge doodle. */
const Shot98: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(98, 0);
  return (
    <Navy>
      <Line text="That's not an airplane." p={ramp(f, 2, 12)} y={380} size={96} />
      <Svg>
        <Fridge f={Math.max(0, f - b)} p={ramp(f, b - 4, b + 2)} />
      </Svg>
      <TagAt a={4} text="THAT'S NOT AN AIRPLANE" />
    </Navy>
  );
};

const EtTrace: React.FC<{ u: number; p?: number; marks?: { t: number; text: string; color?: string; p?: number }[]; x?: number; w?: number }> = ({ u, p = 1, marks, x = 960, w = 1500 }) => (
  <TraceChart pulses={ET_PULSES} u={u} k={1.2} y={640} h={490} x={x} w={w} p={p} title="STABILIZER TRIM · FLIGHT 302" marks={marks} />
);

/** 99: the stick shaker; beat: flaps up; beat: the first push. */
const Shot99: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(99, 0);
  const b2 = beatAt(99, 1);
  return (
    <Navy>
      <Layer o={1 - ramp(f, b2 - 6, b2)}>
        <Svg>
          <Column x={760} y={560} s={1.15} shake={1} frame={f} />
          <g transform="translate(1400 560)" opacity={ramp(f, b1 - 4, b1 + 4)}>
            <rect x={-170} y={-170} width={340} height={340} rx={16} fill="rgba(5,10,22,0.88)" stroke={INKC} strokeWidth={3} />
            <text x={0} y={-110} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={INKC} letterSpacing={3}>FLAPS</text>
            <text x={0} y={50} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={110} fill={colors.gold}>{f >= b1 + 10 ? "UP" : "5"}</text>
          </g>
        </Svg>
      </Layer>
      <Layer o={ramp(f, b2 - 6, b2)}>
        <Svg>
          <EtTrace u={ramp(f, b2, b2 + 30, 0.05, 0.14)} />
        </Svg>
      </Layer>
      <TagAt a={4} text="STICK SHAKER" color={colors.amber} />
      <TagAt a={b1} text="FLAPS UP" y={180} color={INKC} />
      <TagAt a={b2} text="MCAS: NOSE DOWN" y={280} red />
    </Navy>
  );
};

/** 100: the November bulletin returns, in the cockpit. */
const Shot100: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <BulletinDoc f={f} enter={0} hi={1} x={1100} y={620} w={860} h={640} rot={2} />
      <TagAt a={4} text="THEY KNEW THE BULLETIN" color={colors.ok} />
    </Navy>
  );
};

/** 101: two pushes, then a mark; beat: the cutout switches flip. */
const Shot101: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(101, 0);
  return (
    <Navy>
      <Layer o={1 - ramp(f, b - 6, b)}>
        <Svg>
          <EtTrace u={ramp(f, 0, 50, 0.14, 0.33)} marks={[{ t: 0.33, text: "CUTOUT", color: colors.ok, p: ramp(f, 46, 54) }]} />
        </Svg>
      </Layer>
      <Layer o={ramp(f, b - 6, b)}>
        <Svg>
          <Cutout x={960} y={600} state={ramp(f, b + 4, b + 14)} />
        </Svg>
      </Layer>
      <TagAt a={4} text="AFTER TWO PUSHES" />
      <TagAt a={b} text="ELECTRIC TRIM: CUT OUT" y={180} color={colors.ok} />
    </Navy>
  );
};

/** 102: overspeed; the trim gauge stuck nose-down. */
const Shot102: React.FC = () => {
  const f = useCurrentFrame();
  const spd = Math.round(300 + 40 * ramp(f, 0, 70));
  return (
    <Navy>
      <Svg>
        <PFD x={760} y={620} s={0.92} spd={`${spd}`} alt="8100" overspeed={ramp(f, 20, 50)} pitch={-2} />
        <TrimGauge x={1500} y={600} s={0.85} nd={0.85} />
        <text x={1500} y={860} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={colors.mcas} letterSpacing={3}>TRIM STUCK NOSE-DOWN</text>
      </Svg>
      <TagAt a={4} text="VERY FAST" red />
      <TagAt a={at(102, "S141:nose")} text="NOSE TRIMMED DOWN" y={180} red />
    </Navy>
  );
};

/** 103: the trim wheel; beat: it won't move. */
const Shot103: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(103, 0);
  const push = ramp(f, 10, 40);
  return (
    <Navy>
      <Svg>
        <TrimWheel x={960} y={580} r={240} rot={4 * Math.sin(f / 2) * push} strain={push} locked={ramp(f, b, b + 8)} />
        <path d="M 1260 380 A 340 340 0 0 1 1300 760" fill="none" stroke={colors.gold} strokeWidth={10} strokeLinecap="round" opacity={push} />
        <path d="M 1282 790 L 1320 740 L 1270 740 Z" fill={colors.gold} opacity={push} />
      </Svg>
      <TagAt a={4} text="THE TRIM WHEEL" />
      <TagAt a={b} text="IT WOULDN'T MOVE" y={180} red />
    </Navy>
  );
};

/** 104: both pilots pulling, more than two minutes. */
const Shot104: React.FC = () => {
  const f = useCurrentFrame();
  const sec = Math.floor(130 * ramp(f, 4, shotLen(104) - 10));
  return (
    <Navy>
      <Svg>
        <ForceBar x={620} y={840} h={520} lb={80 + 6 * Math.sin(f / 5)} label="CAPTAIN" p={ramp(f, 2, 10)} />
        <ForceBar x={1000} y={840} h={520} lb={78 + 6 * Math.sin(f / 6 + 1)} label="FIRST OFFICER" p={ramp(f, 4, 12)} />
      </Svg>
      <Timer x={1560} y={540} text={`${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, "0")}`} label="PULLING" color={colors.gold} />
      <TagAt a={4} text="BOTH PILOTS PULLING · > 2 MINUTES" />
    </Navy>
  );
};

/** 105: the switches flip back to NORMAL. */
const Shot105: React.FC = () => {
  const f = useCurrentFrame();
  const s = at(105, "S145:switched");
  return (
    <Navy>
      <Svg>
        <Cutout x={960} y={600} state={1 - ramp(f, s, s + 10)} />
      </Svg>
      <TagAt a={s} text="ELECTRIC TRIM BACK ON" color={colors.amber} />
    </Navy>
  );
};

/** 106: five seconds; one more push. */
const Shot106: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.max(0, 5 - Math.floor(f / 10));
  return (
    <Navy>
      <Svg>
        <EtTrace u={ramp(f, 46, 70, 0.82, 0.93)} x={820} w={1300} marks={[{ t: 0.33, text: "CUTOUT", color: colors.ok }, { t: 0.8, text: "BACK ON", color: colors.amber }]} />
        <text x={1680} y={420} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={180} fill={n ? INKC : colors.mcas}>
          {n ? `${n}` : "!"}
        </text>
        <text x={1680} y={500} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={GRAY} letterSpacing={3}>SECONDS</text>
      </Svg>
      <TagAt a={4} text="5 S LATER: MCAS AGAIN" red />
    </Navy>
  );
};

/** 107: the flight line near Addis Ababa stops and turns dashed. No aircraft, no impact. */
const Shot107: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <FadeIn n={8}>
      <GeoMap view={VIEWS.addisClose}>
        {(vv) => (
          <>
            <FlightLine id="et107" v={vv} pts={ET_PATH} p={ramp(f, 0, 70)} dash={ramp(f, 90, 130)} />
            <Town v={vv} at={PLACES.addis} text="ADDIS ABABA" dy={-26} dx={-20} anchor="end" />
          </>
        )}
      </GeoMap>
      <TagAt a={at(107, "S147:five")} text="~5 MINUTES AFTER LIFTOFF" />
    </FadeIn>
  );
};

/** 108: plain navy; one line. */
const Shot108: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Layer o={ramp(f, 4, 24)}>
        <Line text="157 PEOPLE" p={1} y={470} size={120} font="mono" color={INKC} />
      </Layer>
      <div style={{ position: "absolute", top: 580, width: "100%", textAlign: "center", ...mono, fontSize: 34, letterSpacing: 6, color: GRAY, opacity: ramp(f, 20, 40) }}>
        ETHIOPIAN AIRLINES FLIGHT 302
      </div>
    </Navy>
  );
};

/** 109: two report covers; a scale tips slightly; beat: one shared line. */
const Shot109: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(109, 0);
  const tilt = 6 * ramp(f, 30, 70) * (1 - ramp(f, b - 10, b + 10));
  const line = { row: 5, text: "ERRONEOUS AOA → MCAS", p: ramp(f, b, b + 10) };
  return (
    <Navy>
      <Paper x={560} y={600} w={620} h={600} rot={-2} title="FINAL REPORT · ET302" sub="EAIB (ETHIOPIA)" lines={7} p={ramp(f, 2, 12)} hi={[line]} />
      <Paper x={1360} y={600} w={620} h={600} rot={2} title="NTSB · BEA COMMENTS" sub="ON THE ET302 REPORT (US · FRANCE)" lines={7} p={ramp(f, 8, 18)} hi={[line]} />
      <Svg>
        <g transform={`translate(960 400) rotate(${tilt})`} opacity={ramp(f, 20, 30) * (1 - ramp(f, b - 6, b))}>
          <line x1={-160} y1={0} x2={160} y2={0} stroke={INKC} strokeWidth={8} strokeLinecap="round" />
          <path d="M -200 50 L -120 50 L -160 0 Z M 120 50 L 200 50 L 160 0 Z" fill="none" stroke={INKC} strokeWidth={5} />
        </g>
        <path d="M 960 400 L 960 520 M 910 520 L 1010 520" stroke={INKC} strokeWidth={8} opacity={ramp(f, 20, 30) * (1 - ramp(f, b - 6, b))} />
      </Svg>
      <TagAt a={4} text="INVESTIGATORS DISAGREE ON THE CREW'S HANDLING" />
      <TagAt a={b} text="NOT ON WHAT STARTED IT" y={180} color={colors.gold} />
    </Navy>
  );
};

export const CHF: Record<number, React.FC> = {
  88: Shot88,
  89: Shot89,
  90: Shot90,
  91: Shot91,
  92: Shot92,
  93: Shot93,
  94: Shot94,
  95: Shot95,
  96: Shot96,
  97: Shot97,
  98: Shot98,
  99: Shot99,
  100: Shot100,
  101: Shot101,
  102: Shot102,
  103: Shot103,
  104: Shot104,
  105: Shot105,
  106: Shot106,
  107: Shot107,
  108: Shot108,
  109: Shot109,
};

