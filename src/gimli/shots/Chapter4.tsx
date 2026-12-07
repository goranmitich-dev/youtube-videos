import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { shotByNumber } from "../data";
import { CanadaMap, PLACES, useCanadaMap } from "../map";
import { Jet767 } from "../three/Jet767";
import { toonGradient } from "../three/toon";
import { CameraSpec, Scene3D } from "../three/World";
import { colors, fonts } from "../theme";
import { DateBox, GridBackground, Label, ParchmentCard, useEnter } from "../ui";
import { Apron } from "./Chapter3";
import { ChapterCard, clamp, lerp, local, PlaneIcon } from "./common";

const ease = Easing.inOut(Easing.cubic);
const GREEN = "#3fae5a";
type P = [number, number];

/** Fade-and-rise for a block entering at `from`. */
const rise = (p: number): React.CSSProperties => ({ opacity: p, translate: `0px ${interpolate(p, [0, 1], [24, 0])}px` });

/** Top-center parchment caption card. */
const TopCard: React.FC<{ text: React.ReactNode; p: number; size?: number; color?: string; top?: number }> = ({ text, p, size = 54, color, top = 80 }) => (
  <AbsoluteFill style={{ alignItems: "center", top }}>
    <div style={{ ...rise(p), height: "fit-content" }}>
      <ParchmentCard style={{ fontSize: size, fontWeight: 700, letterSpacing: 4, color }}>{text}</ParchmentCard>
    </div>
  </AbsoluteFill>
);

/** Hand-drawn check mark that draws on with p (0..1). */
const Check: React.FC<{ p: number; size?: number; color?: string }> = ({ p, size = 70, color = GREEN }) => (
  <svg width={size} height={size} viewBox="0 0 100 100" style={{ overflow: "visible" }}>
    <path d="M 12 54 L 40 80 L 90 18" fill="none" stroke={color} strokeWidth={16} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={130} strokeDashoffset={130 * (1 - p)} />
  </svg>
);

/** A unit tag in its color: kg teal, lb orange, L ink; `wrong` 0..1 turns it red. */
const U: React.FC<{ u: string; wrong?: number; size?: number }> = ({ u, wrong = 0, size }) => {
  const base = /kg|KILOGRAM/.test(u) ? colors.kg : /lb|POUND/.test(u) ? colors.lb : colors.ink;
  const c = wrong > 0.5 ? colors.redBright : base;
  return <span style={{ color: c, fontWeight: 700, fontSize: size, textDecoration: wrong > 0.5 ? "line-through" : undefined, textDecorationThickness: 5 }}>{u}</span>;
};

/* ------------------------------------------------------------------ the worked sum */

type SumState = {
  lines: number[]; // reveal 0..1 for lines 0..3
  checks?: number; // 0..1 draws a check on each line
  wrong?: number; // units turn red
  ellipse?: number; // red ellipse around every 1.77 (0..1), pulses when > 1
  kgWobble?: number; // wobble of the assumed "kg?" on line 1
  scale?: number;
  title?: string;
  titleP?: number;
};

/** Writes a string on character by character with p (0..1). */
const typed = (s: string, p: number) => s.slice(0, Math.round(s.length * Math.max(0, Math.min(1, p))));

