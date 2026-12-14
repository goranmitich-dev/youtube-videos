import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Scene3D } from "../../gimli/three/World";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { useEnter } from "../../grid/ui";
import { shotByNumber } from "../data";
import { REMIND_FROM, remindClicks } from "../remind";
import { camAt, OrbitScene, Rocket, SalyutFlying, SoyuzFlying } from "../three/scenes";
import { Steppe } from "../three/Craft";
import { colors, fonts } from "../theme";
import { at, beatAt, ramp, shotLen, TopTag } from "./common";
import { PlaceDate } from "./Chapter1";
import { DockDiagram, StampBox } from "./Chapter2";
import { BeatTag } from "./Chapter3";
import { Calendar, INK, Navy, OUT } from "./parts";

const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;

/** Station and ship layout (as in chapter 2): Salyut port at x = S - 3.6, Soyuz nose at P + 4.8. */
const S_X = 6;
const DOCKED_P = S_X - 8.4;

/** 50: night launch at Baikonur: the rocket rises on its exhaust glow. */
const Shot50: React.FC = () => {
  const f = useCurrentFrame();
  const rise = Math.max(0, f - 20);
  const y = 0.004 * rise * rise;
  const cam = camAt({ position: [-60, 14, 90], target: [0, 22, 0], fov: 40 }, { position: [-56, 16, 86], target: [0, 26 + y * 0.5, 0], fov: 40 }, shotLen(50), f);
  return (
    <AbsoluteFill>
      <Scene3D camera={{ far: 3000, ...cam }} sky="linear-gradient(180deg, #04060d 0%, #0b1226 60%, #1b2340 100%)" fog="#0d1226" fogRange={[150, 1500]} sun={{ position: [-100, 80, 120], color: "#7d8fbf", intensity: 0.55 }}>
        <Steppe />
        <group position={[0, y, 0]}>
          <Rocket flame={ramp(f, 0, 14)} f={f} />
          <pointLight position={[0, -4, 4]} color="#ffb060" intensity={ramp(f, 0, 14) * 900} distance={80} decay={2} />
        </group>
      </Scene3D>
      <PlaceDate date="JUNE 6, 1971" place="BAIKONUR" placeFrom={30} />
    </AbsoluteFill>
  );
};

/** 51: Soyuz 11 closes on Salyut 1 and docks (small bump); beat: hard dock this time, the hatch opens. */
const Shot51: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(51, 0);
  const contact = 56;
  const approach = interpolate(f, [0, contact], [DOCKED_P - 9, DOCKED_P], { extrapolateRight: "clamp", easing: (x) => 1 - Math.pow(1 - x, 2) });
  const bump = f > contact ? Math.sin((f - contact) / 3) * 0.12 * Math.exp(-(f - contact) / 8) : 0;
  const cam = camAt({ position: [-4, 6, 26], target: [1, 0, 0], fov: 40 }, { position: [-2, 5, 24], target: [2, 0, 0], fov: 40 }, b, f);
  if (f >= b) {
    return (
      <Navy>
        <DockDiagram soft={1} latch={ramp(f, b + 4, b + 16)} hatch={ramp(f, b + 26, b + 44)} />
        <div style={{ position: "absolute", left: 960, top: 790, translate: "-50% 0", opacity: ramp(f, b + 14, b + 24), ...mono, fontSize: 44, letterSpacing: 4, color: colors.ok, whiteSpace: "nowrap" }}>HARD DOCK ✓</div>
        <TopTag from={b + 30} color={colors.ok}>
          HATCH OPEN
        </TopTag>
      </Navy>
    );
  }
  return (
    <AbsoluteFill>
      <OrbitScene camera={cam} spin={1.4}>
        <SalyutFlying position={[S_X, 0, 0]} lights={0.4} />
        <SoyuzFlying position={[approach - bump, 0, 0]} roll={0.3} />
      </OrbitScene>
      <TopTag from={4}>JUNE 7 · DOCKED</TopTag>
    </AbsoluteFill>
  );
};

