import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { useEnter } from "../../grid/ui";
import { camAt, Moon, OrbitScene, orbit, SalyutFlying, SoyuzFlying } from "../three/scenes";
import { colors, fonts } from "../theme";
import { at, beatAt, ramp, shotLen, TopTag } from "./common";
import { PlaceDate, SalyutIcon } from "./Chapter1";
import { Calendar, CrewCard, Gear, INK, Mark, Navy, OUT, Struck } from "./parts";

const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;

// ---------- Second place ----------

/** 14: the Moon, slowly turning. */
const Shot14: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [0, 2, 40], target: [0, 0, 0], fov: 40 }, { position: [4, 2, 36], target: [0, 0, 0], fov: 40 }, shotLen(14), f);
  return (
    <AbsoluteFill>
      <OrbitScene camera={cam} earth={false} sun={[-0.8, 0.3, 0.5]}>
        <group rotation={[0.2, f * 0.003, 0]}>
          <Moon r={10} />
        </group>
      </OrbitScene>
      <PlaceDate date="1969" />
    </AbsoluteFill>
  );
};

/** Lunar lander with a flag (icon). */
const LanderIcon: React.FC<{ x: number; y: number; p: number }> = ({ x, y, p }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
    <g transform={`translate(${x} ${y})`} fill="rgba(233,241,251,0.1)" stroke={INK} strokeWidth={5} strokeLinejoin="round">
      <path d="M -70 -60 L 70 -60 L 80 0 L -80 0 Z" fill="rgba(212,162,58,0.45)" />
      <path d="M -50 -60 L -40 -130 L 40 -130 L 50 -60" />
      <path d="M -70 0 L -120 90 M 70 0 L 120 90 M -40 0 L -60 90 M 40 0 L 60 90" />
      <path d="M -140 90 L -100 90 M 100 90 L 140 90" strokeWidth={7} />
      <path d="M 190 90 L 190 -60" />
      <rect x={190} y={-60} width={90} height={56} fill="rgba(233,241,251,0.2)" />
      <path d="M -260 90 L 330 90" strokeWidth={3} opacity={0.5} />
    </g>
  </svg>
);

/** N1 rocket silhouette (icon). */
const N1Icon: React.FC<{ x: number; y: number; p: number }> = ({ x, y, p }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
    <g transform={`translate(${x} ${y})`} fill="rgba(233,241,251,0.1)" stroke={INK} strokeWidth={5} strokeLinejoin="round">
      <path d="M -80 120 L -30 -150 L -20 -220 L 0 -260 L 20 -220 L 30 -150 L 80 120 Z" />
      <path d="M -62 20 L 62 20 M -42 -90 L 42 -90" />
    </g>
  </svg>
);

/** 15: Apollo 11 lands (check); the N1 blows up twice (two red crosses). */
const Shot15: React.FC = () => {
  const f = useCurrentFrame();
  const r = at(15, "S20:N1");
  const L = useEnter(4);
  const R = useEnter(r - 6);
  const x1 = ramp(f, r + 30, r + 44);
  const x2 = ramp(f, r + 52, r + 66);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 200, bottom: 200, width: 3, background: "rgba(233,241,251,0.25)" }} />
      <LanderIcon x={520} y={480} p={L} />
      <Mark kind="check" x={520} y={310} s={1.2} p={ramp(f, 20, 34)} />
      <div style={{ position: "absolute", left: 520, top: 640, translate: "-50% 0", opacity: L, ...mono, fontSize: 40, letterSpacing: 4, color: INK, whiteSpace: "nowrap" }}>APOLLO 11 · JULY 1969</div>
      <N1Icon x={1400} y={460} p={R} />
      <Mark kind="cross" x={1290} y={360} s={0.9} p={x1} />
      <Mark kind="cross" x={1510} y={360} s={0.9} p={x2} />
      <div style={{ position: "absolute", left: 1400, top: 640, translate: "-50% 0", opacity: R, ...mono, fontSize: 40, letterSpacing: 4, color: INK, whiteSpace: "nowrap" }}>N1 · 2 FLIGHTS, 2 FAILURES</div>
      <TopTag from={6}>APOLLO 11 LANDS · N1 FAILS TWICE</TopTag>
    </Navy>
  );
};