export const SumCard: React.FC<SumState> = ({ lines, checks = 0, wrong = 0, ellipse = 0, kgWobble = 0, scale = 1, title, titleP = 1 }) => {
  const f = useCurrentFrame();
  const pulse = ellipse > 1 ? 1 + 0.08 * Math.sin(f / 3) : 1;
  const E: React.FC<{ children: React.ReactNode }> = ({ children }) => (
    <span style={{ position: "relative", display: "inline-block" }}>
      {children}
      {ellipse > 0 ? (
        <svg width={200} height={110} viewBox="0 0 200 110" style={{ position: "absolute", left: "50%", top: "50%", translate: "-50% -50%", scale: String(pulse), overflow: "visible" }}>
          <ellipse cx={100} cy={55} rx={92} ry={46} fill="none" stroke={colors.redBright} strokeWidth={7} strokeDasharray={460} strokeDashoffset={460 * (1 - Math.min(1, ellipse))} />
        </svg>
      ) : null}
    </span>
  );
  const row = (i: number, body: React.ReactNode) => (
    <div key={i} style={{ display: "flex", alignItems: "center", gap: 24, minHeight: 92, opacity: Math.min(1, lines[i] * 3) }}>
      <div style={{ flex: 1 }}>{body}</div>
      <div style={{ width: 80 }}>{checks > 0 && lines[i] > 0.99 ? <Check p={interpolate(checks, [i * 0.15, i * 0.15 + 0.4], [0, 1], clamp)} /> : null}</div>
    </div>
  );
  const kgTag = (
    <span style={{ display: "inline-block", rotate: `${kgWobble * Math.sin(f / 2.5) * 8}deg` }}>
      <U u={kgWobble > 0 ? "kg?" : "kg"} wrong={wrong} />
    </span>
  );
  const l1 = typed("7,682 L × 1.77 = 13,600", lines[1]);
  return (
    <div style={{ scale: String(scale) }}>
      {title ? (
        <div style={{ textAlign: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 52, letterSpacing: 5, color: colors.parchment, marginBottom: 22, opacity: titleP }}>{title}</div>
      ) : null}
      <div
        style={{
          width: 1180,
          background: "#f4efe2",
          backgroundImage: "repeating-linear-gradient(180deg, transparent 0 91px, rgba(80,110,160,0.25) 91px 93px)",
          border: `4px solid ${colors.ink}`,
          boxShadow: "12px 14px 0 rgba(0,0,0,0.4)",
          padding: "26px 48px",
          fontFamily: fonts.mono,
          fontWeight: 600,
          fontSize: 58,
          color: colors.ink,
        }}
      >
        {row(0, (
          <span>
            7,682 <U u="L" /> <span style={{ fontSize: 34, opacity: 0.6 }}>IN THE TANKS</span>
          </span>
        ))}
        {row(1, (
          <span>
            {l1.includes("1.77") ? (
              <>
                {l1.split("1.77")[0]}
                <E>1.77</E>
                {l1.split("1.77")[1]}
              </>
            ) : (
              l1
            )}
            {lines[1] > 0.99 ? <> {kgTag}</> : null}
          </span>
        ))}
        {row(2, (
          <span>
            {typed("22,300 − 13,600 = 8,700", lines[2])} {lines[2] > 0.99 ? <U u="kg" wrong={wrong} /> : null}
          </span>
        ))}
        {row(3, (
          <span>
            {lines[3] > 0 ? (
              <>
                {typed("8,700 ÷ ", Math.min(1, lines[3] * 2))}
                {lines[3] > 0.5 ? <E>1.77</E> : null}
                {typed(" = 4,900 L", (lines[3] - 0.5) * 2)}
              </>
            ) : null}{" "}
            {lines[3] > 0.99 ? <span style={{ fontSize: 34, opacity: 0.6 }}>TO ADD</span> : null}
          </span>
        ))}
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------ shot 37: night apron */

const SKY_NIGHT = "linear-gradient(180deg, #03060f 0%, #0b1730 65%, #1b2a48 100%)";
const JET_Y = 5.0;

const FuelTruck3D: React.FC<{ position: [number, number, number]; rotation?: number }> = ({ position, rotation = 0 }) => {
  const toon = toonGradient();
  return (
    <group position={position} rotation={[0, rotation, 0]}>
      <mesh position={[0, 1.9, 0]}>
        <cylinderGeometry args={[1.4, 1.4, 7, 16]} />
        <meshToonMaterial color="#e9e5da" gradientMap={toon} />
      </mesh>
      <mesh position={[0, 1.9, 0]} rotation={[0, 0, Math.PI / 2]}>
        <cylinderGeometry args={[1.4, 1.4, 7, 16]} />
        <meshToonMaterial color="#e9e5da" gradientMap={toon} />
      </mesh>
      <mesh position={[4.6, 1.6, 0]}>
        <boxGeometry args={[2.4, 2.6, 2.6]} />
        <meshToonMaterial color={colors.lb} gradientMap={toon} />
      </mesh>
      {[-2.5, 1.5, 4.6].map((x) =>
        [-1.2, 1.2].map((z) => (
          <mesh key={`${x}${z}`} position={[x, 0.55, z]} rotation={[Math.PI / 2, 0, 0]}>
            <cylinderGeometry args={[0.55, 0.55, 0.4, 12]} />
            <meshToonMaterial color="#1a1a1a" gradientMap={toon} />
          </mesh>
        )),
      )}
    </group>
  );
};

const Floodlight: React.FC<{ position: [number, number, number] }> = ({ position }) => {
  const toon = toonGradient();
  return (
    <group position={position}>
      <mesh position={[0, 11, 0]}>
        <cylinderGeometry args={[0.25, 0.35, 22, 8]} />
        <meshToonMaterial color="#555b63" gradientMap={toon} />
      </mesh>
      <mesh position={[0, 22.2, 0]}>
        <boxGeometry args={[3, 1.2, 1.2]} />
        <meshBasicMaterial color="#fff3cf" />
      </mesh>
      <pointLight position={[0, 21, 0]} intensity={900} distance={90} color="#ffe9bf" />
    </group>
  );
};

/** A ground crew member with a flashlight beam. */
const Crew: React.FC<{ position: [number, number, number]; beam: number }> = ({ position, beam }) => {
  const toon = toonGradient();
  return (
    <group position={position}>
      <mesh position={[0, 0.9, 0]}>
        <capsuleGeometry args={[0.32, 1.0, 4, 8]} />
        <meshToonMaterial color="#e6b422" gradientMap={toon} />
      </mesh>
      <mesh position={[0, 1.95, 0]}>
        <sphereGeometry args={[0.26, 10, 8]} />
        <meshToonMaterial color="#d9b48c" gradientMap={toon} />
      </mesh>
      <mesh position={[0, 3.4, 0]} rotation={[0, 0, 0]}>
        <coneGeometry args={[0.9, 2.6, 16, 1, true]} />
        <meshBasicMaterial color="#fff6d8" transparent opacity={0.35 * beam} depthWrite={false} />
      </mesh>
    </group>
  );
};

/** Shot 37: night apron in Montreal; floodlights; the jet and a fuel truck. Beat: crew with flashlights. */
export const Shot37: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(37);
  const beat = shot.beats[0].at;
  const p = lerp(f, 0, shot.durationInFrames, 0, 1, Easing.linear);
  const cam: CameraSpec = { position: [-8 + p * 6, 8, 52 - p * 6], target: [2, 4, 0], fov: 42 };
  const walk = interpolate(f, [beat - 10, shot.durationInFrames], [0, 1], clamp);
  const beam = interpolate(f, [beat - 6, beat + 4], [0, 1], clamp);
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky={SKY_NIGHT} fog="#0b1730" fogRange={[70, 220]} sun={{ position: [-20, 30, 20], color: "#9fb3d1", intensity: 0.5 }}>
        <Apron />
        <Floodlight position={[-22, 0, -26]} />
        <Floodlight position={[26, 0, -24]} />
        <group position={[0, JET_Y, 0]}>
          <Jet767 gear={1} lit={0.5} />
        </group>
        <FuelTruck3D position={[-6, 0, 14]} rotation={0.2} />
        {beam > 0
          ? [
              [-4, 5],
              [-1, 7],
              [2, 6],
            ].map(([x, z], i) => <Crew key={i} position={[x + walk * 3, 0, z - walk * 2]} beam={beam} />)
          : null}
      </Scene3D>
      <DateBox text="22–23 JULY 1983 · MONTREAL" />
      <TopCard text="DO IT BY HAND" p={useEnter(beat - 4, 200, 14)} top={170} />
      <ChapterCard number={3} title="THE MATH" outAt={20} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ shot 38: drip stick */

/** Shot 38: a drip stick drawn down from under the wing; inset: a car dipstick. */
export const Shot38: React.FC = () => {
  const f = useCurrentFrame();
  const draw = interpolate(f, [local(38, "S50:measure") - 10, local(38, "S50:measure") + 30], [0, 1], { ...clamp, easing: ease });
  const inset = useEnter(local(38, "S50:oil") - 14, 200, 16);
  const stickTop = 330;
  const len = 420 * draw;
  return (
    <GridBackground>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {/* Wing underside, seen from below and ahead */}
        <path d="M 0 120 L 1500 250 L 1500 320 L 0 340 Z" fill="#cfd4d8" stroke={colors.ink} strokeWidth={6} />
        <path d="M 0 340 L 1500 320" stroke="#9aa1a8" strokeWidth={10} />
        {/* Fuel inside (cutaway) */}
        <path d="M 300 180 L 1100 236 L 1100 300 L 300 316 Z" fill={colors.kg} opacity={0.35} />
        {/* Drip stick housing */}
        <rect x={700} y={stickTop - 20} width={60} height={22} fill="#7d858c" stroke={colors.ink} strokeWidth={4} />
        {/* The stick */}
        <rect x={715} y={stickTop} width={30} height={len} fill="#e9e5da" stroke={colors.ink} strokeWidth={4} />
        {Array.from({ length: 14 }, (_, i) => {
          const y = stickTop + 20 + i * 28;
          return y < stickTop + len ? <line key={i} x1={715} y1={y} x2={i % 5 === 0 ? 760 : 740} y2={y} stroke={colors.ink} strokeWidth={3} /> : null;
        })}
        {/* Wet mark where fuel reached */}
        {draw > 0.6 ? <rect x={715} y={stickTop} width={30} height={Math.min(len, 160)} fill={colors.kg} opacity={0.5} /> : null}
        {/* A worker's arm/glove pulling */}
        <circle cx={730} cy={stickTop + len + 26} r={28} fill="#e6b422" stroke={colors.ink} strokeWidth={4} />
      </svg>
      <Label text="DRIP STICK" sub="READ IN CENTIMETERS" x={420} y={600} pinX={730} pinY={stickTop + Math.max(60, len * 0.6)} from={local(38, "S50:drip") - 8} fontSize={50} />
      <div
        style={{
          position: "absolute",
          right: 90,
          top: 470,
          opacity: inset,
          scale: String(interpolate(inset, [0, 1], [0.9, 1])),
          background: colors.parchment,
          border: `4px solid ${colors.ink}`,
          boxShadow: "8px 10px 0 rgba(0,0,0,0.4)",
          padding: 24,
          textAlign: "center",
          fontFamily: fonts.serif,
          fontWeight: 700,
          fontSize: 36,
          color: colors.ink,
        }}
      >
        <svg width={420} height={120} viewBox="0 0 420 120">
          <circle cx={40} cy={60} r={30} fill="#e6b422" stroke={colors.ink} strokeWidth={5} />
          <rect x={70} y={52} width={330} height={16} rx={6} fill="#b8bcc2" stroke={colors.ink} strokeWidth={4} />
          <rect x={300} y={52} width={100} height={16} rx={6} fill="#6b4a12" opacity={0.8} />
        </svg>
        <div style={{ marginTop: 8 }}>LIKE CHECKING YOUR OIL</div>
      </div>
    </GridBackground>
  );
};

/* ------------------------------------------------------------------ shot 39: lookup chart */

/** Shot 39: a lookup chart turns stick readings into liters. */
export const Shot39: React.FC = () => {
  const f = useCurrentFrame();
  const a = useEnter(0, 200, 12);
  const hl = interpolate(f, [16, 28], [0, 1], clamp);
  const rows = [
    ["58", "2,940"],
    ["60", "3,050"],
    ["62", "3,160"],
    ["64", "3,270"],
    ["66", "3,390"],
  ];
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 60 }}>
        <div style={{ ...rise(a), background: "#f4efe2", border: `4px solid ${colors.ink}`, boxShadow: "12px 14px 0 rgba(0,0,0,0.4)", fontFamily: fonts.mono, fontSize: 46, color: colors.ink }}>
          <div style={{ display: "flex", background: colors.ink, color: colors.parchment, fontWeight: 600 }}>
            <div style={{ width: 320, padding: "14px 30px" }}>READING (cm)</div>
            <div style={{ width: 320, padding: "14px 30px" }}>LITERS</div>
          </div>
          {rows.map(([cm, l], i) => (
            <div key={cm} style={{ display: "flex", background: i === 2 ? `rgba(255,214,90,${0.9 * hl})` : undefined, borderTop: "2px solid #c9c3b0" }}>
              <div style={{ width: 320, padding: "12px 30px" }}>{cm}</div>
              <div style={{ width: 320, padding: "12px 30px", fontWeight: i === 2 ? 700 : 500 }}>{l}</div>
            </div>
          ))}
        </div>
      </AbsoluteFill>
      <TopCard text="READING → LITERS" p={a} />
    </GridBackground>
  );
};

