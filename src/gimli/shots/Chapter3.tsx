import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { shotByNumber } from "../data";
import { CanadaMap, PLACES, useCanadaMap } from "../map";
import { Cockpit } from "../three/Cockpit";
import { Jet767 } from "../three/Jet767";
import { FOG_DUSK, SKY_DUSK } from "../three/Sky";
import { toonGradient } from "../three/toon";
import { CameraSpec, Scene3D, toScreen } from "../three/World";
import { colors, fonts } from "../theme";
import { DateBox, GridBackground, Label, ParchmentCard, useEnter } from "../ui";
import { ChapterCard, clamp, lerp, local, mix3, PlaneIcon } from "./common";

const ease = Easing.inOut(Easing.cubic);

/* ------------------------------------------------------------------ shared pieces */

/** Deterministic flicker: 0 or 1 per frame, from `from` for `len` frames, then `end`. */
const flicker = (f: number, from: number, len: number, start: number, end: number) => {
  if (f < from) return start;
  if (f >= from + len) return end;
  const k = Math.floor(f - from);
  return [1, 0, 1, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 0][k % 15] ? 1 : 0;
};

/** The overhead fuel quantity panel, flat: three digital readouts (kg). `on` 0..1 lights them. */
export const OverheadGauges: React.FC<{ on: number; values?: string[]; width?: number }> = ({
  on,
  values = ["4.2", "0.0", "4.1"],
  width = 900,
}) => {
  const names = ["LEFT", "CENTER", "RIGHT"];
  return (
    <svg width={width} height={width * 0.42} viewBox="0 0 900 380">
      <rect x={4} y={4} width={892} height={372} rx={18} fill="#2c3139" stroke={colors.ink} strokeWidth={6} />
      <text x={450} y={62} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={34} fill="#c9ced4" letterSpacing={6}>
        FUEL QTY
      </text>
      {names.map((n, i) => {
        const x = 60 + i * 270;
        return (
          <g key={n}>
            <rect x={x} y={100} width={240} height={150} rx={10} fill="#05070a" stroke="#555c66" strokeWidth={5} />
            <text
              x={x + 120}
              y={202}
              textAnchor="middle"
              fontFamily={fonts.mono}
              fontWeight={600}
              fontSize={84}
              fill="#f4f6f8"
              opacity={on}
              style={{ filter: on > 0.5 ? "drop-shadow(0 0 8px rgba(255,255,255,0.6))" : undefined }}
            >
              {values[i]}
            </text>
            <text x={x + 120} y={300} textAnchor="middle" fontFamily={fonts.mono} fontSize={30} fill="#c9ced4" letterSpacing={3}>
              {n}
            </text>
          </g>
        );
      })}
      <text x={450} y={350} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={26} fill={colors.kg} letterSpacing={3}>
        KG × 1000
      </text>
    </svg>
  );
};

/** Inset box (top-right) holding a small overhead gauge panel. */
const GaugeInset: React.FC<{ on: number; opacity?: number }> = ({ on, opacity = 1 }) => (
  <div style={{ position: "absolute", right: 70, top: 70, opacity, filter: "drop-shadow(8px 10px 0 rgba(0,0,0,0.4))" }}>
    <OverheadGauges on={on} width={460} />
  </div>
);

/** Place tag, top-left (EDMONTON / MONTREAL). */
const PlaceTag: React.FC<{ text: string }> = ({ text }) => <DateBox text={text} />;

/* ------------------------------------------------------------------ shot 22: at the gate */

export const Apron: React.FC = () => {
  const toon = toonGradient();
  return (
    <group>
      <mesh position={[0, -0.05, 0]}>
        <boxGeometry args={[400, 0.1, 400]} />
        <meshToonMaterial color="#5d5f61" gradientMap={toon} />
      </mesh>
      {/* Lead-in line */}
      <mesh position={[0, 0.01, 0]}>
        <boxGeometry args={[120, 0.02, 0.4]} />
        <meshBasicMaterial color="#d8b23a" />
      </mesh>
      {/* Terminal building, behind the nose */}
      <mesh position={[48, 7, -10]}>
        <boxGeometry args={[14, 14, 120]} />
        <meshToonMaterial color="#6f7782" gradientMap={toon} />
      </mesh>
      {Array.from({ length: 14 }, (_, i) => (
        <mesh key={i} position={[40.9, 9, -60 + i * 8]}>
          <boxGeometry args={[0.1, 3, 5]} />
          <meshBasicMaterial color="#ffd89a" />
        </mesh>
      ))}
      {/* Jet bridge to the forward door */}
      <mesh position={[32, 6.2, -7]} rotation={[0, -0.25, 0]}>
        <boxGeometry args={[18, 3.2, 3]} />
        <meshToonMaterial color="#8b929c" gradientMap={toon} />
      </mesh>
      <mesh position={[24, 2.4, -5.4]}>
        <boxGeometry args={[1, 4.8, 1]} />
        <meshToonMaterial color="#444a52" gradientMap={toon} />
      </mesh>
    </group>
  );
};

const JET_Y = 5.0;

