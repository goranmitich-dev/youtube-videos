import { geoInterpolate } from "d3-geo";
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { cueFrame, shotByNumber } from "../data";
import { CanadaMap, PLACES, useCanadaMap } from "../map";
import { Cockpit } from "../three/Cockpit";
import { FOG_DUSK, SKY_CRUISE, SKY_DUSK } from "../three/Sky";
import { CameraSpec, Scene3D, toScreen } from "../three/World";
import { colors, fonts } from "../theme";
import { DataBox, GridBackground, Label, ParchmentCard, useEnter } from "../ui";
import { CruiseScene, useAbs } from "./Chapter1";
import { SumCard } from "./Chapter4";
import { ChapterCard, clamp, lerp, local, mix3, PlaneIcon } from "./common";

const ease = Easing.inOut(Easing.cubic);
type P = [number, number];

/** Absolute frames at which the engines stop in this chapter. */
const LEFT_STOP = () => cueFrame("S87:stops");
const RIGHT_STOP = () => cueFrame("S92:stopped");

/** Fade-and-rise for a block entering with p (0..1). */
const rise = (p: number): React.CSSProperties => ({ opacity: p, translate: `0px ${interpolate(p, [0, 1], [24, 0])}px` });

/** Top-center parchment caption card. */
const TopCard: React.FC<{ text: React.ReactNode; p: number; size?: number; color?: string; top?: number }> = ({ text, p, size = 54, color, top = 80 }) => (
  <AbsoluteFill style={{ alignItems: "center", top }}>
    <div style={{ ...rise(p), height: "fit-content" }}>
      <ParchmentCard style={{ fontSize: size, fontWeight: 700, letterSpacing: 4, color }}>{text}</ParchmentCard>
    </div>
  </AbsoluteFill>
);

/* ------------------------------------------------------------------ map */

const MAP_EXT = { west: -117, east: -71, south: 42, north: 58, pad: 30 };

/** Great-circle points between two [lon, lat] places. */
const arc = (a: [number, number], b: [number, number], n = 40): [number, number][] => {
  const g = geoInterpolate(a, b);
  return Array.from({ length: n + 1 }, (_, i) => g(i / n) as [number, number]);
};
const ROUTE = [...arc(PLACES.Ottawa, PLACES["Red Lake"]), ...arc(PLACES["Red Lake"], PLACES.Edmonton).slice(1)];
const RED_LAKE_T = 40 / (ROUTE.length - 1);
const DIVERT = arc(PLACES["Red Lake"], PLACES.Winnipeg, 20);

