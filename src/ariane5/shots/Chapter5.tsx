import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Stamp } from "../../aiteam/ui";
import { cueFrame, sentenceEndFrame, shotByNumber } from "../data";
import { Caption, FlightClock, HexDump, Navy, NumberBox, ObcBox, RocketGlyph, SriBox, Term } from "../parts";
import { colors, fonts } from "../theme";
import { Ariane5, blastPuffs, camAt, flight, FlyingA5, Fragments, KourouScene, Puffs, trailPuffs, V3 } from "../three/Kourou";
import { ChapterOpen } from "./kit";
import { at, beatAt, ramp, shotLen, TopTag } from "./common";

const OUT = "#0c0f18";

/** Mission clock (seconds from main-engine ignition) for a video frame: story time, not real time. */
const missionT = (gf: number) => {
  const k: [number, number][] = [
    [cueFrame("S89:ignites"), 0],
    [cueFrame("S91"), 7],
    [shotByNumber(70).from, 12],
    [sentenceEndFrame(92), 36],
    [cueFrame("S93:bigger"), 36.7],
    [shotByNumber(79).from, 36.9],
    [shotByNumber(80).from, 37.3],
    [shotByNumber(82).from, 38.2],
    [cueFrame("S109:ignition"), 39],
  ];
  return interpolate(gf, k.map((x) => x[0]), k.map((x) => x[1]), { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
};
const Clock: React.FC<{ n: number; red?: boolean }> = ({ n, red }) => {
  const f = useCurrentFrame();
  return <FlightClock t={missionT(shotByNumber(n).from + f)} red={red} />;
};

/** Where the rocket breaks up (flight time 37 s on the shared path). */
const T_BREAK = 37;
const BREAK: V3 = (() => {
  const { p } = flight(T_BREAK);
  return [p[0], p[1] + 30, p[2]];
})();

/** 67: chapter card; then the pad in low cloud with the countdown held. */
const Shot67: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(67, 0);
  const cam = camAt({ position: [260, 50, 320], target: [0, 30, 0], fov: 38 }, { position: [240, 46, 300], target: [0, 30, 0], fov: 38 }, shotLen(67), f);
  return (
    <ChapterOpen title="THIRTY-SEVEN" sub="SECONDS" until={b}>
      <KourouScene mood="cloudy" camera={cam} fogRange={[200, 1400]}>
        <group position={[0, 7.5, 0]}>
          <Ariane5 />
        </group>
      </KourouScene>
      <div style={{ position: "absolute", top: 76, left: 80, background: "rgba(0,0,0,0.78)", border: `2px solid ${colors.amber}`, padding: "10px 24px", fontFamily: fonts.mono, fontWeight: 600, color: colors.amber }}>
        <div style={{ fontSize: 22, letterSpacing: 3 }}>COUNTDOWN</div>
        <div style={{ fontSize: 54, letterSpacing: 3 }}>HOLD {Math.floor(f / 15) % 2 === 0 ? "■" : "□"}</div>
      </div>
      <TopTag from={b + 4} size={40} top={110}>
        COUNTDOWN HELD ~1 HOUR · VISIBILITY
      </TopTag>
    </ChapterOpen>
  );
};

/** 68: main-engine ignition, then the boosters fire. */
const Shot68: React.FC = () => {
  const f = useCurrentFrame();
  const ign = at(68, "S89:ignites");
  const b = beatAt(68, 0);
  const cam = camAt({ position: [70, 8, 92], target: [0, 8, 0], fov: 40 }, { position: [84, 14, 104], target: [0, 16, 0], fov: 44 }, shotLen(68), f);
  const steam = f >= ign ? trailPuffs(0.01, { padCloud: ramp(f, ign, ign + 60, 0.05, 0.3) }) : [];
  const smoke = f >= b ? trailPuffs(0.01, { padCloud: ramp(f, b, b + 40, 0.3, 1) }) : [];
  return (
    <AbsoluteFill>
      <KourouScene mood="cloudy" camera={cam} fogRange={[200, 1400]}>
        <group position={[0, 7.5, 0]}>
          <Ariane5 main={ramp(f, ign, ign + 8)} boosters={ramp(f, b, b + 6)} />
        </group>
        <Puffs puffs={f >= b ? smoke : steam} />
      </KourouScene>
      {f >= ign - 2 ? <Clock n={68} /> : null}
      {f >= ign - 2 ? (
        <TopTag from={ign} size={42}>
          09:33:59 LOCAL · H0
        </TopTag>
      ) : null}
    </AbsoluteFill>
  );
};

/** 69: liftoff, camera low at the pad. */
const Shot69: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const { p } = flight(t);
  return (
    <AbsoluteFill>
      <KourouScene mood="cloudy" camera={{ position: [70, 4, 95], target: [0, Math.max(28, p[1] + 26), 0], fov: 46 }} fogRange={[200, 1400]}>
        <FlyingA5 t={t} main={1} boosters={1} />
        <Puffs puffs={trailPuffs(t + 1.5)} />
      </KourouScene>
      <Clock n={69} />
      <TopTag from={2} size={50}>
        LIFTOFF
      </TopTag>
    </AbsoluteFill>
  );
};

