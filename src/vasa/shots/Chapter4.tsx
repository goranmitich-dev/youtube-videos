import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { cueFrame, shotByNumber } from "../data";
import { BalticMap, City, PLACES } from "../map";
import { Person, Quay } from "../three/Props";
import { railAt, Ship } from "../three/Ship";
import { rand } from "../three/toon";
import { CameraSpec, Harbor, Scene3D, toScreen, Water, waveHeight } from "../three/World";
import { colors, fonts } from "../theme";
import { DataBox, DateBox, GridBackground, Label, ParchmentCard, useEnter } from "../ui";
import { ChapterCard } from "./Chapter1_3D";
import { Stamp } from "./Chapter2";
import { Crown } from "./Opening2D";

const local = (n: number, cue: string) => cueFrame(cue) - shotByNumber(n).from;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ramp = (f: number, a: number, b: number, e = Easing.inOut(Easing.cubic)) =>
  interpolate(f, [a, b], [0, 1], { ...clamp, easing: e });
type V3 = [number, number, number];
const mix3 = (p: number, a: V3, b: V3): V3 => [a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p, a[2] + (b[2] - a[2]) * p];
const DEG = Math.PI / 180;
const GREEN = "#3fa34d";

/* ---------- The heel test: crew runs drive a rolling hull ---------- */

/** Crew scale: Vasa is ~69 m long and the model 12 units, so a person is ~0.31 units (drawn a little larger). */
const CREW_SCALE = 0.2;
const deckY = (x: number) => railAt(x) - 0.3;

/** The three runs, in absolute video frames: each crossing takes RUN_FRAMES. */
const RUN_FRAMES = 26;
export const runStarts = () => [cueFrame("S70:ran"), cueFrame("S71:back") - 6, cueFrame("S72:runs") - 8];
/** Where the slow motion starts (the music-only pause after "before she went over"). */
const slowFrom = () => shotByNumber(54).from;
const SLOW = 0.3;

/** Crew side, −1 = starboard (+z) to +1 = port (−z), at absolute (sim) frame t. Starts on starboard. */
const crewSide = (t: number) => {
  let side = -1;
  for (const [i, s] of runStarts().entries()) {
    const target = i % 2 === 0 ? 1 : -1;
    if (t >= s) {
      const p = Math.min(1, (t - s) / RUN_FRAMES);
      side = side + (target - side) * Easing.inOut(Easing.sin)(p);
    }
  }
  return side;
};

/** Sim time: real frames until the pause, then slowed down. */
const simTime = (absFrame: number) => {
  const s = slowFrom();
  return absFrame <= s ? absFrame : s + (absFrame - s) * SLOW;
};

/**
 * Roll angle in radians (positive = port side down), from a damped oscillator forced by
 * the crew's weight. The runs are timed close to her natural period, so the roll builds.
 * Integrated from the first run; deterministic for any frame.
 */
const rollCache = new Map<number, number>();
const PEAK = 11 * DEG;
export const rollAt = (absFrame: number) => {
  const t1 = simTime(absFrame);
  const key = Math.round(t1 * 10);
  const hit = rollCache.get(key);
  if (hit !== undefined) return hit;
  const t0 = runStarts()[0] - 20;
  const period = 2 * (runStarts()[1] - runStarts()[0]);
  const w = (2 * Math.PI) / period;
  const zeta = 0.035;
  const dt = 0.25;
  let th = 0;
  let v = 0;
  // Static heel from the crew on one side is ~1.6°, the dynamics do the rest
  const k = w * w * 1.0;
  const steps = Math.max(0, Math.round((t1 - t0) / dt));
  const stopAt = cueFrame("S72:stopped");
  for (let i = 0; i < steps; i++) {
    const t = t0 + i * dt;
    // After the stop the crew stays where it is (the last run ended on port)
    const force = k * crewSide(Math.min(t, stopAt + 40));
    const a = force - w * w * th - 2 * zeta * w * v;
    v += a * dt;
    th += v * dt;
  }
  // Normalize against the simulated peak over the whole test (computed once)
  const norm = PEAK / simPeak();
  const out = th * norm;
  rollCache.set(key, out);
  return out;
};
let peakCache = 0;
const simPeak = () => {
  if (peakCache) return peakCache;
  const t0 = runStarts()[0] - 20;
  const period = 2 * (runStarts()[1] - runStarts()[0]);
  const w = (2 * Math.PI) / period;
  const zeta = 0.035;
  const dt = 0.25;
  let th = 0;
  let v = 0;
  const k = w * w;
  const end = shotByNumber(54).from;
  const stopAt = cueFrame("S72:stopped");
  for (let t = t0; t < end; t += dt) {
    const a = k * crewSide(Math.min(t, stopAt + 40)) - w * w * th - 2 * zeta * w * v;
    v += a * dt;
    th += v * dt;
    peakCache = Math.max(peakCache, Math.abs(th));
  }
  return peakCache;
};

