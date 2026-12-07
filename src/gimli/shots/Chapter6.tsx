import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { shotByNumber } from "../data";
import { CanadaMap, PLACES, useCanadaMap } from "../map";
import { Airfield, DRAG_X0, DRAG_X1, RWY_L_Z, RWY_R_Z, RWY_W } from "../three/Airfield";
import { Cockpit } from "../three/Cockpit";
import { Jet767 } from "../three/Jet767";
import { Sailplane } from "../three/Sailplane";
import { CloudLayer, SKY_CRUISE } from "../three/Sky";
import { CameraSpec, Scene3D, toScreen } from "../three/World";
import { colors, fonts } from "../theme";
import { GridBackground, Label, ParchmentCard, useEnter } from "../ui";
import { CruiseScene, useAbs } from "./Chapter1";
import { ChapterCard, clamp, lerp, local, mix3, PlaneIcon } from "./common";

const ease = Easing.inOut(Easing.cubic);
type P = [number, number];
const GREEN = "#3fae5a";

/** Fade-and-rise; uses transform so it never overrides a `translate` used for centering. */
const rise = (p: number): React.CSSProperties => ({ opacity: p, transform: `translateY(${interpolate(p, [0, 1], [24, 0])}px)` });

const TopCard: React.FC<{ text: React.ReactNode; p: number; size?: number; color?: string; top?: number }> = ({ text, p, size = 54, color, top = 80 }) => (
  <AbsoluteFill style={{ alignItems: "center", top }}>
    <div style={{ ...rise(p), height: "fit-content" }}>
      <ParchmentCard style={{ fontSize: size, fontWeight: 700, letterSpacing: 4, color }}>{text}</ParchmentCard>
    </div>
  </AbsoluteFill>
);

/** Big kinetic LUCK #n card with a slow push. */
const LuckCard: React.FC<{ n: number; p: number; z: number }> = ({ n, p, z }) => (
  <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
    <div style={{ opacity: p, scale: String(z * interpolate(p, [0, 1], [0.85, 1])) }}>
      <ParchmentCard style={{ textAlign: "center", padding: "34px 90px" }}>
        <div style={{ fontSize: 150, fontWeight: 700, letterSpacing: 14, color: GREEN }}>
          LUCK <span style={{ color: colors.ink }}>#{n}</span>
        </div>
      </ParchmentCard>
    </div>
  </AbsoluteFill>
);

/** Shot 72: chapter card, then LUCK #1. */
export const Shot72: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(72);
  const p = useEnter(18, 12, 20);
  return (
    <GridBackground>
      <LuckCard n={1} p={p} z={lerp(f, 0, d, 1, 1.06, Easing.linear)} />
      <ChapterCard number={5} title="GLIDER MATH" outAt={16} />
    </GridBackground>
  );
};

/** Shot 73: a sailplane soaring; it dissolves into the 767 in the same pose. */
export const Shot73: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(73);
  const { durationInFrames: d } = shotByNumber(73);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  const mix = interpolate(f, [d - 30, d - 8], [0, 1], { ...clamp, easing: ease });
  const cam: CameraSpec = { position: mix3(p, [40, 16, -68], [20, 13, -74]), target: [0, 0, 0], fov: 34 };
  return (
    <AbsoluteFill>
      <AbsoluteFill>
        <Scene3D camera={cam} sky={SKY_CRUISE} fog="#e9b47c" fogRange={[180, 1100]} sun={{ position: [-60, 30, -40], color: "#ffd2a0", intensity: 2.6 }}>
          <CloudLayer frame={abs} />
          <group scale={2.6} rotation={[0.04, 0, -0.06]}>
            <Sailplane />
          </group>
        </Scene3D>
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: mix }}>
        <CruiseScene camera={cam} abs={abs} leftStop={-1} rightStop={-1} contrails={false} jetRot={[0.04, 0, -0.06]} jet={{ rat: 1, ratSpin: abs * 0.9 }} />
      </AbsoluteFill>
      <div style={{ position: "absolute", top: 80, left: 80, ...rise(useEnter(local(73, "S104:pearson") - 4, 200, 16)) }}>
        <ParchmentCard style={{ fontSize: 46, fontWeight: 700, letterSpacing: 4, padding: "12px 30px" }}>
          PEARSON · GLIDER PILOT
        </ParchmentCard>
      </div>
    </AbsoluteFill>
  );
};