/** 70: chase camera on the climb; all systems OK. */
const Shot70: React.FC = () => {
  const f = useCurrentFrame();
  const t = 12 + f / 12;
  const { p } = flight(t);
  const cam = { position: [p[0] + 120, p[1] - 30, 150] as V3, target: [p[0], p[1] + 25, 0] as V3, fov: 38, far: 9000 };
  const rows = ["SRI 1 (BACKUP)", "SRI 2 (ACTIVE)", "FLIGHT COMPUTER", "ENGINES"];
  return (
    <AbsoluteFill>
      <KourouScene mood="cloudy" camera={cam} fogRange={[600, 6000]}>
        <FlyingA5 t={t} main={1} boosters={1} />
        <Puffs puffs={trailPuffs(t)} />
      </KourouScene>
      <Clock n={70} />
      <div style={{ position: "absolute", right: 80, top: 300, padding: "20px 30px", background: "rgba(6,10,20,0.85)", border: "1px solid rgba(255,255,255,0.25)", opacity: ramp(f, 4, 14) }}>
        {rows.map((r) => (
          <div key={r} style={{ display: "flex", alignItems: "center", gap: 18, fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: colors.white, height: 56 }}>
            <div style={{ width: 24, height: 24, borderRadius: 12, background: colors.ok, boxShadow: `0 0 14px ${colors.ok}` }} />
            {r}
          </div>
        ))}
      </div>
      <TopTag from={6} size={42}>
        ALL NOMINAL
      </TopTag>
    </AbsoluteFill>
  );
};

/** 71: BH rolls past 32,767. */
const Shot71: React.FC = () => {
  const f = useCurrentFrame();
  const v = Math.round(ramp(f, 4, 60, 31800, 33600));
  const over = v > 32767;
  return (
    <Navy>
      <Clock n={71} />
      <NumberBox x={960} y={560} w={330} h={170} label="BH · 16-BIT" value={String(v)} overflow={over ? ramp(f, 34, 50) : 0} lid="MAX 32,767" size={76} />
      <TopTag from={at(71, "S93:bigger")} size={50} color={over ? colors.alert : colors.white}>
        BH &gt; 32,767
      </TopTag>
    </Navy>
  );
};

/** The two SRI boxes: SRI 1 (backup, left) and SRI 2 (active, right). k1/k2: 0 = running, 1 = error, 2 = dark. */
const Pair: React.FC<{ k1: number; k2: number; code1?: string; code2?: string }> = ({ k1, k2, code1, code2 }) => {
  const led = (k: number, normal: "green" | "amber") => (k >= 2 ? "off" : k >= 1 ? "red" : normal);
  return (
    <>
      <SriBox x={600} y={540} label="SRI 1" tag="BACKUP" led={led(k1, "amber")} dark={k1 >= 2 ? 1 : 0} code={code1} />
      <SriBox x={1320} y={540} label="SRI 2" tag="ACTIVE" led={led(k2, "green")} dark={k2 >= 2 ? 1 : 0} code={code2} />
    </>
  );
};

/** 72: the backup SRI hits the Operand Error and shuts down. */
const Shot72: React.FC = () => {
  const f = useCurrentFrame();
  const e = at(72, "S94:operand");
  const d = at(72, "S94:shuts");
  const k1 = f >= d ? 2 : f >= e ? 1 : 0;
  return (
    <Navy>
      <Clock n={72} />
      <Pair k1={k1} k2={0} code1={f >= e ? "OPERAND ERROR" : undefined} />
      <TopTag from={d} size={46} color={colors.alert}>
        BACKUP SRI: SHUTDOWN
      </TopTag>
    </Navy>
  );
};

