import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { shotByNumber } from "../data";
import { CanadaMap } from "../map";
import { Cockpit } from "../three/Cockpit";
import { Jet767 } from "../three/Jet767";
import { SKY_CRUISE } from "../three/Sky";
import { toonGradient } from "../three/toon";
import { CameraSpec, Scene3D, toScreen } from "../three/World";
import { colors, fonts } from "../theme";
import { GridBackground, Label, ParchmentCard, useEnter } from "../ui";
import { ChapterCard, clamp, lerp, local, mix3, PlaneIcon, Unit } from "./common";

const ease = Easing.inOut(Easing.cubic);
const flip = (f: number, at: number, len = 14) => interpolate(f, [at, at + len], [0, 1], { ...clamp, easing: ease });

/** A card that flips over (scaleY) from `a` to `b` at frame `at`. */
const FlipCard: React.FC<{ at: number; a: React.ReactNode; b: React.ReactNode }> = ({ at, a, b }) => {
  const f = useCurrentFrame();
  const p = flip(f, at);
  const sy = Math.abs(Math.cos(p * Math.PI));
  return <div style={{ scale: `1 ${Math.max(0.02, sy)}` }}>{p < 0.5 ? a : b}</div>;
};

/** Shot 10: chapter card, then the map of Canada; a ruler flips from inches to centimeters. */
export const Shot10: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(10);
  const zoom = lerp(f, 0, d, 1, 1.06, Easing.linear);
  const title = useEnter(30, 200, 20);
  const rulerAt = local(10, "S12:metric") - 4;
  const ruler = useEnter(34, 200, 20);
  const p = flip(f, rulerAt);
  const ticks = p < 0.5 ? 12 : 30;
  return (
    <GridBackground>
      <CanadaMap extent={{ west: -136, east: -55, south: 41, north: 76, pad: 30 }} zoom={zoom} />
      <AbsoluteFill style={{ alignItems: "center", top: 90 }}>
        <div style={{ opacity: title, height: "fit-content" }}>
          <ParchmentCard style={{ fontSize: 64, fontWeight: 700, letterSpacing: 6 }}>1970s · CANADA GOES METRIC</ParchmentCard>
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ alignItems: "center", top: 700 }}>
        <div style={{ opacity: ruler, scale: `1 ${Math.max(0.03, Math.abs(Math.cos(p * Math.PI)))}`, height: "fit-content" }}>
          <svg width={1100} height={150} viewBox="0 0 1100 150">
            <rect x={2} y={2} width={1096} height={146} rx={8} fill={p < 0.5 ? "#e9c37a" : "#bfe3dd"} stroke={colors.ink} strokeWidth={4} />
            {Array.from({ length: ticks + 1 }, (_, i) => {
              const x = 40 + (i * 1020) / ticks;
              return <line key={i} x1={x} y1={2} x2={x} y2={i % 2 ? 40 : 70} stroke={colors.ink} strokeWidth={3} />;
            })}
            <text x={550} y={125} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={44} fill={p < 0.5 ? colors.lb : colors.kg}>
              {p < 0.5 ? "INCHES" : "CENTIMETERS"}
            </text>
          </svg>
        </div>
      </AbsoluteFill>
      <ChapterCard number={1} title="A NEW JET, A NEW UNIT" outAt={24} />
    </GridBackground>
  );
};

/** Canadian-style road sign: white board, black text. */
const SpeedSign: React.FC<{ value: string; unit: string; color: string }> = ({ value, unit, color }) => (
  <div
    style={{
      width: 380,
      height: 470,
      background: "#f6f4ee",
      border: `10px solid ${colors.ink}`,
      borderRadius: 26,
      display: "flex",
      flexDirection: "column",
      alignItems: "center",
      justifyContent: "center",
      fontFamily: fonts.sans,
      color: colors.ink,
      boxShadow: "10px 14px 0 rgba(0,0,0,0.35)",
    }}
  >
    <div style={{ fontSize: 44, fontWeight: 700, letterSpacing: 2 }}>SPEED LIMIT</div>
    <div style={{ fontSize: 190, fontWeight: 700, lineHeight: 1 }}>{value}</div>
    <div style={{ fontSize: 60, fontWeight: 700, color }}>{unit}</div>
  </div>
);