/** Shot 74: glide distance against airspeed; a dot feels its way to the peak. */
export const Shot74: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(74);
  const X0 = 360;
  const X1 = 1560;
  const Y0 = 820;
  const Y1 = 300;
  const peak = 0.55;
  const curve = (t: number) => 1 - Math.pow((t - peak) / 0.62, 2);
  const px = (t: number) => X0 + t * (X1 - X0);
  const py = (v: number) => Y0 - v * (Y0 - Y1 - 60);
  const draw = interpolate(f, [4, 34], [0, 1], { ...clamp, easing: ease });
  const pts = Array.from({ length: 61 }, (_, i) => i / 60).filter((t) => t <= draw + 1e-6);
  const path = pts.map((t, i) => `${i ? "L" : "M"} ${px(t).toFixed(1)} ${py(curve(t)).toFixed(1)}`).join(" ");
  // The dot overshoots either side before settling on the peak: "by feel".
  const g = Math.max(0, f - 36);
  const settle = Math.exp(-g / 22);
  const t = peak + 0.3 * Math.cos(g / 7) * settle * (f >= 36 ? 1 : 0) - (f < 36 ? 0.3 : 0);
  const dot = interpolate(f, [30, 38], [0, 1], clamp);
  const found = interpolate(f, [local(74, "S105:farthest") - 4, local(74, "S105:farthest") + 8], [0, 1], clamp);
  const feel = useEnter(local(74, "S105:feel") - 4, 200, 16);
  const z = lerp(f, 0, d, 1, 1.05, Easing.linear);
  return (
    <GridBackground>
      <AbsoluteFill style={{ scale: String(z) }}>
        <svg width={1920} height={1080}>
          <line x1={X0} y1={Y0} x2={X1 + 40} y2={Y0} stroke={colors.parchment} strokeWidth={4} />
          <line x1={X0} y1={Y0} x2={X0} y2={Y1 - 20} stroke={colors.parchment} strokeWidth={4} />
          <text x={(X0 + X1) / 2} y={Y0 + 60} textAnchor="middle" fontFamily={fonts.mono} fontSize={36} fill={colors.parchment}>
            AIRSPEED →
          </text>
          <text x={X0 - 40} y={(Y0 + Y1) / 2} textAnchor="middle" fontFamily={fonts.mono} fontSize={36} fill={colors.parchment} transform={`rotate(-90 ${X0 - 40} ${(Y0 + Y1) / 2})`}>
            GLIDE DISTANCE →
          </text>
          <path d={path} fill="none" stroke={colors.kg} strokeWidth={8} strokeLinecap="round" />
          {found > 0 ? (
            <line x1={px(peak)} y1={py(1)} x2={px(peak)} y2={Y0} stroke={GREEN} strokeWidth={4} strokeDasharray="12 10" opacity={found} />
          ) : null}
          <circle cx={px(t)} cy={py(curve(t))} r={22} fill={found > 0.5 ? GREEN : colors.amber} stroke={colors.white} strokeWidth={5} opacity={dot} />
        </svg>
        <div style={{ position: "absolute", left: px(peak), top: py(1) - 90, translate: "-50% -50%", ...rise(found) }}>
          <ParchmentCard style={{ fontSize: 50, fontWeight: 700, letterSpacing: 4, whiteSpace: "nowrap" }}>BEST GLIDE SPEED</ParchmentCard>
        </div>
        <div style={{ position: "absolute", right: 170, top: 250, fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 600, fontSize: 48, color: colors.parchment, ...rise(feel) }}>
          …mostly by feel
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Pencil notepad that writes rows on. */
const Notepad: React.FC<{ rows: { text: string; p: number; color?: string }[] }> = ({ rows }) => (
  <div
    style={{
      width: 520,
      background: "#f4efe2",
      backgroundImage: "repeating-linear-gradient(180deg, transparent 0 63px, rgba(80,110,160,0.3) 63px 65px)",
      border: `4px solid ${colors.ink}`,
      boxShadow: "12px 14px 0 rgba(0,0,0,0.4)",
      padding: "18px 34px 26px",
      fontFamily: fonts.mono,
      fontWeight: 600,
      fontSize: 40,
      color: colors.ink,
      lineHeight: "65px",
      rotate: "2deg",
    }}
  >
    {rows.map((r, i) => (
      <div key={i} style={{ color: r.color, whiteSpace: "nowrap", overflow: "hidden", width: `${Math.max(0, Math.min(1, r.p)) * 100}%` }}>
        {r.text}
      </div>
    ))}
  </div>
);

/** Shot 75: the first officer at work; his notepad. */
export const Shot75: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(75);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  const cam: CameraSpec = { position: mix3(p, [0.95, 1.5, -0.25], [0.85, 1.45, -0.05]), target: [0.0, 1.2, 0.62], fov: 58 };
  const pad = useEnter(10, 200, 18);
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky={SKY_CRUISE} fog="#000000" fogRange={[50, 200]} sun={{ position: [6, 8, -4], color: "#ffd9b0", intensity: 1.2 }}>
        <pointLight position={[0.3, 1.9, 0]} intensity={1.6} distance={4} color="#ffe2b8" />
        <Cockpit pilots screens={[0, 0, 0, 0, 0, 0]} standby={1} />
      </Scene3D>
      <div style={{ position: "absolute", left: 120, top: 220, ...rise(pad) }}>
        <Notepad
          rows={[
            { text: "QUINTAL'S MATH", p: interpolate(f, [12, 30], [0, 1], clamp) },
            { text: "HEIGHT LOST?", p: interpolate(f, [30, 48], [0, 1], clamp) },
            { text: "DISTANCE FLOWN?", p: interpolate(f, [48, 68], [0, 1], clamp) },
          ]}
        />
      </div>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ glide triangle */

const TA: P = [600, 300];
const TB: P = [1680, 700];
const TC: P = [600, 700];

/** Glide triangle: drop on the left (altimeter), distance along the bottom (radar), glide path as hypotenuse. */
const GlideTriangle: React.FC<{ glide: number; dist: number; drop: number; distText: number; dropText: number; tags: number }> = ({ glide, dist, drop, distText, dropText, tags }) => {
  const gp: P = [TA[0] + (TB[0] - TA[0]) * glide, TA[1] + (TB[1] - TA[1]) * glide];
  const ang = (Math.atan2(TB[1] - TA[1], TB[0] - TA[0]) * 180) / Math.PI;
  const hyp = Math.hypot(TB[0] - TA[0], TB[1] - TA[1]);
  return (
    <>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={TA[0]} y1={TA[1]} x2={TB[0]} y2={TB[1]} stroke={colors.parchment} strokeWidth={5} strokeDasharray={`${hyp}`} strokeDashoffset={hyp * (1 - glide)} />
        <line x1={TC[0]} y1={TC[1]} x2={TC[0] + (TB[0] - TC[0]) * dist} y2={TC[1]} stroke={colors.kg} strokeWidth={9} strokeLinecap="round" />
        <line x1={TA[0]} y1={TA[1]} x2={TA[0]} y2={TA[1] + (TC[1] - TA[1]) * drop} stroke={colors.lb} strokeWidth={9} strokeLinecap="round" />
        {drop > 0.99 ? <rect x={TC[0]} y={TC[1] - 34} width={34} height={34} fill="none" stroke={colors.parchment} strokeWidth={3} /> : null}
      </svg>
      <div style={{ position: "absolute", left: gp[0], top: gp[1], translate: "-50% -50%", rotate: `${ang + 90}deg`, opacity: glide > 0 ? 1 : 0 }}>
        <PlaneIcon size={110} color={colors.parchment} />
      </div>
      {/* leg values */}
      <div style={{ position: "absolute", left: (TC[0] + TB[0]) / 2, top: TC[1] + 66, translate: "-50% -50%", textAlign: "center", ...rise(distText) }}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 64, color: colors.kg }}>10 nm</div>
      </div>
      <div style={{ position: "absolute", left: TA[0] - 40, top: (TA[1] + TC[1]) / 2, translate: "-100% -50%", textAlign: "right", ...rise(dropText) }}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 64, color: colors.lb, whiteSpace: "nowrap" }}>−5,000 ft</div>
      </div>
      {/* where the numbers come from */}
      <div style={{ position: "absolute", left: (TC[0] + TB[0]) / 2, top: TC[1] + 128, translate: "-50% -50%", fontFamily: fonts.mono, fontSize: 32, color: colors.parchment, opacity: tags * 0.85 }}>
        FROM THE CONTROLLERS&apos; RADAR
      </div>
      <div style={{ position: "absolute", left: TA[0] - 40, top: (TA[1] + TC[1]) / 2 + 60, translate: "-100% -50%", fontFamily: fonts.mono, fontSize: 32, color: colors.parchment, opacity: drop > 0 ? 0.85 : 0, whiteSpace: "nowrap" }}>
        FROM THE ALTIMETER
      </div>
      <div style={{ position: "absolute", right: 120, top: 980 - 60, fontFamily: fonts.mono, fontSize: 24, color: colors.parchment, opacity: 0.5 }}>NOT TO SCALE</div>
    </>
  );
};

