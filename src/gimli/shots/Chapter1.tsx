import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { cueFrame, shotByNumber } from "../data";
import { CloudLayer, Contrail, FOG_CRUISE, FOG_DUSK, SKY_CRUISE, SKY_DUSK } from "../three/Sky";
import { fanAngleAt, Jet767, JetProps } from "../three/Jet767";
import { CameraSpec, Scene3D } from "../three/World";
import { colors, fonts } from "../theme";
import { DataBox, DateBox, GridBackground, ParchmentCard, useEnter } from "../ui";

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.inOut(Easing.cubic);
export const lerp = (f: number, a: number, b: number, from: number, to: number, e = ease) =>
  interpolate(f, [a, b], [from, to], { ...clamp, easing: e });
export type V3 = [number, number, number];
export const mix3 = (p: number, a: V3, b: V3): V3 => [
  a[0] + (b[0] - a[0]) * p,
  a[1] + (b[1] - a[1]) * p,
  a[2] + (b[2] - a[2]) * p,
];
/** Local frame (inside shot n) of a narration cue. */
export const local = (n: number, cue: string) => cueFrame(cue) - shotByNumber(n).from;

/** Absolute video frame → used so clouds and fans keep moving across cuts. */
export const useAbs = (n: number) => useCurrentFrame() + shotByNumber(n).from;

/** Absolute frames at which each engine stops (shot 3). */
const LEFT_STOP = () => cueFrame("S3:left");
const RIGHT_STOP = () => cueFrame("S4") + 4;

/** Engine exhaust points for contrails (world, jet at origin). */
export const EXHAUST_L: V3 = [-2.4, -2.9, -7.9];
export const EXHAUST_R: V3 = [-2.4, -2.9, 7.9];

/** The cruising jet over the cloud deck, with contrails. */
export const CruiseScene: React.FC<{
  camera: CameraSpec;
  abs: number;
  leftStop?: number;
  rightStop?: number;
  sky?: string;
  fog?: string;
  clouds?: boolean;
  contrails?: boolean;
  jetPos?: V3;
  jetRot?: V3;
  /** Extra props for the jet (ram air turbine, gear, ...). */
  jet?: Partial<JetProps>;
}> = ({
  camera,
  abs,
  leftStop = Infinity,
  rightStop = Infinity,
  sky = SKY_CRUISE,
  fog = FOG_CRUISE,
  clouds = true,
  contrails = true,
  jetPos = [0, 0, 0],
  jetRot = [0, 0, 0],
  jet = {},
}) => (
  <Scene3D
    camera={camera}
    sky={sky}
    fog={fog}
    fogRange={[180, 1100]}
    sun={{ position: [-60, 30, -40], color: "#ffd2a0", intensity: 2.6 }}
  >
    {clouds ? <CloudLayer frame={abs} /> : null}
    <group position={jetPos} rotation={jetRot}>
      <Jet767 fanLeft={fanAngleAt(abs, leftStop)} fanRight={fanAngleAt(abs, rightStop)} {...jet} />
      {contrails ? (
        <>
          <Contrail from={EXHAUST_L} frame={abs} stopFrame={leftStop} />
          <Contrail from={EXHAUST_R} frame={abs} stopFrame={rightStop} />
        </>
      ) : null}
    </group>
  </Scene3D>
);

/** Shot 1: fade up above the clouds; the 767 cruises toward camera, slow push-in. */
export const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(1);
  const { durationInFrames: d } = shotByNumber(1);
  const p = lerp(f, 0, d, 0, 1, Easing.out(Easing.quad));
  const fadeIn = interpolate(f, [0, 20], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ opacity: fadeIn }}>
        <CruiseScene camera={{ position: mix3(p, [95, 9, -48], [78, 6, -38]), target: [0, 0, 0], fov: 36 }} abs={abs} />
      </AbsoluteFill>
      <DateBox text="23 JULY 1983 · OVER ONTARIO" from={12} />
    </AbsoluteFill>
  );
};

/** Shot 2: tracking alongside; the data box fills in on the words. */
export const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(2);
  const { durationInFrames: d } = shotByNumber(2);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  const alt = local(2, "S2:fortyone");
  const people = local(2, "S2:sixtynine");
  const rows = [
    { label: "AIRCRAFT", value: "BOEING 767" },
    ...(f >= alt ? [{ label: "ALTITUDE", value: "41,000 ft" }] : []),
    ...(f >= people ? [{ label: "ON BOARD", value: "69" }] : []),
  ];
  return (
    <AbsoluteFill>
      <CruiseScene
        camera={{ position: mix3(p, [30, 4, -62], [-12, 2, -58]), target: mix3(p, [6, 0, 0], [-2, 0, 0]), fov: 38 }}
        abs={abs}
      />
      <DataBox rows={rows} from={local(2, "S2:boeing")} />
    </AbsoluteFill>
  );
};