type CrewMember = { x: number; row: number; delay: number; coat: string };
const COATS = ["#4a3b2c", "#5b4636", "#3d3a44", "#6b4a2e", "#2f3a40"];
const CREW: CrewMember[] = Array.from({ length: 30 }, (_, i) => {
  const col = i % 10;
  return {
    x: -2.95 + col * 0.62 + (col >= 5 ? 0.35 : 0),
    row: Math.floor(i / 10) - 1,
    delay: rand(i + 7) * 5,
    coat: COATS[i % COATS.length],
  };
});

/** Thirty sailors on the weather deck. `frozen` holds them at a given sim time (the slow-motion pause). */
const Crew: React.FC<{ t: number }> = ({ t }) => (
  <group>
    {CREW.map((c, i) => {
      const side = crewSide(t - c.delay);
      const z = -side * 0.72 + c.row * 0.34;
      // Running: lean into the direction of travel while moving
      const moving = Math.abs(crewSide(t - c.delay + 1) - side) > 0.01;
      const dir = Math.sign(crewSide(t - c.delay + 1) - side);
      return (
        <group key={i} position={[c.x, deckY(c.x) + 0.02, z]} rotation={[moving ? dir * 0.25 : 0, 0, 0]} scale={CREW_SCALE}>
          <Person position={[0, 0, 0]} coat={c.coat} rotY={moving ? (dir > 0 ? Math.PI : 0) : Math.PI / 2} hat={i % 3 !== 0} />
        </group>
      );
    })}
  </group>
);

/** Vasa at the quay, rolled by the test. Everything aboard rolls with her. */
export const TestScene: React.FC<{ cam: CameraSpec; absFrame: number; crew?: boolean; officer?: boolean; sky?: string }> = ({
  cam,
  absFrame,
  crew = true,
  officer = true,
  sky,
}) => {
  const t = absFrame / 30;
  const st = simTime(absFrame);
  const roll = rollAt(absFrame);
  const bob = waveHeight(0, 0, t, 0.5) * 0.6;
  return (
    <Scene3D camera={cam} sky={sky}>
      <Water t={t} amp={0.5} />
      <Harbor />
      <Quay />
      <group position={[0, bob, 0]} rotation={[-roll, 0, 0]}>
        <Ship sailsSet={0} wave={t * 3} ensign={1} />
        {crew ? <Crew t={st} /> : null}
        {officer ? (
          <group position={[-3.0, deckY(-3.0) + 0.02, -1.25]} scale={CREW_SCALE * 1.05}>
            <Person position={[0, 0, 0]} coat={colors.swedenBlue} rotY={Math.PI / 2} />
          </group>
        ) : null}
      </group>
    </Scene3D>
  );
};