/** Slow zoom shared by shots 76 and 77, on absolute frames so it continues across the cut. */
const useTriZoom = (n: number) => {
  const abs = useAbs(n);
  const from = shotByNumber(76).from;
  const to = shotByNumber(77).from + shotByNumber(77).durationInFrames;
  return interpolate(abs, [from, to], [1, 1.08], clamp);
};

/** Shot 76: the glide triangle builds on the words. */
export const Shot76: React.FC = () => {
  const f = useCurrentFrame();
  const z = useTriZoom(76);
  const radar = local(76, "S107:radar");
  const alt = local(76, "S107:altimeter");
  const five = local(76, "S107:five");
  const ten = local(76, "S107:ten");
  return (
    <GridBackground>
      <AbsoluteFill style={{ scale: String(z), paddingBottom: 40 }}>
        <GlideTriangle
          glide={interpolate(f, [6, ten + 30], [0.02, 1], { ...clamp, easing: Easing.inOut(Easing.sin) })}
          dist={interpolate(f, [radar - 4, radar + 20], [0, 1], { ...clamp, easing: ease })}
          tags={interpolate(f, [radar, radar + 12], [0, 1], clamp)}
          drop={interpolate(f, [alt - 4, alt + 18], [0, 1], { ...clamp, easing: ease })}
          dropText={interpolate(f, [five - 4, five + 10], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) })}
          distText={interpolate(f, [ten - 4, ten + 10], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) })}
        />
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Shot 77: the same triangle; the ratio card lands. */
export const Shot77: React.FC = () => {
  const z = useTriZoom(77);
  const card = useEnter(local(77, "S108:glide") - 4, 200, 16);
  return (
    <GridBackground>
      <AbsoluteFill style={{ scale: String(z), paddingBottom: 40 }}>
        <GlideTriangle glide={1} dist={1} drop={1} tags={1} dropText={1} distText={1} />
      </AbsoluteFill>
      <AbsoluteFill style={{ alignItems: "center", top: 80 }}>
        <div style={{ ...rise(card), height: "fit-content" }}>
          <ParchmentCard style={{ textAlign: "center", padding: "16px 50px" }}>
            <div style={{ fontSize: 76, fontWeight: 700, letterSpacing: 6 }}>GLIDE RATIO ≈ 12 : 1</div>
            <div style={{ fontFamily: fonts.mono, fontSize: 30, marginTop: 4, opacity: 0.75 }}>1 ft DOWN FOR EVERY 12 ft FORWARD</div>
          </ParchmentCard>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/* ------------------------------------------------------------------ Manitoba map */

const MB_EXT = { west: -99.2, east: -94.6, south: 49.45, north: 51.45, pad: 0 };
/** Rough outline of Lake Winnipeg's south basin and the start of the north basin. */
const LAKE: [number, number][] = [
  [-96.85, 50.36], [-96.93, 50.42], [-96.96, 50.5], [-96.98, 50.6], [-96.99, 50.68], [-96.98, 50.8], [-96.99, 50.95], [-97.03, 51.08],
  [-97.1, 51.2], [-97.25, 51.35], [-97.45, 51.55], [-97.7, 51.8], [-95.6, 51.8], [-95.9, 51.5], [-96.2, 51.3], [-96.35, 51.12],
  [-96.3, 50.95], [-96.45, 50.8], [-96.55, 50.68], [-96.6, 50.56], [-96.72, 50.45],
];
const JET: [number, number] = [-96.35, 50.32];
const KM_PER_DEG_LAT = 111.2;

const GlideMap: React.FC<{ r: number; wpgRed: number; gimli: number; zoom?: number }> = ({ r, wpgRed, gimli, zoom = 1 }) => {
  const f = useCurrentFrame();
  const { project } = useCanadaMap(MB_EXT);
  const j = project(...JET);
  const top = project(JET[0], JET[1] + r / KM_PER_DEG_LAT);
  const rpx = Math.abs(j[1] - top[1]);
  const w = project(...PLACES.Winnipeg);
  const g = project(...PLACES.Gimli);
  const lake = LAKE.map((q) => project(...q));
  const pulse = gimli > 0 ? (f / 30) % 1 : 0;
  return (
    <CanadaMap extent={MB_EXT} zoom={zoom} focus={[(j[0] + g[0] + w[0]) / 3, (j[1] + g[1] + w[1]) / 3 - 30]}>
      <polygon points={lake.map((q) => q.join(",")).join(" ")} fill={colors.lake} stroke={colors.ink} strokeWidth={1.6} />
      <circle cx={j[0]} cy={j[1]} r={rpx} fill="rgba(63,174,90,0.14)" stroke={GREEN} strokeWidth={5} strokeDasharray="18 12" />
      <g>
        <circle cx={w[0]} cy={w[1]} r={16} fill={wpgRed > 0.5 ? colors.redBright : colors.ink} stroke={colors.white} strokeWidth={4} />
        <text x={w[0]} y={w[1] + 58} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={40} fill={wpgRed > 0.5 ? colors.redBright : colors.ink}>
          WINNIPEG
        </text>
        {wpgRed > 0 ? (
          <g stroke={colors.redBright} strokeWidth={9} strokeLinecap="round" opacity={wpgRed}>
            <line x1={w[0] - 34} y1={w[1] - 34} x2={w[0] + 34} y2={w[1] + 34} />
            <line x1={w[0] + 34} y1={w[1] - 34} x2={w[0] - 34} y2={w[1] + 34} />
          </g>
        ) : null}
      </g>
      {gimli > 0 ? (
        <g opacity={gimli}>
          <circle cx={g[0]} cy={g[1]} r={18 + 34 * pulse} fill="none" stroke={GREEN} strokeWidth={5} opacity={1 - pulse} />
          <circle cx={g[0]} cy={g[1]} r={16} fill={GREEN} stroke={colors.white} strokeWidth={4} />
          <text x={g[0] - 30} y={g[1] + 12} textAnchor="end" fontFamily={fonts.mono} fontWeight={700} fontSize={42} fill={colors.ink}>
            GIMLI
          </text>
        </g>
      ) : null}
      <foreignObject x={j[0] - 50} y={j[1] - 50} width={100} height={100}>
        <div style={{ rotate: "-120deg" }}>
          <PlaneIcon size={100} color={colors.ink} />
        </div>
      </foreignObject>
    </CanadaMap>
  );
};

/** Shot 78: the glide circle shrinks; Winnipeg falls outside it. */
export const Shot78: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(78);
  const redAt = shot.beats[0].at;
  const r = interpolate(f, [0, local(78, "S109:far") + 6], [100, 60], { ...clamp, easing: ease });
  const wpgRed = interpolate(f, [redAt - 2, redAt + 6], [0, 1], clamp);
  const card = useEnter(local(78, "S109:far") - 4, 200, 16);
  return (
    <GridBackground>
      <GlideMap r={r} wpgRed={wpgRed} gimli={0} zoom={lerp(f, 0, shot.durationInFrames, 1, 1.06, Easing.linear)} />
      <TopCard text="WINNIPEG: OUT OF REACH" p={card} color={colors.redBright} />
    </GridBackground>
  );
};

/** Sepia "photo" of the old air force station; `closed` stamps it. */
const BaseCard: React.FC<{ p: number; closed?: number; caption?: number }> = ({ p, closed = 0, caption = 1 }) => (
  <div style={{ position: "relative", ...rise(p) }}>
    <div style={{ background: "#efe6cf", padding: "22px 22px 90px", border: `3px solid ${colors.ink}`, boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", rotate: "-1.5deg" }}>
      <svg width={880} height={460} viewBox="0 0 880 460" style={{ display: "block", filter: "sepia(0.7) contrast(0.95)" }}>
        <rect width={880} height={460} fill="#b9c7cf" />
        <rect y={300} width={880} height={160} fill="#9a9a6a" />
        <rect y={330} width={880} height={36} fill="#6f6f68" />
        {[60, 280, 500].map((x) => (
          <g key={x}>
            <rect x={x} y={190} width={190} height={115} fill="#8d8f86" stroke="#3a3a36" strokeWidth={3} />
            <path d={`M ${x} 190 Q ${x + 95} 120 ${x + 190} 190 Z`} fill="#77796f" stroke="#3a3a36" strokeWidth={3} />
            <rect x={x + 55} y={235} width={80} height={70} fill="#3d3f3a" />
          </g>
        ))}
        <rect x={740} y={150} width={16} height={155} fill="#3a3a36" />
        <rect x={720} y={130} width={56} height={34} fill="#5a5c55" stroke="#3a3a36" strokeWidth={3} />
        <line x1={830} y1={90} x2={830} y2={305} stroke="#3a3a36" strokeWidth={5} />
        <rect x={832} y={92} width={40} height={26} fill="#a33" />
        <rect x={250} y={370} width={380} height={56} fill="#e8e1cc" stroke="#3a3a36" strokeWidth={3} />
        <text x={440} y={408} textAnchor="middle" fontFamily={fonts.serif} fontWeight={700} fontSize={30} fill="#3a3a36" letterSpacing={3}>
          RCAF STATION GIMLI
        </text>
      </svg>
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 22, textAlign: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 46, letterSpacing: 4, color: colors.ink, opacity: caption }}>
        QUINTAL · EX-RCAF GIMLI
      </div>
    </div>
    {closed > 0 ? (
      <div
        style={{
          position: "absolute",
          left: "50%",
          top: "42%",
          translate: "-50% -50%",
          rotate: "-12deg",
          scale: String(interpolate(closed, [0, 1], [1.8, 1])),
          opacity: closed,
          border: `10px solid ${colors.redBright}`,
          color: colors.redBright,
          fontFamily: fonts.serif,
          fontWeight: 700,
          fontSize: 150,
          letterSpacing: 14,
          padding: "0 40px",
          background: "rgba(244,239,226,0.8)",
        }}
      >
        CLOSED
      </div>
    ) : null}
  </div>
);

/** Shot 79: LUCK #2; beat: the old air force station; beat: Gimli inside the glide circle. */
export const Shot79: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(79);
  const [baseAt, mapAt] = shot.beats.map((b) => b.at);
  const luck = useEnter(2, 12, 20);
  const base = useEnter(baseAt, 200, 18);
  const gimli = interpolate(f, [mapAt + 4, mapAt + 14], [0, 1], clamp);
  const card = useEnter(mapAt + 6, 200, 16);
  if (f >= mapAt) {
    return (
      <GridBackground>
        <GlideMap r={60} wpgRed={1} gimli={gimli} zoom={lerp(f, mapAt, shot.durationInFrames, 1.06, 1.12, Easing.linear)} />
        <TopCard text="GIMLI, MANITOBA" p={card} />
      </GridBackground>
    );
  }
  if (f >= baseAt) {
    return (
      <GridBackground>
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 70, scale: String(lerp(f, baseAt, mapAt, 1, 1.05, Easing.linear)) }}>
          <BaseCard p={base} />
        </AbsoluteFill>
      </GridBackground>
    );
  }
  return (
    <GridBackground>
      <LuckCard n={2} p={luck} z={lerp(f, 0, baseAt, 1, 1.05, Easing.linear)} />
    </GridBackground>
  );
};