/** Rubber-stamp text that can be struck through. */
export const StampBox: React.FC<{ text: string; x: number; y: number; p: number; color?: string; rot?: number; size?: number; strike?: number }> = ({ text, x, y, p, color = colors.redBright, rot = -6, size = 80, strike = 0 }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", rotate: `${rot}deg`, opacity: Math.min(1, p * 1.5), scale: String(1.6 - 0.6 * p), border: `8px solid ${color}`, padding: "6px 30px", ...mono, fontSize: size, letterSpacing: 6, color, whiteSpace: "nowrap", background: "rgba(7,11,24,0.35)" }}>
    {text}
    {strike > 0 ? <div style={{ position: "absolute", left: -20, top: "50%", height: 12, width: `calc(${strike * 100}% + ${40 * strike}px)`, background: INK, rotate: "4deg" }} /> : null}
  </div>
);

/** 16: FIRST ON THE MOON struck out; beat: FIRST TO LIVE IN SPACE stamped. */
const Shot16: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(16, 0);
  return (
    <Navy>
      <Struck text="FIRST ON THE MOON" strike={ramp(f, 30, 46)} y={390} size={90} p={ramp(f, 0, 10)} />
      <StampBox text="FIRST TO LIVE IN SPACE" x={960} y={590} p={ramp(f, b + 4, b + 12)} color={colors.gold} rot={-3} size={78} />
      <TopTag from={6} key={f >= b ? "b" : "a"}>
        {f >= b ? "FIRST TO LIVE IN SPACE" : "NEW GOAL"}
      </TopTag>
    </Navy>
  );
};

/** Skylab icon (side view: workshop, telescope mount with its four-blade array, one wing). */
const SkylabIcon: React.FC<{ x: number; y: number; s?: number; p?: number }> = ({ x, y, s = 1, p = 1 }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
    <g transform={`translate(${x} ${y}) scale(${s})`} fill="rgba(233,241,251,0.12)" stroke={INK} strokeWidth={4} strokeLinejoin="round">
      <rect x={-40} y={-50} width={190} height={100} rx={8} />
      <rect x={-120} y={-28} width={80} height={56} rx={6} />
      <rect x={-170} y={-18} width={50} height={36} rx={4} />
      <rect x={-10} y={50} width={130} height={60} fill="rgba(69,101,181,0.6)" />
      <g transform="translate(-95 -80)">
        <rect x={-20} y={-20} width={40} height={40} />
        {[0, 90, 180, 270].map((a) => (
          <rect key={a} x={22} y={-14} width={70} height={28} fill="rgba(69,101,181,0.6)" transform={`rotate(${a + 45})`} />
        ))}
      </g>
    </g>
  </svg>
);

/** 17: the race: a Soviet station versus Skylab (planned 1973). */
const Shot17: React.FC = () => {
  const f = useCurrentFrame();
  const a = useEnter(4);
  const b = useEnter(at(17, "S23:Americans") - 6);
  const line = ramp(f, 20, 70);
  return (
    <Navy>
      <SalyutIcon x={480} y={420} s={1.1} p={a} color={colors.gold} />
      <div style={{ position: "absolute", left: 480, top: 560, translate: "-50% 0", opacity: a, ...mono, fontSize: 36, letterSpacing: 4, color: colors.gold, whiteSpace: "nowrap" }}>SOVIET STATION</div>
      <SkylabIcon x={1460} y={420} s={1.1} p={b} />
      <div style={{ position: "absolute", left: 1460, top: 560, translate: "-50% 0", opacity: b, ...mono, fontSize: 36, letterSpacing: 4, color: INK, whiteSpace: "nowrap" }}>SKYLAB · PLANNED 1973</div>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={300} y1={700} x2={300 + 1320 * line} y2={700} stroke={colors.gold} strokeWidth={6} strokeDasharray="20 14" />
        <path d={`M ${300 + 1320 * line} 700 l -22 -14 l 0 28 Z`} fill={colors.gold} opacity={line > 0.02 ? 1 : 0} />
      </svg>
      <TopTag from={6}>BEAT SKYLAB</TopTag>
    </Navy>
  );
};