/** Side cutaway of the station's inside (compartments as an outline). */
const StationCut: React.FC<{ haze?: number; shake?: number; f?: number; children?: React.ReactNode; p?: number }> = ({ haze = 0, shake = 0, f = 0, children, p = 1 }) => {
  const dx = shake * Math.sin(f * 2.3) * 6;
  const dy = shake * Math.cos(f * 3.1) * 4;
  const path = "M 230 470 L 330 470 L 330 430 L 620 430 L 680 380 L 1460 380 L 1460 430 L 1640 430 L 1640 650 L 1460 650 L 1460 700 L 680 700 L 620 650 L 330 650 L 330 610 L 230 610 Z";
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", opacity: p, transform: `translate(${dx}px, ${dy}px)` }}>
      <defs>
        <clipPath id="stationClip">
          <path d={path} />
        </clipPath>
      </defs>
      <path d={path} fill="rgba(233,241,251,0.07)" />
      <g clipPath="url(#stationClip)">
        <rect x={0} y={0} width={1920} height={1080} fill="#9a9a90" opacity={0.6 * haze} />
        {haze > 0
          ? [0, 1, 2, 3, 4].map((i) => (
              <ellipse key={i} cx={420 + i * 280 + Math.sin(f / 30 + i) * 40} cy={500 + (i % 2) * 70} rx={200} ry={60} fill="#c9c9bd" opacity={0.25 * haze} />
            ))
          : null}
        {children}
      </g>
      <path d={path} fill="none" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
      {[620, 1460].map((x) => (
        <line key={x} x1={x} y1={430} x2={x} y2={650} stroke={INK} strokeWidth={3} opacity={0.4} strokeDasharray="10 10" />
      ))}
      {shake > 0
        ? [-1, 1].map((s) => (
            <g key={s} opacity={shake}>
              {[0, 1, 2].map((k) => (
                <path key={k} d={`M ${s < 0 ? 180 - k * 26 : 1690 + k * 26} 470 q ${s * 14} 70 0 140`} fill="none" stroke={colors.gold} strokeWidth={5} strokeLinecap="round" />
              ))}
            </g>
          ))
        : null}
    </svg>
  );
};

/** 52: the empty station inside, a gray haze; beat: it thickens: smoky and stale. */
const Shot52: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(52, 0);
  return (
    <Navy>
      <StationCut haze={ramp(f, 10, 40, 0, 0.45) + ramp(f, b, b + 24, 0, 0.55)} f={f} />
      <BeatTag
        items={[
          { at: 2, text: "FIRST: THE AIR" },
          { at: b, text: "SMOKY AND STALE" },
        ]}
      />
    </Navy>
  );
};

/** Fan icon (blades turn with rot). */
const Fan: React.FC<{ x: number; y: number; r: number; rot: number; color: string; p?: number }> = ({ x, y, r, rot, color, p = 1 }) => (
  <g transform={`translate(${x} ${y})`} opacity={p}>
    <circle r={r} fill="rgba(233,241,251,0.06)" stroke={color} strokeWidth={6} />
    <g transform={`rotate(${rot})`}>
      {[0, 120, 240].map((a) => (
        <path key={a} transform={`rotate(${a})`} d={`M 0 0 C ${r * 0.2} ${-r * 0.3} ${r * 0.6} ${-r * 0.55} ${r * 0.75} ${-r * 0.2} C ${r * 0.6} ${r * 0.05} ${r * 0.25} ${r * 0.05} 0 0 Z`} fill={color} />
      ))}
    </g>
    <circle r={r * 0.12} fill={OUT} />
  </g>
);

/** 53: the fan replaced; a day back in the Soyuz while the air cleared. */
const Shot53: React.FC = () => {
  const f = useCurrentFrame();
  const swap = ramp(f, 14, 34);
  const back = useEnter(at(53, "S76:spent") - 4);
  return (
    <Navy>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <Fan x={560} y={480} r={150} rot={swap > 0.5 ? f * 9 : 0} color={swap > 0.5 ? colors.gold : "#8a8f99"} />
        <path d={`M 760 480 L ${760 + 420 * back} 480`} stroke={INK} strokeWidth={6} />
        {back > 0.95 ? <path d="M 1180 480 l -24 -16 l 0 32 Z" fill={INK} /> : null}
      </svg>
      <div style={{ position: "absolute", left: 560, top: 680, translate: "-50% 0", opacity: ramp(f, 30, 40), ...mono, fontSize: 36, letterSpacing: 4, color: colors.gold, whiteSpace: "nowrap" }}>NEW FAN</div>
      <div style={{ position: "absolute", left: 1430, top: 480, translate: "-50% -50%", opacity: back, background: "rgba(0,0,0,0.5)", border: `3px solid ${INK}`, padding: "18px 30px", ...mono, fontSize: 40, letterSpacing: 4, color: INK, textAlign: "center", lineHeight: 1.3 }}>
        BACK IN
        <br />
        THE SOYUZ
        <div style={{ fontSize: 30, color: colors.gold, marginTop: 6 }}>A DAY</div>
      </div>
      <TopTag from={4} size={44}>
        NEW FAN · A DAY BACK IN THE SOYUZ
      </TopTag>
    </Navy>
  );
};