const polyPath = (pts: P[]) => pts.map((q, i) => `${i ? "L" : "M"} ${q[0].toFixed(1)} ${q[1].toFixed(1)}`).join(" ");
const lengthOf = (pts: P[]) => pts.reduce((s, q, i) => (i ? s + Math.hypot(q[0] - pts[i - 1][0], q[1] - pts[i - 1][1]) : 0), 0);
const pointAt = (pts: P[], t: number): { p: P; angle: number } => {
  const x = Math.max(0, Math.min(1, t)) * (pts.length - 1);
  const i = Math.min(pts.length - 2, Math.floor(x));
  const k = x - i;
  const a = pts[i];
  const b = pts[i + 1];
  return { p: [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k], angle: (Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI };
};

const City: React.FC<{ q: P; name: string; dy?: number; color?: string; r?: number; left?: boolean }> = ({ q, name, dy = 58, color = colors.ink, r = 14, left }) => (
  <g>
    <circle cx={q[0]} cy={q[1]} r={r} fill={color} stroke={colors.white} strokeWidth={4} />
    <text x={left ? q[0] - 26 : q[0]} y={left ? q[1] + 13 : q[1] + dy} textAnchor={left ? "end" : "middle"} fontFamily={fonts.mono} fontWeight={600} fontSize={38} fill={colors.ink}>
      {name}
    </text>
  </g>
);

/** Ottawa → Edmonton over Red Lake; optional diversion to Winnipeg. */
const FlightMap: React.FC<{ draw: number; plane: number; divert?: number; pulse?: number; zoom?: number }> = ({ draw, plane, divert = 0, pulse = 0, zoom = 1 }) => {
  const { project } = useCanadaMap(MAP_EXT);
  const route = ROUTE.map((q) => project(...q));
  const dv = DIVERT.map((q) => project(...q));
  const len = lengthOf(route);
  const dlen = lengthOf(dv);
  const o = project(...PLACES.Ottawa);
  const e = project(...PLACES.Edmonton);
  const w = project(...PLACES.Winnipeg);
  const rl = project(...PLACES["Red Lake"]);
  const pl = divert > 0 ? pointAt(dv, divert * 0.7) : pointAt(route, plane);
  return (
    <CanadaMap extent={MAP_EXT} zoom={zoom} focus={zoom > 1 ? [(rl[0] + w[0]) / 2, (rl[1] + w[1]) / 2 + 40] : undefined}>
      <path
        d={polyPath(route)}
        fill="none"
        stroke={colors.redBright}
        strokeWidth={7}
        strokeDasharray={len}
        strokeDashoffset={len * (1 - draw)}
        strokeLinecap="round"
        opacity={divert > 0 ? 1 - 0.6 * Math.min(1, divert * 3) : 1}
      />
      {divert > 0 ? (
        <path d={polyPath(dv)} fill="none" stroke={colors.amber} strokeWidth={8} strokeDasharray={dlen} strokeDashoffset={dlen * (1 - divert)} strokeLinecap="round" />
      ) : null}
      <City q={o} name="OTTAWA" />
      <City q={e} name="EDMONTON" />
      {divert > 0 || pulse > 0 ? (
        <g>
          {pulse > 0 ? <circle cx={w[0]} cy={w[1]} r={18 + 30 * ((pulse * 1.6) % 1)} fill="none" stroke={colors.amber} strokeWidth={5} opacity={1 - ((pulse * 1.6) % 1)} /> : null}
          <City q={w} name="WINNIPEG" color={colors.amber} left />
        </g>
      ) : null}
      {plane >= RED_LAKE_T - 0.02 || divert > 0 ? (
        <text x={rl[0] + 26} y={rl[1] - 26} fontFamily={fonts.mono} fontWeight={600} fontSize={30} fill={colors.ink} opacity={0.75}>
          RED LAKE
        </text>
      ) : null}
      {draw > 0.02 ? (
        <foreignObject x={pl.p[0] - 45} y={pl.p[1] - 45} width={90} height={90}>
          <div style={{ rotate: `${pl.angle + 90}deg` }}>
            <PlaneIcon size={90} color={colors.ink} />
          </div>
        </foreignObject>
      ) : null}
    </CanadaMap>
  );
};

/* ------------------------------------------------------------------ cabin */

/** Stylized cabin looking down the aisle: seat rows, heads, warm evening windows. */
const Cabin: React.FC<{ t: number }> = ({ t }) => {
  const rows = 9;
  const vx = 960;
  const vy = 430;
  const items: React.ReactNode[] = [];
  for (let k = rows - 1; k >= 0; k--) {
    const s = 1 / (1 + k * 0.42);
    const y = vy + 560 * s;
    const seatW = 230 * s;
    const seatH = 300 * s;
    const aisle = 150 * s;
    for (const side of [-1, 1]) {
      for (let j = 0; j < 2; j++) {
        const cx = vx + side * (aisle + seatW * (j + 0.5) + 6 * s * j);
        const occupied = (k * 3 + j * 2 + (side > 0 ? 1 : 0)) % 5 !== 0;
        const bob = Math.sin(t / 12 + k + j) * 2 * s;
        items.push(
          <g key={`${k}-${side}-${j}`}>
            {occupied ? (
              <>
                <circle cx={cx} cy={y - seatH * 0.98 + bob} r={seatW * 0.2} fill="#3a2a22" />
                <ellipse cx={cx} cy={y - seatH * 0.62} rx={seatW * 0.3} ry={seatH * 0.2} fill={["#6d7fa6", "#a3604a", "#5b7c5f", "#8a7c9e"][(k + j) % 4]} />
              </>
            ) : null}
            <rect x={cx - seatW * 0.46} y={y - seatH * 0.78} width={seatW * 0.92} height={seatH * 0.78} rx={22 * s} fill="#2d4b7a" stroke={colors.ink} strokeWidth={3 * s} />
            <rect x={cx - seatW * 0.38} y={y - seatH * 0.78} width={seatW * 0.76} height={seatH * 0.16} rx={8 * s} fill="#e6e1d3" opacity={0.9} />
          </g>,
        );
      }
    }
  }
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #e9dcc3 0%, #d2c3a5 100%)" }}>
      <svg width={1920} height={1080}>
        {/* ceiling and walls */}
        <polygon points={`0,0 1920,0 ${vx + 200},${vy - 150} ${vx - 200},${vy - 150}`} fill="#efe6d2" />
        <polygon points={`0,0 ${vx - 200},${vy - 150} ${vx - 200},${vy + 140} 0,1080`} fill="#d9ccb2" />
        <polygon points={`1920,0 ${vx + 200},${vy - 150} ${vx + 200},${vy + 140} 1920,1080`} fill="#d9ccb2" />
        {/* overhead bins */}
        <polygon points={`0,40 ${vx - 200},${vy - 140} ${vx - 200},${vy - 90} 0,250`} fill="#f4eee0" stroke="#b9ad93" strokeWidth={3} />
        <polygon points={`1920,40 ${vx + 200},${vy - 140} ${vx + 200},${vy - 90} 1920,250`} fill="#f4eee0" stroke="#b9ad93" strokeWidth={3} />
        {/* windows with evening light */}
        {Array.from({ length: 7 }, (_, i) => {
          const s = 1 / (1 + i * 0.55);
          const wy = vy - 40 + 120 * s;
          return [-1, 1].map((side) => {
            const wx = vx + side * (210 + 700 * s);
            return <rect key={`${i}${side}`} x={wx - 34 * s} y={wy - 60 * s} width={68 * s} height={100 * s} rx={30 * s} fill="url(#sunset)" stroke="#9c8f74" strokeWidth={4 * s} />;
          });
        })}
        <defs>
          <linearGradient id="sunset" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#f6c27a" />
            <stop offset="1" stopColor="#e9875a" />
          </linearGradient>
        </defs>
        {/* aisle floor */}
        <polygon points={`${vx - 60},${vy + 140} ${vx + 60},${vy + 140} ${vx + 260},1080 ${vx - 260},1080`} fill="#6d4f45" />
        {items}
      </svg>
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 40%, rgba(255,190,120,0.18) 0%, rgba(0,0,0,0) 60%)" }} />
    </AbsoluteFill>
  );
};

/** Shot 57: map, Ottawa → Edmonton route draws west; beat: the cabin, 61 passengers · 8 crew. */
export const Shot57: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(57);
  const cabinAt = shot.beats[0].at;
  const draw = interpolate(f, [24, 90], [0, 1], { ...clamp, easing: ease });
  const plane = interpolate(f, [24, cabinAt + 20], [0, 0.18], clamp);
  const card = useEnter(26, 200, 16);
  if (f >= cabinAt) {
    const g = f - cabinAt;
    const z = interpolate(g, [0, shot.durationInFrames - cabinAt], [1, 1.08], clamp);
    return (
      <AbsoluteFill style={{ background: "#000" }}>
        <AbsoluteFill style={{ scale: String(z) }}>
          <Cabin t={f} />
        </AbsoluteFill>
        <DataBox
          from={cabinAt + 2}
          rows={[
            { label: "PASSENGERS", value: "61" },
            { label: "CREW", value: "8" },
          ]}
        />
      </AbsoluteFill>
    );
  }
  return (
    <GridBackground>
      <FlightMap draw={draw} plane={plane} />
      <TopCard text="FLIGHT 143 · OTTAWA → EDMONTON" p={card} size={50} />
      <ChapterCard number={4} title="41,000 FEET" outAt={20} />
    </GridBackground>
  );
};

/* ------------------------------------------------------------------ cockpit scenes */

/** Cockpit scene in evening light; `dark` dims the cabin lighting (0..1). */
const CockpitScene: React.FC<{ camera: CameraSpec; children?: React.ReactNode; dark?: number }> = ({ camera, children, dark = 0 }) => (
  <Scene3D camera={camera} sky={SKY_CRUISE} fog="#000000" fogRange={[50, 200]} sun={{ position: [6, 8, -4], color: "#ffd9b0", intensity: 1.6 - dark * 1.2 }}>
    <pointLight position={[0.3, 1.9, 0]} intensity={2.5 - dark * 2.3} distance={4} color="#ffe2b8" />
    {children}
  </Scene3D>
);