/** Heel gauge: a half dial with green / amber / red zones, and a needle. */
export const HeelGauge: React.FC<{ roll: number; from: number; x?: number; y?: number }> = ({ roll, from, x = 1640, y = 300 }) => {
  const p = useEnter(from, 200, 14);
  const r = 150;
  const arc = (a0: number, a1: number) => {
    const pt = (a: number) => [r * Math.sin(a * DEG), -r * Math.cos(a * DEG)];
    const [x0, y0] = pt(a0);
    const [x1, y1] = pt(a1);
    return `M ${x0} ${y0} A ${r} ${r} 0 0 1 ${x1} ${y1}`;
  };
  // Dial spans ±90° for ±15° of heel
  const needle = Math.max(-88, Math.min(88, (roll / DEG) * 6));
  const zones: [number, number, string][] = [
    [-90, -60, colors.redBright],
    [-60, -36, colors.orange],
    [-36, 36, GREEN],
    [36, 60, colors.orange],
    [60, 90, colors.redBright],
  ];
  return (
    <svg width={420} height={260} viewBox="-210 -190 420 260" style={{ position: "absolute", left: x - 210, top: y - 190, opacity: p }}>
      <rect x={-200} y={-182} width={400} height={240} rx={10} fill="rgba(0,0,0,0.78)" stroke="rgba(255,255,255,0.25)" />
      {zones.map(([a, b, c], i) => (
        <path key={i} d={arc(a, b)} fill="none" stroke={c} strokeWidth={26} />
      ))}
      <line x1={0} y1={0} x2={r * 0.95 * Math.sin(needle * DEG)} y2={-r * 0.95 * Math.cos(needle * DEG)} stroke={colors.white} strokeWidth={7} strokeLinecap="round" />
      <circle r={12} fill={colors.white} />
      <text y={46} textAnchor="middle" fontFamily={fonts.mono} fontSize={28} fill={colors.white} opacity={0.75}>
        HEEL
      </text>
    </svg>
  );
};

/* ---------- Shots ---------- */

/** Shot 50: chapter card, then Vasa at the quay; "STABILITY TEST … FAILED". */
export const Shot50: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(50);
  const beat = shot.beats[0].at;
  const cam: CameraSpec = {
    position: mix3(ramp(f, 30, shot.durationInFrames), [14, 4.5, 17], [11, 4.2, 15]),
    target: [0, 2.6, 0],
    fov: 40,
  };
  const failedAt = local(50, "S68:failed");
  const dots = Math.floor(interpolate(f, [beat + 10, failedAt - 2], [0, 6], clamp));
  return (
    <AbsoluteFill>
      <TestScene cam={cam} absFrame={f + shot.from} crew={false} officer={false} />
      <AbsoluteFill style={{ alignItems: "center", top: 110 }}>
        <div style={{ height: "fit-content", display: "flex", alignItems: "center", gap: 26 }}>
          <ParchmentCard from={beat} style={{ fontFamily: fonts.mono, fontSize: 50, fontWeight: 600, letterSpacing: 3, padding: "14px 36px" }}>
            STABILITY TEST {"·".repeat(dots).padEnd(6, " ")}
          </ParchmentCard>
          <Stamp text="FAILED" from={failedAt} size={64} rotate={-6} />
        </div>
      </AbsoluteFill>
      <ChapterCard number={4} title="THE TEST" outAt={36} />
    </AbsoluteFill>
  );
};

/** Shot 51: on deck, Admiral Klas Fleming at the rail before handover. */
export const Shot51: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(51);
  const cam: CameraSpec = {
    position: mix3(ramp(f, 0, shot.durationInFrames), [2.5, 5.6, 4.2], [1.4, 5.0, 3.6]),
    target: [-2.4, 1.8, -0.6],
    fov: 40,
  };
  const pin = toScreen(cam, [-3.0, deckY(-3.0) + 0.38, -1.25]);
  return (
    <AbsoluteFill>
      <TestScene cam={cam} absFrame={f + shot.from} />
      <DateBox text="1628 · BEFORE HANDOVER" from={6} />
      <Label
        text="ADMIRAL KLAS FLEMING"
        sub="runs a stability check"
        x={pin[0] + 420}
        y={pin[1] - 220}
        pinX={pin[0]}
        pinY={pin[1]}
        from={local(51, "S69:admiral") - 4}
        fontSize={44}
      />
    </AbsoluteFill>
  );
};