/* ------------------------------------------------------------------ shots 40–41 */

/** Shot 40: the sum card starts: 7,682 L in the tanks. */
export const Shot40: React.FC = () => {
  const f = useCurrentFrame();
  const l0 = interpolate(f, [local(40, "S52:answer") + 4, local(40, "S52:answer") + 16], [0, 1], clamp);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
        <div style={rise(useEnter(0, 200, 14))}>
          <SumCard lines={[l0, 0, 0, 0]} />
        </div>
      </AbsoluteFill>
      <TopCard text={<>7,682 <U u="L" /> IN THE TANKS</>} p={interpolate(f, [local(40, "S52:answer") + 12, local(40, "S52:answer") + 26], [0, 1], clamp)} />
    </GridBackground>
  );
};

/** Two horizontal fuel bars: needed (outline) and on board (fill). */
const FuelBars: React.FC<{ need: number; have: number; haveLabel?: React.ReactNode; gap?: number }> = ({ need, have, haveLabel, gap = 0 }) => {
  const W = 1300;
  return (
    <div style={{ fontFamily: fonts.mono, color: colors.parchment, fontSize: 36 }}>
      <div style={{ marginBottom: 10, opacity: need }}>
        NEEDED TO REACH EDMONTON: <U u="22,300 kg" />
      </div>
      <div style={{ position: "relative", width: W, height: 110, border: `5px solid ${colors.kg}`, opacity: need, background: "rgba(42,157,143,0.12)" }}>
        <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: `${have * 100}%`, background: colors.kg }} />
        {gap > 0 ? (
          <div
            style={{
              position: "absolute",
              left: `${have * 100}%`,
              top: 0,
              bottom: 0,
              right: 0,
              background: `repeating-linear-gradient(45deg, rgba(192,57,43,${0.55 * gap}) 0 18px, transparent 18px 36px)`,
            }}
          />
        ) : null}
      </div>
      {haveLabel ? <div style={{ marginTop: 14 }}>{haveLabel}</div> : null}
    </div>
  );
};