/** Shot 22: C-GAUN at a gate at dusk, slow orbit; label; beat: calendar MARCH → JULY 1983. */
export const Shot22: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(22);
  const beat = shot.beats[0].at;
  const p = lerp(f, 0, shot.durationInFrames, 0, 1, Easing.linear);
  const ang = 1.05 + p * 0.3;
  const cam: CameraSpec = { position: [6 + Math.cos(ang) * 58, 9, Math.sin(ang) * 58], target: [6, 5, -2], fov: 40 };
  const reg = toScreen(cam, [-6, JET_Y + 1.5, 2.5]);
  const cal = useEnter(beat, 200, 16);
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky={SKY_DUSK} fog={FOG_DUSK} fogRange={[90, 300]} sun={{ position: [-40, 20, 60], color: "#ffc49a", intensity: 2 }}>
        <Apron />
        <group position={[0, JET_Y, 0]}>
          <Jet767 gear={1} lit={0.6} />
        </group>
      </Scene3D>
      <Label text="C-GAUN" sub="FLEET 604" x={Math.max(300, reg[0] - 260)} y={230} pinX={reg[0]} pinY={reg[1]} from={local(22, "S25:registered")} fontSize={52} />
      {f >= beat - 2 ? (
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", background: `rgba(11,19,41,${0.65 * cal})` }}>
          <div style={{ opacity: cal, scale: String(interpolate(cal, [0, 1], [0.9, 1])), display: "flex", alignItems: "center", gap: 50 }}>
            {[
              ["MARCH", "1983", false],
              ["JULY", "1983", true],
            ].map(([m, y, hl]) => (
              <div
                key={m as string}
                style={{
                  width: 300,
                  background: colors.white,
                  border: `4px solid ${colors.ink}`,
                  boxShadow: "8px 10px 0 rgba(0,0,0,0.4)",
                  fontFamily: fonts.serif,
                  textAlign: "center",
                  opacity: hl ? interpolate(f, [beat + 8, beat + 18], [0, 1], clamp) : 1,
                }}
              >
                <div style={{ background: colors.redBright, color: colors.white, fontFamily: fonts.mono, fontSize: 34, fontWeight: 600, padding: 8 }}>{m}</div>
                <div style={{ fontSize: 96, fontWeight: 700, color: colors.ink, padding: "14px 0" }}>{y}</div>
              </div>
            ))}
          </div>
          <div style={{ position: "absolute", top: 730, opacity: cal }}>
            <ParchmentCard style={{ fontSize: 56, fontWeight: 700, letterSpacing: 4 }}>4 MONTHS OLD</ParchmentCard>
          </div>
        </AbsoluteFill>
      ) : null}
      <ChapterCard number={2} title="THE GAUGES GO BLANK" outAt={22} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ shots 23–24: the FQIS */

type P = [number, number];
const LEFT_WING: P[] = [[1070, 470], [820, 470], [590, 120], [690, 120]];
const RIGHT_WING: P[] = LEFT_WING.map(([x, y]) => [x, 1080 - y]);
const LEFT_TANK: P[] = [[1040, 470], [850, 470], [700, 250], [790, 250]];
const RIGHT_TANK: P[] = LEFT_TANK.map(([x, y]) => [x, 1080 - y]);
const PROBES: P[] = [
  [990, 445], [900, 445], [930, 380], [840, 380], [830, 300],
  [990, 635], [900, 635], [930, 700], [840, 700], [830, 780],
  [910, 520], [980, 560],
];
const BOX: P = [1340, 540];
const COCKPIT: P = [1620, 540];
const pts = (a: P[]) => a.map((q) => q.join(",")).join(" ");

/** Position along a polyline at t (0..1). */
const along = (path: P[], t: number): P => {
  const seg = path.slice(1).map((q, i) => Math.hypot(q[0] - path[i][0], q[1] - path[i][1]));
  const total = seg.reduce((a, b) => a + b, 0);
  let d = Math.max(0, Math.min(1, t)) * total;
  for (let i = 0; i < seg.length; i++) {
    if (d <= seg[i]) {
      const k = d / seg[i];
      return [path[i][0] + (path[i + 1][0] - path[i][0]) * k, path[i][1] + (path[i + 1][1] - path[i][1]) * k];
    }
    d -= seg[i];
  }
  return path[path.length - 1];
};
const wirePath = (p: P): P[] => [p, [p[0], 540], [1100, 540], BOX];

const FqisDiagram: React.FC<{ probes: number; wires: number; pulses: number; toCockpit: number }> = ({ probes, wires, pulses, toCockpit }) => {
  const f = useCurrentFrame();
  const line = colors.parchment;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      {/* Airframe in plan view, nose right */}
      <polygon points={pts(LEFT_WING)} fill="rgba(220,211,184,0.12)" stroke={line} strokeWidth={4} />
      <polygon points={pts(RIGHT_WING)} fill="rgba(220,211,184,0.12)" stroke={line} strokeWidth={4} />
      <polygon points="330,540 230,330 290,330 420,480" fill="rgba(220,211,184,0.12)" stroke={line} strokeWidth={4} />
      <polygon points="330,540 230,750 290,750 420,600" fill="rgba(220,211,184,0.12)" stroke={line} strokeWidth={4} />
      <rect x={260} y={475} width={1400} height={130} rx={65} fill="#16213f" stroke={line} strokeWidth={4} />
      {/* Fuel tanks */}
      <polygon points={pts(LEFT_TANK)} fill={colors.kg} opacity={0.35} />
      <polygon points={pts(RIGHT_TANK)} fill={colors.kg} opacity={0.35} />
      <rect x={860} y={490} width={180} height={100} rx={10} fill={colors.kg} opacity={0.35} />
      {/* Wires */}
      {PROBES.map((p, i) => {
        const path = wirePath(p);
        const len = path.slice(1).reduce((a, q, k) => a + Math.hypot(q[0] - path[k][0], q[1] - path[k][1]), 0);
        return (
          <polyline
            key={i}
            points={pts(path)}
            fill="none"
            stroke="#9fb3d1"
            strokeWidth={3}
            strokeDasharray={len}
            strokeDashoffset={len * (1 - wires)}
            opacity={0.8}
          />
        );
      })}
      <line x1={BOX[0]} y1={BOX[1]} x2={BOX[0] + (COCKPIT[0] - BOX[0]) * toCockpit} y2={540} stroke="#9fb3d1" strokeWidth={5} />
      {/* Probes */}
      {PROBES.map(([x, y], i) => (
        <circle key={i} cx={x} cy={y} r={11 * probes} fill={colors.amber} stroke={colors.ink} strokeWidth={3} />
      ))}
      {/* Pulses */}
      {pulses > 0
        ? PROBES.map((p, i) => {
            const t = (((f + i * 7) % 36) / 36) as number;
            const [x, y] = along(wirePath(p), t);
            return <circle key={i} cx={x} cy={y} r={8} fill="#ffffff" opacity={pulses} />;
          })
        : null}
      {pulses > 0 ? (
        <circle cx={BOX[0] + ((f * 9) % (COCKPIT[0] - BOX[0]))} cy={540} r={10} fill="#ffffff" opacity={pulses * toCockpit} />
      ) : null}
      {/* The FQIS box */}
      <rect x={BOX[0] - 70} y={BOX[1] - 45} width={140} height={90} rx={8} fill="#8b929c" stroke={colors.ink} strokeWidth={5} />
      <text x={BOX[0]} y={BOX[1] + 12} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={34} fill={colors.ink}>
        FQIS
      </text>
      <circle cx={COCKPIT[0]} cy={540} r={18} fill="none" stroke={line} strokeWidth={4} opacity={toCockpit} />
    </svg>
  );
};