/** 73: 0.05 s later the active SRI does exactly the same. */
const Shot73: React.FC = () => {
  const f = useCurrentFrame();
  const tm = at(73, "S95:twentieth");
  const same = at(73, "S95:exactly");
  const timer = ramp(f, tm, tm + 40, 0, 0.05);
  const k2 = f >= same + 14 ? 2 : f >= same ? 1 : 0;
  return (
    <Navy>
      <Clock n={73} />
      <Pair k1={2} k2={k2} code1="OPERAND ERROR" code2={f >= same ? "OPERAND ERROR" : undefined} />
      <div style={{ position: "absolute", left: 960, top: 270, translate: "-50% -50%", fontFamily: fonts.mono, fontWeight: 600, fontSize: 64, color: colors.amber, opacity: ramp(f, tm - 4, tm + 4) }}>+{timer.toFixed(3)} S</div>
      {f >= same ? (
        <TopTag from={same + 6} size={44} color={colors.alert}>
          ACTIVE SRI: SHUTDOWN
        </TopTag>
      ) : null}
    </Navy>
  );
};

/** 74: identical backups, failing identically. */
const Shot74: React.FC = () => {
  const b = beatAt(74, 0);
  return (
    <Navy>
      <Clock n={74} />
      <Pair k1={2} k2={2} />
      <TopTag from={4} size={46}>
        IDENTICAL BACKUPS
      </TopTag>
      <Stamp text="FAILED" at={b + 4} x={600} y={560} size={90} rot={-8} color={colors.redBright} />
      <Stamp text="FAILED" at={b + 4} x={1320} y={560} size={90} rot={-8} color={colors.redBright} />
      <Caption x={960} y={860} from={b + 10} size={40} color={colors.alert}>
        FAILING IDENTICALLY
      </Caption>
    </Navy>
  );
};

/** 75: the dying active box sends a diagnostic packet; it's an error report. */
const Shot75: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(75, 0);
  const send = at(75, "S98:diagnostic") - 10;
  const x = ramp(f, send, send + 40, 560, 1240);
  const open = ramp(f, b, b + 12);
  return (
    <Navy>
      <Clock n={75} />
      <SriBox x={380} y={540} label="SRI 2" tag="ACTIVE" led="red" dark={0.6} />
      <ObcBox x={1560} y={540} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={560} y1={540} x2={1390} y2={540} stroke="rgba(255,255,255,0.3)" strokeWidth={6} strokeDasharray="14 12" />
      </svg>
      {f >= send ? (
        <div style={{ position: "absolute", left: x, top: 540 - 160 * open, translate: "-50% -50%", padding: `${14 + 20 * open}px 28px`, background: open > 0.5 ? colors.term : colors.gold, border: `5px solid ${OUT}`, fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: open > 0.5 ? colors.termRed : OUT, whiteSpace: "nowrap" }}>
          {open > 0.5 ? "1011 0010 0111 1100 · ERROR REPORT" : "DIAGNOSTIC"}
        </div>
      ) : null}
      <TopTag from={send} size={44}>
        DIAGNOSTIC MESSAGE
      </TopTag>
      {f >= b ? (
        <TopTag from={b + 4} size={40} color={colors.termRed} top={190}>
          AN ERROR REPORT
        </TopTag>
      ) : null}
    </Navy>
  );
};

/** 76: the flight computer reads it as flight data. */
const Shot76: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Clock n={76} />
      <ObcBox x={960} y={560} s={1.4} />
      <div style={{ position: "absolute", left: 960, top: 300, translate: "-50% -50%", padding: "12px 28px", background: colors.gold, border: `5px solid ${OUT}`, fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: OUT, opacity: 1 - ramp(f, 20, 34) }}>1011 0010 0111 1100</div>
      <div style={{ position: "absolute", left: 960, top: 300, translate: "-50% -50%", padding: "12px 28px", background: colors.term, border: `3px solid ${colors.termGreen}`, fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: colors.termGreen, opacity: ramp(f, 26, 36) }}>ATTITUDE: 1011 0010…</div>
      <TopTag from={20} size={44} top={820}>
        READ AS FLIGHT DATA
      </TopTag>
    </Navy>
  );
};