/** Telescope with a spectrum drawing across (inset). */
const TelescopeInset: React.FC<{ p: number; draw: number }> = ({ p, draw }) => (
  <div style={{ position: "absolute", right: 90, top: 190, width: 620, height: 380, opacity: p, translate: `${(1 - p) * 120}px 0`, background: "rgba(7,11,24,0.92)", border: `3px solid ${INK}`, boxShadow: "12px 14px 0 rgba(0,0,0,0.45)" }}>
    <svg width={620} height={380} style={{ position: "absolute" }}>
      <g transform="translate(150 150) rotate(-24)" stroke={INK} strokeWidth={4} fill="rgba(233,241,251,0.1)">
        <rect x={-110} y={-34} width={220} height={68} rx={8} />
        <rect x={110} y={-42} width={30} height={84} rx={4} />
        <rect x={-150} y={-22} width={40} height={44} rx={4} />
      </g>
      <defs>
        <linearGradient id="spec" x1="0" x2="1">
          <stop offset="0" stopColor="#6a3cff" />
          <stop offset="0.25" stopColor="#3c7bff" />
          <stop offset="0.45" stopColor="#3ccf6e" />
          <stop offset="0.65" stopColor="#ffe14a" />
          <stop offset="0.82" stopColor="#ff8a3a" />
          <stop offset="1" stopColor="#e0403a" />
        </linearGradient>
      </defs>
      <rect x={40} y={270} width={540 * draw} height={44} fill="url(#spec)" />
      {[0.18, 0.31, 0.47, 0.6].map((x) => (x < draw ? <rect key={x} x={40 + 540 * x} y={270} width={5} height={44} fill="#05070f" /> : null))}
      <text x={40} y={352} fontFamily={fonts.mono} fontWeight={600} fontSize={22} fill={INK} letterSpacing={3}>
        ORION 1 · STAR SPECTRUM
      </text>
    </svg>
  </div>
);

/** 54: Salyut 1 in sunlight, lights on; beat: the Orion 1 telescope inset, a spectrum drawing across. */
const Shot54: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(54, 0);
  const cam = camAt({ position: [-10, 8, 34], target: [3, 0, 0], fov: 40 }, { position: [-4, 7, 32], target: [3, 0, 0], fov: 40 }, shotLen(54), f);
  return (
    <AbsoluteFill>
      <OrbitScene camera={cam} spin={1.5 + f * 0.0006}>
        <SalyutFlying position={[S_X, 0, 0]} lights={1} />
        <SoyuzFlying position={[DOCKED_P, 0, 0]} roll={0.3} />
      </OrbitScene>
      <TelescopeInset p={ramp(f, b, b + 14)} draw={ramp(f, b + 18, b + 90)} />
      <BeatTag
        items={[
          { at: 2, text: "DAY 2: WORK" },
          { at: b, text: "FIRST TELESCOPE RUN BY A CREW IN ORBIT", color: colors.gold },
        ]}
        size={42}
      />
    </AbsoluteFill>
  );
};