/** Shot 41: the target: 22,300 kg needed (teal). */
export const Shot41: React.FC = () => {
  const need = useEnter(local(41, "S53:needs") - 6, 200, 16);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", gap: 70, paddingBottom: 60 }}>
        <SumCard lines={[1, 0, 0, 0]} scale={0.8} />
        <div style={rise(need)}>
          <FuelBars need={1} have={0} />
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/* ------------------------------------------------------------------ shots 42–45: density */

const Box: React.FC<{ children: React.ReactNode; p: number; dashed?: boolean; color?: string; w?: number }> = ({ children, p, dashed, color = colors.ink, w = 380 }) => (
  <div
    style={{
      ...rise(p),
      width: w,
      height: 200,
      background: dashed ? "rgba(244,239,226,0.08)" : "#f4efe2",
      border: `5px ${dashed ? "dashed" : "solid"} ${dashed ? colors.parchment : colors.ink}`,
      display: "flex",
      flexDirection: "column",
      justifyContent: "center",
      alignItems: "center",
      fontFamily: fonts.mono,
      fontWeight: 600,
      fontSize: 56,
      color,
      boxShadow: dashed ? undefined : "10px 12px 0 rgba(0,0,0,0.35)",
    }}
  >
    {children}
  </div>
);

const Arrow: React.FC<{ p: number }> = ({ p }) => (
  <svg width={140} height={60} viewBox="0 0 140 60" style={{ opacity: p }}>
    <path d="M 5 30 L 115 30 M 95 10 L 125 30 L 95 50" fill="none" stroke={colors.parchment} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

const ConvertRow: React.FC<{ a: number; b: number; c: number; mid: React.ReactNode; midDashed?: boolean }> = ({ a, b, c, mid, midDashed = true }) => (
  <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
    <Box p={a}>
      7,682 <span style={{ fontSize: 40 }}>LITERS</span>
    </Box>
    <Arrow p={b} />
    <Box p={b} dashed={midDashed} color={colors.parchment} w={320}>
      {mid}
    </Box>
    <Arrow p={c} />
    <Box p={c} color={colors.kg}>
      ? <span style={{ fontSize: 40 }}>KILOGRAMS</span>
    </Box>
  </div>
);

/** Shot 42: liters → [ ] → kilograms. */
export const Shot42: React.FC = () => {
  const a = useEnter(0, 200, 12);
  const b = useEnter(local(42, "S54:turn") - 4, 200, 12);
  const c = useEnter(local(42, "S54:kilograms") - 6, 200, 12);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
        <ConvertRow a={a} b={b} c={c} mid={null} />
      </AbsoluteFill>
      <TopCard text={<>LITERS → <U u="KILOGRAMS" /></>} p={a} />
    </GridBackground>
  );
};

/** Shot 43: the blank box is the density. */
export const Shot43: React.FC = () => {
  const d = useEnter(local(43, "S55:density") - 6, 12, 16);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
        <ConvertRow a={1} b={1} c={1} mid={<span style={{ opacity: d, fontSize: 46 }}>DENSITY</span>} />
      </AbsoluteFill>
      <TopCard text="DENSITY = ?" p={d} />
    </GridBackground>
  );
};

/** A one-liter cube sitting on a scale reading `reading`. */
const CubeOnScale: React.FC<{ reading: React.ReactNode; p: number }> = ({ reading, p }) => (
  <svg width={620} height={560} viewBox="0 0 620 560" style={{ overflow: "visible" }}>
    {/* cube */}
    <g transform={`translate(0 ${interpolate(p, [0, 1], [-120, 0])})`} opacity={Math.min(1, p * 2)}>
      <polygon points="200,90 380,90 440,40 260,40" fill="#f2d48a" stroke={colors.ink} strokeWidth={5} />
      <polygon points="380,90 440,40 440,210 380,260" fill="#d8b05c" stroke={colors.ink} strokeWidth={5} />
      <rect x={200} y={90} width={180} height={170} fill="#e9c37a" stroke={colors.ink} strokeWidth={5} />
      <text x={290} y={190} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={52} fill={colors.ink}>
        1 L
      </text>
    </g>
    {/* scale */}
    <rect x={120} y={262} width={400} height={26} rx={6} fill="#9aa1a8" stroke={colors.ink} strokeWidth={5} />
    <rect x={150} y={288} width={340} height={180} rx={14} fill="#cfd4d8" stroke={colors.ink} strokeWidth={5} />
    <rect x={190} y={320} width={260} height={110} rx={8} fill="#101418" />
    <foreignObject x={190} y={320} width={260} height={110}>
      <div style={{ height: 110, display: "flex", justifyContent: "center", alignItems: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 58 }}>{reading}</div>
    </foreignObject>
  </svg>
);

/** Shot 44: one liter of jet fuel weighs about 0.8 kg (teal). Beat: green check. */
export const Shot44: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(44);
  const beat = shot.beats[0].at;
  const drop = interpolate(f, [4, 22], [0, 1], { ...clamp, easing: Easing.out(Easing.bounce) });
  const val = interpolate(f, [22, 40], [0, 0.8], clamp);
  const check = interpolate(f, [beat - 4, beat + 10], [0, 1], clamp);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "row", gap: 40, paddingBottom: 60 }}>
        <CubeOnScale p={drop} reading={<span style={{ color: colors.kg }}>{val.toFixed(2)} kg</span>} />
        <div style={{ width: 120 }}>{check > 0 ? <Check p={check} size={120} /> : null}</div>
      </AbsoluteFill>
      <TopCard text={<>1 L JET FUEL ≈ <U u="0.8 kg" /></>} p={useEnter(local(44, "S56:weighs") - 4, 200, 14)} />
    </GridBackground>
  );
};

/** Shot 45: the refueler's slip: 1.77. Beat: a check; beat: the unit appears — lb/L — circled red. */
export const Shot45: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(45);
  const [checkAt, unitAt] = shot.beats.map((b) => b.at);
  const slip = interpolate(f, [0, 16], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const circ = interpolate(f, [local(45, "S58:one") - 2, local(45, "S58:one") + 18], [0, 1], clamp);
  const check = interpolate(f, [checkAt - 2, checkAt + 10], [0, 1], clamp);
  const unit = interpolate(f, [unitAt - 4, unitAt + 6], [0, 1], clamp);
  const ell = interpolate(f, [unitAt + 4, unitAt + 20], [0, 1], clamp);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
        <div
          style={{
            translate: `${interpolate(slip, [0, 1], [900, 0])}px 0px`,
            rotate: "-3deg",
            width: 900,
            background: "#fbf7ea",
            border: `4px solid ${colors.ink}`,
            boxShadow: "12px 14px 0 rgba(0,0,0,0.4)",
            padding: "30px 50px 50px",
            fontFamily: fonts.mono,
            color: colors.ink,
          }}
        >
          <div style={{ fontSize: 32, letterSpacing: 4, opacity: 0.7, borderBottom: "3px solid #c9c3b0", paddingBottom: 12 }}>REFUELING SLIP · MONTREAL</div>
          <div style={{ display: "flex", alignItems: "center", gap: 40, marginTop: 30, fontSize: 44 }}>
            <span style={{ opacity: 0.7 }}>DENSITY</span>
            <span style={{ position: "relative", fontSize: 140, fontWeight: 700, fontFamily: fonts.serif }}>
              1.77
              <svg width={320} height={200} viewBox="0 0 320 200" style={{ position: "absolute", left: "50%", top: "52%", translate: "-50% -50%", overflow: "visible" }}>
                <ellipse cx={160} cy={100} rx={150} ry={80} fill="none" stroke={colors.ink} strokeWidth={5} strokeDasharray={760} strokeDashoffset={760 * (1 - circ)} opacity={1 - ell} />
                <ellipse cx={160} cy={100} rx={150} ry={80} fill="none" stroke={colors.redBright} strokeWidth={8} strokeDasharray={760} strokeDashoffset={760 * (1 - ell)} />
              </svg>
            </span>
            <span style={{ opacity: unit, fontSize: 70, fontWeight: 700, color: colors.lb, translate: `${interpolate(unit, [0, 1], [-20, 0])}px 0px` }}>lb/L</span>
            {check > 0 ? <Check p={check} size={100} /> : null}
          </div>
        </div>
      </AbsoluteFill>
      <TopCard
        text={unit > 0.5 ? <>1.77 <U u="lb/L" /> (POUNDS)</> : "1.77"}
        p={useEnter(local(45, "S58:one") - 4, 200, 14)}
        color={undefined}
      />
    </GridBackground>
  );
};