/** 18: Salyut 1 in orbit, slow fly-around. */
const Shot18: React.FC = () => {
  const f = useCurrentFrame();
  const cam = orbit([4, 0, 0], 30, 6, 1.1, 1.35, shotLen(18), f, 40);
  return (
    <AbsoluteFill>
      <OrbitScene camera={cam} spin={0.9}>
        <SalyutFlying position={[0, 0, 0]} lights={0.4} />
      </OrbitScene>
      <TopTag from={4}>SALYUT 1</TopTag>
    </AbsoluteFill>
  );
};

/** April 1971 starts on a Thursday. */
const APRIL = { month: "APRIL 1971", first: 4, days: 30 };

/** 19: the plan: April 12, 1971, ten years after Gagarin. */
const Shot19: React.FC = () => {
  const f = useCurrentFrame();
  const g = at(19, "S25:Gagarins");
  return (
    <Navy>
      <Calendar {...APRIL} y={560} scale={0.82} p={ramp(f, 0, 12)} ring={12} ringP={ramp(f, 26, 40)} marks={{ 12: { text: "PLANNED", p: ramp(f, 34, 46), color: colors.gold } }} />
      <TopTag from={g - 4} key={f >= g - 4 ? "b" : "a"}>
        {f >= g - 4 ? "GAGARIN + 10 YEARS" : "PLANNED: APRIL 12"}
      </TopTag>
    </Navy>
  );
};

/** 20: launched a week late (April 19): LATE; beat: struck, EARLY (by space standards). */
const Shot20: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(20, 0);
  const slide = ramp(f, 6, 30);
  return (
    <Navy>
      <Calendar {...APRIL} x={760} y={560} scale={0.82} ring={slide < 0.5 ? 12 : 19} ringP={slide < 0.5 ? 1 - slide * 2 : slide * 2 - 1} marks={{ 12: { text: "PLANNED", p: 1 - slide, color: colors.gold }, 19: { text: "LAUNCHED", p: slide, color: colors.gold } }} />
      <StampBox text="LATE" x={1560} y={330} p={ramp(f, 28, 36)} strike={ramp(f, b + 6, b + 18)} />
      <StampBox text="EARLY*" x={1560} y={500} p={ramp(f, b + 20, b + 28)} color={colors.gold} rot={-4} />
      <div style={{ position: "absolute", left: 1560, top: 590, translate: "-50% 0", opacity: ramp(f, b + 28, b + 38), ...mono, fontSize: 26, letterSpacing: 3, color: colors.gold, whiteSpace: "nowrap" }}>*BY SPACE STANDARDS</div>
      <TopTag from={4}>LAUNCHED: APRIL 19</TopTag>
    </Navy>
  );
};

/** Station and ship layout for the docking shots: Salyut port at x = S - 3.6, Soyuz nose at P + 4.8. */
const S_X = 6;
const DOCKED_P = S_X - 8.4;

/** 21: Soyuz 10 closes on Salyut 1, nose to nose. */
const Shot21: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(21);
  const P = interpolate(f, [0, d], [DOCKED_P - 16, DOCKED_P - 3], { extrapolateRight: "clamp" });
  const cam = camAt({ position: [-6, 7, 30], target: [0, 0, 0], fov: 40 }, { position: [-3, 6, 27], target: [1, 0, 0], fov: 40 }, d, f);
  return (
    <AbsoluteFill>
      <OrbitScene camera={cam} spin={1.0}>
        <SalyutFlying position={[S_X, 0, 0]} lights={0.4} />
        <SoyuzFlying position={[P, 0, 0]} roll={0.3} />
      </OrbitScene>
      <TopTag from={4}>SOYUZ 10 · APRIL 1971</TopTag>
    </AbsoluteFill>
  );
};