/* ------------------------------------------------------------------ the airfield */

export const AIR_FOG = "#e2c799";
export const FieldScene: React.FC<{ camera: CameraSpec; frame: number; children?: React.ReactNode }> = ({ camera, frame, children }) => (
  <Scene3D logDepth supersample camera={{ far: 30000, ...camera }} fog={AIR_FOG} fogRange={[3000, 16000]} sun={{ position: [-40, 30, 30], color: "#ffd59a", intensity: 2.4 }}>
    <Airfield frame={frame} />
    {children}
  </Scene3D>
);

/** Shot 80: aerial, two long runways on the prairie. */
export const Shot80: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(80);
  const { durationInFrames: d } = shotByNumber(80);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  const cam: CameraSpec = { position: mix3(p, [-1900, 950, -1500], [-1750, 860, -1350]), target: [0, 0, 0], fov: 42 };
  const a = toScreen(cam, [300, 0, RWY_L_Z]);
  const b = toScreen(cam, [300, 0, RWY_R_Z]);
  return (
    <AbsoluteFill>
      <FieldScene camera={cam} frame={abs} />
      <Label text="TWO 6,800 ft RUNWAYS" sub="(2,070 m)" x={Math.min(1450, (a[0] + b[0]) / 2 + 200)} y={210} pinX={b[0]} pinY={b[1]} from={4} fontSize={46} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <circle cx={a[0]} cy={a[1]} r={9 * interpolate(f, [4, 10], [0, 1], clamp)} fill={colors.redBright} stroke={colors.white} strokeWidth={3} />
      </svg>
    </AbsoluteFill>
  );
};