/** Gas pump display. */
const PumpDisplay: React.FC<{ value: string; unit: string; color: string }> = ({ value, unit, color }) => (
  <div
    style={{
      width: 640,
      background: "#c9cdd2",
      border: `6px solid ${colors.ink}`,
      borderRadius: 20,
      padding: 30,
      boxShadow: "10px 14px 0 rgba(0,0,0,0.35)",
      fontFamily: fonts.mono,
    }}
  >
    <div style={{ fontFamily: fonts.sans, fontWeight: 700, fontSize: 38, color: colors.ink, marginBottom: 14 }}>REGULAR</div>
    <div style={{ background: "#101418", borderRadius: 8, padding: "16px 26px", display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
      <span style={{ color: "#ffb347", fontSize: 110, fontWeight: 600 }}>{value}</span>
      <span style={{ color, fontSize: 52, fontWeight: 600 }}>{unit}</span>
    </div>
  </div>
);

/** Shot 11: the road sign flips from mph to km/h; beat: a gas pump flips from gallons to liters. */
export const Shot11: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(11);
  const beat = shot.beats[0].at;
  const signFlip = local(11, "S13:kilometers") - 6;
  const pumpFlip = local(11, "S14:liters") - 6;
  const a = useEnter(0, 200, 16);
  const showPump = f >= beat;
  const caption = (t: string) => (
    <ParchmentCard style={{ fontSize: 52, fontWeight: 700, letterSpacing: 4 }}>{t}</ParchmentCard>
  );
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", gap: 40, paddingBottom: 100 }}>
        {!showPump ? (
          <>
            <div style={{ opacity: a, translate: `0px ${interpolate(a, [0, 1], [40, 0])}px` }}>
              <FlipCard
                at={signFlip}
                a={<SpeedSign value="60" unit="mph" color={colors.lb} />}
                b={<SpeedSign value="100" unit="km/h" color={colors.kg} />}
              />
            </div>
            {caption("MILES → KILOMETERS")}
          </>
        ) : (
          <>
            <FlipCard
              at={pumpFlip}
              a={<PumpDisplay value="12.0" unit="GAL" color={colors.lb} />}
              b={<PumpDisplay value="45.4" unit="L" color={colors.kg} />}
            />
            {caption("GALLONS → LITERS")}
          </>
        )}
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Shot 12: a fleet of airliners; only some turn teal (metric), the rest stay orange. */
export const Shot12: React.FC = () => {
  const f = useCurrentFrame();
  const n = 18;
  const metric = new Set([2, 9, 13]); // the few that switch
  const s1 = local(12, "S15:slowly");
  const s2 = local(12, "S15:unevenly");
  const text = useEnter(s1 - 4, 200, 18);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 140 }}>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(6, 180px)", gap: 36 }}>
          {Array.from({ length: n }, (_, i) => {
            const at = metric.has(i) ? (i === 2 ? s1 + 4 : i === 9 ? s2 : s2 + 28) : 1e9;
            const p = interpolate(f, [at, at + 12], [0, 1], clamp);
            const appear = interpolate(f, [i * 1.5, i * 1.5 + 12], [0, 1], clamp);
            const c = p > 0.5 ? colors.kg : colors.lb;
            return (
              <div key={i} style={{ opacity: appear, display: "flex", flexDirection: "column", alignItems: "center", scale: String(1 + 0.15 * Math.sin(p * Math.PI)) }}>
                <PlaneIcon size={150} color={c} rotate={90} />
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ alignItems: "center", top: 760 }}>
        <div style={{ opacity: text, height: "fit-content", display: "flex", gap: 30, alignItems: "center" }}>
          <ParchmentCard style={{ fontSize: 52, fontWeight: 700, letterSpacing: 4 }}>SLOWLY. UNEVENLY.</ParchmentCard>
          <Unit u="kg" size={44} />
          <Unit u="lb" size={44} />
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Low-poly maintenance hangar around the origin. */
const Hangar: React.FC = () => {
  const toon = toonGradient();
  return (
    <group>
      <mesh position={[0, -0.05, 0]}>
        <boxGeometry args={[140, 0.1, 110]} />
        <meshToonMaterial color="#5c6066" gradientMap={toon} />
      </mesh>
      {/* Floor markings */}
      {[-1, 1].map((s) => (
        <mesh key={s} position={[0, 0.01, s * 18]}>
          <boxGeometry args={[110, 0.02, 0.5]} />
          <meshBasicMaterial color="#d8b23a" />
        </mesh>
      ))}
      {/* Back and side walls */}
      <mesh position={[-45, 18, 0]}>
        <boxGeometry args={[1, 36, 110]} />
        <meshToonMaterial color="#3d4450" gradientMap={toon} />
      </mesh>
      {[-1, 1].map((s) => (
        <mesh key={s} position={[0, 18, s * 55]}>
          <boxGeometry args={[140, 36, 1]} />
          <meshToonMaterial color="#353b46" gradientMap={toon} />
        </mesh>
      ))}
      {/* Roof trusses and work lights */}
      {Array.from({ length: 7 }, (_, i) => (
        <group key={i} position={[-40 + i * 14, 30, 0]}>
          <mesh>
            <boxGeometry args={[0.8, 1.2, 110]} />
            <meshToonMaterial color="#262b33" gradientMap={toon} />
          </mesh>
          {[-30, -10, 10, 30].map((z) => (
            <mesh key={z} position={[0, -1, z]}>
              <boxGeometry args={[2.4, 0.4, 1.2]} />
              <meshBasicMaterial color="#fff3d1" />
            </mesh>
          ))}
        </group>
      ))}
      {/* Work stands */}
      {[
        [8, -9],
        [-10, 9],
      ].map(([x, z], i) => (
        <group key={i} position={[x, 0, z]}>
          <mesh position={[0, 2.5, 0]}>
            <boxGeometry args={[4, 0.3, 2]} />
            <meshToonMaterial color="#d8b23a" gradientMap={toon} />
          </mesh>
          {[-1.8, 1.8].map((dx) => (
            <mesh key={dx} position={[dx, 1.25, 0]}>
              <boxGeometry args={[0.2, 2.5, 0.2]} />
              <meshToonMaterial color="#8a7424" gradientMap={toon} />
            </mesh>
          ))}
        </group>
      ))}
    </group>
  );
};

const HANGAR_SKY = "linear-gradient(180deg, #11151c 0%, #1d232d 100%)";
const JET_Y = 5.0; // gear down: wheels on the floor

/** Shot 13: the new 767 in a hangar under work lights; slow push-in; label on "metric". */
export const Shot13: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(13);
  const p = lerp(f, 0, d, 0, 1, Easing.out(Easing.quad));
  const cam: CameraSpec = { position: mix3(p, [52, 9, 42], [38, 7, 30]), target: [2, 5, 0], fov: 40 };
  const tail = toScreen(cam, [-20, JET_Y + 8, 0]);
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky={HANGAR_SKY} fog="#1a1f27" fogRange={[60, 160]} sun={{ position: [20, 40, 20], color: "#fff1d6", intensity: 2.2 }}>
        <pointLight position={[0, 24, 0]} intensity={600} distance={80} color="#fff1d6" />
        <Hangar />
        <group position={[0, JET_Y, 0]}>
          <Jet767 gear={1} lit={0.3} />
        </group>
      </Scene3D>
      <Label
        text="BOEING 767-200"
        sub="AIR CANADA'S FIRST METRIC JET"
        x={Math.min(1500, tail[0] + 300)}
        y={230}
        pinX={tail[0]}
        pinY={tail[1]}
        from={local(13, "S16:metric") - 10}
        fontSize={46}
      />
    </AbsoluteFill>
  );
};

/** Shot 14: FUEL IN KILOGRAMS (teal). */
export const Shot14: React.FC = () => {
  const a = useEnter(0, 200, 16);
  const b = useEnter(local(14, "S17:kilograms") - 4, 12, 18);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", gap: 30, paddingBottom: 80 }}>
        <div style={{ opacity: a, fontFamily: fonts.serif, fontWeight: 700, fontSize: 80, color: colors.parchment, letterSpacing: 8 }}>
          767 FUEL IN
        </div>
        <div style={{ opacity: b, scale: String(interpolate(b, [0, 1], [1.4, 1])) }}>
          <Unit u="KILOGRAMS" size={120} />
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Simple 2D fuel truck. */
const FuelTruck: React.FC<{ color: string }> = ({ color }) => (
  <svg width={300} height={160} viewBox="0 0 300 160">
    <rect x={10} y={40} width={190} height={80} rx={30} fill="#e9e5da" stroke={colors.ink} strokeWidth={5} />
    <rect x={200} y={60} width={80} height={60} rx={8} fill={color} stroke={colors.ink} strokeWidth={5} />
    <rect x={225} y={70} width={35} height={22} fill="#9fc3dd" stroke={colors.ink} strokeWidth={3} />
    {[60, 160, 245].map((x) => (
      <circle key={x} cx={x} cy={128} r={20} fill="#222" stroke={colors.ink} strokeWidth={4} />
    ))}
    <text x={105} y={92} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={30} fill={colors.ink}>
      FUEL
    </text>
  </svg>
);

/** Simple 2D person in a work vest. */
const Worker: React.FC<{ color: string }> = ({ color }) => (
  <svg width={90} height={170} viewBox="0 0 90 170">
    <circle cx={45} cy={28} r={20} fill="#e2c3a0" stroke={colors.ink} strokeWidth={4} />
    <path d="M 15 160 L 18 70 Q 45 52 72 70 L 75 160 Z" fill={color} stroke={colors.ink} strokeWidth={4} />
  </svg>
);

/** Shot 15: the 767 in kilograms; everyone and everything else in pounds. */
export const Shot15: React.FC = () => {
  const f = useCurrentFrame();
  const left = useEnter(0, 200, 16);
  const items = [0, 14, 28, 42, 56].map((d) => useEnter(local(15, "S18:rest") + d - 6, 200, 16));
  const banner = useEnter(local(15, "S18:pounds") - 6, 12, 18);
  void f;
  return (
    <GridBackground>
      <AbsoluteFill style={{ flexDirection: "row" }}>
        <div style={{ flex: 0.38, display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center", gap: 26, opacity: left, borderRight: `3px dashed ${colors.parchmentDark}` }}>
          <PlaneIcon size={280} color={colors.kg} rotate={90} />
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 48, color: colors.parchment, letterSpacing: 4 }}>THE NEW 767</div>
          <Unit u="kg" size={56} />
        </div>
        <div style={{ flex: 0.62, display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center", gap: 40, paddingBottom: 60 }}>
          <div style={{ display: "flex", gap: 40 }}>
            {[0, 1].map((i) => (
              <div key={i} style={{ opacity: items[i] }}>
                <PlaneIcon size={200} color={colors.lb} rotate={90} />
              </div>
            ))}
          </div>
          <div style={{ display: "flex", gap: 40, alignItems: "flex-end" }}>
            <div style={{ opacity: items[2] }}>
              <FuelTruck color={colors.lb} />
            </div>
            <div style={{ opacity: items[3] }}>
              <Worker color={colors.lb} />
            </div>
            <div style={{ opacity: items[4] }}>
              <Worker color={colors.lb} />
            </div>
          </div>
          <div style={{ opacity: banner, scale: String(interpolate(banner, [0, 1], [1.3, 1])), display: "flex", gap: 24, alignItems: "center" }}>
            <ParchmentCard style={{ fontSize: 50, fontWeight: 700, letterSpacing: 4 }}>EVERYONE ELSE:</ParchmentCard>
            <Unit u="POUNDS" size={60} />
          </div>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Cockpit scene with the cruise sky outside. */
const CockpitScene: React.FC<{ camera: CameraSpec; children?: React.ReactNode; dim?: number }> = ({ camera, children, dim = 0 }) => (
  <Scene3D
    camera={camera}
    sky={SKY_CRUISE}
    fog="#000000"
    fogRange={[50, 200]}
    sun={{ position: [6, 8, -4], color: "#ffd9b0", intensity: 1.6 - dim }}
  >
    <pointLight position={[0.3, 1.9, 0]} intensity={2.5 - dim * 2} distance={4} color="#ffe2b8" />
    {children}
  </Scene3D>
);

/** Shot 16: the 767 cockpit, wide, glowing screens; slow drift. */
export const Shot16: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(16);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  return (
    <AbsoluteFill>
      <CockpitScene camera={{ position: mix3(p, [-1.1, 1.6, -0.15], [-0.85, 1.55, 0.15]), target: [1.3, 1.0, 0], fov: 68 }}>
        <Cockpit />
      </CockpitScene>
    </AbsoluteFill>
  );
};

/** Shot 17: two seats lit; a ghost outline where the third crew member would sit. */
export const Shot17: React.FC = () => {
  const f = useCurrentFrame();
  const lit = lerp(f, 0, 20, 0, 1);
  const ghost = lerp(f, 18, 40, 0, 1);
  const cam: CameraSpec = { position: [-1.6, 1.8, -1.0], target: [0.0, 0.7, 0.25], fov: 66 };
  const g = toScreen(cam, [-0.9, 1.3, 0.75]);
  return (
    <AbsoluteFill>
      <CockpitScene camera={cam}>
        <Cockpit seatsLit={lit} ghostSeat={ghost} />
      </CockpitScene>
      <AbsoluteFill style={{ alignItems: "center", top: 90 }}>
        <div style={{ opacity: useEnter(6, 200, 18), height: "fit-content" }}>
          <ParchmentCard style={{ fontSize: 52, fontWeight: 700, letterSpacing: 4 }}>TWO-PERSON COCKPIT</ParchmentCard>
        </div>
      </AbsoluteFill>
      <div
        style={{
          position: "absolute",
          left: g[0],
          top: g[1],
          translate: "-50% -50%",
          opacity: ghost,
          fontFamily: fonts.serif,
          fontWeight: 700,
          fontSize: 110,
          color: "#b8c4d6",
        }}
      >
        ?
      </div>
    </AbsoluteFill>
  );
};

/** Shot 18: an older three-person cockpit; the flight engineer's panel, fuel dials highlighted. */
export const Shot18: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(18);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  const hl = interpolate(f, [local(18, "S21:fuel") - 6, local(18, "S21:fuel") + 6], [0, 1], clamp);
  const cam: CameraSpec = { position: mix3(p, [-0.3, 1.5, -0.05], [-0.45, 1.42, 0.15]), target: [-0.9, 1.02, 1.18], fov: 52 };
  const panel = toScreen(cam, [-0.9, 0.81, 1.13]);
  return (
    <AbsoluteFill style={{ filter: "sepia(0.25)" }}>
      <CockpitScene camera={cam}>
        <Cockpit classic engineerHighlight={hl} seatsLit={0.6} />
      </CockpitScene>
      <Label
        text="FLIGHT ENGINEER"
        sub="OWNED THE FUEL FIGURES"
        x={Math.min(1480, Math.max(420, panel[0]))}
        y={200}
        pinX={panel[0]}
        pinY={panel[1]}
        from={local(18, "S21:engineer") - 10}
        fontSize={46}
      />
      <div style={{ position: "absolute", left: 80, top: 80, fontFamily: fonts.mono, fontSize: 30, color: colors.parchment, background: "rgba(0,0,0,0.6)", padding: "8px 18px" }}>
        OLDER JETS · 3 CREW
      </div>
    </AbsoluteFill>
  );
};

/** Shot 19: back in the 767: the fuel page on a screen, and a chip icon: THE COMPUTER. */
export const Shot19: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(19);
  const p = lerp(f, 0, d, 0, 1, Easing.out(Easing.quad));
  const cam: CameraSpec = { position: mix3(p, [0.2, 1.3, 0.05], [0.55, 1.15, 0.12]), target: [1.3, 0.92, 0.17], fov: 45 };
  const scr = toScreen(cam, [1.3, 0.95, 0.17]);
  return (
    <AbsoluteFill>
      <CockpitScene camera={cam}>
        <Cockpit fuelPage />
      </CockpitScene>
      <Label text="THE COMPUTER" sub="WORKS OUT THE FUEL" x={Math.min(1500, scr[0] + 420)} y={230} pinX={scr[0]} pinY={scr[1]} from={local(19, "S22:computer") - 10} fontSize={46} />
    </AbsoluteFill>
  );
};

/** Org-chart box. */
const Box: React.FC<{ text: string; x: number; y: number; from: number; dashed?: boolean; color?: string }> = ({ text, x, y, from, dashed, color }) => {
  const p = useEnter(from, 200, 16);
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        translate: "-50% -50%",
        opacity: p,
        background: colors.parchment,
        border: `3px ${dashed ? "dashed" : "solid"} ${color ?? colors.ink}`,
        color: color ?? colors.ink,
        fontFamily: fonts.mono,
        fontWeight: 600,
        fontSize: 34,
        padding: "14px 26px",
        whiteSpace: "nowrap",
        boxShadow: "6px 8px 0 rgba(0,0,0,0.35)",
      }}
    >
      {text}
    </div>
  );
};