/** Docking diagram: probe (left) into the station's cone (right). soft 0..1 = probe seated; latch 0..1 closed. */
export const DockDiagram: React.FC<{ soft: number; latch: number; latchFail?: number; hatch?: number; p?: number }> = ({ soft, latch, latchFail = 0, hatch = 0, p = 1 }) => {
  const px = interpolate(soft, [0, 1], [-260, 0]);
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
      <g transform="translate(960 470)" strokeLinejoin="round">
        {/* station side: cone (drogue) */}
        <path d="M 40 -200 L 420 -200 L 420 200 L 40 200 L 40 120 L 200 20 L 200 -20 L 40 -120 Z" fill="rgba(233,241,251,0.12)" stroke={INK} strokeWidth={6} />
        <text x={300} y={260} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={30} fill={INK} opacity={0.8} letterSpacing={3}>
          SALYUT 1
        </text>
        {/* ship side with probe */}
        <g transform={`translate(${px} 0)`}>
          <path d="M -420 -200 L 0 -200 L 0 -150 L -20 -150 L -20 150 L 0 150 L 0 200 L -420 200 Z" fill="rgba(233,241,251,0.12)" stroke={INK} strokeWidth={6} />
          <path d="M -20 -14 L 190 -6 L 200 0 L 190 6 L -20 14 Z" fill={colors.gold} stroke={OUT} strokeWidth={4} />
          <text x={-220} y={260} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={30} fill={INK} opacity={0.8} letterSpacing={3}>
            SOYUZ
          </text>
          {/* latches (hooks) on the rim */}
          {[-1, 1].map((s) => {
            const closed = latch * (1 - latchFail);
            return (
              <g key={s} transform={`translate(0 ${s * 175})`}>
                <path d={`M 0 0 L ${30 + 20 * closed} ${s * -10 * closed} L ${44 + 10 * closed} ${s * (-30 + 30 * (1 - closed))}`} fill="none" stroke={latchFail > 0.5 ? colors.redBright : closed > 0.5 ? colors.ok : INK} strokeWidth={10} strokeLinecap="round" transform={`rotate(${s * (1 - closed) * 50})`} />
              </g>
            );
          })}
          {/* hatch in the ship's front face */}
          {hatch > 0 ? <rect x={-14} y={-110} width={16} height={220} fill={colors.ok} opacity={0.85} transform={`rotate(${-hatch * 70} -14 -110)`} /> : null}
        </g>
      </g>
    </svg>
  );
};

/** 22: soft dock yes (probe seated), hard dock no (latches stay open). */
const Shot22: React.FC = () => {
  const f = useCurrentFrame();
  const l = at(22, "S29:latches");
  const soft = ramp(f, 6, 40);
  const fail = ramp(f, l + 4, l + 14);
  return (
    <Navy>
      <DockDiagram soft={soft} latch={ramp(f, l - 8, l + 4) * 0.4} latchFail={fail} />
      <div style={{ position: "absolute", left: 600, top: 790, translate: "-50% 0", opacity: ramp(f, 36, 46), ...mono, fontSize: 44, letterSpacing: 4, color: colors.ok }}>SOFT DOCK ✓</div>
      <div style={{ position: "absolute", left: 1320, top: 790, translate: "-50% 0", opacity: fail, ...mono, fontSize: 44, letterSpacing: 4, color: colors.redBright }}>HARD DOCK ✗</div>
      <TopTag from={4}>LATCHES NEVER LOCKED</TopTag>
    </Navy>
  );
};