const TOP_CAM: CameraSpec = { position: [5.5, 9.5, 9.5], target: [0, 1.5, 0], fov: 38 };
export const BOW_CAM = (k: number): CameraSpec => ({
  position: [12.5 - 1.5 * k, 5.2, 6.2 - 0.6 * k],
  target: [0, 1.8, 0],
  fov: 38,
});

/** Shot 52: from above, thirty men run across the deck; then from the bow, back again, and she rocks. */
export const Shot52: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(52);
  const beat = shot.beats[0].at;
  const abs = f + shot.from;
  const cam = f < beat ? TOP_CAM : BOW_CAM(ramp(f, beat, shot.durationInFrames + 143));
  return (
    <AbsoluteFill>
      <TestScene cam={cam} absFrame={abs} />
      {f < beat ? <DataBox from={local(52, "S70:thirty")} rows={[{ label: "CREW RUNNING", value: "30" }]} /> : null}
      {f < beat ? (
        <AbsoluteFill style={{ alignItems: "center", top: 110, opacity: ramp(f, 30, 40) * (1 - ramp(f, beat - 8, beat)) }}>
          <div style={{ height: "fit-content", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.white, textShadow: "0 2px 8px rgba(0,0,0,0.9)" }}>
            STARBOARD ⟶ PORT
          </div>
        </AbsoluteFill>
      ) : null}
      {f >= beat ? <HeelGauge roll={rollAt(abs)} from={beat} /> : null}
    </AbsoluteFill>
  );
};

/** Shot 53: three runs, the roll builds into the red; STOP. */
export const Shot53: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(53);
  const abs = f + shot.from;
  // Continues the bow camera from shot 52's beat
  const s52 = shotByNumber(52);
  const k = ramp(f + shot.from - s52.from - s52.beats[0].at, 0, s52.durationInFrames - s52.beats[0].at + shot.durationInFrames);
  const cam = BOW_CAM(k);
  const runs = runStarts();
  const current = runs.filter((s) => abs >= s).length;
  const stopAt = local(53, "S72:stopped");
  return (
    <AbsoluteFill>
      <TestScene cam={cam} absFrame={abs} />
      <HeelGauge roll={rollAt(abs)} from={-20} />
      <div style={{ position: "absolute", left: 80, top: 90, display: "flex", gap: 16, alignItems: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40 }}>
        <span style={{ color: colors.white, opacity: 0.7, textShadow: "0 2px 6px rgba(0,0,0,0.9)" }}>RUN</span>
        {[1, 2, 3].map((n) => (
          <div
            key={n}
            style={{
              width: 66,
              height: 66,
              display: "flex",
              justifyContent: "center",
              alignItems: "center",
              background: n <= current ? (n === 3 ? colors.redBright : colors.parchment) : "rgba(0,0,0,0.6)",
              color: n <= current ? (n === 3 ? colors.white : colors.ink) : "rgba(255,255,255,0.4)",
              border: "2px solid rgba(255,255,255,0.4)",
            }}
          >
            {n}
          </div>
        ))}
      </div>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 120 }}>
        <Stamp text="STOP" from={stopAt} size={120} rotate={-8} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Shot 54 (music only): slow motion; the crew frozen mid-stride, the hull still rolling, the gauge swinging. */