/** Shot 81: the station card gets a CLOSED stamp. */
export const Shot81: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(81);
  const closedAt = local(81, "S115:closed");
  const closed = interpolate(f, [closedAt - 4, closedAt + 4], [0, 1], { ...clamp, easing: Easing.out(Easing.back(2)) });
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 70, scale: String(lerp(f, 0, d, 1.03, 1.08, Easing.linear)) }}>
        <BaseCard p={useEnter(0, 200, 10)} closed={closed} caption={0} />
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Shot 82: push in on the drag strip and its guardrail. */
export const Shot82: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(82);
  const { durationInFrames: d } = shotByNumber(82);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  const cam: CameraSpec = { position: mix3(p, [DRAG_X0 - 190, 80, RWY_L_Z - 230], [DRAG_X0 - 110, 48, RWY_L_Z - 150]), target: [DRAG_X0 + 200, 0, RWY_L_Z], fov: 42 };
  const rail = toScreen(cam, [(DRAG_X0 + DRAG_X1) / 2, 1, RWY_L_Z]);
  return (
    <AbsoluteFill>
      <FieldScene camera={cam} frame={abs} />
      <Label text="NOW A DRAG STRIP" sub="GUARDRAIL DOWN THE MIDDLE" x={Math.min(1450, rail[0] + 120)} y={210} pinX={rail[0]} pinY={rail[1]} from={local(82, "S116:drag") - 8} fontSize={46} />
    </AbsoluteFill>
  );
};