/** 23: Soyuz 10 backs away from the station. */
const Shot23: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(23);
  const P = interpolate(f, [0, d], [DOCKED_P - 0.4, DOCKED_P - 14], { easing: (x) => x * x * (3 - 2 * x) });
  const cam = camAt({ position: [-2, 8, 28], target: [1, 0, 0], fov: 40 }, { position: [-6, 7, 32], target: [-2, 0, 0], fov: 40 }, d, f);
  return (
    <AbsoluteFill>
      <OrbitScene camera={cam} spin={1.05}>
        <SalyutFlying position={[S_X, 0, 0]} lights={0.4} />
        <SoyuzFlying position={[P, 0, 0]} roll={0.3} />
      </OrbitScene>
      <TopTag from={4}>HATCH NEVER OPENED</TopTag>
    </AbsoluteFill>
  );
};

/** 24: the station, still empty. */
const Shot24: React.FC = () => {
  const f = useCurrentFrame();
  const p = useEnter(2);
  return (
    <Navy>
      <SalyutIcon x={960} y={430} s={1.8} p={p} />
      <div style={{ position: "absolute", left: 960, top: 690, translate: "-50% -50%", opacity: ramp(f, 14, 26), ...mono, fontSize: 56, letterSpacing: 6, color: INK, whiteSpace: "nowrap" }}>
        CREW ABOARD: <span style={{ color: colors.gold }}>0</span>
      </div>
      <TopTag from={6}>STILL EMPTY</TopTag>
    </Navy>
  );
};

/** 25: mission patch-style title: SOYUZ 11. */
const Shot25: React.FC = () => {
  const p = useEnter(2, 200, 14);
  return (
    <Navy>
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
        <g transform={`translate(960 470) scale(${0.9 + 0.1 * p})`}>
          <circle r={250} fill="#0f1a3a" stroke={colors.gold} strokeWidth={14} />
          <circle r={222} fill="none" stroke={INK} strokeWidth={3} opacity={0.6} />
          <path d="M -150 60 Q 0 -10 150 60" fill="none" stroke={colors.air} strokeWidth={5} opacity={0.8} />
          <path d="M 0 -150 l 14 40 l 42 0 l -34 26 l 13 40 l -35 -25 l -35 25 l 13 -40 l -34 -26 l 42 0 Z" fill={colors.gold} />
          <text y={30} textAnchor="middle" fontFamily={fonts.serif} fontWeight={700} fontSize={86} fill={INK} letterSpacing={4}>
            SOYUZ 11
          </text>
          <text y={150} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={30} fill={colors.gold} letterSpacing={6}>
            JUNE 1971
          </text>
        </g>
      </svg>
    </Navy>
  );
};

// ---------- The crew that wasn't ----------

const ROW = [470, 960, 1450];

/** Three name cards in a row (no portraits). focus = index lifted (others dim). */
const CrewRow: React.FC<{ names: { name: string; role: string }[]; enter?: number[]; gray?: number; focus?: number | null; focusP?: number; tags?: (string | undefined)[]; tagP?: number[]; y?: number; slideFrom?: "below" | "right" }> = ({ names, enter = [1, 1, 1], gray = 0, focus = null, focusP = 0, tags = [], tagP = [], y = 520, slideFrom = "below" }) => (
  <>
    {names.map((c, i) => {
      const on = focus === i ? focusP : 0;
      const dim = focus !== null && focus !== i ? focusP * 0.55 : 0;
      const e = enter[i] ?? 1;
      return (
        <div key={c.name} style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, translate: slideFrom === "right" ? `${(1 - e) * 600}px 0` : undefined, opacity: 1 - dim * 0.6 }}>
          <CrewCard name={c.name} role={c.role} x={ROW[i]} y={y} p={e} gray={gray} w={430} lift={on} tag={tags[i]} tagP={tagP[i] ?? 0} />
        </div>
      );
    })}
  </>
);

const PRIME = [
  { name: "Alexei Leonov", role: "COMMANDER" },
  { name: "Valery Kubasov", role: "FLIGHT ENGINEER" },
  { name: "Pyotr Kolodin", role: "RESEARCH ENGINEER" },
];
const FLIGHT = [
  { name: "Georgy Dobrovolsky", role: "COMMANDER" },
  { name: "Vladislav Volkov", role: "FLIGHT ENGINEER" },
  { name: "Viktor Patsayev", role: "RESEARCH ENGINEER" },
];