/** Shot 23: plan-view cutaway: wing tanks with sensors, wires to a gray box. */
export const Shot23: React.FC = () => {
  const f = useCurrentFrame();
  const probes = interpolate(f, [0, 16], [0, 1], clamp);
  const wires = interpolate(f, [10, 50], [0, 1], { ...clamp, easing: ease });
  return (
    <GridBackground>
      <FqisDiagram probes={probes} wires={wires} pulses={0} toCockpit={0} />
      <Label text="FUEL QUANTITY INFORMATION SYSTEM" x={1340} y={250} pinX={BOX[0]} pinY={BOX[1] - 45} from={local(23, "S27:box") - 6} fontSize={40} />
    </GridBackground>
  );
};

/** Shot 24: signals run from the tank sensors to the box and on to the overhead gauges. */
export const Shot24: React.FC = () => {
  const f = useCurrentFrame();
  const toCockpit = interpolate(f, [local(24, "S28:shows") - 20, local(24, "S28:shows")], [0, 1], clamp);
  const gauges = interpolate(f, [local(24, "S28:gauges") - 8, local(24, "S28:gauges") + 4], [0, 1], clamp);
  const inset = useEnter(local(24, "S28:shows") - 10, 200, 14);
  return (
    <GridBackground>
      <FqisDiagram probes={1} wires={1} pulses={interpolate(f, [0, 10], [0, 1], clamp)} toCockpit={toCockpit} />
      <GaugeInset on={gauges} opacity={inset} />
    </GridBackground>
  );
};

/* ------------------------------------------------------------------ shot 25: two channels */