/** Shot 58: the cockpit from behind the seats; the two pilots are named. */
export const Shot58: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(58);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  const cam: CameraSpec = { position: mix3(p, [1.05, 1.52, 0.1], [0.95, 1.5, -0.05]), target: [-0.3, 1.15, 0], fov: 68 };
  const capt = toScreen(cam, [0.02, 1.52, -0.62]);
  const fo = toScreen(cam, [0.02, 1.52, 0.62]);
  return (
    <AbsoluteFill>
      <CockpitScene camera={cam}>
        <Cockpit pilots />
      </CockpitScene>
      <Label text="CAPT. BOB PEARSON" x={capt[0] + 40} y={190} pinX={capt[0]} pinY={capt[1]} from={local(58, "S80:pearson") - 6} fontSize={42} />
      <Label text="F/O MAURICE QUINTAL" x={fo[0] - 40} y={190} pinX={fo[0]} pinY={fo[1]} from={local(58, "S80:first") - 6} fontSize={42} />
    </AbsoluteFill>
  );
};

/** Blinking amber CAUTION lamp (top-left). */
const CautionLamp: React.FC<{ from: number; text?: string; color?: string }> = ({ from, text = "CAUTION", color = colors.amber }) => {
  const f = useCurrentFrame();
  const g = f - from;
  if (g < 0) return null;
  const on = Math.floor(g / 9) % 2 === 0 ? 1 : 0.35;
  return (
    <div
      style={{
        position: "absolute",
        top: 80,
        left: 80,
        padding: "14px 30px",
        fontFamily: fonts.mono,
        fontWeight: 700,
        fontSize: 44,
        letterSpacing: 4,
        color: "#1a1a1a",
        background: color,
        opacity: on,
        border: "4px solid #111",
        borderRadius: 8,
        boxShadow: `0 0 ${40 * on}px ${color}`,
      }}
    >
      {text}
    </div>
  );
};