/* ------------------------------------------------------------------ shots 46–50: the math */

/** Shot 46: THE MATH THEY DID: line 1, and the assumed "kg?". */
export const Shot46: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(46);
  const [l1At, kgAt] = shot.beats.map((b) => b.at);
  const l1 = interpolate(f, [l1At, local(46, "S62:gives") + 30], [0, 1], clamp);
  const wob = interpolate(f, [kgAt - 4, kgAt + 6], [0, 1], clamp);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
        <SumCard lines={[1, l1, 0, 0]} title="THE MATH THEY DID" titleP={useEnter(0, 200, 14)} kgWobble={wob} />
      </AbsoluteFill>
      {wob > 0 ? <TopCard text={<>THEY ASSUMED: <U u="kg" /></>} p={wob} top={860} /> : null}
    </GridBackground>
  );
};

/** Shot 47: line 2: 22,300 − 13,600 = 8,700. */
export const Shot47: React.FC = () => {
  const f = useCurrentFrame();
  const l2 = interpolate(f, [local(47, "S64:subtract"), local(47, "S64:more") + 4], [0, 1], clamp);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
        <SumCard lines={[1, 1, l2, 0]} title="THE MATH THEY DID" />
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Shot 48: line 3: 8,700 ÷ 1.77 = 4,900 L to add; a fuel hose flows. */
export const Shot48: React.FC = () => {
  const f = useCurrentFrame();
  const l3 = interpolate(f, [local(48, "S65:convert"), local(48, "S65:add") + 6], [0, 1], clamp);
  const hose = useEnter(local(48, "S65:add") - 4, 200, 14);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 140 }}>
        <SumCard lines={[1, 1, 1, l3]} title="THE MATH THEY DID" />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 0, right: 0, top: 790, display: "flex", justifyContent: "center", alignItems: "center", gap: 30, opacity: hose }}>
        <svg width={420} height={60} viewBox="0 0 420 60">
          <line x1={0} y1={30} x2={420} y2={30} stroke="#222" strokeWidth={18} strokeLinecap="round" />
          <line x1={0} y1={30} x2={420} y2={30} stroke={colors.kg} strokeWidth={8} strokeDasharray="20 22" strokeDashoffset={-f * 4} />
        </svg>
        <ParchmentCard style={{ fontSize: 50, fontWeight: 700, letterSpacing: 4 }}>ADD 4,900 L</ParchmentCard>
      </div>
    </GridBackground>
  );
};

/** Shot 49: two check marks: CHECKED. */
export const Shot49: React.FC = () => {
  const f = useCurrentFrame();
  const c = interpolate(f, [local(49, "S66:checked") - 6, local(49, "S67:twice") + 8], [0, 1], clamp);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
        <SumCard lines={[1, 1, 1, 1]} title="THE MATH THEY DID" checks={c} />
      </AbsoluteFill>
    </GridBackground>
  );
};

// Wide enough that Ottawa and Montreal sit left of center, leaving room for the sum card.
const MAP_EXT = { west: -80, east: -52, south: 40, north: 52, pad: 0 };

/** Shot 50: Montreal and Ottawa; the same sum stamped CHECKED; beat: all checks; beat: every unit turns red. */
export const Shot50: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(50);
  const [mathAt, unitsAt] = shot.beats.map((b) => b.at);
  const { project } = useCanadaMap(MAP_EXT);
  const m = project(...PLACES.Montreal);
  const o = project(...PLACES.Ottawa);
  const pins = (k: number, at: number) => interpolate(f, [at, at + 10], [0, 1], clamp) * k;
  const s1 = interpolate(f, [8, 16], [0, 1], { ...clamp, easing: Easing.out(Easing.back(2)) });
  const ottAt = local(50, "S68:ottawa") - 6;
  const s2 = interpolate(f, [ottAt, ottAt + 8], [0, 1], { ...clamp, easing: Easing.out(Easing.back(2)) });
  const mathCard = useEnter(mathAt, 200, 12);
  if (f >= mathAt) {
    const checks = interpolate(f, [mathAt, mathAt + 30], [0, 1], clamp);
    const wrong = interpolate(f, [unitsAt - 4, unitsAt + 2], [0, 1], clamp);
    const ell = interpolate(f, [unitsAt, unitsAt + 14], [0, 1], clamp) + (f > unitsAt + 14 ? 1 : 0);
    return (
      <GridBackground>
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 40 }}>
          <SumCard lines={[1, 1, 1, 1]} checks={checks} wrong={wrong} ellipse={ell} scale={0.9} />
        </AbsoluteFill>
        <div style={{ position: "absolute", top: 60, left: 0, right: 0, display: "flex", justifyContent: "center", gap: 60 }}>
          <div style={rise(mathCard)}>
            <ParchmentCard style={{ fontSize: 54, fontWeight: 700, letterSpacing: 4, color: "#1f6b34" }}>THE MATH: ✓</ParchmentCard>
          </div>
          <div style={rise(wrong)}>
            <ParchmentCard style={{ fontSize: 54, fontWeight: 700, letterSpacing: 4, color: colors.red }}>THE UNITS: ✗</ParchmentCard>
          </div>
        </div>
      </GridBackground>
    );
  }
  const stamp = (s: number, label: string) => (
    <div
      style={{
        opacity: s,
        scale: String(interpolate(s, [0, 1], [1.8, 1])),
        rotate: "-8deg",
        border: `7px solid ${GREEN}`,
        color: GREEN,
        fontFamily: fonts.serif,
        fontWeight: 700,
        fontSize: 54,
        padding: "4px 24px",
        letterSpacing: 4,
        background: "rgba(244,239,226,0.85)",
        whiteSpace: "nowrap",
      }}
    >
      {label}
    </div>
  );
  return (
    <GridBackground>
      <CanadaMap extent={MAP_EXT}>
        {[
          ["OTTAWA", o, 0, "end", -30],
          ["MONTREAL", m, 0, "start", 30],
        ].map(([n, q, at, anchor, dx]) => (
          <g key={n as string} opacity={pins(1, at as number)}>
            <circle cx={(q as P)[0]} cy={(q as P)[1]} r={16} fill={colors.redBright} stroke={colors.white} strokeWidth={5} />
            <text x={(q as P)[0] + (dx as number)} y={(q as P)[1] + 16} textAnchor={anchor as "start" | "end"} fontFamily={fonts.mono} fontWeight={600} fontSize={44} fill={colors.ink}>
              {n as string}
            </text>
          </g>
        ))}
      </CanadaMap>
      <div style={{ position: "absolute", left: 1380, top: 560, translate: "-50% -50%" }}>
        <SumCard lines={[1, 1, 1, 1]} scale={0.6} />
      </div>
      <div style={{ position: "absolute", left: 1380, top: 330, translate: "-50% -50%" }}>{stamp(s1, "CHECKED · MONTREAL")}</div>
      <div style={{ position: "absolute", left: 1400, top: 790, translate: "-50% -50%" }}>{stamp(s2, "CHECKED AGAIN · OTTAWA")}</div>
    </GridBackground>
  );
};