export const Shot54: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(54);
  const abs = f + shot.from;
  const k = ramp(f, 0, shot.durationInFrames, Easing.inOut(Easing.sin));
  const cam: CameraSpec = {
    position: mix3(k, [7.5, 2.6, 4.6], [5.5, 2.3, 3.6]),
    target: [-0.5, 1.9, 0],
    fov: 40,
  };
  const fade = 1 - ramp(f, shot.durationInFrames - 14, shot.durationInFrames);
  return (
    <AbsoluteFill style={{ opacity: fade }}>
      <TestScene cam={cam} absFrame={abs} sky="linear-gradient(180deg, #4f6688 0%, #8796a3 40%, #c9ad86 64%, #d6b98a 100%)" />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 45%, rgba(5,10,25,0.55) 100%)" }} />
      <HeelGauge roll={rollAt(abs)} from={-20} />
    </AbsoluteFill>
  );
};

const ReportRow: React.FC<{ label: string; value: React.ReactNode; from: number }> = ({ label, value, from }) => {
  const p = useEnter(from, 200, 12);
  return (
    <div style={{ display: "flex", justifyContent: "space-between", gap: 60, opacity: p }}>
      <span>{label}</span>
      <span style={{ fontWeight: 600 }}>{value}</span>
    </div>
  );
};

/** The 1628 test report: used in shots 55 and 58. */
const Report: React.FC<{ resultFrom?: number; workedFrom?: number; style?: React.CSSProperties; instant?: boolean }> = ({
  resultFrom = -100,
  workedFrom = 10000,
  style,
  instant,
}) => {
  const f = useCurrentFrame();
  const at = (n: number) => (instant ? -100 : n);
  const worked = ramp(f, workedFrom, workedFrom + 12);
  return (
    <div style={{ rotate: "-1deg", ...style }}>
      <ParchmentCard from={at(0)} style={{ padding: "30px 50px 38px", width: 980, fontFamily: fonts.mono, fontSize: 36, lineHeight: 1.7 }}>
        <div style={{ fontFamily: fonts.serif, fontSize: 54, fontWeight: 700, letterSpacing: 4 }}>STABILITY TEST REPORT</div>
        <div style={{ fontFamily: fonts.serif, fontStyle: "italic", fontSize: 30, opacity: 0.75 }}>Vasa · Stockholm · summer 1628 · witnessed by Adm. Fleming</div>
        <div style={{ height: 3, background: colors.ink, margin: "10px 0 16px" }} />
        <ReportRow label="METHOD" value="30 MEN RUN ACROSS DECK" from={at(6)} />
        <ReportRow label="RUNS COMPLETED" value="3 (TEST HALTED)" from={at(12)} />
        <ReportRow label="RESULT" value={<span style={{ color: colors.redBright }}>UNSTABLE</span>} from={at(resultFrom)} />
        <div style={{ height: 2, background: "rgba(0,0,0,0.3)", margin: "14px 0" }} />
        <div style={{ display: "flex", justifyContent: "space-between", opacity: worked, color: GREEN, fontWeight: 600 }}>
          <span>DID THE TEST WORK?</span>
          <span>YES ✓</span>
        </div>
      </ParchmentCard>
    </div>
  );
};

/** Shot 55: the report: result unstable; and the test did exactly its job. */
export const Shot55: React.FC = () => {
  const resultAt = local(55, "S73:clear");
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 90 }}>
        <Report resultFrom={resultAt - 4} workedFrom={local(55, "S74:exactly") - 6} />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 1160, top: 800 }}>
        <Stamp text="UNSTABLE" from={resultAt + 6} size={60} rotate={-10} />
      </div>
    </GridBackground>
  );
};

const MAP_CY = 690;