/** SVG fuel gauge: the needle falls to empty. */
const FuelGauge: React.FC<{ value: number }> = ({ value }) => {
  // value 0..1 maps to −120°..+120°
  const a = -120 + 240 * value;
  return (
    <svg width={620} height={620} viewBox="-310 -310 620 620">
      <circle r={290} fill="#111418" stroke="#3a3f46" strokeWidth={14} />
      <circle r={250} fill="#0b0d10" />
      {Array.from({ length: 9 }, (_, i) => {
        const t = -120 + i * 30;
        const r = (t * Math.PI) / 180;
        return (
          <line
            key={i}
            x1={Math.sin(r) * 200}
            y1={-Math.cos(r) * 200}
            x2={Math.sin(r) * 240}
            y2={-Math.cos(r) * 240}
            stroke={i === 0 ? colors.redBright : "#d6dbe0"}
            strokeWidth={i % 2 ? 6 : 10}
          />
        );
      })}
      <text x={-128} y={92} textAnchor="middle" fill={colors.redBright} fontFamily={fonts.mono} fontSize={56} fontWeight={600}>
        E
      </text>
      <text x={128} y={92} textAnchor="middle" fill="#d6dbe0" fontFamily={fonts.mono} fontSize={56} fontWeight={600}>
        F
      </text>
      <text x={0} y={175} textAnchor="middle" fill="#d6dbe0" fontFamily={fonts.mono} fontSize={40} letterSpacing={6}>
        FUEL
      </text>
      <g transform={`rotate(${a})`}>
        <polygon points="-10,20 10,20 3,-215 -3,-215" fill={colors.amber} />
      </g>
      <circle r={26} fill="#3a3f46" />
    </svg>
  );
};

/** Shot 3: the left engine spools down; cut to the right one; then the fuel gauge falls to zero. */
export const Shot3: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(3);
  const shot = shotByNumber(3);
  const [cutRight, cutGauge] = shot.beats.map((b) => b.at);
  const leftStop = LEFT_STOP();
  const rightStop = RIGHT_STOP();
  const engines = abs < leftStop + 30 ? (abs < leftStop ? "2" : "2 → 1") : abs < rightStop + 30 ? "1" : "0";
  const color = engines === "0" ? colors.redBright : engines === "2" ? colors.white : colors.amber;
  if (f >= cutGauge) {
    const g = f - cutGauge;
    const v = interpolate(g, [0, 26], [0.42, 0], { ...clamp, easing: Easing.in(Easing.cubic) });
    const shake = g > 26 && g < 34 ? Math.sin(g * 4) * 3 : 0;
    return (
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, #1d2330 0%, #07090d 70%)" }}>
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 60 }}>
          <div style={{ rotate: `${shake}deg` }}>
            <FuelGauge value={v} />
          </div>
        </AbsoluteFill>
        <DataBox rows={[{ label: "FUEL", value: "0", color: colors.redBright }]} />
      </AbsoluteFill>
    );
  }
  const right = f >= cutRight;
  const p = right ? lerp(f, cutRight, cutGauge, 0, 1) : lerp(f, 0, cutRight, 0, 1);
  const cam: CameraSpec = right
    ? { position: mix3(p, [16, -1.2, 19], [14, -1.6, 17]), target: [0.5, -2.8, 7.9], fov: 34 }
    : { position: mix3(p, [17, -1, -19], [14, -1.5, -16.5]), target: [0.5, -2.8, -7.9], fov: 34 };
  return (
    <AbsoluteFill>
      <CruiseScene camera={cam} abs={abs} leftStop={leftStop} rightStop={rightStop} />
      <DataBox rows={[{ label: "ENGINES", value: engines, color }]} />
    </AbsoluteFill>
  );
};