/* ------------------------------------------------------------------ shots 51–54: what was really on board */

/** Shot 51: needed 22,300 kg vs on board ~10,100 kg; beat: the red gap, LESS THAN HALF. */
export const Shot51: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(51);
  const beat = shot.beats[0].at;
  const have = interpolate(f, [local(51, "S71:ten") - 20, local(51, "S71:ten") + 20], [0, 0.45], { ...clamp, easing: Easing.out(Easing.cubic) });
  const gap = interpolate(f, [beat - 4, beat + 10], [0, 1], clamp);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 60 }}>
        <FuelBars need={1} have={have} gap={gap} haveLabel={<>ON BOARD: ~<U u="10,100 kg" /></>} />
      </AbsoluteFill>
      {gap > 0 ? <TopCard text="LESS THAN HALF" p={gap} color={colors.red} /> : null}
    </GridBackground>
  );
};

/** The jet's own fuel display: TOTAL FUEL with a value and a unit that can flip kg → lb. */
const JetDisplay: React.FC<{ flip: number; bar?: number; barIn?: number; circle?: number }> = ({ flip, bar, barIn = 1, circle = 0 }) => {
  const sy = Math.abs(Math.cos(flip * Math.PI));
  const unit = flip < 0.5 ? "KG" : "LB";
  return (
    <div style={{ background: "#2c3139", border: `6px solid ${colors.ink}`, borderRadius: 18, padding: 26, boxShadow: "12px 14px 0 rgba(0,0,0,0.4)" }}>
      <div style={{ background: "#05070a", borderRadius: 10, padding: "30px 60px", width: 900, boxSizing: "border-box", fontFamily: fonts.mono, color: "#f4f6f8" }}>
        <div style={{ fontSize: 36, letterSpacing: 6, color: "#9fb3d1" }}>TOTAL FUEL</div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 30, marginTop: 10 }}>
          <span style={{ fontSize: 170, fontWeight: 600, textShadow: "0 0 14px rgba(255,255,255,0.4)" }}>22,300</span>
          <span style={{ position: "relative", display: "inline-block" }}>
            <span style={{ fontSize: 110, fontWeight: 600, color: flip < 0.5 ? colors.kg : colors.lb, display: "inline-block", scale: `1 ${Math.max(0.03, sy)}` }}>{unit}</span>
            {circle > 0 ? (
              <svg width={240} height={180} viewBox="0 0 260 190" style={{ position: "absolute", left: "50%", top: "50%", translate: "-44% -46%", overflow: "visible" }}>
                <ellipse cx={130} cy={95} rx={118} ry={78} fill="none" stroke={colors.redBright} strokeWidth={10} strokeLinecap="round" strokeDasharray={640} strokeDashoffset={640 * (1 - circle)} transform="rotate(-8 130 95)" />
              </svg>
            ) : null}
          </span>
        </div>
        {bar !== undefined ? (
          <div style={{ marginTop: 20, height: 40, border: `4px solid ${colors.kg}`, position: "relative", opacity: barIn }}>
            <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: `${bar * 100}%`, background: colors.lb }} />
          </div>
        ) : null}
      </div>
    </div>
  );
};

/** "REALITY" in large red letters, shared by shots 53 and 54 so it carries across the cut unchanged. */
const RealityTitle: React.FC<{ p: number }> = ({ p }) => (
  <div
    style={{
      position: "absolute",
      top: 70,
      left: 0,
      right: 0,
      textAlign: "center",
      opacity: p,
      fontFamily: fonts.serif,
      fontWeight: 700,
      fontSize: 130,
      letterSpacing: 16,
      color: colors.redBright,
      textShadow: "6px 8px 0 rgba(0,0,0,0.45)",
    }}
  >
    REALITY
  </div>
);

/** Shot 52: THE JET THOUGHT: 22,300 kg. */
export const Shot52: React.FC = () => (
  <GridBackground>
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 90 }}>
      <div style={rise(useEnter(0, 200, 14))}>
        <JetDisplay flip={0} bar={0} barIn={0} />
      </div>
    </AbsoluteFill>
    <TopCard text={<>THE JET THOUGHT: <U u="22,300 kg" /></>} p={useEnter(local(52, "S73:thought") - 4, 200, 14)} />
  </GridBackground>
);

/** Shot 53: the kg flips to lb: REALITY: 22,300 lb. */
export const Shot53: React.FC = () => {
  const f = useCurrentFrame();
  const at = local(53, "S74:pounds") - 8;
  const flip = interpolate(f, [at, at + 12], [0, 1], { ...clamp, easing: ease });
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 90, scale: String(lerp(f, 0, 101, 1, 1.05, Easing.linear)) }}>
        <JetDisplay flip={flip} bar={0} barIn={0} />
      </AbsoluteFill>
      <RealityTitle p={interpolate(f, [at + 6, at + 16], [0, 1], clamp)} />
    </GridBackground>
  );
};

/** Shot 54: hold on the flipped unit; the bar sits at 45%. Music only. */
export const Shot54: React.FC = () => {
  const f = useCurrentFrame();
  const bar = interpolate(f, [4, 40], [0, 0.45], { ...clamp, easing: Easing.out(Easing.cubic) });
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 90, scale: String(lerp(f, 0, 100, 1.05, 1.28, Easing.inOut(Easing.sin))) }}>
        <JetDisplay flip={1} bar={bar} barIn={interpolate(f, [0, 8], [0, 1], clamp)} circle={interpolate(f, [12, 34], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) })} />
      </AbsoluteFill>
      {/* Same title as shot 53, fully on, so it carries straight across the cut */}
      <RealityTitle p={1} />
    </GridBackground>
  );
};

/* ------------------------------------------------------------------ shots 55–56: write the units */