/** Shot 83: ground level on race day: cars lined up, a banner. */
export const Shot83: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(83);
  const { durationInFrames: d } = shotByNumber(83);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  const zEdge = RWY_L_Z - RWY_W / 2;
  const cam: CameraSpec = { position: mix3(p, [DRAG_X0 + 22, 2.4, zEdge + 6], [DRAG_X0 + 30, 2.3, zEdge + 4]), target: [DRAG_X0 + 90, 2.4, zEdge - 18], fov: 55 };
  const card = useEnter(local(83, "S117:family") - 4, 200, 16);
  return (
    <AbsoluteFill>
      <FieldScene camera={cam} frame={abs} />
      <TopCard text="FAMILY DAY AT THE RACE TRACK" p={card} />
    </AbsoluteFill>
  );
};

/** Shot 84: campers, kids on bikes, barbecue smoke. */
export const Shot84: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(84);
  const { durationInFrames: d } = shotByNumber(84);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  const zEdge = RWY_L_Z - RWY_W / 2;
  const cam: CameraSpec = { position: mix3(p, [DRAG_X0 + 128, 1.9, zEdge + 4], [DRAG_X0 + 136, 1.8, zEdge + 3]), target: [DRAG_X0 + 152, 1.6, zEdge - 32], fov: 55 };
  return (
    <AbsoluteFill>
      <FieldScene camera={cam} frame={abs} />
    </AbsoluteFill>
  );
};