/** Shot 25: two channels, A and B; A is crossed out, B carries on. */
export const Shot25: React.FC = () => {
  const f = useCurrentFrame();
  const a = useEnter(0, 200, 14);
  const b = useEnter(local(25, "S29:two"), 200, 14);
  const fail = interpolate(f, [local(25, "S29:fails") - 4, local(25, "S29:fails") + 8], [0, 1], clamp);
  const carry = interpolate(f, [local(25, "S29:other") - 4, local(25, "S29:other") + 8], [0, 1], clamp);
  const lane = (y: number, name: string, opacity: number, dead: number, glow: number) => (
    <g opacity={opacity}>
      <line x1={560} y1={y} x2={1360} y2={y} stroke={glow > 0 ? colors.kg : "#9fb3d1"} strokeWidth={6 + glow * 4} opacity={1 - dead * 0.6} />
      <rect x={810} y={y - 70} width={300} height={140} rx={12} fill={glow > 0.5 ? colors.kg : colors.parchment} stroke={colors.ink} strokeWidth={5} />
      <text x={960} y={y + 16} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={46} fill={glow > 0.5 ? colors.white : colors.ink}>
        {name}
      </text>
      {dead > 0 ? (
        <g stroke={colors.redBright} strokeWidth={14} strokeLinecap="round">
          <line x1={830} y1={y - 60} x2={830 + 260 * dead} y2={y - 60 + 120 * dead} />
          <line x1={1090} y1={y - 60} x2={1090 - 260 * dead} y2={y - 60 + 120 * dead} />
        </g>
      ) : null}
    </g>
  );
  return (
    <GridBackground>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={280} y={300} width={280} height={340} rx={14} fill="#16213f" stroke={colors.parchment} strokeWidth={4} opacity={a} />
        <text x={420} y={460} textAnchor="middle" fontFamily={fonts.mono} fontSize={34} fill={colors.parchment} opacity={a}>
          TANK
        </text>
        <text x={420} y={505} textAnchor="middle" fontFamily={fonts.mono} fontSize={34} fill={colors.parchment} opacity={a}>
          SENSORS
        </text>
        <rect x={1360} y={300} width={280} height={340} rx={14} fill="#16213f" stroke={colors.parchment} strokeWidth={4} opacity={a} />
        <text x={1500} y={485} textAnchor="middle" fontFamily={fonts.mono} fontSize={34} fill={colors.parchment} opacity={a}>
          GAUGES
        </text>
        {lane(380, "CHANNEL A", a, fail, 0)}
        {lane(560, "CHANNEL B", b, 0, carry)}
      </svg>
      <AbsoluteFill style={{ alignItems: "center", top: 760 }}>
        <div style={{ opacity: carry, height: "fit-content" }}>
          <ParchmentCard style={{ fontSize: 48, fontWeight: 700, letterSpacing: 4 }}>ONE FAILS → THE OTHER CARRIES ON</ParchmentCard>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/* ------------------------------------------------------------------ shot 26: the solder joint */

const rnd = (i: number) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
const JOINT: P = [1010, 560];

const CircuitBoard: React.FC = () => (
  <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute" }}>
    <rect width={1920} height={1080} fill="#1f5c3a" />
    {Array.from({ length: 70 }, (_, i) => {
      const x = rnd(i) * 1920;
      const y = rnd(i + 100) * 1080;
      const h = rnd(i + 200) > 0.5;
      const l = 120 + rnd(i + 300) * 420;
      return (
        <polyline
          key={i}
          points={h ? `${x},${y} ${x + l},${y} ${x + l + 40},${y + 40}` : `${x},${y} ${x},${y + l} ${x + 40},${y + l + 40}`}
          fill="none"
          stroke="#c8a44a"
          strokeWidth={6}
          opacity={0.75}
        />
      );
    })}
    {/* Chips */}
    {[
      [380, 260, 300, 180],
      [1300, 220, 260, 260],
      [520, 700, 340, 160],
      [1350, 700, 220, 150],
    ].map(([x, y, w, h], i) => (
      <g key={i}>
        <rect x={x} y={y} width={w} height={h} rx={6} fill="#15181c" stroke="#000" strokeWidth={4} />
        {Array.from({ length: Math.floor(w / 30) }, (_, k) => (
          <g key={k}>
            <rect x={x + 12 + k * 30} y={y - 16} width={10} height={16} fill="#b8bcc2" />
            <rect x={x + 12 + k * 30} y={y + h} width={10} height={16} fill="#b8bcc2" />
          </g>
        ))}
      </g>
    ))}
    {/* A row of good solder joints and the bad one */}
    {Array.from({ length: 9 }, (_, i) => {
      const x = 770 + i * 60;
      const bad = x === JOINT[0] - 0 || i === 4;
      return bad ? (
        <g key={i}>
          <circle cx={JOINT[0]} cy={JOINT[1]} r={24} fill="#8a8d90" stroke="#4a4d50" strokeWidth={4} />
          <path d={`M ${JOINT[0] - 18} ${JOINT[1] - 8} L ${JOINT[0] - 4} ${JOINT[1] + 2} L ${JOINT[0] + 4} ${JOINT[1] - 6} L ${JOINT[0] + 18} ${JOINT[1] + 8}`} stroke="#1a1a1a" strokeWidth={4} fill="none" />
        </g>
      ) : (
        <g key={i}>
          <circle cx={x} cy={560} r={24} fill="#e9edf1" stroke="#9aa2aa" strokeWidth={4} />
          <circle cx={x - 7} cy={552} r={7} fill="#ffffff" />
        </g>
      );
    })}
  </svg>
);

/** Shot 26: macro on a circuit board, one dull cracked joint; beat: both channels flicker and go gray. */
export const Shot26: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(26);
  const beat = shot.beats[0].at;
  const z = lerp(f, 0, shot.durationInFrames, 1.0, 1.35, Easing.inOut(Easing.sin));
  const shiftX = (960 - JOINT[0]) * (z - 1) * 0.6;
  const sx = JOINT[0] + shiftX;
  const sy = JOINT[1];
  const lamps = useEnter(beat - 6, 200, 12);
  const lampOn = (k: number) => flicker(f, beat + k * 3, 40, 1, 0);
  return (
    <AbsoluteFill style={{ background: "#0b1329" }}>
      <AbsoluteFill style={{ scale: String(z), transformOrigin: `${JOINT[0]}px ${JOINT[1]}px`, translate: `${shiftX}px 0px` }}>
        <CircuitBoard />
      </AbsoluteFill>
      <Label text="BAD SOLDER JOINT" x={sx + 80} y={230} pinX={sx} pinY={sy - 26 * z} from={local(26, "S30:solder") - 8} fontSize={46} />
      {f >= beat - 6 ? (
        <div
          style={{
            position: "absolute",
            right: 70,
            bottom: 200,
            opacity: lamps,
            background: "rgba(0,0,0,0.8)",
            border: "2px solid rgba(255,255,255,0.3)",
            padding: "20px 30px",
            display: "flex",
            gap: 30,
          }}
        >
          {["A", "B"].map((c, k) => (
            <div key={c} style={{ textAlign: "center", fontFamily: fonts.mono, color: colors.white, fontSize: 30 }}>
              <div
                style={{
                  width: 90,
                  height: 90,
                  borderRadius: 45,
                  background: lampOn(k) ? colors.kg : "#3a3f46",
                  boxShadow: lampOn(k) ? `0 0 24px ${colors.kg}` : "none",
                  border: "4px solid #111",
                  marginBottom: 10,
                }}
              />
              CH {c}
            </div>
          ))}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ shot 27: blank */

/** Shot 27: the three fuel gauges go blank. */
export const Shot27: React.FC = () => {
  const f = useCurrentFrame();
  const blankAt = local(27, "S32:blank") - 10;
  const on = flicker(f, blankAt, 12, 1, 0);
  const t = useEnter(blankAt + 8, 200, 14);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", gap: 40, paddingBottom: 120 }}>
        <div style={{ filter: "drop-shadow(10px 12px 0 rgba(0,0,0,0.4))" }}>
          <OverheadGauges on={on} width={1100} />
        </div>
        <div style={{ opacity: t }}>
          <ParchmentCard style={{ fontSize: 52, fontWeight: 700, letterSpacing: 4, color: colors.red }}>FUEL GAUGES: BLANK</ParchmentCard>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/* ------------------------------------------------------------------ shot 28: rulebook, stamp, map */

const MAP_EXT = { west: -122, east: -62, south: 40, north: 61, pad: 40 };

const RouteMap: React.FC<{ draw: number; plane?: number; children?: React.ReactNode }> = ({ draw, plane, children }) => {
  const { project } = useCanadaMap(MAP_EXT);
  const e = project(...PLACES.Edmonton);
  const m = project(...PLACES.Montreal);
  const mid: P = [(e[0] + m[0]) / 2, Math.min(e[1], m[1]) - 160];
  const curve = `M ${e[0]} ${e[1]} Q ${mid[0]} ${mid[1]} ${m[0]} ${m[1]}`;
  const at = (t: number): P => [
    (1 - t) * (1 - t) * e[0] + 2 * (1 - t) * t * mid[0] + t * t * m[0],
    (1 - t) * (1 - t) * e[1] + 2 * (1 - t) * t * mid[1] + t * t * m[1],
  ];
  const pp = plane !== undefined ? at(plane) : null;
  const pd = plane !== undefined ? at(Math.min(1, plane + 0.01)) : null;
  return (
    <CanadaMap extent={MAP_EXT}>
      <path d={curve} fill="none" stroke={colors.redBright} strokeWidth={7} strokeDasharray="2000" strokeDashoffset={2000 * (1 - draw)} strokeLinecap="round" />
      {[
        ["EDMONTON", e],
        ["MONTREAL", m],
      ].map(([n, q]) => (
        <g key={n as string}>
          <circle cx={(q as P)[0]} cy={(q as P)[1]} r={14} fill={colors.ink} stroke={colors.white} strokeWidth={4} />
          <text x={(q as P)[0]} y={(q as P)[1] + 58} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={40} fill={colors.ink}>
            {n as string}
          </text>
        </g>
      ))}
      {pp && pd ? (
        <foreignObject x={pp[0] - 50} y={pp[1] - 50} width={100} height={100}>
          <div style={{ rotate: `${(Math.atan2(pd[1] - pp[1], pd[0] - pp[0]) * 180) / Math.PI + 90}deg` }}>
            <PlaneIcon size={100} color={colors.ink} />
          </div>
        </foreignObject>
      ) : null}
      {children}
    </CanadaMap>
  );
};

/** Shot 28: the MEL opens and a line highlights; beat: NO GO stamp; beat: the route map, THE HANDOVER CHAIN. */
export const Shot28: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(28);
  const [stampAt, mapAt] = shot.beats.map((b) => b.at);
  const open = interpolate(f, [0, 16], [0, 1], { ...clamp, easing: ease });
  const hl = interpolate(f, [18, 32], [0, 1], clamp);
  const stamp = interpolate(f, [stampAt + 4, stampAt + 12], [0, 1], { ...clamp, easing: Easing.out(Easing.back(2)) });
  const rule = useEnter(stampAt + 18, 200, 16);
  if (f >= mapAt) {
    const g = f - mapAt;
    return (
      <GridBackground>
        <RouteMap draw={interpolate(g, [8, 40], [0, 1], { ...clamp, easing: ease })} />
        <AbsoluteFill style={{ alignItems: "center", top: 90 }}>
          <div style={{ opacity: interpolate(g, [0, 12], [0, 1], clamp), height: "fit-content" }}>
            <ParchmentCard style={{ fontSize: 60, fontWeight: 700, letterSpacing: 5 }}>THE HANDOVER CHAIN</ParchmentCard>
          </div>
        </AbsoluteFill>
      </GridBackground>
    );
  }
  const lines = [0, 1, 2, 3, 4, 5, 6, 7];
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
        <div style={{ display: "flex", filter: "drop-shadow(12px 14px 0 rgba(0,0,0,0.4))" }}>
          <div
            style={{
              width: 560,
              height: 680,
              background: "#7a1f24",
              border: `4px solid ${colors.ink}`,
              display: "flex",
              flexDirection: "column",
              justifyContent: "center",
              alignItems: "center",
              fontFamily: fonts.serif,
              color: colors.parchment,
              textAlign: "center",
              gap: 20,
            }}
          >
            <div style={{ fontSize: 34, letterSpacing: 6, opacity: 0.8 }}>AIR CANADA · 767</div>
            <div style={{ fontSize: 76, fontWeight: 700, lineHeight: 1.05 }}>
              MINIMUM
              <br />
              EQUIPMENT
              <br />
              LIST
            </div>
          </div>
          <div
            style={{
              width: 640,
              height: 680,
              background: colors.white,
              border: `4px solid ${colors.ink}`,
              borderLeft: "none",
              transformOrigin: "left center",
              transform: `perspective(1600px) rotateY(${(1 - open) * -90}deg)`,
              padding: 44,
              boxSizing: "border-box",
              display: "flex",
              flexDirection: "column",
              gap: 26,
            }}
          >
            {lines.map((i) =>
              i === 3 ? (
                <div
                  key={i}
                  style={{
                    fontFamily: fonts.mono,
                    fontWeight: 600,
                    fontSize: 30,
                    color: colors.ink,
                    padding: "8px 10px",
                    background: `linear-gradient(90deg, rgba(255,214,90,0.9) ${hl * 100}%, transparent ${hl * 100}%)`,
                  }}
                >
                  FUEL QUANTITY GAUGES:
                  <br />
                  REQUIRED FOR DISPATCH
                </div>
              ) : (
                <div key={i} style={{ height: 18, width: `${60 + rnd(i) * 35}%`, background: "#c9c3b0", borderRadius: 4 }} />
              ),
            )}
          </div>
        </div>
      </AbsoluteFill>
      {f >= stampAt ? (
        <>
          <div
            style={{
              position: "absolute",
              left: 1180,
              top: 560,
              translate: "-50% -50%",
              rotate: "-12deg",
              scale: String(interpolate(stamp, [0, 1], [2.2, 1])),
              opacity: stamp,
              border: `10px solid ${colors.redBright}`,
              color: colors.redBright,
              fontFamily: fonts.serif,
              fontWeight: 700,
              fontSize: 150,
              padding: "0 40px",
              letterSpacing: 10,
              background: "rgba(244,239,226,0.6)",
            }}
          >
            NO GO
          </div>
          <AbsoluteFill style={{ alignItems: "center", top: 70 }}>
            <div style={{ opacity: rule, height: "fit-content" }}>
              <ParchmentCard style={{ fontSize: 46, fontWeight: 700, letterSpacing: 3 }}>NO WORKING FUEL GAUGES = NO DISPATCH</ParchmentCard>
            </div>
          </AbsoluteFill>
        </>
      ) : null}
    </GridBackground>
  );
};

/* ------------------------------------------------------------------ shots 29, 31, 32: breaker panel */

const TARGET = { col: 3, row: 1 };
const COLS = 7;
const ROWS = 4;
const OTHER = ["HYD", "NAV", "PITOT", "ICE", "COMM", "LTS", "APU"];
const cell = (col: number, row: number): P => [420 + col * 180, 260 + row * 170];

/** A circuit breaker panel; the FUEL QTY breaker can be pulled (white collar shows) and tagged. */
const BreakerPanel: React.FC<{ pulled: number; tag: number; tagSwing?: number; glow?: number }> = ({ pulled, tag, tagSwing = 0, glow = 0 }) => {
  const [tx, ty] = cell(TARGET.col, TARGET.row);
  return (
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      <rect x={290} y={150} width={1340} height={760} rx={20} fill="#2c3139" stroke={colors.ink} strokeWidth={8} />
      {Array.from({ length: COLS * ROWS }, (_, i) => {
        const col = i % COLS;
        const row = Math.floor(i / COLS);
        const [x, y] = cell(col, row);
        const isT = col === TARGET.col && row === TARGET.row;
        const p = isT ? pulled : 0;
        return (
          <g key={i}>
            {isT && glow > 0 ? <circle cx={x} cy={y} r={70} fill={colors.amber} opacity={glow * 0.35} /> : null}
            {/* white collar visible when pulled */}
            <circle cx={x} cy={y} r={38 + p * 10} fill="#f4f6f8" opacity={p} />
            <circle cx={x} cy={y} r={34} fill="#121417" stroke="#000" strokeWidth={4} />
            <circle cx={x - 9} cy={y - 9} r={9} fill="#3a3f46" />
            <text x={x} y={y + 74} textAnchor="middle" fontFamily={fonts.mono} fontSize={24} fill="#d6dbe0" fontWeight={isT ? 600 : 500}>
              {isT ? "FUEL QTY" : `${OTHER[(col + row * 3) % OTHER.length]} ${row + 1}`}
            </text>
          </g>
        );
      })}
      {tag > 0 ? (
        <g opacity={tag} transform={`rotate(${tagSwing} ${tx} ${ty + 20})`}>
          <line x1={tx} y1={ty + 20} x2={tx + 10} y2={ty + 140} stroke="#e9e5da" strokeWidth={3} />
          <g transform={`translate(${tx + 10} ${ty + 140 + (1 - tag) * -40}) rotate(6)`}>
            <rect x={-70} y={0} width={140} height={190} rx={10} fill="#e6b422" stroke={colors.ink} strokeWidth={4} />
            <circle cx={0} cy={22} r={9} fill="#2c3139" />
            <text x={0} y={92} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={40} fill={colors.ink}>
              INOP
            </text>
            <line x1={-48} y1={124} x2={48} y2={124} stroke={colors.ink} strokeWidth={3} />
            <line x1={-48} y1={150} x2={30} y2={150} stroke={colors.ink} strokeWidth={3} />
          </g>
        </g>
      ) : null}
    </svg>
  );
};

/** Shot 29: Edmonton: the breaker is pulled and tagged. */
export const Shot29: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(29);
  const pullAt = local(29, "S36:breaker") - 2;
  const tagAt = local(29, "S36:tag") - 6;
  const pulled = interpolate(f, [pullAt, pullAt + 6], [0, 1], { ...clamp, easing: Easing.out(Easing.back(3)) });
  const tag = interpolate(f, [tagAt, tagAt + 10], [0, 1], clamp);
  const swing = f > tagAt ? Math.sin((f - tagAt) / 5) * 10 * Math.exp(-(f - tagAt) / 30) : 0;
  const z = lerp(f, 0, d, 1, 1.12, Easing.inOut(Easing.sin));
  const [tx, ty] = cell(TARGET.col, TARGET.row);
  return (
    <GridBackground>
      <AbsoluteFill style={{ scale: String(z), transformOrigin: `${tx}px ${ty}px` }}>
        <BreakerPanel pulled={pulled} tag={tag} tagSwing={swing} />
      </AbsoluteFill>
      <PlaceTag text="EDMONTON" />
      <Label text="BREAKER PULLED · TAGGED" x={1020} y={95} pinX={tx + 30} pinY={ty - 30} from={tagAt + 6} fontSize={40} />
    </GridBackground>
  );
};

/** Shot 30: gauges back on; the jet flies Edmonton → Montreal. */
export const Shot30: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(30);
  const on = interpolate(f, [4, 10], [0, 1], clamp);
  const fly = interpolate(f, [local(30, "S37:flew") - 10, d - 6], [0, 1], { ...clamp, easing: ease });
  return (
    <GridBackground>
      <RouteMap draw={1} plane={fly} />
      <GaugeInset on={on} />
      <AbsoluteFill style={{ alignItems: "center", top: 80 }}>
        <div style={{ opacity: useEnter(6, 200, 14), height: "fit-content" }}>
          <ParchmentCard style={{ fontSize: 48, fontWeight: 700, letterSpacing: 4 }}>EDMONTON → MONTREAL</ParchmentCard>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Shot 31: Montreal: a test, then the breaker is pushed back in; beat: gauges blank again. */
export const Shot31: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(31);
  const beat = shot.beats[0].at;
  const resetAt = local(31, "S38:reset") - 2;
  const pulled = 1 - interpolate(f, [resetAt, resetAt + 5], [0, 1], clamp);
  const glow = interpolate(f, [resetAt - 40, resetAt - 30, resetAt, resetAt + 10], [0, 1, 1, 0], clamp) * (0.6 + 0.4 * Math.sin(f / 3));
  const [tx, ty] = cell(TARGET.col, TARGET.row);
  const on = flicker(f, beat - 4, 10, 1, 0);
  return (
    <GridBackground>
      <AbsoluteFill style={{ scale: "1.12", transformOrigin: `${tx}px ${ty}px` }}>
        <BreakerPanel pulled={pulled} tag={1} glow={glow} />
      </AbsoluteFill>
      <PlaceTag text="MONTREAL" />
      <Label text="BREAKER RESET" x={1020} y={95} pinX={tx + 40} pinY={ty - 40} from={resetAt + 4} fontSize={40} />
      {f >= beat - 14 ? <GaugeInset on={on} opacity={interpolate(f, [beat - 14, beat - 6], [0, 1], clamp)} /> : null}
    </GridBackground>
  );
};

/** Simple person silhouette (head and shoulders), optional pilot cap. */
const Person: React.FC<{ color?: string; cap?: boolean; flip?: boolean; size?: number }> = ({ color = "#9fb3d1", cap, flip, size = 300 }) => (
  <svg width={size} height={size * 1.2} viewBox="0 0 200 240" style={{ scale: flip ? "-1 1" : undefined }}>
    <circle cx={100} cy={70} r={46} fill={color} stroke={colors.ink} strokeWidth={5} />
    {cap ? <path d="M 52 52 Q 100 6 148 52 L 160 60 L 40 60 Z" fill="#1f2a44" stroke={colors.ink} strokeWidth={5} /> : null}
    <path d="M 20 240 Q 24 140 100 130 Q 176 140 180 240 Z" fill={color} stroke={colors.ink} strokeWidth={5} />
    <path d="M 128 70 L 150 78" stroke={colors.ink} strokeWidth={5} />
  </svg>
);

/** Shot 32: a phone rings; the technician walks away; the tag still hangs on a breaker that is back in. */
export const Shot32: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(32);
  const walk = interpolate(f, [18, d], [0, 1], { ...clamp, easing: Easing.in(Easing.quad) });
  const ring = f < 50 ? Math.sin(f * 1.6) * 12 : 0;
  const [tx, ty] = cell(TARGET.col, TARGET.row);
  return (
    <GridBackground>
      <AbsoluteFill style={{ opacity: 0.55, scale: "1.12", transformOrigin: `${tx}px ${ty}px` }}>
        <BreakerPanel pulled={0} tag={1} tagSwing={Math.sin(f / 8) * 4} />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 700 + walk * 1500, top: 520, filter: "drop-shadow(8px 10px 0 rgba(0,0,0,0.4))" }}>
        <Person color="#c9a36a" size={360} />
      </div>
      <div style={{ position: "absolute", left: 1500, top: 120, rotate: `${ring}deg`, fontSize: 150, opacity: interpolate(f, [0, 6, 60, 70], [0, 1, 1, 0], clamp) }}>
        <svg width={170} height={170} viewBox="0 0 100 100">
          <path d="M 20 30 Q 50 5 80 30 L 72 42 Q 50 30 28 42 Z" fill={colors.parchment} stroke={colors.ink} strokeWidth={4} />
          <rect x={22} y={44} width={56} height={40} rx={8} fill={colors.parchment} stroke={colors.ink} strokeWidth={4} />
          <circle cx={50} cy={64} r={10} fill="none" stroke={colors.ink} strokeWidth={4} />
        </svg>
      </div>
      <AbsoluteFill style={{ alignItems: "center", top: 90 }}>
        <div style={{ opacity: useEnter(local(32, "S40:called") - 4, 200, 14), height: "fit-content" }}>
          <ParchmentCard style={{ fontSize: 56, fontWeight: 700, letterSpacing: 5 }}>CALLED AWAY</ParchmentCard>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/* ------------------------------------------------------------------ shot 33: the captain */

const SKY_NIGHT = "linear-gradient(180deg, #050914 0%, #0d1a33 70%, #1d2c4a 100%)";

/** Shot 33: cockpit at night; the captain's seat; the blank overhead gauges. */
export const Shot33: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(33);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  const cam: CameraSpec = { position: mix3(p, [-1.5, 1.6, 0.6], [-1.25, 1.55, 0.45]), target: [0.6, 1.3, -0.3], fov: 60 };
  const seat = toScreen(cam, [0.05, 1.3, -0.62]);
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky={SKY_NIGHT} fog="#000000" fogRange={[50, 200]} sun={{ position: [-4, 6, 3], color: "#9fb3d1", intensity: 0.6 }}>
        <pointLight position={[0.3, 1.9, 0]} intensity={1.4} distance={4} color="#ffe2b8" />
        <Cockpit fuelGauges={0} seatsLit={0.5} />
      </Scene3D>
      <Label text="CAPT. BOB PEARSON" x={Math.max(360, seat[0] - 120)} y={230} pinX={seat[0]} pinY={seat[1]} from={local(33, "S41:pearson") - 8} fontSize={46} />
      <GaugeInset on={0} opacity={useEnter(local(33, "S41:blank") - 10, 200, 14)} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ shots 34–36: the conversation */

const Bubble: React.FC<{ text: string; x: number; y: number; w?: number; thought?: boolean; opacity: number; tail?: "left" | "right"; color?: string }> = ({
  text,
  x,
  y,
  w = 520,
  thought,
  opacity,
  tail = "left",
  color,
}) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity, scale: String(interpolate(opacity, [0, 1], [0.85, 1])) }}>
    <div
      style={{
        width: w,
        background: colors.white,
        border: `4px solid ${colors.ink}`,
        borderRadius: thought ? 80 : 30,
        padding: "26px 34px",
        boxSizing: "border-box",
        fontFamily: fonts.serif,
        fontWeight: 700,
        fontSize: 44,
        color: color ?? colors.ink,
        textAlign: "center",
        boxShadow: "8px 10px 0 rgba(0,0,0,0.35)",
        lineHeight: 1.15,
      }}
    >
      {text}
    </div>
    {thought ? (
      [0, 1].map((k) => (
        <div
          key={k}
          style={{
            position: "absolute",
            left: tail === "left" ? 80 - k * 30 : w - 110 + k * 30,
            top: "100%",
            marginTop: 10 + k * 34,
            width: 34 - k * 12,
            height: 34 - k * 12,
            borderRadius: 30,
            background: colors.white,
            border: `4px solid ${colors.ink}`,
          }}
        />
      ))
    ) : (
      <svg width={80} height={60} style={{ position: "absolute", top: "100%", marginTop: -4, left: tail === "left" ? 60 : w - 140 }}>
        <path d={tail === "left" ? "M 0 0 L 30 56 L 60 0" : "M 20 0 L 50 56 L 80 0"} fill={colors.white} stroke={colors.ink} strokeWidth={4} />
      </svg>
    )}
  </div>
);