/** Shot 59: cruising over the lakes of northwestern Ontario; a warning sounds. */
export const Shot59: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(59);
  const { durationInFrames: d } = shotByNumber(59);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  const warnAt = local(59, "S81:warning");
  const tint = f >= warnAt ? 0.12 + 0.1 * Math.sin((f - warnAt) / 3) : 0;
  return (
    <AbsoluteFill>
      <CruiseScene camera={{ position: mix3(p, [-40, 10, -55], [-20, 6, -62]), target: mix3(p, [2, -2, 0], [-2, -1, 0]), fov: 38 }} abs={abs} />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, rgba(255,176,0,0) 45%, rgba(255,176,0,${tint}) 100%)` }} />
      <DataBox
        from={4}
        rows={[
          { label: "OVER", value: "RED LAKE, ONT." },
          { label: "ALTITUDE", value: "41,000 ft" },
        ]}
      />
      <CautionLamp from={warnAt} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ EICAS */

const CRT: React.FC<{ children: React.ReactNode; w?: number; h?: number }> = ({ children, w = 860, h = 560 }) => (
  <div style={{ padding: 26, background: "#23272e", border: "4px solid #0c0e11", borderRadius: 18, boxShadow: "14px 16px 0 rgba(0,0,0,0.45)" }}>
    <div
      style={{
        width: w,
        height: h,
        background: "radial-gradient(circle at 50% 45%, #0b1410 0%, #030605 80%)",
        borderRadius: 10,
        position: "relative",
        overflow: "hidden",
        fontFamily: fonts.mono,
        fontWeight: 600,
      }}
    >
      {children}
      <div style={{ position: "absolute", inset: 0, backgroundImage: "repeating-linear-gradient(180deg, rgba(255,255,255,0.035) 0 2px, transparent 2px 5px)" }} />
    </div>
  </div>
);

/** The engine/alert screen: two N1 arcs and a stack of amber messages. */
const Eicas: React.FC<{ msgs: { text: string; p: number }[]; n1?: [number, number] }> = ({ msgs, n1 = [0.82, 0.82] }) => {
  const f = useCurrentFrame();
  return (
    <CRT>
      <svg width={860} height={300} style={{ position: "absolute", top: 20, left: 0 }}>
        {n1.map((v, i) => {
          const cx = 250 + i * 360;
          const cy = 150;
          const r = 105;
          const a0 = Math.PI * 0.85;
          const a = a0 + v * Math.PI * 1.3;
          const pt = (ang: number, rr: number) => `${cx + Math.cos(ang) * rr} ${cy + Math.sin(ang) * rr}`;
          return (
            <g key={i}>
              <path d={`M ${pt(a0, r)} A ${r} ${r} 0 1 1 ${pt(a0 + Math.PI * 1.3, r)}`} fill="none" stroke="#e8eef4" strokeWidth={6} />
              <line x1={cx} y1={cy} x2={cx + Math.cos(a) * (r - 10)} y2={cy + Math.sin(a) * (r - 10)} stroke={colors.screen} strokeWidth={7} strokeLinecap="round" />
              <text x={cx} y={cy + 92} textAnchor="middle" fontFamily={fonts.mono} fontSize={40} fill="#e8eef4">
                {(v * 100).toFixed(1)}
              </text>
              <text x={cx} y={cy - 125} textAnchor="middle" fontFamily={fonts.mono} fontSize={28} fill="#5fd3ff">
                {i === 0 ? "L ENG" : "R ENG"}
              </text>
            </g>
          );
        })}
      </svg>
      <div style={{ position: "absolute", left: 60, top: 350, display: "flex", flexDirection: "column", gap: 18 }}>
        {msgs.map((m) => (
          <div
            key={m.text}
            style={{
              fontSize: 64,
              letterSpacing: 6,
              color: colors.amber,
              opacity: m.p > 0 ? (m.p < 1 ? m.p : Math.floor(f / 10) % 2 === 0 ? 1 : 0.82) : 0,
              textShadow: `0 0 18px ${colors.amber}`,
            }}
          >
            {m.text}
          </div>
        ))}
      </div>
    </CRT>
  );
};

/** Centrifugal pump icon. */
const PumpIcon: React.FC<{ spin: number }> = ({ spin }) => (
  <svg width={300} height={300} viewBox="0 0 300 300">
    <rect x={10} y={128} width={70} height={44} fill={colors.metal} stroke={colors.ink} strokeWidth={5} />
    <rect x={128} y={10} width={44} height={70} fill={colors.metal} stroke={colors.ink} strokeWidth={5} />
    <circle cx={150} cy={150} r={95} fill="#c9ced3" stroke={colors.ink} strokeWidth={6} />
    <g transform={`rotate(${spin} 150 150)`}>
      {[0, 60, 120, 180, 240, 300].map((a) => (
        <path key={a} d="M 150 150 Q 175 115 150 75" fill="none" stroke={colors.ink} strokeWidth={9} strokeLinecap="round" transform={`rotate(${a} 150 150)`} />
      ))}
    </g>
    <circle cx={150} cy={150} r={16} fill={colors.ink} />
  </svg>
);

/** Shot 60: FUEL PRESS L on the alert screen; beat: a pump with a question mark. */
export const Shot60: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(60);
  const pumpAt = shot.beats[0].at;
  const msg = interpolate(f, [2, 8], [0, 1], clamp);
  const card = useEnter(6, 200, 16);
  const card2 = useEnter(pumpAt + 2, 200, 16);
  const pump = useEnter(pumpAt, 200, 18);
  const slide = interpolate(f, [pumpAt - 4, pumpAt + 14], [0, 1], { ...clamp, easing: ease });
  const z = lerp(f, 0, shot.durationInFrames, 1, 1.05, Easing.linear);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 110, paddingBottom: 60 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 70 * slide, scale: String(z * interpolate(slide, [0, 1], [1, 0.78])) }}>
          <Eicas msgs={[{ text: "FUEL PRESS L", p: msg }]} />
          <div style={{ width: 380 * slide, overflow: "visible", opacity: pump, position: "relative", display: "flex", justifyContent: "center" }}>
            <div style={{ scale: String(interpolate(pump, [0, 1], [0.7, 1.25])), position: "relative" }}>
              <PumpIcon spin={f * 2} />
              <div style={{ position: "absolute", right: -60, top: -70, fontFamily: fonts.serif, fontWeight: 700, fontSize: 170, color: colors.amber, textShadow: "6px 6px 0 rgba(0,0,0,0.4)" }}>?</div>
            </div>
          </div>
        </div>
      </AbsoluteFill>
      {f < pumpAt ? <TopCard text="LOW FUEL PRESSURE · LEFT" p={card} /> : <TopCard text="A PUMP?" p={card2} />}
    </GridBackground>
  );
};

/** The fuel page: FUEL REMAINING looks healthy, from the crew's starting figure. */
const FuelPage: React.FC<{ hl: number }> = ({ hl }) => {
  const f = useCurrentFrame();
  const fill = interpolate(f, [4, 30], [0, 0.74], { ...clamp, easing: ease });
  return (
    <CRT w={820} h={540}>
      <div style={{ position: "absolute", top: 34, width: "100%", textAlign: "center", fontSize: 42, letterSpacing: 6, color: "#5fd3ff" }}>FUEL</div>
      <div style={{ position: "absolute", top: 120, left: 70, fontSize: 36, color: "#e8eef4", letterSpacing: 3 }}>REMAINING</div>
      <div style={{ position: "absolute", top: 180, left: 70, width: 680, height: 80, border: "4px solid #e8eef4" }}>
        <div style={{ width: `${fill * 100}%`, height: "100%", background: colors.screen, boxShadow: `0 0 24px ${colors.screen}` }} />
      </div>
      <div style={{ position: "absolute", top: 280, left: 70, fontSize: 52, color: colors.screen, letterSpacing: 6, opacity: interpolate(f, [26, 34], [0, 1], clamp) }}>
        PLENTY ✓
      </div>
      <div
        style={{
          position: "absolute",
          top: 410,
          left: 50,
          padding: "10px 20px",
          fontSize: 36,
          letterSpacing: 1,
          whiteSpace: "nowrap",
          color: "#e8eef4",
          border: `4px solid rgba(255,176,0,${hl})`,
          borderRadius: 8,
          boxShadow: `0 0 ${24 * hl}px rgba(255,176,0,${hl * 0.8})`,
        }}
      >
        START FUEL (ENTERED) <span style={{ color: colors.kg }}>22,300 kg</span>
      </div>
    </CRT>
  );
};

/** Shot 61: the fuel page says plenty; beat: it traces back to the crew's sum; beat: a second warning. */
export const Shot61: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(61);
  const [traceAt, warnAt] = shot.beats.map((b) => b.at);
  const card = useEnter(4, 200, 16);
  const card2 = useEnter(traceAt + 26, 200, 16);
  const slide = interpolate(f, [traceAt - 6, traceAt + 14], [0, 1], { ...clamp, easing: ease });
  const sum = useEnter(traceAt + 6, 200, 18);
  const line = interpolate(f, [traceAt + 16, traceAt + 32], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const hl = interpolate(f, [traceAt, traceAt + 10], [0, 1], clamp);
  const msg2 = interpolate(f, [warnAt + 4, warnAt + 10], [0, 1], clamp);
  if (f >= warnAt) {
    return (
      <GridBackground>
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 110, paddingBottom: 60 }}>
          <div style={{ scale: String(lerp(f, warnAt, shot.durationInFrames, 1, 1.05, Easing.linear)) }}>
            <Eicas msgs={[{ text: "FUEL PRESS L", p: 1 }, { text: "FUEL PRESS R", p: msg2 }]} />
          </div>
        </AbsoluteFill>
        <CautionLamp from={warnAt + 4} />
      </GridBackground>
    );
  }
  const zoom = lerp(f, 0, traceAt, 1, 1.05, Easing.linear);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 110, paddingBottom: 60 }}>
        <div style={{ display: "flex", alignItems: "flex-end" }}>
          <div style={{ width: interpolate(slide, [0, 1], [872, 720]), height: 600, position: "relative" }}>
            <div style={{ position: "absolute", left: 0, top: 0, transformOrigin: "left center", scale: String(zoom * interpolate(slide, [0, 1], [1, 0.82])) }}>
              <FuelPage hl={hl} />
            </div>
          </div>
          <svg width={150 * slide} height={80} viewBox="0 0 150 80" style={{ marginBottom: 90, overflow: "visible" }}>
            <line x1={10} y1={40} x2={10 + 110 * line} y2={40} stroke={colors.amber} strokeWidth={8} strokeDasharray="16 10" />
            {line > 0.95 ? <path d="M 105 18 L 135 40 L 105 62" fill="none" stroke={colors.amber} strokeWidth={8} strokeLinejoin="round" /> : null}
          </svg>
          <div style={{ width: 700 * slide, height: 560, position: "relative", opacity: sum }}>
            <div style={{ position: "absolute", left: 0, top: 40, transformOrigin: "top left", scale: "0.6", translate: `${interpolate(sum, [0, 1], [40, 0])}px 0px` }}>
              <SumCard lines={[1, 1, 1, 1]} />
            </div>
            <div style={{ position: "absolute", left: 0, width: 710, textAlign: "center", top: 330, fontFamily: fonts.serif, fontWeight: 700, fontSize: 46, color: colors.parchment, letterSpacing: 3, ...rise(card2) }}>
              (THE CREW&apos;S NUMBER)
            </div>
          </div>
        </div>
      </AbsoluteFill>
      <TopCard text="COMPUTER: PLENTY OF FUEL" p={card} />
    </GridBackground>
  );
};

/* ------------------------------------------------------------------ engines */

/** Shot 62: the left engine spools down. */
export const Shot62: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(62);
  const { durationInFrames: d } = shotByNumber(62);
  const p = lerp(f, 0, d, 0, 1);
  const stop = LEFT_STOP();
  const engines = abs < stop ? "2" : abs < stop + 20 ? "2 → 1" : "1";
  return (
    <AbsoluteFill>
      <CruiseScene camera={{ position: mix3(p, [17, -1, -19], [14, -1.5, -16.5]), target: [0.5, -2.8, -7.9], fov: 34 }} abs={abs} leftStop={stop} rightStop={RIGHT_STOP()} />
      <DataBox rows={[{ label: "ENGINES", value: engines, color: engines === "2" ? colors.white : colors.amber }]} />
    </AbsoluteFill>
  );
};

/** Shot 63: the route bends toward Winnipeg; Winnipeg pulses. */
export const Shot63: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(63);
  const divert = interpolate(f, [local(63, "S88:descent") - 4, local(63, "S88:winnipeg") + 10], [0.001, 1], { ...clamp, easing: ease });
  const zoom = lerp(f, 0, d, 1.0, 1.35, Easing.inOut(Easing.sin));
  const card = useEnter(local(63, "S88:winnipeg") - 4, 200, 16);
  const pulse = f >= local(63, "S88:winnipeg") ? (f - local(63, "S88:winnipeg")) / 30 : 0;
  return (
    <GridBackground>
      <FlightMap draw={1} plane={RED_LAKE_T} divert={divert} pulse={pulse} zoom={zoom} />
      <TopCard text="DIVERT: WINNIPEG" p={card} />
      <DataBox from={local(63, "S88:one") - 4} rows={[{ label: "ENGINES", value: "1", color: colors.amber }]} />
    </GridBackground>
  );
};

/** Shot 64: slow push toward the panel; the warning lights come on. */
export const Shot64: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(64);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  const soundAt = local(64, "S89:sound");
  const warn = f >= soundAt ? (Math.floor((f - soundAt) / 8) % 2 === 0 ? 1 : 0.25) : 0;
  const cam: CameraSpec = { position: mix3(p, [-0.9, 1.5, -0.15], [-0.35, 1.42, -0.05]), target: [1.1, 1.1, 0], fov: 60 };
  return (
    <AbsoluteFill>
      <CockpitScene camera={cam} dark={0.2}>
        <Cockpit pilots warn={warn} warnColor="#ff3b30" />
        {warn > 0 ? <pointLight position={[0.7, 1.3, 0]} intensity={2.2 * warn} distance={2.5} color="#ff3b30" /> : null}
      </CockpitScene>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, rgba(255,40,30,0) 50%, rgba(255,40,30,${0.22 * warn}) 100%)` }} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ checklist binder */