/** Shot 56: the king away at the war in Poland; a sealed letter travels back to Stockholm. */
export const Shot56: React.FC = () => {
  const f = useCurrentFrame();
  const beat = shotByNumber(56).beats[0].at;
  const king = PLACES.danzig;
  const home = PLACES.stockholm;
  const ctrl: [number, number] = [(king[0] + home[0]) / 2 + 160, (king[1] + home[1]) / 2];
  const bez = (u: number): [number, number] => [
    (1 - u) * (1 - u) * king[0] + 2 * (1 - u) * u * ctrl[0] + u * u * home[0],
    (1 - u) * (1 - u) * king[1] + 2 * (1 - u) * u * ctrl[1] + u * u * home[1],
  ];
  const line = ramp(f, 14, 50);
  const travel = ramp(f, beat - 4, beat + 34, Easing.inOut(Easing.quad));
  const [lx, ly] = bez(travel);
  const crown = useEnter(local(56, "S75:king") - 4, 12, 16);
  return (
    <AbsoluteFill>
      <BalticMap light={{ sweden: 1, poland: 1 }} view={{ cx: 1000, cy: MAP_CY, scale: 1.12 }}>
        <path
          d={`M ${king[0]} ${king[1]} Q ${ctrl[0]} ${ctrl[1]} ${home[0]} ${home[1]}`}
          fill="none"
          stroke={colors.ink}
          strokeWidth={4 / 1.12}
          strokeDasharray={`${12 / 1.12} ${10 / 1.12}`}
          opacity={line}
        />
        <City at={PLACES.stockholm} name="Stockholm" scale={1.12} />
        {/* Swords crossed over the war in Polish Prussia */}
        <g transform={`translate(${king[0] + 50} ${king[1] + 40})`} opacity={ramp(f, local(56, "S75:war") - 4, local(56, "S75:war") + 8)}>
          <line x1={-22} y1={-22} x2={22} y2={22} stroke={colors.redBright} strokeWidth={7} />
          <line x1={22} y1={-22} x2={-22} y2={22} stroke={colors.redBright} strokeWidth={7} />
        </g>
        {travel > 0 && travel < 1 ? (
          <g transform={`translate(${lx} ${ly})`}>
            <rect x={-30} y={-20} width={60} height={40} fill={colors.white} stroke={colors.ink} strokeWidth={2.5} />
            <path d="M -30 -20 L 0 4 L 30 -20" fill="none" stroke={colors.ink} strokeWidth={2.5} />
            <circle cx={0} cy={6} r={8} fill={colors.redBright} />
          </g>
        ) : null}
      </BalticMap>
      <div style={{ position: "absolute", left: (king[0] - 1000) * 1.12 + 960 - 250, top: (king[1] - MAP_CY) * 1.12 + 540 - 120, opacity: crown, scale: String(interpolate(crown, [0, 1], [0.6, 1])) }}>
        <Crown size={140} />
      </div>
      <AbsoluteFill style={{ alignItems: "center", top: 90 }}>
        <div style={{ height: "fit-content" }}>
          <ParchmentCard from={local(56, "S75:king")} style={{ fontSize: 50, fontWeight: 700, letterSpacing: 3, padding: "12px 36px" }}>
            {f < beat ? "THE KING: AT WAR IN POLAND" : "THE KING WANTS HIS SHIP"}
          </ParchmentCard>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** A flat silhouette figure with a speech bubble above. */
const Figure: React.FC<{ x: number; title: string; coat: string; from: number; bubble: string; bubbleFrom: number }> = ({
  x,
  title,
  coat,
  from,
  bubble,
  bubbleFrom,
}) => {
  const p = useEnter(from, 200, 14);
  const b = useEnter(bubbleFrom, 14, 12);
  return (
    <div style={{ position: "absolute", left: x - 130, top: 300, width: 260, opacity: p, translate: `0px ${interpolate(p, [0, 1], [40, 0])}px` }}>
      {/* Bubble */}
      <div
        style={{
          position: "absolute",
          left: 20,
          top: -170,
          width: 220,
          height: 120,
          background: colors.white,
          border: `3px solid ${colors.ink}`,
          borderRadius: 60,
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          fontFamily: fonts.mono,
          fontSize: bubble.length > 6 ? 22 : 48,
          fontWeight: 600,
          color: colors.ink,
          textAlign: "center",
          padding: "0 18px",
          opacity: b,
          scale: String(interpolate(b, [0, 1], [0.6, 1])),
        }}
      >
        {bubble}
        <div style={{ position: "absolute", bottom: -22, left: 70, width: 0, height: 0, borderLeft: "16px solid transparent", borderRight: "16px solid transparent", borderTop: `22px solid ${colors.ink}` }} />
      </div>
      <svg width={260} height={380} viewBox="0 0 260 380">
        <ellipse cx={130} cy={86} rx={88} ry={14} fill="#1c1714" />
        <rect x={98} y={44} width={64} height={44} rx={6} fill="#1c1714" />
        <circle cx={130} cy={128} r={40} fill="#d9b08c" />
        <ellipse cx={130} cy={174} rx={58} ry={14} fill={colors.white} />
        <path d={`M 70 180 L 190 180 L 220 370 L 40 370 Z`} fill={coat} />
      </svg>
      <div style={{ textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: colors.parchment, marginTop: 6 }}>{title}</div>
    </div>
  );
};

/** Shot 57: everyone involved, every speech bubble empty. Nobody says it. */
export const Shot57: React.FC = () => {
  const f = useCurrentFrame();
  const sayAt = local(57, "S77:say");
  const wrongStart = local(57, "S77:we've");
  const phrase = "WE'VE BUILT IT WRONG";
  // The words start to appear in one bubble, then get deleted again
  const typed = Math.floor(interpolate(f, [wrongStart - 2, wrongStart + 30], [0, phrase.length], clamp));
  const erased = Math.floor(interpolate(f, [wrongStart + 44, wrongStart + 60], [0, phrase.length], clamp));
  const shown = phrase.slice(0, Math.max(0, typed - erased));
  const people = [
    { title: "ADMIRAL", coat: colors.swedenBlue },
    { title: "SHIPWRIGHT", coat: "#5b4636" },
    { title: "BUILDER", coat: "#3d3a44" },
    { title: "CAPTAIN", coat: "#6b2b1f" },
  ];
  return (
    <GridBackground>
      {people.map((p, i) => (
        <Figure
          key={p.title}
          x={420 + i * 360}
          title={p.title}
          coat={p.coat}
          from={4 + i * 5}
          bubbleFrom={14 + i * 6}
          bubble={i === 1 && shown ? shown : "…"}
        />
      ))}
      <AbsoluteFill style={{ alignItems: "center", top: 790 }}>
        <div style={{ height: "fit-content" }}>
          <Stamp text="NOBODY SAYS IT" from={Math.max(sayAt, wrongStart + 58)} size={58} rotate={-3} />
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Shot 58: from above: the report drops into an open drawer, which slides shut. */
export const Shot58: React.FC = () => {
  const f = useCurrentFrame();
  const drop = ramp(f, 10, 40, Easing.in(Easing.cubic));
  const close = ramp(f, 44, 66, Easing.inOut(Easing.cubic));
  const drawerTop = 500 - 340 * close;
  return (
    <GridBackground>
      {/* Drawer box, seen from above (drawn under the cabinet so it slides in beneath it) */}
      <div style={{ position: "absolute", left: 610, top: drawerTop, width: 700, height: 340, background: "#7a5232", border: `3px solid ${colors.ink}` }}>
        <div style={{ position: "absolute", inset: 18, background: "#3b2414" }} />
        {/* The report, once it has landed in the drawer */}
        {drop >= 1 ? (
          <div style={{ position: "absolute", left: 350, top: 165, translate: "-50% -50%", scale: "0.5", rotate: "3deg" }}>
            <Report instant />
          </div>
        ) : null}
        {/* Drawer front with its handle */}
        <div style={{ position: "absolute", left: -10, bottom: -36, width: 716, height: 40, background: "#8d6440", border: `3px solid ${colors.ink}` }}>
          <div style={{ position: "absolute", left: 298, top: 10, width: 120, height: 14, borderRadius: 7, background: colors.gold, border: `2px solid ${colors.ink}` }} />
        </div>
      </div>
      {/* Cabinet top */}
      <div style={{ position: "absolute", left: 560, top: 110, width: 800, height: 400, background: "#5a3a22", border: `3px solid ${colors.ink}`, boxShadow: "10px 12px 0 rgba(0,0,0,0.35)" }}>
        <div style={{ position: "absolute", inset: 0, backgroundImage: "repeating-linear-gradient(90deg, rgba(0,0,0,0.12) 0 2px, transparent 2px 60px)" }} />
        <div style={{ position: "absolute", left: 40, top: 40, fontFamily: fonts.mono, fontSize: 30, color: colors.parchment, opacity: 0.7, letterSpacing: 4 }}>
          ADMIRALTY · FILED
        </div>
      </div>
      {/* The report falling in (drawn above the cabinet until it lands) */}
      {drop < 1 ? (
        <div
          style={{
            position: "absolute",
            left: 960,
            top: interpolate(drop, [0, 1], [300, 500 + 165]),
            translate: "-50% -50%",
            scale: String(interpolate(drop, [0, 1], [0.7, 0.5])),
            rotate: `${interpolate(drop, [0, 1], [0, 3])}deg`,
          }}
        >
          <Report instant />
        </div>
      ) : null}
    </GridBackground>
  );
};

/** Shot 59: a red flag shrinks into a footnote at the bottom of a page. */
export const Shot59: React.FC = () => {
  const f = useCurrentFrame();
  const flagAt = local(59, "S79:flag");
  const shrink = ramp(f, local(59, "S79:quietly") - 2, local(59, "S79:footnote") + 8, Easing.inOut(Easing.cubic));
  const note = ramp(f, local(59, "S79:footnote") + 2, local(59, "S79:footnote") + 16);
  const flag = useEnter(flagAt - 6, 12, 14);
  // Flag position: from the middle of the page to the footnote marker
  const fx = interpolate(shrink, [0, 1], [960, 1144]);
  const fy = interpolate(shrink, [0, 1], [440, 352]);
  const size = interpolate(shrink, [0, 1], [260, 18]);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 120 }}>
        <div style={{ position: "relative", width: 900, height: 720, background: colors.parchment, boxShadow: "10px 14px 0 rgba(0,0,0,0.4)", rotate: "-0.6deg" }}>
          <div style={{ position: "absolute", left: 60, top: 50, fontFamily: fonts.serif, fontSize: 44, fontWeight: 700, color: colors.ink }}>
            Vasa: status report to His Majesty
          </div>
          {Array.from({ length: 9 }, (_, i) => (
            <div key={i} style={{ position: "absolute", left: 60, top: 140 + i * 44, width: i % 3 === 2 ? 560 : 780, height: 12, background: "rgba(26,26,26,0.22)" }} />
          ))}
          {/* Footnote marker in the text, and the footnote */}
          <div style={{ position: "absolute", left: 60 + 560 + 6, top: 128 + 2 * 44, fontFamily: fonts.serif, fontSize: 26, color: colors.redBright, opacity: note }}>¹</div>
          <div style={{ position: "absolute", left: 60, right: 60, top: 600, height: 2, background: "rgba(26,26,26,0.4)", opacity: note }} />
          <div style={{ position: "absolute", left: 60, top: 614, fontFamily: fonts.serif, fontStyle: "italic", fontSize: 24, color: colors.ink, opacity: note }}>
            ¹ Some rolling observed during a crew test. Ship ready for her maiden voyage.
          </div>
        </div>
      </AbsoluteFill>
      {/* The red flag */}
      <svg
        width={size}
        height={size}
        viewBox="0 0 100 100"
        style={{ position: "absolute", left: fx - size / 2, top: fy - size / 2, opacity: flag * (1 - ramp(f, local(59, "S79:footnote") + 6, local(59, "S79:footnote") + 14)) }}
      >
        <rect x={14} y={6} width={6} height={90} fill={colors.ink} />
        <path d="M 20 8 L 90 24 L 20 44 Z" fill={colors.redBright} stroke={colors.ink} strokeWidth={2} />
      </svg>
    </GridBackground>
  );
};