/** Shot 34: one speech bubble, two different thought bubbles; beat: IT FLEW IN LIKE THAT → IT'S FINE. */
export const Shot34: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(34);
  const beat = shot.beats[0].at;
  const title = useEnter(0, 200, 16);
  const say = useEnter(local(34, "S42:fuel") - 8, 200, 14);
  const t1 = useEnter(local(34, "S42:walked") - 6, 200, 14);
  const t2 = useEnter(local(34, "S42:believing") - 6, 200, 14);
  const swap = interpolate(f, [beat - 4, beat + 4], [0, 1], clamp);
  return (
    <GridBackground>
      <AbsoluteFill style={{ alignItems: "center", top: 60 }}>
        <div style={{ opacity: title, height: "fit-content" }}>
          <ParchmentCard style={{ fontSize: 46, fontWeight: 700, letterSpacing: 3 }}>WHAT WAS SAID ≠ WHAT WAS HEARD</ParchmentCard>
        </div>
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 300, top: 470 }}>
        <Person cap color="#9fb3d1" size={280} />
        <div style={{ fontFamily: fonts.mono, color: colors.parchment, fontSize: 28, textAlign: "center", marginTop: 8 }}>PREVIOUS CAPTAIN</div>
      </div>
      <div style={{ position: "absolute", left: 1340, top: 470 }}>
        <Person cap flip color="#c9a36a" size={280} />
        <div style={{ fontFamily: fonts.mono, color: colors.parchment, fontSize: 28, textAlign: "center", marginTop: 8 }}>CAPT. PEARSON</div>
      </div>
      <Bubble text="“…a fuel gauge problem…”" x={900} y={430} w={600} opacity={say} tail="left" />
      <Bubble text="Gauges worked: breaker pulled" x={440} y={260} w={460} thought opacity={t1 * (1 - swap * 0.35)} tail="left" />
      {swap < 1 ? <Bubble text="It flew in with blank gauges" x={1480} y={260} w={460} thought opacity={t2 * (1 - swap)} tail="right" /> : null}
      {swap > 0 ? <Bubble text="It flew in like that → it's fine" x={1480} y={260} w={460} thought opacity={swap} tail="right" color={colors.red} /> : null}
    </GridBackground>
  );
};