/** 77: the flight computer's picture swings to a wildly wrong direction. */
const Shot77: React.FC = () => {
  const f = useCurrentFrame();
  const sw = ramp(f, 14, 40, 0, 78);
  return (
    <Navy>
      <Clock n={77} />
      <div style={{ position: "absolute", left: 960, top: 520, translate: "-50% -50%", width: 860, height: 640, background: "#0d1a12", border: `10px solid #2b3344`, boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", overflow: "hidden" }}>
        <svg width={840} height={620} style={{ position: "absolute" }}>
          {Array.from({ length: 9 }, (_, i) => (
            <line key={i} x1={0} y1={i * 80} x2={840} y2={i * 80} stroke="rgba(126,231,135,0.15)" strokeWidth={2} />
          ))}
          <g transform="translate(420 330)">
            <g opacity={0.35}>
              <rect x={-24} y={-170} width={48} height={300} fill="none" stroke={colors.termGreen} strokeWidth={5} />
              <path d="M -24 -170 Q 0 -230 24 -170" fill="none" stroke={colors.termGreen} strokeWidth={5} />
            </g>
            <g transform={`rotate(${sw})`}>
              <rect x={-24} y={-170} width={48} height={300} fill="none" stroke={colors.termRed} strokeWidth={7} strokeDasharray="14 8" />
              <path d="M -24 -170 Q 0 -230 24 -170" fill="none" stroke={colors.termRed} strokeWidth={7} />
            </g>
          </g>
        </svg>
        <div style={{ position: "absolute", left: 24, top: 18, fontFamily: fonts.mono, fontWeight: 600, fontSize: 26, color: colors.termGreen }}>FLIGHT COMPUTER · ATTITUDE</div>
      </div>
      <TopTag from={18} size={42} color={colors.alert}>
        "WE'RE POINTING THE WRONG WAY"
      </TopTag>
    </Navy>
  );
};

/** 78: the flight computer corrects. */
const Shot78: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Clock n={78} />
      <ObcBox x={960} y={540} s={1.6} alert={f >= 10 ? 1 : 0} />
    </Navy>
  );
};

/** Close camera on the rocket at flight time t, offset from it. */
const camNear = (t: number, off: V3, look: V3 = [0, 25, 0], fov = 40) => {
  const { p } = flight(t);
  return { position: [p[0] + off[0], p[1] + off[1], p[2] + off[2]] as V3, target: [p[0] + look[0], p[1] + look[1], p[2] + look[2]] as V3, fov, far: 12000 };
};

/** 79: the nozzles snap to full deflection; close on them. */
const Shot79: React.FC = () => {
  const f = useCurrentFrame();
  const hard = beatAt(79, 0);
  const close = beatAt(79, 1);
  const t = 36.2 + f / 300;
  const noz = ramp(f, 6, hard + 4, 0, 0.32);
  const cam = f < close ? camNear(t, [90, 10, 120]) : camNear(t, [26, -6, 34], [0, 0, 0], 44);
  return (
    <AbsoluteFill>
      <KourouScene mood="cloudy" camera={cam} fogRange={[1500, 9000]}>
        <FlyingA5 t={t} main={1} boosters={1} nozzle={noz} extraPitch={ramp(f, hard, shotLen(79), 0, 0.12)} />
        <Puffs puffs={trailPuffs(t)} />
      </KourouScene>
      <Clock n={79} />
      <TopTag from={6} size={44} color={colors.alert}>
        FULL NOZZLE DEFLECTION
      </TopTag>
    </AbsoluteFill>
  );
};

/** 80: the rocket pitches sideways; the angle passes 20°. */
const Shot80: React.FC = () => {
  const f = useCurrentFrame();
  const t = 36.6 + f / 300;
  const pitch = ramp(f, 0, shotLen(80) - 10, 0.12, 0.62);
  const deg = (pitch / Math.PI) * 180;
  return (
    <AbsoluteFill>
      <KourouScene mood="cloudy" camera={camNear(t, [10, 10, 150])} fogRange={[1500, 9000]}>
        <FlyingA5 t={t} main={1} boosters={1} nozzle={0.32} extraPitch={pitch} />
        <Puffs puffs={trailPuffs(t)} />
      </KourouScene>
      <Clock n={80} />
      <div style={{ position: "absolute", right: 100, top: 300, width: 300, padding: "18px 0", background: "rgba(6,10,20,0.85)", border: `3px solid ${deg > 20 ? colors.alert : "rgba(255,255,255,0.3)"}`, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600 }}>
        <div style={{ fontSize: 24, color: "#aab3c5", letterSpacing: 3 }}>ANGLE OF ATTACK</div>
        <div style={{ fontSize: 76, color: deg > 20 ? colors.alert : colors.white }}>{Math.round(deg)}°</div>
      </div>
      <TopTag from={6} size={44}>
        ANGLE OF ATTACK &gt; 20°
      </TopTag>
    </AbsoluteFill>
  );
};