/** 26: the prime crew, on the names. */
const Shot26: React.FC = () => {
  const f = useCurrentFrame();
  const e = ["S33:Leonov", "S33:Kubasov", "S33:Kolodin"].map((c) => ramp(f, at(26, c) - 4, at(26, c) + 8));
  return (
    <Navy>
      <CrewRow names={PRIME} enter={e} />
      <TopTag from={4}>PRIME CREW</TopTag>
    </Navy>
  );
};

/** Voskhod 2 with the spacewalker on a tether (icon). */
const SpacewalkIcon: React.FC<{ x: number; y: number; p: number; f: number }> = ({ x, y, p, f }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
    <g transform={`translate(${x} ${y})`} stroke={INK} strokeWidth={5} strokeLinejoin="round" strokeLinecap="round">
      <circle cx={-120} cy={0} r={70} fill="rgba(233,241,251,0.12)" />
      <rect x={-60} y={-24} width={90} height={48} rx={10} fill="rgba(233,241,251,0.12)" />
      <path d={`M 30 0 Q 110 ${-60 + Math.sin(f / 15) * 8} 170 ${-30 + Math.sin(f / 20) * 6}`} fill="none" strokeWidth={3} />
      <g transform={`translate(190 ${-36 + Math.sin(f / 20) * 6}) rotate(${-20 + Math.sin(f / 25) * 6})`} fill="#f1f1ec">
        <circle cx={0} cy={-34} r={16} />
        <rect x={-14} y={-18} width={28} height={40} rx={8} />
        <path d="M -14 -10 L -34 14 M 14 -10 L 34 8 M -8 22 L -14 56 M 8 22 L 16 54" fill="none" strokeWidth={9} stroke="#f1f1ec" />
      </g>
    </g>
  </svg>
);

/** 27: Leonov's card lifts; beat: Voskhod 2 and the first spacewalk, 1965. */
const Shot27: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(27, 0);
  const lift = ramp(f, 4, 20);
  const slide = ramp(f, b - 6, b + 10);
  return (
    <Navy>
      <div style={{ position: "absolute", inset: 0, translate: `${-slide * 420}px 0`, opacity: 1 - slide }}>
        <CrewRow names={PRIME} focus={0} focusP={lift} />
      </div>
      {slide > 0 ? (
        <>
          <div style={{ position: "absolute", inset: 0, opacity: slide }}>
            <CrewCard name="Alexei Leonov" role="COMMANDER" x={470} y={520} w={430} lift={1} />
          </div>
          <SpacewalkIcon x={1300} y={500} p={slide} f={f} />
          <div style={{ position: "absolute", left: 1300, top: 640, translate: "-50% 0", opacity: slide, ...mono, fontSize: 34, letterSpacing: 4, color: INK }}>VOSKHOD 2 · 1965</div>
        </>
      ) : null}
      <TopTag from={f >= b ? b + 2 : 6} key={f >= b ? "b" : "a"}>
        {f >= b ? "FIRST SPACEWALK · 1965" : "ALEXEI LEONOV"}
      </TopTag>
    </Navy>
  );
};