/** 55: medicine, plants, live TV. */
const Shot55: React.FC = () => {
  const f = useCurrentFrame();
  const q = (cue: string) => ramp(f, at(55, cue) - 4, at(55, cue) + 8);
  const a = q("S79:medical");
  const b = q("S79:plants");
  const c = q("S79:live");
  const blink = Math.floor(f / 10) % 2 === 0;
  return (
    <Navy>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g transform="translate(460 470)" opacity={a} stroke={INK} strokeWidth={6} fill="none" strokeLinejoin="round">
          <rect x={-110} y={-140} width={220} height={280} rx={10} fill="rgba(233,241,251,0.08)" />
          <path d="M -80 0 L -40 0 L -20 -50 L 10 60 L 30 -10 L 80 -10" stroke={colors.ok} />
          <path d="M -70 -100 L 70 -100 M -70 90 L 40 90" opacity={0.6} />
        </g>
        <g transform="translate(960 520)" opacity={b} stroke={INK} strokeWidth={6} strokeLinejoin="round">
          <path d="M -90 40 L 90 40 L 70 130 L -70 130 Z" fill="rgba(212,162,58,0.5)" />
          <path d={`M 0 40 L 0 ${-60 - 40 * b}`} stroke={colors.ok} fill="none" />
          <path d={`M 0 -30 C -70 -60 -90 -120 -60 -130 C -30 -110 -10 -70 0 -30 Z`} fill={colors.ok} />
          <path d={`M 0 -60 C 60 -90 90 -150 60 -160 C 30 -140 10 -100 0 -60 Z`} fill={colors.ok} />
        </g>
        <g transform="translate(1460 470)" opacity={c} stroke={INK} strokeWidth={6} strokeLinejoin="round">
          <rect x={-150} y={-110} width={300} height={210} rx={18} fill="rgba(233,241,251,0.08)" />
          <path d="M -60 -170 L 0 -110 L 60 -170" fill="none" />
          <circle cx={-90} cy={-60} r={12} fill={blink ? colors.redBright : "#5a2020"} stroke="none" />
          <text x={-66} y={-48} fontFamily={fonts.mono} fontWeight={600} fontSize={34} fill={colors.redBright} stroke="none" letterSpacing={3}>
            LIVE
          </text>
        </g>
      </svg>
      {[
        ["MEDICAL TESTS", 460, a],
        ["PLANTS", 960, b],
        ["LIVE TV", 1460, c],
      ].map(([t, x, q]) => (
        <div key={t as string} style={{ position: "absolute", left: x as number, top: 700, translate: "-50% 0", opacity: q as number, ...mono, fontSize: 36, letterSpacing: 4, color: INK, whiteSpace: "nowrap" }}>
          {t}
        </div>
      ))}
      <TopTag from={4}>MEDICINE · PLANTS · LIVE TV</TopTag>
    </Navy>
  );
};

/** 56: June 19 circled; a cake with 38. June 1971 starts on a Tuesday. */
const Shot56: React.FC = () => {
  const f = useCurrentFrame();
  const cake = useEnter(at(56, "S80:thirtyeight") - 6);
  return (
    <Navy>
      <Calendar month="JUNE 1971" first={2} days={30} x={760} y={560} scale={0.82} p={ramp(f, 0, 12)} ring={19} ringP={ramp(f, 16, 30)} marks={{ 19: { text: "IN ORBIT", p: ramp(f, 24, 36), color: colors.gold } }} />
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: cake }}>
        <g transform={`translate(1520 520) scale(${0.85 + 0.15 * cake})`} stroke={OUT} strokeWidth={5} strokeLinejoin="round">
          <rect x={-140} y={-20} width={280} height={140} rx={14} fill="#f1e2c4" />
          <path d="M -140 20 Q -100 50 -60 20 Q -20 50 20 20 Q 60 50 100 20 Q 120 40 140 20" fill="none" stroke={colors.redBright} strokeWidth={8} />
          <text x={0} y={100} textAnchor="middle" fontFamily={fonts.serif} fontWeight={700} fontSize={64} fill={colors.ink} stroke="none">
            38
          </text>
          {[-80, 0, 80].map((x) => (
            <g key={x}>
              <rect x={x - 8} y={-80} width={16} height={60} fill={colors.air} />
              <path d={`M ${x} -84 q -12 -20 0 -40 q 12 20 0 40`} fill={colors.gold} stroke="none" opacity={0.6 + 0.4 * Math.abs(Math.sin(f / 5 + x))} />
            </g>
          ))}
        </g>
      </svg>
      <TopTag from={4}>PATSAYEV TURNS 38 · IN ORBIT</TopTag>
    </Navy>
  );
};

/** Treadmill (side view) inside the station cutaway. */
const Treadmill: React.FC<{ f: number }> = ({ f }) => (
  <g transform="translate(1050 640)" stroke={INK} strokeWidth={5} strokeLinejoin="round">
    <rect x={-160} y={-24} width={320} height={30} rx={15} fill="rgba(233,241,251,0.15)" />
    {Array.from({ length: 8 }, (_, i) => {
      const x = -150 + (((i * 40 + f * 6) % 300) + 300) % 300;
      return <line key={i} x1={x} y1={-24} x2={x} y2={6} strokeWidth={3} opacity={0.6} />;
    })}
    <path d="M 140 -24 L 170 -150 L 130 -160" fill="none" />
  </g>
);