/** Shot 20: org chart; FUEL CALCULATION has no line to anyone. WHOSE JOB? */
export const Shot20: React.FC = () => {
  const f = useCurrentFrame();
  const q = useEnter(local(20, "S23:whose") - 4, 10, 18);
  const lines = interpolate(f, [10, 30], [0, 1], clamp);
  const fuelAt = local(20, "S23:computer") - 4;
  const wobble = f > fuelAt + 20 ? Math.sin(f / 5) * 2 : 0;
  const nodes: [string, number, number][] = [
    ["CAPTAIN", 560, 300],
    ["FIRST OFFICER", 960, 300],
    ["COMPUTER", 1360, 300],
  ];
  return (
    <GridBackground>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {nodes.map(([t, x, y]) => (
          <line key={t} x1={960} y1={170} x2={x} y2={y - 40} stroke={colors.parchment} strokeWidth={4} opacity={lines} />
        ))}
      </svg>
      <Box text="FLIGHT 143" x={960} y={150} from={0} />
      {nodes.map(([t, x, y], i) => (
        <Box key={t} text={t} x={x} y={y} from={6 + i * 4} />
      ))}
      <div style={{ position: "absolute", left: 960, top: 620, translate: "-50% -50%", rotate: `${wobble}deg` }}>
        <Box text="FUEL CALCULATION" x={0} y={0} from={fuelAt} dashed color={colors.redBright} />
      </div>
      <div
        style={{
          position: "absolute",
          left: 960,
          top: 790,
          translate: "-50% -50%",
          opacity: q,
          scale: String(interpolate(q, [0, 1], [1.5, 1])),
          fontFamily: fonts.serif,
          fontWeight: 700,
          fontSize: 90,
          color: colors.parchment,
          letterSpacing: 6,
        }}
      >
        WHOSE JOB?
      </div>
    </GridBackground>
  );
};