/** Stylized chest X-ray (line drawing), spot on one lung. */
const XRay: React.FC<{ p: number; spot: number; label: number }> = ({ p, spot, label }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
    <rect x={560} y={170} width={800} height={640} rx={12} fill="#0b1220" stroke="#3a4a6a" strokeWidth={6} />
    <g transform="translate(960 500)" fill="none" stroke="#b9c8e6" strokeWidth={5} strokeLinecap="round" opacity={0.85}>
      <path d="M -30 -260 L -30 230 M 30 -260 L 30 230" opacity={0.7} />
      <path d="M -50 -200 C -220 -190 -280 0 -250 170 C -200 220 -90 210 -60 180 C -40 60 -40 -100 -50 -200 Z" />
      <path d="M 50 -200 C 220 -190 280 0 250 170 C 200 220 90 210 60 180 C 40 60 40 -100 50 -200 Z" />
      {[-140, -90, -40, 10, 60, 110].map((yy) => (
        <g key={yy} opacity={0.45}>
          <path d={`M -36 ${yy} Q -200 ${yy - 30} -280 ${yy + 50}`} />
          <path d={`M 36 ${yy} Q 200 ${yy - 30} 280 ${yy + 50}`} />
        </g>
      ))}
    </g>
    <circle cx={1090} cy={420} r={18} fill="#e9f1fb" opacity={0.55 * spot} />
    <circle cx={1090} cy={420} r={40 + 20 * (1 - spot)} fill="none" stroke={colors.gold} strokeWidth={6} opacity={spot} />
    <g opacity={label}>
      <line x1={1130} y1={420} x2={1400} y2={420} stroke={colors.gold} strokeWidth={4} />
    </g>
  </svg>
);

/** 28: the X-ray with a spot on Kubasov's lung; beat: suspected tuberculosis. */
const Shot28: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(28, 0);
  const s = at(28, "S36:spot");
  const label = ramp(f, b + 2, b + 14);
  return (
    <Navy>
      <XRay p={ramp(f, 0, 12)} spot={ramp(f, s - 2, s + 10)} label={label} />
      <div style={{ position: "absolute", left: 1410, top: 420, translate: "0 -50%", opacity: label, background: colors.parchment, border: `2px solid ${OUT}`, padding: "8px 18px", ...mono, fontSize: 30, letterSpacing: 2, color: colors.ink, lineHeight: 1.25 }}>
        SUSPECTED
        <br />
        TUBERCULOSIS
      </div>
      <div style={{ position: "absolute", left: 600, top: 760, opacity: ramp(f, 10, 20), ...mono, fontSize: 26, letterSpacing: 3, color: "#b9c8e6" }}>KUBASOV · CHEST X-RAY</div>
      <TopTag from={4} size={44}>
        MEDICAL CHECK · DAYS BEFORE LAUNCH
      </TopTag>
    </Navy>
  );
};