/** Shot 4: wide; the jet tiny and silent against a huge sunset sky. */
export const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(4);
  const { durationInFrames: d } = shotByNumber(4);
  const p = lerp(f, 0, d, 0, 1, Easing.linear);
  const how = useEnter(local(4, "S6:how"), 200, 20);
  return (
    <AbsoluteFill>
      <CruiseScene
        camera={{ position: [260, 70, -330], target: mix3(p, [0, 20, 0], [0, 14, 0]), fov: 26 }}
        abs={abs}
        leftStop={LEFT_STOP()}
        rightStop={RIGHT_STOP()}
        sky={SKY_DUSK}
        fog={FOG_DUSK}
        contrails={false}
        jetPos={[0, -p * 6, 0]}
        jetRot={[0, 0, -0.04]}
      />
      <AbsoluteFill style={{ alignItems: "center", top: 150 }}>
        <div style={{ opacity: how, translate: `0px ${interpolate(how, [0, 1], [-20, 0])}px`, height: "fit-content" }}>
          <ParchmentCard style={{ fontSize: 76, fontWeight: 700, letterSpacing: 10 }}>HOW?</ParchmentCard>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Shot 5 (music only): title card; the silent glider crosses the dusk sky. */
export const Shot5: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(5);
  const { durationInFrames: d } = shotByNumber(5);
  const p = lerp(f, 0, d, 0, 1, Easing.linear);
  const title = useEnter(10, 200, 30);
  const sub = useEnter(34, 200, 30);
  const out = interpolate(f, [d - 12, d], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ opacity: out }}>
        <CruiseScene
          camera={{ position: [0, -10, -160], target: [0, 4, 0], fov: 40 }}
          abs={abs}
          leftStop={LEFT_STOP()}
          rightStop={RIGHT_STOP()}
          sky={SKY_DUSK}
          fog={FOG_DUSK}
          contrails={false}
          jetPos={[-70 + p * 120, 30 - p * 8, 0]}
          jetRot={[0, 0, -0.05]}
        />
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 300 }}>
          <div style={{ opacity: title, scale: String(interpolate(title, [0, 1], [0.94, 1])) }}>
            <ParchmentCard style={{ textAlign: "center", padding: "24px 70px 30px" }}>
              <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 112, letterSpacing: 14, lineHeight: 1, marginRight: -14 }}>
                THE GIMLI GLIDER
              </div>
              <div style={{ opacity: sub, fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 500, fontSize: 40, marginTop: 14 }}>
                A unit mix-up left a passenger jet
                <br />
                with no fuel at 41,000 feet.
              </div>
            </ParchmentCard>
          </div>
        </AbsoluteFill>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Shot 6: a flight strip slides in on the navy grid. */