const TABS = ["ENG FIRE", "ENG FAIL", "FUEL", "HYD", "ELEC", "PRESS"];

/** One checklist page with a title and ruled lines. */
const Sheet: React.FC<{ title: string; style?: React.CSSProperties }> = ({ title, style }) => (
  <div
    style={{
      position: "absolute",
      left: 40,
      top: 30,
      width: 640,
      height: 560,
      background: "#f4efe2",
      border: `3px solid ${colors.ink}`,
      fontFamily: fonts.mono,
      color: colors.ink,
      padding: "34px 40px",
      boxSizing: "border-box",
      overflow: "hidden",
      ...style,
    }}
  >
    <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 50, letterSpacing: 4, whiteSpace: "nowrap" }}>{title}</div>
    {Array.from({ length: 7 }, (_, i) => (
      <div key={i} style={{ height: 14, width: `${88 - (i % 3) * 14}%`, background: "rgba(26,26,26,0.16)", marginTop: 26 }} />
    ))}
  </div>
);

/**
 * Checklist binder: colored tabs down the side; `missing` shows the gap where no tab is.
 * While `flip` runs 0..1, the page `turning` folds flat toward the spine, revealing `page`.
 */
const Binder: React.FC<{ missing: number; flip?: number; page?: string; turning?: string }> = ({ missing, flip = 0, page, turning }) => (
  <div style={{ position: "relative", width: 760, height: 620, filter: "drop-shadow(14px 16px 0 rgba(0,0,0,0.45))" }}>
    <div style={{ position: "absolute", inset: 0, background: "#7a1f24", border: `4px solid ${colors.ink}`, borderRadius: 10 }} />
    <Sheet title={page ?? "EMERGENCY CHECKLISTS"} />
    {turning && flip > 0 ? (
      <>
        {/* shadow cast by the turning page */}
        <div style={{ position: "absolute", left: 40, top: 30, width: 640 * (1 - flip) + 30, height: 560, background: `linear-gradient(90deg, rgba(0,0,0,${0.25 * (1 - flip)}) 0%, rgba(0,0,0,0) 100%)` }} />
        <Sheet
          title={turning}
          style={{
            transformOrigin: "left center",
            transform: `scaleX(${1 - flip})`,
            filter: `brightness(${1 - 0.25 * flip})`,
          }}
        />
      </>
    ) : null}
    {TABS.map((t, i) => (
      <div
        key={t}
        style={{
          position: "absolute",
          right: -150,
          top: 40 + i * 82,
          width: 170,
          height: 66,
          background: ["#c0392b", "#d97706", "#2a9d8f", "#3b6ea5", "#8a6bbf", "#5b7c5f"][i],
          border: `3px solid ${colors.ink}`,
          borderRadius: "0 10px 10px 0",
          fontFamily: fonts.mono,
          fontWeight: 700,
          fontSize: 26,
          color: "#fff",
          display: "flex",
          alignItems: "center",
          paddingLeft: 26,
          boxSizing: "border-box",
        }}
      >
        {t}
      </div>
    ))}
    <div
      style={{
        position: "absolute",
        right: -150,
        top: 40 + TABS.length * 82,
        width: 170,
        height: 66,
        border: `4px dashed rgba(244,239,226,${missing})`,
        borderRadius: "0 10px 10px 0",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        fontFamily: fonts.serif,
        fontWeight: 700,
        fontSize: 52,
        color: colors.redBright,
        opacity: missing,
      }}
    >
      ?
    </div>
  </div>
);