/** Simple chair silhouette. */
const Chair: React.FC<{ flip?: boolean }> = ({ flip }) => (
  <svg width={240} height={300} viewBox="0 0 240 300" style={{ scale: flip ? "-1 1" : undefined }}>
    <path d="M 40 20 L 70 20 L 70 170 L 200 170 L 200 200 L 70 200 L 70 290 L 50 290 L 50 200 L 40 200 Z" fill="#8a6a4a" stroke={colors.ink} strokeWidth={6} strokeLinejoin="round" />
    <rect x={180} y={200} width={20} height={90} fill="#8a6a4a" stroke={colors.ink} strokeWidth={6} />
  </svg>
);

/** Shot 21: NEW AIRCRAFT · NEW UNIT · NO OWNER; the third card falls and lands between two chairs. */
export const Shot21: React.FC = () => {
  const f = useCurrentFrame();
  const c1 = useEnter(local(21, "S24:aircraft") - 4, 14, 20);
  const c2 = useEnter(local(21, "S24:unit") - 4, 14, 20);
  const c3 = useEnter(local(21, "S24:responsibility") - 4, 14, 20);
  const fallAt = local(21, "S24:fell") - 4;
  const fall = interpolate(f, [fallAt, fallAt + 24], [0, 1], { ...clamp, easing: Easing.in(Easing.quad) });
  const chairs = useEnter(local(21, "S24:quietly") - 10, 200, 18);
  const card = (t: string, p: number, x: number, color?: string) => (
    <div
      key={t}
      style={{ position: "absolute", left: x, top: 260, translate: `-50% ${interpolate(p, [0, 1], [-140, -50])}%`, opacity: p }}
    >
      <ParchmentCard style={{ fontSize: 58, fontWeight: 700, letterSpacing: 4, whiteSpace: "nowrap", color }}>{t}</ParchmentCard>
    </div>
  );
  const fx = lerp(fall, 0, 1, 1540, 960, Easing.linear);
  const fy = lerp(fall, 0, 1, 260, 790, Easing.linear);
  return (
    <GridBackground>
      {card("NEW AIRCRAFT", c1, 380)}
      {card("NEW UNIT", c2, 960)}
      <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, opacity: chairs }}>
        <div style={{ position: "absolute", left: 960 - 200 - 240, top: 600 }}>
          <Chair />
        </div>
        <div style={{ position: "absolute", left: 960 + 200, top: 600 }}>
          <Chair flip />
        </div>
      </div>
      <div
        style={{
          position: "absolute",
          left: fx,
          top: fy,
          translate: `-50% ${interpolate(c3, [0, 1], [-140, -50])}%`,
          opacity: c3,
          rotate: `${fall * -14}deg`,
        }}
      >
        <ParchmentCard style={{ fontSize: 58, fontWeight: 700, letterSpacing: 4, whiteSpace: "nowrap", color: colors.red }}>NO OWNER</ParchmentCard>
      </div>
    </GridBackground>
  );
};