/** The 767 on final, coming in silently from +x toward the drag strip. */
const approach = (abs: number) => {
  const a = shotByNumber(85).from;
  const b = shotByNumber(86).from + shotByNumber(86).durationInFrames;
  const t = interpolate(abs, [a, b], [0, 1], clamp);
  const x = interpolate(t, [0, 1], [7500, 3200]);
  return { x, y: x * 0.09 };
};

const ApproachScene: React.FC<{ camera: CameraSpec; abs: number }> = ({ camera, abs }) => {
  const j = approach(abs);
  return (
    <FieldScene camera={camera} frame={abs}>
      <group position={[j.x, j.y, RWY_L_Z]} rotation={[0, Math.PI, -0.05]}>
        <Jet767 rat={1} ratSpin={abs * 0.9} />
      </group>
    </FieldScene>
  );
};

/** Shot 85: low angle from the strip; the jet a silent speck in the evening sky. */
export const Shot85: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(85);
  const { durationInFrames: d } = shotByNumber(85);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  const zEdge = RWY_L_Z - RWY_W / 2;
  const j = approach(abs);
  const cam: CameraSpec = { position: [DRAG_X0 + 95, 1.4, zEdge - 3], target: mix3(p, [j.x, j.y * 0.75, RWY_L_Z + 300], [j.x, j.y * 0.8, RWY_L_Z + 250]), fov: 44 };
  const s = toScreen(cam, [j.x, j.y, RWY_L_Z]);
  const ring = interpolate(f, [10, 24], [0, 1], clamp);
  return (
    <AbsoluteFill>
      <ApproachScene camera={cam} abs={abs} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <circle cx={s[0]} cy={s[1]} r={70 - 20 * ring} fill="none" stroke={colors.white} strokeWidth={4} opacity={ring * 0.8} strokeDasharray="10 8" />
      </svg>
      <div style={{ position: "absolute", left: s[0], top: s[1] - 110, translate: "-50% -50%", ...rise(useEnter(local(85, "S119:no") - 6, 200, 16)) }}>
        <ParchmentCard style={{ fontSize: 40, fontWeight: 700, letterSpacing: 4, padding: "8px 24px", whiteSpace: "nowrap" }}>NO ENGINE NOISE</ParchmentCard>
      </div>
    </AbsoluteFill>
  );
};

/** Shot 86: the speck grows; the crowd, backs turned, hasn't looked up. */
export const Shot86: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(86);
  const { durationInFrames: d } = shotByNumber(86);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  const zEdge = RWY_L_Z - RWY_W / 2;
  const j = approach(abs);
  const cam: CameraSpec = { position: mix3(p, [DRAG_X0 + 60, 2.2, zEdge - 40], [DRAG_X0 + 66, 2.1, zEdge - 36]), target: [j.x * 0.5, j.y * 0.45, RWY_L_Z + 120], fov: 48 };
  return (
    <AbsoluteFill>
      <ApproachScene camera={cam} abs={abs} />
    </AbsoluteFill>
  );
};