/** 57: the treadmill, twice a day; beat: the whole station shakes. */
const Shot57: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(57, 0);
  const shake = ramp(f, b, b + 8);
  return (
    <Navy>
      <StationCut f={f} shake={shake}>
        <Treadmill f={f} />
      </StationCut>
      <div style={{ position: "absolute", left: 1050, top: 760, translate: "-50% 0", opacity: ramp(f, 14, 24), background: colors.gold, padding: "6px 18px", ...mono, fontSize: 34, letterSpacing: 3, color: colors.ink }}>2× / DAY</div>
      <BeatTag
        items={[
          { at: 2, text: "TREADMILL · TWICE A DAY" },
          { at: b, text: "THE STATION SHOOK", color: colors.gold },
        ]}
      />
    </Navy>
  );
};

/** 58: kinetic: SPACE STATION: HARD; beat: TREADMILL: ALSO HARD. */
const Shot58: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(58, 0);
  const line = (t: React.ReactNode, y: number, p: number) => (
    <div style={{ position: "absolute", left: 960, top: y, translate: `-50% ${-50 + (1 - p) * 20}%`, opacity: p, ...mono, fontSize: 88, letterSpacing: 6, color: INK, whiteSpace: "nowrap" }}>{t}</div>
  );
  return (
    <Navy>
      {line(
        <>
          SPACE STATION: <span style={{ color: colors.gold }}>HARD</span>
        </>,
        400,
        ramp(f, 2, 12),
      )}
      {line(
        <>
          TREADMILL: <span style={{ color: colors.gold }}>ALSO HARD</span>
        </>,
        590,
        ramp(f, b, b + 10),
      )}
    </Navy>
  );
};

/** Station plan (top view) with panels; optional flame in one panel. */
const StationPlan: React.FC<{ fire: number; f: number; out?: number }> = ({ fire, f, out = 0 }) => (
  <svg width={1920} height={1080} style={{ position: "absolute" }}>
    <g transform="translate(960 520)" stroke={INK} strokeWidth={5} fill="rgba(233,241,251,0.08)" strokeLinejoin="round">
      <rect x={-640} y={-90} width={220} height={180} rx={10} />
      <rect x={-420} y={-130} width={640} height={260} rx={14} />
      <rect x={220} y={-110} width={360} height={220} rx={12} />
      {[-300, -140, 20].map((x, i) => (
        <rect key={x} x={x} y={-100} width={140} height={90} fill={i === 1 ? `rgba(192,57,43,${0.35 * fire * (1 - out)})` : "rgba(233,241,251,0.05)"} strokeWidth={3} />
      ))}
      {fire > 0 && out < 1 ? (
        <g transform={`translate(-70 -55) scale(${(0.8 + 0.12 * Math.sin(f / 2.5)) * (1 - out)})`} stroke="none">
          <path d="M 0 -40 C 26 -10 30 14 0 34 C -30 14 -26 -10 0 -40 Z" fill={colors.redBright} />
          <path d="M 0 -14 C 12 0 14 12 0 24 C -14 12 -12 0 0 -14 Z" fill={colors.gold} />
        </g>
      ) : null}
    </g>
  </svg>
);

/** 59: day 11: an electrical fire in one panel. */
const Shot59: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <StationPlan fire={ramp(f, 10, 20)} f={f} />
      <div style={{ position: "absolute", left: 220, top: 760, opacity: ramp(f, 4, 14), background: "rgba(0,0,0,0.6)", border: `2px solid ${INK}`, padding: "8px 20px", ...mono, fontSize: 40, letterSpacing: 4, color: INK }}>DAY 11</div>
      <TopTag from={4} color={colors.redBright}>
        DAY 11 · ELECTRICAL FIRE
      </TopTag>
    </Navy>
  );
};

/** 60: the flame goes out; a mission-control note: ABANDON STATION?; beat: stamped NO: the crew stayed. */
const Shot60: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(60, 0);
  const note = useEnter(at(60, "S86:abandoning") - 10);
  return (
    <Navy>
      <div style={{ position: "absolute", inset: 0, opacity: 1 - 0.6 * note }}>
        <StationPlan fire={1} out={ramp(f, 6, 26)} f={f} />
      </div>
      <div style={{ position: "absolute", left: 960, top: 480, translate: "-50% -50%", rotate: "-2deg", opacity: note, scale: String(0.9 + 0.1 * note), background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", padding: "26px 60px", textAlign: "center" }}>
        <div style={{ ...mono, fontSize: 26, letterSpacing: 4, color: "#5a4a30" }}>MISSION CONTROL · NOTE</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 84, color: colors.ink, marginTop: 8, whiteSpace: "nowrap" }}>ABANDON STATION?</div>
      </div>
      <StampBox text="NO" x={1330} y={650} p={ramp(f, b + 20, b + 28)} size={100} rot={-10} />
      <BeatTag
        items={[
          { at: 2, text: "ABANDON?" },
          { at: b, text: "THE CREW STAYED", color: colors.gold },
        ]}
      />
    </Navy>
  );
};