/** 81: airflow hits the side; the boosters bend away. */
const Shot81: React.FC = () => {
  const f = useCurrentFrame();
  const t = 36.9 + f / 300;
  const tear = at(81, "S107:tear");
  return (
    <AbsoluteFill>
      <KourouScene mood="cloudy" camera={camNear(t, [10, 10, 150])} fogRange={[1500, 9000]}>
        <FlyingA5 t={t} main={1} boosters={1} nozzle={0.32} extraPitch={0.62} breakup={ramp(f, tear - 6, shotLen(81), 0, 0.28)} />
        <Puffs puffs={trailPuffs(t)} />
      </KourouScene>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {Array.from({ length: 9 }, (_, i) => {
          const y = 250 + i * 70;
          const x = 1920 - ((f * 40 + i * 210) % 1300);
          return <line key={i} x1={x} y1={y} x2={x + 260} y2={y} stroke="rgba(255,255,255,0.75)" strokeWidth={6} strokeLinecap="round" />;
        })}
      </svg>
      <Clock n={81} />
      <TopTag from={6} size={44}>
        AERODYNAMIC LOADS
      </TopTag>
    </AbsoluteFill>
  );
};

/** 82: a booster separates; self-destruct. */
const Shot82: React.FC = () => {
  const f = useCurrentFrame();
  const t = 37.2 + f / 300;
  const sd = at(82, "S108:selfdestruct");
  const blast = Math.max(0, (f - sd - 10) / 30);
  const { p } = flight(t);
  const c: V3 = [p[0], p[1] + 30, p[2]];
  return (
    <AbsoluteFill>
      <KourouScene mood="cloudy" camera={camNear(t, [10, 10, 220])} fogRange={[1500, 9000]}>
        {blast < 0.3 ? <FlyingA5 t={t} main={1} boosters={1} nozzle={0.32} extraPitch={0.62} breakup={ramp(f, 0, sd + 10, 0.28, 0.9)} /> : null}
        <Puffs puffs={[...trailPuffs(t), ...(blast > 0 ? blastPuffs(c, blast, 1.2) : [])]} />
        {blast > 0 && blast < 1 ? <Puffs puffs={blastPuffs(c, blast * 0.7, 0.8).slice(0, 30)} color={colors.flame} dark="#e0702a" /> : null}
        {blast > 0 ? <Fragments center={c} k={blast} scale={0.6} /> : null}
      </KourouScene>
      <Clock n={82} red={f >= sd} />
      {f >= sd ? (
        <div style={{ position: "absolute", left: 960, top: 160, translate: "-50% -50%", padding: "14px 40px", background: colors.alert, border: `5px solid ${OUT}`, fontFamily: fonts.mono, fontWeight: 600, fontSize: 64, color: "#fff", letterSpacing: 6, opacity: Math.floor((f - sd) / 6) % 2 === 0 ? 1 : 0.55 }}>SELF-DESTRUCT</div>
      ) : null}
    </AbsoluteFill>
  );
};

/** The debris cloud seen from the coast, k seconds after the break-up. */
const DebrisWide: React.FC<{ k: number; cam: { position: V3; target: V3; fov?: number } }> = ({ k, cam }) => (
  <KourouScene mood="cloudy" camera={{ ...cam, far: 14000 }} fogRange={[3500, 13000]}>
    <Puffs puffs={[...trailPuffs(T_BREAK), ...blastPuffs(BREAK, 1.2 + k * 0.6, 2.6)]} />
    <Fragments center={BREAK} k={0.6 + k * 0.5} scale={1.5} n={50} />
  </KourouScene>
);

/** 83: wide from the coast: the debris cloud. */
const Shot83: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <DebrisWide k={f / 30} cam={camAt({ position: [1700, 40, 1700], target: [BREAK[0], BREAK[1] * 0.92, 0], fov: 15 }, { position: [1650, 40, 1650], target: [BREAK[0], BREAK[1] * 0.9, 0], fov: 17 }, shotLen(83), f)} />
      <Clock n={83} red />
      <TopTag from={at(83, "S109:four") - 4} size={42}>
        T+39 S · ~4 KM / 2.5 MI UP
      </TopTag>
    </AbsoluteFill>
  );
};

/** 84: music only: the cloud drifting over the coast, fragments falling. */
const Shot84: React.FC = () => {
  const f = useCurrentFrame();
  const k = shotLen(83) / 30 + f / 30;
  return <DebrisWide k={k} cam={camAt({ position: [2600, 90, 2900], target: [BREAK[0], BREAK[1] * 0.85, 0], fov: 19 }, { position: [2500, 90, 2800], target: [BREAK[0], BREAK[1] * 0.82, 0], fov: 19 }, shotLen(84), f)} />;
};

export const CH5: Record<number, React.FC> = {
  67: Shot67,
  68: Shot68,
  69: Shot69,
  70: Shot70,
  71: Shot71,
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
};

export const _u5 = [HexDump, Term, RocketGlyph];