/** 29: rule card: ONE OUT = ALL OUT; the three prime cards go gray. */
const Shot29: React.FC = () => {
  const f = useCurrentFrame();
  const w = at(29, "S38:whole");
  const rule = useEnter(6);
  return (
    <Navy>
      <CrewRow names={PRIME} y={600} gray={ramp(f, w, w + 16)} />
      <div style={{ position: "absolute", left: 960, top: 280, translate: "-50% -50%", opacity: rule, scale: String(0.92 + 0.08 * rule), background: colors.parchment, border: `3px solid ${OUT}`, padding: "14px 50px", ...mono, fontSize: 70, letterSpacing: 6, color: colors.ink, boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", whiteSpace: "nowrap" }}>
        ONE OUT = ALL OUT
      </div>
      <TopTag from={4} top={60}>
        MISSION RULES
      </TopTag>
    </Navy>
  );
};

/** 30: the backup crew slides in: BACKUP CREW → FLIGHT CREW. */
const Shot30: React.FC = () => {
  const f = useCurrentFrame();
  const e = [0, 1, 2].map((i) => ramp(f, 2 + i * 6, 16 + i * 6));
  const flip = f >= 40;
  return (
    <Navy>
      <CrewRow names={FLIGHT} enter={e} slideFrom="right" />
      <TopTag from={flip ? 40 : 4} key={flip ? "b" : "a"} color={flip ? colors.gold : colors.white}>
        {flip ? "FLIGHT CREW" : "BACKUP CREW"}
      </TopTag>
    </Navy>
  );
};

/** 31–33: one card at a time lifts with its tag. */
const Focus: React.FC<{ i: number; tag: string; title: string; extra?: React.ReactNode }> = ({ i, tag, title, extra }) => {
  const f = useCurrentFrame();
  const lift = ramp(f, 2, 16);
  const tags: (string | undefined)[] = [undefined, undefined, undefined];
  tags[i] = tag;
  const tp: number[] = [0, 0, 0];
  tp[i] = ramp(f, 16, 28);
  return (
    <Navy>
      {extra}
      <CrewRow names={FLIGHT} focus={i} focusP={lift} tags={tags} tagP={tp} />
      <TopTag from={4} size={42}>
        {title}
      </TopTag>
    </Navy>
  );
};
const Shot31: React.FC = () => <Focus i={0} tag="FIRST FLIGHT" title="GEORGY DOBROVOLSKY · COMMANDER" />;
const Shot32: React.FC = () => <Focus i={1} tag="2ND FLIGHT" title="VLADISLAV VOLKOV · FLIGHT ENGINEER" />;
const Shot33: React.FC = () => {
  const p = useEnter(10);
  return <Focus i={2} tag="HELPED DESIGN SALYUT 1" title="VIKTOR PATSAYEV · RESEARCH ENGINEER" extra={<SalyutIcon x={1450} y={250} s={1.0} p={p * 0.5} color={colors.air} />} />;
};

/** Three meshing gears; `jam` stops them and swaps the middle one. */
const Gears: React.FC<{ f: number; spin: number; swap?: number; jam?: number; p?: number }> = ({ f, spin, swap = 0, jam = 0, p = 1 }) => {
  const rot = f * 2 * spin * (1 - jam);
  const midY = 560 - Math.sin(Math.min(1, swap) * Math.PI) * 380;
  const newGear = swap > 0.5;
  return (
    <>
      <Gear x={700} y={560} r={120} rot={rot} p={p} />
      <Gear x={960} y={newGear ? midY : midY} r={120} rot={-rot + 18 + (newGear ? 9 : 0)} color={newGear ? "#8a8f99" : colors.gold} p={p} />
      <Gear x={1220} y={560} r={120} rot={rot} p={p} />
    </>
  );
};

/** 34: the three cards lock into one row (check); beat: three gears mesh and turn together. */
const Shot34: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(34, 0);
  const lock = ramp(f, 8, 30);
  const g = ramp(f, b - 6, b + 10);
  return (
    <Navy>
      <div style={{ position: "absolute", inset: 0, opacity: 1 - g }}>
        {FLIGHT.map((c, i) => (
          <CrewCard key={c.name} name={c.name} role={c.role} x={ROW[i] + (960 - ROW[i]) * 0.1 * lock} y={520} w={430} />
        ))}
        <Mark kind="check" x={960} y={810} s={1.3} p={ramp(f, 34, 50)} />
      </div>
      {g > 0 ? <Gears f={f - b} spin={1} p={g} /> : null}
      <TopTag from={4}>WHOLE-CREW SWAP</TopTag>
    </Navy>
  );
};

/** 35: one gear swapped out a few days before launch; the others jam. */
const Shot35: React.FC = () => {
  const f = useCurrentFrame();
  const swap = ramp(f, 14, 70, 0, 1, (x) => x);
  const jam = ramp(f, 66, 74);
  return (
    <Navy>
      <Gears f={f + 200} spin={1} swap={swap} jam={jam} />
      <Mark kind="cross" x={960} y={830} s={1.2} p={ramp(f, 76, 92)} />
      <TopTag from={4}>ONE PART SWAPPED</TopTag>
    </Navy>
  );
};

export const CH2: Record<number, React.FC> = {
  14: Shot14,
  15: Shot15,
  16: Shot16,
  17: Shot17,
  18: Shot18,
  19: Shot19,
  20: Shot20,
  21: Shot21,
  22: Shot22,
  23: Shot23,
  24: Shot24,
  25: Shot25,
  26: Shot26,
  27: Shot27,
  28: Shot28,
  29: Shot29,
  30: Shot30,
  31: Shot31,
  32: Shot32,
  33: Shot33,
  34: Shot34,
  35: Shot35,
};