export const Notebook: React.FC<{ ticks: number; close?: number }> = ({ ticks, close = 0 }) => {
  const lines: [string, string][] = [
    ["7,682 L × 0.803 kg/L", "= 6,170 kg"],
    ["22,300 kg − 6,170 kg", "= 16,130 kg"],
    ["16,130 kg ÷ 0.803 kg/L", "= 20,090 L"],
  ];
  return (
    <div style={{ display: "flex", perspective: 2000 }}>
      <div
        style={{
          width: 760,
          height: 640,
          background: "#fbf7ea",
          backgroundImage: "repeating-linear-gradient(180deg, transparent 0 62px, rgba(80,110,160,0.35) 62px 64px)",
          border: `4px solid ${colors.ink}`,
          borderRight: "2px solid #c9c3b0",
          padding: "70px 40px 40px 90px",
          boxSizing: "border-box",
          fontFamily: fonts.serif,
          fontStyle: "italic",
          fontWeight: 600,
          fontSize: 42,
          color: "#1f3a7a",
          position: "relative",
          transformOrigin: "right center",
          transform: `rotateY(${close * 178}deg)`,
          backfaceVisibility: "hidden",
          boxShadow: "12px 14px 0 rgba(0,0,0,0.4)",
        }}
      >
        <div style={{ position: "absolute", left: 66, top: 0, bottom: 0, width: 3, background: "rgba(192,57,43,0.6)" }} />
        {lines.map(([a, b], i) => (
          <div key={i} style={{ height: 128, position: "relative" }}>
            <div>{a}</div>
            <div style={{ paddingLeft: 120 }}>{b}</div>
            <svg width={80} height={80} viewBox="0 0 100 100" style={{ position: "absolute", right: -10, top: 10 }}>
              <path d="M 12 54 L 40 80 L 90 18" fill="none" stroke={colors.redBright} strokeWidth={10} strokeLinecap="round" strokeDasharray={130} strokeDashoffset={130 * (1 - interpolate(ticks, [i * 0.25, i * 0.25 + 0.3], [0, 1], clamp))} />
            </svg>
          </div>
        ))}
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 44, color: colors.redBright, rotate: "-4deg", opacity: interpolate(ticks, [0.8, 1], [0, 1], clamp) }}>Units on every line!</div>
      </div>
      <div
        style={{
          width: 760,
          height: 640,
          background: "#fbf7ea",
          backgroundImage: "repeating-linear-gradient(180deg, transparent 0 62px, rgba(80,110,160,0.35) 62px 64px)",
          border: `4px solid ${colors.ink}`,
          boxShadow: "12px 14px 0 rgba(0,0,0,0.4)",
          position: "relative",
        }}
      >
        {/* The cover lands here as the book closes */}
        <div style={{ position: "absolute", inset: -4, background: "#1f3a7a", border: `4px solid ${colors.ink}`, opacity: close > 0.5 ? 1 : 0 }} />
      </div>
    </div>
  );
};

/** Shot 55: a school notebook, units written on every line; red pen. WRITE THE UNITS. */
export const Shot55: React.FC = () => {
  const f = useCurrentFrame();
  const ticks = interpolate(f, [local(55, "S75:units") - 30, local(55, "S75:units") + 20], [0, 1], clamp);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
        <div style={{ scale: "0.9", ...rise(useEnter(0, 200, 14)) }}>
          <Notebook ticks={ticks} />
        </div>
      </AbsoluteFill>
      <TopCard text="WRITE THE UNITS" p={useEnter(local(55, "S75:units") - 6, 200, 14)} top={40} />
    </GridBackground>
  );
};

/* ------------------------------------------------------------------ like & subscribe */

const ThumbUp: React.FC<{ fill: number; size?: number }> = ({ fill, size = 120 }) => (
  <svg width={size} height={size} viewBox="0 0 100 100">
    <path
      d="M 12 46 L 28 46 L 28 88 L 12 88 Z M 32 46 L 48 16 C 56 14 60 20 58 28 L 55 40 L 82 40 C 90 40 93 47 90 54 L 82 82 C 80 87 76 88 72 88 L 32 88 Z"
      fill={fill > 0.5 ? "#3ea6ff" : "none"}
      stroke={fill > 0.5 ? "#3ea6ff" : colors.ink}
      strokeWidth={7}
      strokeLinejoin="round"
    />
  </svg>
);

const Bell: React.FC<{ ring: number; size?: number }> = ({ ring, size = 110 }) => (
  <svg width={size} height={size} viewBox="0 0 100 100" style={{ overflow: "visible" }}>
    <g transform={`rotate(${Math.sin(ring * Math.PI * 6) * 22 * (1 - ring)} 50 12)`}>
      <path d="M 50 12 C 30 12 24 30 24 46 L 24 64 L 14 76 L 86 76 L 76 64 L 76 46 C 76 30 70 12 50 12 Z" fill={ring > 0 ? colors.gold : "none"} stroke={colors.ink} strokeWidth={7} strokeLinejoin="round" />
      <circle cx={50} cy={86} r={8} fill={colors.ink} />
    </g>
    {ring > 0 && ring < 1
      ? [-1, 1].map((sd) => (
          <g key={sd} stroke={colors.gold} strokeWidth={6} strokeLinecap="round" opacity={1 - ring}>
            <path d={`M ${50 + sd * 44} 30 Q ${50 + sd * 54} 46 ${50 + sd * 44} 62`} fill="none" />
            <path d={`M ${50 + sd * 56} 22 Q ${50 + sd * 70} 46 ${50 + sd * 56} 70`} fill="none" />
          </g>
        ))
      : null}
  </svg>
);

const Cursor: React.FC = () => (
  <svg width={70} height={90} viewBox="0 0 70 90" style={{ filter: "drop-shadow(4px 5px 0 rgba(0,0,0,0.4))" }}>
    <path d="M 4 4 L 4 70 L 20 56 L 32 84 L 44 78 L 32 52 L 54 52 Z" fill="#fff" stroke={colors.ink} strokeWidth={5} strokeLinejoin="round" />
  </svg>
);

/** Burst of short rays around a point, 0..1. */
const Burst: React.FC<{ p: number; color: string; r?: number }> = ({ p, color, r = 90 }) =>
  p > 0 && p < 1 ? (
    <svg width={r * 3} height={r * 3} style={{ position: "absolute", left: "50%", top: "50%", translate: "-50% -50%", pointerEvents: "none" }}>
      {Array.from({ length: 10 }, (_, i) => {
        const a = (i / 10) * Math.PI * 2;
        const r0 = r * (0.6 + 0.5 * p);
        const r1 = r0 + 26 * (1 - p);
        return (
          <line key={i} x1={r * 1.5 + Math.cos(a) * r0} y1={r * 1.5 + Math.sin(a) * r0} x2={r * 1.5 + Math.cos(a) * r1} y2={r * 1.5 + Math.sin(a) * r1} stroke={color} strokeWidth={7} strokeLinecap="round" opacity={1 - p} />
        );
      })}
    </svg>
  ) : null;