/** A long, steady tone as a waveform. */
const Waveform: React.FC<{ p: number }> = ({ p }) => {
  const f = useCurrentFrame();
  const pts = Array.from({ length: 241 }, (_, i) => {
    const x = i * 6;
    const env = Math.min(1, i / 20) * Math.min(1, (240 - i) / 20);
    const y = 120 + Math.sin(i * 0.9 + f * 0.8) * 90 * env * (i / 240 < p ? 1 : 0);
    return `${x},${y.toFixed(1)}`;
  }).join(" ");
  return (
    <svg width={1440} height={240}>
      <line x1={0} y1={120} x2={1440} y2={120} stroke="rgba(244,239,226,0.25)" strokeWidth={2} />
      <polyline points={pts} fill="none" stroke={colors.redBright} strokeWidth={5} strokeLinejoin="round" />
    </svg>
  );
};

/** Shot 65: the all-engines-out tone and card; beat: a checklist binder with no tab for it. */
export const Shot65: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(65);
  const binderAt = shot.beats[0].at;
  const wave = interpolate(f, [0, 40], [0, 1], clamp);
  const card = useEnter(local(65, "S90:all") - 6, 200, 16);
  const binder = useEnter(binderAt, 200, 18);
  const missing = interpolate(f, [local(65, "S91:need") - 10, local(65, "S91:need") + 4], [0, 1], clamp);
  if (f >= binderAt) {
    const z = lerp(f, binderAt, shot.durationInFrames, 1, 1.06, Easing.linear);
    return (
      <GridBackground>
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingRight: 150, paddingBottom: 60 }}>
          <div style={{ ...rise(binder), scale: String(z) }}>
            <Binder missing={missing} />
          </div>
        </AbsoluteFill>
      </GridBackground>
    );
  }
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 220 }}>
        <Waveform p={wave} />
      </AbsoluteFill>
      <AbsoluteFill style={{ alignItems: "center", top: 170 }}>
        <div style={{ ...rise(card), height: "fit-content" }}>
          <ParchmentCard style={{ fontSize: 90, fontWeight: 700, letterSpacing: 8, color: colors.redBright }}>“ALL ENGINES OUT”</ParchmentCard>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Shot 66: the right engine stops; beat: the screens go dark one by one; beat: only standby instruments glow. */