/** Shot 35: two silhouettes, one bubble, two different pictures. */
export const Shot35: React.FC = () => {
  const a = useEnter(0, 200, 14);
  const pics = useEnter(local(35, "S44:two") - 6, 200, 16);
  const text = useEnter(local(35, "S44:understandings") - 10, 200, 16);
  return (
    <GridBackground>
      <div style={{ position: "absolute", left: 640, top: 520, opacity: a }}>
        <Person cap color="#9fb3d1" size={220} />
      </div>
      <div style={{ position: "absolute", left: 1060, top: 520, opacity: a }}>
        <Person cap flip color="#c9a36a" size={220} />
      </div>
      <Bubble text="ONE CONVERSATION" x={960} y={420} w={520} opacity={a} />
      {[
        [300, 1, "GAUGES WORKING"],
        [1620, 0, "GAUGES BLANK"],
      ].map(([x, on, cap]) => (
        <div
          key={cap as string}
          style={{ position: "absolute", left: x as number, top: 560, translate: "-50% -50%", opacity: pics, textAlign: "center", fontFamily: fonts.mono, color: colors.parchment, fontSize: 30 }}
        >
          <div style={{ filter: "drop-shadow(8px 10px 0 rgba(0,0,0,0.4))" }}>
            <OverheadGauges on={on as number} width={440} />
          </div>
          <div style={{ marginTop: 14 }}>{cap as string}</div>
        </div>
      ))}
      <AbsoluteFill style={{ alignItems: "center", top: 860 }}>
        <div style={{ opacity: text, height: "fit-content" }}>
          <ParchmentCard style={{ fontSize: 46, fontWeight: 700, letterSpacing: 3 }}>1 CONVERSATION · 2 UNDERSTANDINGS</ParchmentCard>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Shot 36: NOBODY LIED. / NOBODY CHECKED. (lands with a thud) */
export const Shot36: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(36);
  const beat = shot.beats[0].at;
  const a = useEnter(0, 200, 12);
  const land = interpolate(f, [beat - 2, beat + 6], [0, 1], { ...clamp, easing: Easing.in(Easing.cubic) });
  const shake = f >= beat + 6 && f < beat + 16 ? Math.sin((f - beat) * 3) * (beat + 16 - f) * 1.2 : 0;
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", gap: 50, paddingBottom: 120, translate: `0px ${shake}px` }}>
        <div style={{ opacity: a }}>
          <ParchmentCard style={{ fontSize: 96, fontWeight: 700, letterSpacing: 8 }}>NOBODY LIED.</ParchmentCard>
        </div>
        <div style={{ opacity: land, scale: String(interpolate(land, [0, 1], [2.4, 1])) }}>
          <ParchmentCard style={{ fontSize: 96, fontWeight: 700, letterSpacing: 8, color: colors.red }}>NOBODY CHECKED.</ParchmentCard>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};