export const Shot6: React.FC = () => {
  const p = useEnter(0, 200, 22);
  const rows: [string, string][] = [
    ["AIRCRAFT", "BOEING 767-200 · C-GAUN"],
    ["ROUTE", "MONTREAL → OTTAWA → EDMONTON"],
    ["DATE", "23 JULY 1983"],
  ];
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div
          style={{
            translate: `${interpolate(p, [0, 1], [1500, 0])}px 0px`,
            rotate: `${interpolate(p, [0, 1], [4, -1])}deg`,
            display: "flex",
            background: colors.parchment,
            border: `2px solid ${colors.ink}`,
            boxShadow: "10px 14px 0 rgba(0,0,0,0.35)",
            width: 1300,
          }}
        >
          <div
            style={{
              width: 150,
              background: colors.tail,
              borderRight: `2px solid ${colors.ink}`,
              display: "flex",
              justifyContent: "center",
              alignItems: "center",
            }}
          >
            <PlaneIcon size={96} color={colors.white} />
          </div>
          <div style={{ padding: "34px 50px", fontFamily: fonts.serif, color: colors.ink, flex: 1 }}>
            <div style={{ fontFamily: fonts.mono, fontSize: 30, letterSpacing: 8, opacity: 0.6 }}>FLIGHT</div>
            <div style={{ fontSize: 92, fontWeight: 700, letterSpacing: 4, lineHeight: 1.05 }}>AIR CANADA 143</div>
            <div style={{ height: 3, background: colors.ink, margin: "16px 0 20px" }} />
            {rows.map(([k, v]) => (
              <div key={k} style={{ display: "flex", fontFamily: fonts.mono, fontSize: 36, lineHeight: 1.55 }}>
                <span style={{ width: 220, opacity: 0.6 }}>{k}</span>
                <span style={{ fontWeight: 600 }}>{v}</span>
              </div>
            ))}
          </div>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Simple top-down airliner silhouette. */
export const PlaneIcon: React.FC<{ size: number; color: string; rotate?: number }> = ({ size, color, rotate = 0 }) => (
  <svg width={size} height={size} viewBox="-50 -50 100 100" style={{ rotate: `${rotate}deg` }}>
    <path
      d="M 0 -46 C 5 -46 6 -38 6 -30 L 6 -10 L 44 10 L 44 17 L 6 6 L 5 30 L 16 38 L 16 43 L 0 39 L -16 43 L -16 38 L -5 30 L -6 6 L -44 17 L -44 10 L -6 -10 L -6 -30 C -6 -38 -5 -46 0 -46 Z"
      fill={color}
    />
  </svg>
);

/** Shot 7: "A MIRACLE STORY", then "…and it is one." */
export const Shot7: React.FC = () => {
  const f = useCurrentFrame();
  const second = useEnter(local(7, "S8:is"), 200, 20);
  const glow = 0.5 + 0.5 * Math.sin(f / 14);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", gap: 40 }}>
        <ParchmentCard
          from={0}
          style={{
            fontSize: 110,
            fontWeight: 700,
            letterSpacing: 10,
            padding: "30px 80px",
            boxShadow: `0 0 ${50 + glow * 40}px rgba(242, 194, 48, ${0.35 + glow * 0.2}), 6px 8px 0 rgba(0,0,0,0.35)`,
          }}
        >
          A MIRACLE STORY
        </ParchmentCard>
        <div
          style={{
            opacity: second,
            translate: `0px ${interpolate(second, [0, 1], [20, 0])}px`,
            fontFamily: fonts.serif,
            fontStyle: "italic",
            fontSize: 56,
            color: colors.parchment,
          }}
        >
          …and it is one.
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Shot 8: a case file slides in and opens: PROJECT POST-MORTEM. */
export const Shot8: React.FC = () => {
  const f = useCurrentFrame();
  const slide = useEnter(0, 200, 22);
  const openAt = local(8, "S9:postmortem");
  const open = interpolate(f, [openAt - 14, openAt + 4], [0, 1], { ...clamp, easing: ease });
  const stamp = useEnter(local(8, "S10"), 12, 16);
  const rows = [
    ["PROJECT", "AIR CANADA FLIGHT 143"],
    ["AIRCRAFT", "BOEING 767-200"],
    ["DATE", "23 JULY 1983"],
    ["STATUS", "OUT OF FUEL"],
  ];
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div
          style={{
            position: "relative",
            width: 1100,
            height: 640,
            translate: `${interpolate(slide, [0, 1], [-1400, 0])}px 0px`,
            rotate: `${interpolate(slide, [0, 1], [-6, -1.5])}deg`,
          }}
        >
          <div style={{ position: "absolute", inset: 0, background: "#b8945a", border: `2px solid ${colors.ink}`, boxShadow: "10px 14px 0 rgba(0,0,0,0.35)" }} />
          <div style={{ position: "absolute", top: -44, left: 40, width: 280, height: 46, background: "#b8945a", border: `2px solid ${colors.ink}`, borderBottom: "none" }} />
          <div
            style={{
              position: "absolute",
              inset: "40px 50px",
              background: colors.parchment,
              border: `2px solid ${colors.ink}`,
              padding: "40px 56px",
              fontFamily: fonts.serif,
              color: colors.ink,
            }}
          >
            <div style={{ fontSize: 66, fontWeight: 700, letterSpacing: 4 }}>PROJECT POST-MORTEM</div>
            <div style={{ height: 3, background: colors.ink, margin: "14px 0 26px" }} />
            {rows.map(([k, v]) => (
              <div key={k} style={{ display: "flex", fontFamily: fonts.mono, fontSize: 38, lineHeight: 1.6 }}>
                <span style={{ width: 260, opacity: 0.65 }}>{k}:</span>
                <span style={{ fontWeight: 600, color: k === "STATUS" ? colors.red : colors.ink }}>{v}</span>
              </div>
            ))}
            <div
              style={{
                position: "absolute",
                right: 60,
                bottom: 50,
                border: `6px solid ${colors.redBright}`,
                color: colors.redBright,
                fontFamily: fonts.mono,
                fontWeight: 600,
                fontSize: 44,
                padding: "6px 22px",
                rotate: "-12deg",
                opacity: stamp,
                scale: String(interpolate(stamp, [0, 1], [1.8, 1])),
              }}
            >
              LET'S DO ONE
            </div>
          </div>
          <div
            style={{
              position: "absolute",
              inset: 0,
              background: "#c9a466",
              border: `2px solid ${colors.ink}`,
              transformOrigin: "left center",
              transform: `perspective(2400px) rotateY(${-open * 115}deg)`,
              backfaceVisibility: "hidden",
              display: "flex",
              justifyContent: "center",
              alignItems: "center",
              fontFamily: fonts.mono,
              fontSize: 54,
              fontWeight: 600,
              color: colors.ink,
              letterSpacing: 6,
            }}
          >
            CASE FILE · 1983
          </div>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Icons for shot 9. */
const GaugeIcon: React.FC = () => (
  <svg width={240} height={240} viewBox="-60 -60 120 120">
    <circle r={52} fill="#9aa1a8" stroke={colors.ink} strokeWidth={5} />
    <circle r={42} fill={colors.white} stroke={colors.ink} strokeWidth={2} />
    {Array.from({ length: 7 }, (_, i) => {
      const r = ((-120 + i * 40) * Math.PI) / 180;
      return <line key={i} x1={Math.sin(r) * 30} y1={-Math.cos(r) * 30} x2={Math.sin(r) * 38} y2={-Math.cos(r) * 38} stroke={colors.ink} strokeWidth={3} />;
    })}
    <text y={14} textAnchor="middle" fill={colors.ink} fontFamily={fonts.mono} fontSize={22} fontWeight={600}>
      - - -
    </text>
    <g fill="none" stroke={colors.ink} strokeWidth={2} strokeLinejoin="round" strokeLinecap="round" opacity={0.85}>
      <path d="M -34 -22 L -12 -6 L -18 6 L 6 20 L 28 30" />
      <path d="M -12 -6 L 4 -20 L 12 -36" />
      <path d="M -18 6 L -34 14" />
      <path d="M 6 20 L 10 38" />
    </g>
  </svg>
);
const CalculatorIcon: React.FC = () => (
  <svg width={240} height={240} viewBox="0 0 120 120">
    <rect x={22} y={6} width={76} height={108} rx={8} fill="#2b3038" stroke={colors.ink} strokeWidth={5} />
    <rect x={32} y={16} width={56} height={24} fill="#9fb59a" />
    {[0, 1, 2].map((r) =>
      [0, 1, 2].map((c) => <rect key={`${r}${c}`} x={33 + c * 19} y={50 + r * 19} width={14} height={14} rx={2} fill={colors.parchment} />),
    )}
  </svg>
);
const NumberIcon: React.FC = () => (
  <svg width={240} height={240} viewBox="0 0 120 120">
    <rect x={18} y={6} width={84} height={108} fill="#f4efe2" stroke={colors.ink} strokeWidth={5} />
    {[24, 40, 72, 88].map((y) => (
      <line key={y} x1={30} y1={y} x2={90} y2={y} stroke="#9a9a9a" strokeWidth={4} />
    ))}
    <text x={60} y={63} textAnchor="middle" fontFamily={fonts.mono} fontSize={22} fontWeight={600} fill={colors.ink}>
      1.77
    </text>
    <ellipse cx={60} cy={56} rx={34} ry={15} fill="none" stroke={colors.redBright} strokeWidth={5} />
  </svg>
);

const Tab: React.FC<{ text: string; from: number; icon: React.ReactNode; red?: boolean }> = ({ text, from, icon, red }) => {
  const p = useEnter(from, 14, 20);
  return (
    <div
      style={{
        opacity: Math.min(1, p * 2),
        translate: `0px ${interpolate(p, [0, 1], [60, 0])}px`,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        gap: 18,
      }}
    >
      {icon}
      <ParchmentCard style={{ fontSize: 50, fontWeight: 700, letterSpacing: 4, minWidth: 420, textAlign: "center", color: red ? colors.red : colors.ink }}>
        {text}
      </ParchmentCard>
    </div>
  );
};

/** Shot 9: three tabs on their words: a broken gauge, a calculator, one number. */
export const Shot9: React.FC = () => (
  <GridBackground>
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "row", gap: 50, paddingBottom: 80 }}>
      <Tab text="A BROKEN GAUGE" from={local(9, "S11:gauge") - 4} icon={<GaugeIcon />} />
      <Tab text="A CALCULATOR" from={local(9, "S11:calculator") - 4} icon={<CalculatorIcon />} />
      <Tab text="ONE NUMBER" from={local(9, "S11:number") - 4} icon={<NumberIcon />} red />
    </AbsoluteFill>
  </GridBackground>
);