export const Shot66: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(66);
  const shot = shotByNumber(66);
  const [darkAt, standbyAt] = shot.beats.map((b) => b.at);
  const stop = RIGHT_STOP();
  if (f >= darkAt) {
    const p = lerp(f, darkAt, shot.durationInFrames, 0, 1, Easing.inOut(Easing.sin));
    const order = [2, 3, 0, 5, 1, 4];
    const screens = [0, 1, 2, 3, 4, 5].map((i) => interpolate(f, [darkAt + 6 + order.indexOf(i) * 6, darkAt + 10 + order.indexOf(i) * 6], [1, 0], clamp));
    const dark = interpolate(f, [darkAt + 30, standbyAt], [0, 1], clamp);
    const glow = interpolate(f, [standbyAt, standbyAt + 14], [0, 1], clamp);
    const cam: CameraSpec = { position: mix3(p, [-0.85, 1.6, -0.1], [-0.35, 1.45, 0]), target: [1.3, 0.95, 0], fov: 60 };
    return (
      <AbsoluteFill>
        <CockpitScene camera={cam} dark={dark}>
          <Cockpit pilots screens={screens} standby={glow} />
          {glow > 0 ? <pointLight position={[1.1, 0.9, 0]} intensity={0.8 * glow} distance={1.2} color="#ffe6b0" /> : null}
        </CockpitScene>
        <AbsoluteFill style={{ background: `rgba(0,0,0,${0.45 * dark})` }} />
        <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 30%, rgba(0,0,0,${0.5 * dark}) 100%)` }} />
        {[-0.33, -0.11, 0.11, 0.33].map((z) => {
          const q = toScreen(cam, [1.225, 0.787, z]);
          return (
            <div
              key={z}
              style={{
                position: "absolute",
                left: q[0],
                top: q[1],
                width: 150,
                height: 150,
                translate: "-50% -50%",
                borderRadius: "50%",
                opacity: glow,
                background: "radial-gradient(circle, rgba(255,226,160,0.95) 0%, rgba(255,200,120,0.45) 22%, rgba(255,180,90,0) 65%)",
                mixBlendMode: "screen",
              }}
            />
          );
        })}
      </AbsoluteFill>
    );
  }
  const p = lerp(f, 0, darkAt, 0, 1);
  const engines = abs < stop ? "1" : abs < stop + 16 ? "1 → 0" : "0";
  return (
    <AbsoluteFill>
      <CruiseScene camera={{ position: mix3(p, [16, -1.2, 19], [14, -1.6, 17]), target: [0.5, -2.8, 7.9], fov: 34 }} abs={abs} leftStop={LEFT_STOP()} rightStop={stop} />
      <DataBox rows={[{ label: "ENGINES", value: engines, color: engines === "0" ? colors.redBright : colors.amber }]} />
    </AbsoluteFill>
  );
};

/** Shot 67 (music only): the jet gliding in silence over the clouds at sunset. */
export const Shot67: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(67);
  const { durationInFrames: d } = shotByNumber(67);
  const p = lerp(f, 0, d, 0, 1, Easing.linear);
  return (
    <AbsoluteFill>
      <CruiseScene
        camera={{ position: mix3(p, [150, 30, -170], [130, 22, -150]), target: mix3(p, [0, 6, 0], [0, 2, 0]), fov: 30 }}
        abs={abs}
        leftStop={LEFT_STOP()}
        rightStop={RIGHT_STOP()}
        sky={SKY_DUSK}
        fog={FOG_DUSK}
        contrails={false}
        jetPos={[0, -p * 4, 0]}
        jetRot={[0, 0, -0.05]}
      />
    </AbsoluteFill>
  );
};

/** Shot 68: under the belly the ram air turbine swings down and spins. */
export const Shot68: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(68);
  const { durationInFrames: d } = shotByNumber(68);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  const dropAt = local(68, "S95:drops");
  const rat = interpolate(f, [dropAt - 6, dropAt + 16], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.4)) });
  // Spin speeds up after it locks down.
  const g = Math.max(0, f - (dropAt + 10));
  const spin = g < 30 ? (g * g) / 60 : 15 + (g - 30) * 1.0;
  const cam: CameraSpec = { position: mix3(p, [3.5, -6.6, 7.5], [2.2, -6.0, 6.2]), target: [-1.7, -3.3, 2.1], fov: 40 };
  const pin = toScreen(cam, [-1.75, -3.7, 2.1]);
  return (
    <AbsoluteFill>
      <CruiseScene camera={cam} abs={abs} leftStop={LEFT_STOP()} rightStop={RIGHT_STOP()} contrails={false} jet={{ rat, ratSpin: spin }} />
      <Label
        text="RAM AIR TURBINE"
        sub="WIND-DRIVEN · POWERS THE CONTROLS"
        x={Math.min(1500, Math.max(420, pin[0] + 380))}
        y={210}
        pinX={pin[0]}
        pinY={pin[1]}
        from={local(68, "S95:ram") - 8}
        fontSize={46}
      />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ standby instruments */

const Bezel: React.FC<{ on: number; children: React.ReactNode }> = ({ on, children }) => (
  <div
    style={{
      width: 300,
      height: 300,
      borderRadius: "50%",
      background: "#16191d",
      border: "10px solid #2b3037",
      boxShadow: `0 0 ${60 * on}px rgba(255,214,140,${0.45 * on}), 10px 12px 0 rgba(0,0,0,0.45)`,
      display: "flex",
      justifyContent: "center",
      alignItems: "center",
      overflow: "hidden",
      position: "relative",
    }}
  >
    <div style={{ opacity: 0.15 + 0.85 * on, width: "100%", height: "100%" }}>{children}</div>
  </div>
);

const ticks = (n: number, r1: number, r2: number) =>
  Array.from({ length: n }, (_, i) => {
    const a = (i / n) * Math.PI * 2;
    return <line key={i} x1={150 + Math.cos(a) * r1} y1={150 + Math.sin(a) * r1} x2={150 + Math.cos(a) * r2} y2={150 + Math.sin(a) * r2} stroke="#f4efe2" strokeWidth={i % 5 === 0 ? 5 : 2} />;
  });

const Airspeed: React.FC<{ t: number }> = ({ t }) => (
  <svg width={280} height={280} viewBox="0 0 300 300">
    {ticks(40, 112, 130)}
    <text x={150} y={110} textAnchor="middle" fontFamily={fonts.mono} fontSize={26} fill="#f4efe2">KNOTS</text>
    <line x1={150} y1={150} x2={150 + Math.cos(t) * 110} y2={150 + Math.sin(t) * 110} stroke="#f4efe2" strokeWidth={8} strokeLinecap="round" />
    <circle cx={150} cy={150} r={12} fill="#f4efe2" />
  </svg>
);
const Altimeter: React.FC<{ t: number }> = ({ t }) => (
  <svg width={280} height={280} viewBox="0 0 300 300">
    {ticks(50, 116, 130)}
    {[0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map((n) => {
      const a = (n / 10) * Math.PI * 2 - Math.PI / 2;
      return (
        <text key={n} x={150 + Math.cos(a) * 92} y={160 + Math.sin(a) * 92} textAnchor="middle" fontFamily={fonts.mono} fontSize={30} fill="#f4efe2">
          {n}
        </text>
      );
    })}
    <line x1={150} y1={150} x2={150 + Math.cos(t) * 105} y2={150 + Math.sin(t) * 105} stroke="#f4efe2" strokeWidth={7} strokeLinecap="round" />
    <line x1={150} y1={150} x2={150 + Math.cos(t / 10) * 60} y2={150 + Math.sin(t / 10) * 60} stroke="#f4efe2" strokeWidth={12} strokeLinecap="round" />
    <circle cx={150} cy={150} r={12} fill="#f4efe2" />
  </svg>
);
const Horizon: React.FC<{ roll: number }> = ({ roll }) => (
  <svg width={300} height={300} viewBox="0 0 300 300">
    <g transform={`rotate(${roll} 150 150)`}>
      <rect x={-100} y={-100} width={500} height={250} fill="#2f7fd6" />
      <rect x={-100} y={150} width={500} height={250} fill="#8a5a2b" />
      <line x1={-100} y1={150} x2={400} y2={150} stroke="#fff" strokeWidth={4} />
      {[-40, -20, 20, 40].map((d) => (
        <line key={d} x1={120 - Math.abs(d) / 2} y1={150 + d} x2={180 + Math.abs(d) / 2} y2={150 + d} stroke="#fff" strokeWidth={3} />
      ))}
    </g>
    <path d="M 70 150 L 125 150 L 150 170 L 175 150 L 230 150" fill="none" stroke={colors.amber} strokeWidth={9} strokeLinejoin="round" />
  </svg>
);
const Compass: React.FC<{ hdg: number }> = ({ hdg }) => (
  <svg width={300} height={300} viewBox="0 0 300 300">
    <rect x={0} y={0} width={300} height={300} fill="#22262c" />
    <rect x={30} y={95} width={240} height={110} rx={16} fill="#0d0f12" stroke="#555" strokeWidth={4} />
    {Array.from({ length: 13 }, (_, i) => {
      const deg = Math.round(hdg / 10) * 10 + (i - 6) * 10;
      const x = 150 + (deg - hdg) * 3.2;
      const d = ((deg % 360) + 360) % 360;
      const label = d === 0 ? "N" : d === 90 ? "E" : d === 180 ? "S" : d === 270 ? "W" : d % 30 === 0 ? String(d / 10) : "";
      return (
        <g key={i}>
          <line x1={x} y1={110} x2={x} y2={label ? 135 : 125} stroke="#f4efe2" strokeWidth={3} />
          {label ? (
            <text x={x} y={178} textAnchor="middle" fontFamily={fonts.mono} fontWeight={700} fontSize={38} fill="#f4efe2">
              {label}
            </text>
          ) : null}
        </g>
      );
    })}
    <line x1={150} y1={92} x2={150} y2={208} stroke={colors.redBright} strokeWidth={5} />
  </svg>
);

/** Shot 69: four standby instruments light up in turn. */
export const Shot69: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(69);
  const at = shot.beats.map((b) => b.at);
  const z = lerp(f, 0, shot.durationInFrames, 1, 1.07, Easing.inOut(Easing.sin));
  const ons = at.map((a) => interpolate(f, [a - 4, a + 6], [0, 1], clamp));
  const labels = at.map((a) => interpolate(f, [a, a + 10], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) }));
  const names = ["SPEED", "HEIGHT", "HORIZON", "COMPASS"];
  const card = useEnter(4, 200, 16);
  const gauges = [
    <Airspeed key="a" t={-0.6 + Math.sin(f / 30) * 0.03} />,
    <Altimeter key="b" t={-Math.PI / 2 + 2.4 - f * 0.01} />,
    <Horizon key="c" roll={-6 + Math.sin(f / 25) * 2} />,
    <Compass key="d" hdg={290 + Math.sin(f / 40) * 4} />,
  ];
  return (
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, #2a2f36 0%, #0c0e11 75%)" }}>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 60, paddingBottom: 120, scale: String(z) }}>
        <div style={{ display: "flex", gap: 70 }}>
          {gauges.map((g, i) => (
            <div key={i} style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 34 }}>
              <Bezel on={ons[i]}>
                <div style={{ display: "flex", justifyContent: "center", alignItems: "center", width: "100%", height: "100%" }}>{g}</div>
              </Bezel>
              <div style={{ ...rise(labels[i]) }}>
                <ParchmentCard style={{ fontSize: 44, fontWeight: 700, letterSpacing: 4, padding: "8px 26px" }}>{names[i]}</ParchmentCard>
              </div>
            </div>
          ))}
        </div>
      </AbsoluteFill>
      <TopCard text="BACKUP INSTRUMENTS" p={card} size={50} />
    </AbsoluteFill>
  );
};

/** Shot 70: top-down glide with a wingspan dimension line. */
export const Shot70: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(70);
  const { durationInFrames: d } = shotByNumber(70);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  // Camera centered on the jet's axis, so the wings sit level on screen.
  const cam: CameraSpec = { position: mix3(p, [-30, 92, 0], [-26, 80, 0]), target: [2, 0, 0], fov: 44 };
  const a = toScreen(cam, [-8.4, 0.8, -23.8]);
  const b = toScreen(cam, [-8.4, 0.8, 23.8]);
  const dimAt = local(70, "S101:wingspan") - 6;
  const draw = interpolate(f, [dimAt, dimAt + 18], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const text = useEnter(local(70, "S101:hundred") - 6, 200, 16);
  // Dimension line parallel to the wingtip-to-wingtip axis, offset toward the nose.
  const mid: P = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
  const angle = (Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI;
  const off = -110;
  const half = (len / 2) * draw;
  return (
    <AbsoluteFill>
      <CruiseScene camera={cam} abs={abs} leftStop={LEFT_STOP()} rightStop={RIGHT_STOP()} sky={SKY_DUSK} fog={FOG_DUSK} contrails={false} jet={{ rat: 1, ratSpin: abs * 0.9 }} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g
          transform={`translate(${mid[0]} ${mid[1]}) rotate(${angle})`}
          opacity={draw > 0 ? 1 : 0}
          stroke={colors.white}
          strokeWidth={5}
          style={{ filter: "drop-shadow(2px 3px 0 rgba(0,0,0,0.5))" }}
        >
          <line x1={-len / 2} y1={0} x2={-len / 2} y2={off - 20} strokeDasharray="10 8" opacity={draw} />
          <line x1={len / 2} y1={0} x2={len / 2} y2={off - 20} strokeDasharray="10 8" opacity={draw} />
          <line x1={-half} y1={off} x2={half} y2={off} />
          <path d={`M ${-half + 26} ${off - 16} L ${-half} ${off} L ${-half + 26} ${off + 16}`} fill="none" />
          <path d={`M ${half - 26} ${off - 16} L ${half} ${off} L ${half - 26} ${off + 16}`} fill="none" />
        </g>
      </svg>
      <TopCard text="WINGSPAN 156 ft (47.6 m)" p={text} />
    </AbsoluteFill>
  );
};

/** Shot 71: the checklist binder flips through; there is no page for this. */
export const Shot71: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(71);
  // Pages turn one after another; the last one reveals the empty page.
  const pages = ["ENGINE FIRE", "ENGINE FAILURE", "FUEL", "ELECTRICAL", "ALL ENGINES OUT?"];
  const flips = pages.length - 1;
  const per = 7;
  const k = Math.min(flips, Math.floor(f / per));
  const flip = k < flips ? Easing.inOut(Easing.quad)((f % per) / per) : 0;
  const blank = k >= flips;
  const stamp = interpolate(f, [flips * per + 2, flips * per + 10], [0, 1], { ...clamp, easing: Easing.out(Easing.back(2)) });
  const z = lerp(f, 0, d, 1, 1.05, Easing.linear);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingRight: 150, paddingBottom: 60 }}>
        <div style={{ position: "relative", scale: String(z) }}>
          <Binder missing={0} flip={flip} turning={blank ? undefined : pages[k]} page={pages[Math.min(flips, k + 1)]} />
          {blank ? (
            <div
              style={{
                position: "absolute",
                left: 360,
                top: 330,
                translate: "-50% -50%",
                rotate: "-10deg",
                scale: String(interpolate(stamp, [0, 1], [1.8, 1])),
                opacity: stamp,
                border: `8px solid ${colors.redBright}`,
                color: colors.redBright,
                fontFamily: fonts.serif,
                fontWeight: 700,
                fontSize: 84,
                letterSpacing: 6,
                padding: "6px 30px",
                whiteSpace: "nowrap",
                background: "rgba(244,239,226,0.85)",
              }}
            >
              NO CHECKLIST
            </div>
          ) : null}
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};