/** 61: longest spaceflights so far; the Soyuz 11 bar grows past the record. */
const Shot61: React.FC = () => {
  const f = useCurrentFrame();
  const g = ramp(f, 24, 90, 0, 1, (x) => x);
  const x0 = 520;
  const scale = 46; // px per day
  const bars = [
    { name: "GEMINI 7 · 1965", days: 13.8, p: ramp(f, 2, 14), color: "#8a8f99" },
    { name: "SOYUZ 9 · 1970", days: 17.7, p: ramp(f, 8, 20), color: "#8a8f99", tag: "PREVIOUS RECORD" },
    { name: "SOYUZ 11 · 1971", days: 23.8 * g, p: ramp(f, 14, 24), color: colors.gold },
  ];
  const passed = g * 23.8 > 17.7;
  return (
    <Navy>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={x0 + 17.7 * scale} y1={300} x2={x0 + 17.7 * scale} y2={760} stroke={colors.redBright} strokeWidth={4} strokeDasharray="12 10" opacity={ramp(f, 14, 24)} />
        {bars.map((b, i) => (
          <g key={b.name} opacity={b.p}>
            <text x={x0 - 24} y={378 + i * 150} textAnchor="end" fontFamily={fonts.mono} fontWeight={600} fontSize={32} fill={INK} letterSpacing={2}>
              {b.name}
            </text>
            <rect x={x0} y={340 + i * 150} width={Math.max(0, b.days * scale * (i < 2 ? b.p : 1))} height={60} fill={b.color} stroke={OUT} strokeWidth={3} />
            {b.tag ? (
              <text x={x0 + b.days * scale + 16} y={380 + i * 150} fontFamily={fonts.mono} fontWeight={600} fontSize={24} fill={colors.redBright} letterSpacing={2}>
                {b.tag}
              </text>
            ) : null}
          </g>
        ))}
      </svg>
      <div style={{ position: "absolute", left: x0 + 23.8 * g * scale + 16, top: 670, translate: "0 -50%", opacity: passed ? 1 : 0, ...mono, fontSize: 32, letterSpacing: 2, color: colors.gold, whiteSpace: "nowrap" }}>NEW RECORD</div>
      <TopTag from={4}>LONGEST SPACEFLIGHT YET</TopTag>
    </Navy>
  );
};

/** 62: undocking: the Soyuz backs away, the station shrinks behind it. */
const Shot62: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(62);
  const P = interpolate(f, [0, d], [DOCKED_P, DOCKED_P - 26], { easing: (x) => x * x * (3 - 2 * x) * 0.7 + x * 0.3 });
  const cam = { position: [P - 7, 4, 15] as [number, number, number], target: [(P + S_X) / 2 + 2, 0, 0] as [number, number, number], fov: 40 };
  return (
    <AbsoluteFill>
      <OrbitScene camera={cam} spin={1.7}>
        <SalyutFlying position={[S_X, 0, 0]} lights={0.6} />
        <SoyuzFlying position={[P, 0, 0]} roll={0.3} />
      </OrbitScene>
      <TopTag from={6}>JUNE 29 · UNDOCKED</TopTag>
    </AbsoluteFill>
  );
};

/** 63: like and subscribe (music only, the reminder line plays). */
const Shot63: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + shotByNumber(63).from - REMIND_FROM;
  return (
    <Navy>
      <LikeSubscribe g={g} clicks={remindClicks()} title="FINDING THIS USEFUL?" />
    </Navy>
  );
};

export const CH4: Record<number, React.FC> = {
  50: Shot50,
  51: Shot51,
  52: Shot52,
  53: Shot53,
  54: Shot54,
  55: Shot55,
  56: Shot56,
  57: Shot57,
  58: Shot58,
  59: Shot59,
  60: Shot60,
  61: Shot61,
  62: Shot62,
  63: Shot63,
};