/**
 * Quick like-and-subscribe reminder: the buttons pop in, a cursor clicks LIKE,
 * then SUBSCRIBE, then the bell. `g` is frames since it started.
 */
/** Like / subscribe / bell demo. `clicks` are the frames (from g = 0) where the cursor clicks each button, on the spoken words. */
export const LikeSubscribe: React.FC<{ g: number; clicks?: [number, number, number]; title?: string }> = ({ g, clicks, title: heading = "ENJOYING THE STORY?" }) => {
  const popIn = (at: number) => interpolate(g, [at, at + 8], [0, 1], { ...clamp, easing: Easing.out(Easing.back(2.2)) });
  // default: clicks on "like", "subscribe", "support" in remind.mp3, which starts at g = REMIND_VO_DELAY
  const [LIKE, SUB, BELL] = clicks ?? [REMIND_VO_DELAY + 60, REMIND_VO_DELAY + 78, REMIND_VO_DELAY + 128];
  const press = (at: number) => 1 - 0.12 * interpolate(g, [at - 2, at, at + 4], [0, 1, 0], clamp);
  const burst = (at: number) => interpolate(g, [at, at + 12], [0, 1], clamp);
  // Button centers (video px)
  const pts: [number, number][] = [
    [500, 560],
    [960, 560],
    [1420, 560],
  ];
  const path: [number, number, number][] = [
    [0, 1500, 900],
    [LIKE - 2, pts[0][0] + 10, pts[0][1] + 20],
    [SUB - 2, pts[1][0] + 40, pts[1][1] + 20],
    [BELL - 2, pts[2][0] + 10, pts[2][1] + 20],
    [BELL + 30, pts[2][0] + 160, pts[2][1] + 260],
  ];
  const tx = path.map((q) => q[0]);
  const cx = interpolate(g, tx, path.map((q) => q[1]), { ...clamp, easing: Easing.inOut(Easing.quad) });
  const cy = interpolate(g, tx, path.map((q) => q[2]), { ...clamp, easing: Easing.inOut(Easing.quad) });
  const subbed = g >= SUB;
  const title = popIn(0);
  const box: React.CSSProperties = {
    position: "absolute",
    translate: "-50% -50%",
    display: "flex",
    alignItems: "center",
    gap: 18,
    border: `4px solid ${colors.ink}`,
    boxShadow: "8px 10px 0 rgba(0,0,0,0.4)",
    fontFamily: fonts.mono,
    fontWeight: 700,
    fontSize: 54,
    letterSpacing: 3,
  };
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: 960, top: 360, translate: "-50% -50%", opacity: title, scale: String(interpolate(title, [0, 1], [0.8, 1])) }}>
        <ParchmentCard style={{ fontSize: 56, fontWeight: 700, letterSpacing: 5, whiteSpace: "nowrap" }}>{heading}</ParchmentCard>
      </div>
      <div style={{ ...box, left: pts[0][0], top: pts[0][1], padding: "14px 34px", borderRadius: 60, background: "#f4efe2", color: g >= LIKE ? "#1f6fd1" : colors.ink, scale: String(popIn(6) * press(LIKE) * (g >= LIKE && g < LIKE + 8 ? 1.08 : 1)) }}>
        <ThumbUp fill={g >= LIKE ? 1 : 0} size={84} /> LIKE
        <Burst p={burst(LIKE)} color="#3ea6ff" r={110} />
      </div>
      <div style={{ ...box, left: pts[1][0], top: pts[1][1], padding: "22px 0", width: 470, justifyContent: "center", borderRadius: 12, background: subbed ? "#4a4e55" : "#d6262e", color: "#fff", scale: String(popIn(10) * press(SUB)) }}>
        {subbed ? "SUBSCRIBED ✓" : "SUBSCRIBE"}
        <Burst p={burst(SUB)} color="#d6262e" r={150} />
      </div>
      <div style={{ ...box, left: pts[2][0], top: pts[2][1], padding: 14, borderRadius: "50%", background: "#f4efe2", scale: String(popIn(14) * press(BELL)) }}>
        <Bell ring={interpolate(g, [BELL, BELL + 26], [0, 1], clamp)} size={92} />
      </div>
      <div style={{ position: "absolute", left: cx, top: cy, opacity: interpolate(g, [4, 10], [0, 1], clamp) }}>
        <Cursor />
      </div>
    </AbsoluteFill>
  );
};

/** Local frame of shot 56 where the reminder starts, and the delay before the spoken line. */
export const REMIND = 40;
export const REMIND_VO_DELAY = 8;
/** Word timings (s) of public/gimli/remind.mp3, for its caption. */
export const REMIND_WORDS: [string, number, number][] = [
  ["If", 0, 0.16], ["you're", 0.19, 0.24], ["liking", 0.32, 0.56], ["this", 0.64, 0.72], ["video,", 0.8, 1.36],
  ["please", 1.44, 1.68], ["hit", 1.76, 1.84], ["like", 2, 2.24], ["and", 2.32, 2.4], ["subscribe.", 2.48, 3.36],
  ["It's", 3.4, 3.52], ["a", 3.6, 3.68], ["free", 3.8, 3.92], ["way", 4, 4.16], ["to", 4.2, 4.24], ["support", 4.32, 4.56],
  ["this", 4.68, 4.8], ["channel.", 4.96, 5.28],
];

/** Shot 56: the notebook closes; the jet's silhouette over it; then a like-and-subscribe reminder (music only). */
export const Shot56: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(56);
  const close = interpolate(f, [0, 22], [0, 1], { ...clamp, easing: ease });
  const jet = interpolate(f, [16, 34], [0, 1], clamp);
  const away = interpolate(f, [REMIND - 4, REMIND + 6], [1, 0], clamp);
  const fadeOut = interpolate(f, [d - 8, d], [1, 0], clamp);
  return (
    <GridBackground>
      <AbsoluteFill style={{ opacity: away }}>
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
          <div style={{ scale: "0.9" }}>
            <Notebook ticks={1} close={close} />
          </div>
        </AbsoluteFill>
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80, paddingLeft: 690 }}>
          <div style={{ opacity: jet, scale: String(interpolate(jet, [0, 1], [0.9, 1])) }}>
            <PlaneIcon size={420} color={colors.parchment} rotate={90} />
          </div>
        </AbsoluteFill>
      </AbsoluteFill>
      {f >= REMIND ? (
        <AbsoluteFill style={{ opacity: fadeOut }}>
          <LikeSubscribe g={f - REMIND} />
        </AbsoluteFill>
      ) : null}
    </GridBackground>
  );
};
