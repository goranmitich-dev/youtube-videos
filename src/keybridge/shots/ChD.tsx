import React from "react";
import { AbsoluteFill, interpolate, interpolateColors, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { useEnter } from "../../grid/ui";
import { CanvasSize } from "../../gimli/three/World";
import { BRIDGE, Car, DALI, DECKHOUSE_X, Dali, HarborScene, PoliceCar, Terminal, Tug, WorkTruck, camAt, deckY, useMat, type CameraSpec, type V3 } from "../three/Harbor";
import { colors, fonts } from "../theme";
import { at, beatAt, ramp, shotLen } from "./common";
import {
  ALL,
  BridgeElevation,
  CarIcon,
  EL,
  ForceArrow,
  HBars,
  HarborMap,
  Navy,
  NoSign,
  OneLine,
  PoliceIcon,
  ShipBow,
  ShipSide,
  ShipTop,
  StatusPanel,
  Svg,
  T,
  TD,
  Timer,
  TopDown,
  TruckIcon,
  Waves,
  channelAt,
  ex,
  ey,
  laneY,
  tx,
} from "./kb";

/*
 * Chapter "Four minutes" (shots 70–100): departure, the first blackout, the recovery that came too late,
 * the second blackout, the bridge closed to traffic, the impact as a line drawing, and the eight dots.
 * Sensitivity: no people anywhere (no silhouettes either), the road crew only as parked trucks before
 * the impact, the collapse only as static dashed outlines, no vehicles in the collapse drawings, no names.
 */

const INK = "#e9f1fb";
const OUTC = "#14161c";
const GRAY = "#4a5570";
const GRAYT = "#8a93ad";
const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// ---------------------------------------------------------------------
// Small local helpers
// ---------------------------------------------------------------------

/** Fade a layer in over n frames (shot start after a different look). */
const FadeIn: React.FC<{ n?: number; children: React.ReactNode; bg?: string }> = ({ n = 10, children, bg = "#000" }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: bg }}>
      <AbsoluteFill style={{ opacity: ramp(f, 0, n) }}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Black mono label centered near the top; enters at `from`, leaves at `until`. Children may hold parts that appear later. */
const Label: React.FC<{ children: React.ReactNode; from: number; until?: number; color?: string; size?: number; top?: number; border?: string }> = ({ children, from, until, color = colors.white, size = 44, top = 40, border }) => {
  const f = useCurrentFrame();
  const p = useEnter(from);
  const out = until === undefined ? 1 : 1 - ramp(f, until, until + 6);
  if (p * out <= 0.001) return null;
  return (
    <div style={{ position: "absolute", top, width: "100%", display: "flex", justifyContent: "center" }}>
      <div
        style={{
          ...mono,
          fontSize: size,
          letterSpacing: size * 0.08,
          color,
          background: "rgba(0,0,0,0.78)",
          border: border ? `2px solid ${border}` : "1px solid rgba(255,255,255,0.22)",
          padding: `${size * 0.2}px ${size * 0.5}px`,
          opacity: p * out,
          translate: `0px ${(1 - p) * 16}px`,
          whiteSpace: "nowrap",
        }}
      >
        {children}
      </div>
    </div>
  );
};

/** A part of a label that fades in later (keeps the box size). */
const Later: React.FC<{ from: number; children: React.ReactNode; color?: string }> = ({ from, children, color }) => {
  const f = useCurrentFrame();
  return <span style={{ opacity: ramp(f, from, from + 8), color }}>{children}</span>;
};

/** Clock tag top-left: big gold time, optional sub line that appears later. */
const ClockTag: React.FC<{ text: string; from: number; sub?: string; subFrom?: number; red?: boolean; x?: number; y?: number }> = ({ text, from, sub, subFrom = from, red, x = 80, y = 70 }) => {
  const f = useCurrentFrame();
  const p = useEnter(from);
  return (
    <div style={{ position: "absolute", top: y, left: x, opacity: p, translate: `${(1 - p) * -30}px 0px`, background: "rgba(0,0,0,0.8)", border: `2px solid ${red ? colors.redBright : "rgba(255,255,255,0.3)"}`, padding: "12px 26px" }}>
      <div style={{ ...mono, fontSize: 50, color: red ? "#ff8a7a" : colors.gold, letterSpacing: 3 }}>{text}</div>
      {sub ? <div style={{ ...mono, fontSize: 26, color: colors.white, letterSpacing: 3, opacity: 0.9 * ramp(f, subFrom, subFrom + 8) }}>{sub}</div> : null}
    </div>
  );
};

/** Angle of a pump impeller that runs at `speed` deg/frame and slows linearly to a stop at frame `stopAt`. */
const spin = (f: number, stopAt: number, speed = 14) => {
  const t = Math.min(f, stopAt);
  return speed * (t - (t * t) / (2 * stopAt));
};

/** Pump icon: circle with a three-blade impeller; `on` 1 = gold (running), 0 = gray. */
const Pump: React.FC<{ x: number; y: number; r?: number; angle: number; on: number; label?: string }> = ({ x, y, r = 56, angle, on, label }) => {
  const col = interpolateColors(on, [0, 1], [GRAY, colors.gold]);
  return (
    <g>
      <circle cx={x} cy={y} r={r} fill="#0b1329" stroke={col} strokeWidth={6} />
      <g transform={`rotate(${angle} ${x} ${y})`}>
        {[0, 120, 240].map((a) => (
          <path key={a} d={`M ${x} ${y} Q ${x + r * 0.5} ${y - r * 0.35} ${x + r * 0.72} ${y}`} transform={`rotate(${a} ${x} ${y})`} fill="none" stroke={col} strokeWidth={6} strokeLinecap="round" />
        ))}
        <circle cx={x} cy={y} r={7} fill={col} />
      </g>
      {label ? (
        <T x={x} y={y + r + 42} size={24} color={on > 0.5 ? INK : GRAYT}>
          {label}
        </T>
      ) : null}
    </g>
  );
};

/** Ship's wheel (spoked), rotated by `angle` degrees. */
const Wheel: React.FC<{ x: number; y: number; r?: number; angle: number; color?: string }> = ({ x, y, r = 110, angle, color = INK }) => (
  <g transform={`rotate(${angle} ${x} ${y})`}>
    <circle cx={x} cy={y} r={r} fill="none" stroke={color} strokeWidth={10} />
    <circle cx={x} cy={y} r={22} fill="#0b1329" stroke={color} strokeWidth={8} />
    {Array.from({ length: 8 }, (_, i) => {
      const a = (i / 8) * Math.PI * 2;
      return <line key={i} x1={x + Math.cos(a) * 22} y1={y + Math.sin(a) * 22} x2={x + Math.cos(a) * (r + 34)} y2={y + Math.sin(a) * (r + 34)} stroke={color} strokeWidth={i === 0 ? 12 : 8} strokeLinecap="round" />;
    })}
  </g>
);

/** Small side view of a tug (for the radio shot). */
const TugIcon: React.FC<{ x: number; y: number; s?: number; color?: string; p?: number }> = ({ x, y, s = 1, color = INK, p = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p} fill="rgba(233,241,251,0.08)" stroke={color} strokeWidth={4} strokeLinejoin="round">
    <path d="M -80 0 L 70 0 L 90 -26 L -90 -26 Z" />
    <rect x={-30} y={-62} width={56} height={36} />
    <rect x={-14} y={-86} width={30} height={24} />
    <line x1={34} y1={-26} x2={34} y2={-56} />
  </g>
);

/** Thin tow line between two world points. */
const Rope: React.FC<{ a: V3; b: V3; opacity?: number }> = ({ a, b, opacity = 1 }) => {
  if (opacity <= 0.01) return null;
  const va = new THREE.Vector3(...a);
  const vb = new THREE.Vector3(...b);
  const d = vb.clone().sub(va);
  const len = d.length();
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
  const mid = va.add(vb).multiplyScalar(0.5);
  return (
    <mesh position={mid} quaternion={q}>
      <cylinderGeometry args={[0.35, 0.35, len, 6]} />
      <meshBasicMaterial color="#e6dcc0" transparent opacity={opacity} fog={false} />
    </mesh>
  );
};

/** Lamp posts along the quay at night (a pool of light each, unlit materials). */
const QuayLamps: React.FC<{ x0?: number; x1?: number; z?: number }> = ({ x0 = -380, x1 = 380, z = -14 }) => {
  const xs: number[] = [];
  for (let x = x0; x <= x1; x += 60) xs.push(x);
  return (
    <group>
      {xs.map((x) => (
        <group key={x}>
          <mesh position={[x, 12, z]}>
            <boxGeometry args={[0.8, 20, 0.8]} />
            <meshBasicMaterial color="#20242c" />
          </mesh>
          <mesh position={[x, 22.5, z]}>
            <sphereGeometry args={[1.4, 8, 6]} />
            <meshBasicMaterial color="#ffd99a" fog={false} />
          </mesh>
          <mesh position={[x, 22.5, z]}>
            <sphereGeometry args={[3.5, 12, 8]} />
            <meshBasicMaterial color="#ffcf86" transparent opacity={0.12} fog={false} depthWrite={false} />
          </mesh>
        </group>
      ))}
    </group>
  );
};

/** Dark window frames over the deckhouse's lit front windows (local to Dali, heading 0). No people. */
const Mullions: React.FC<{ position: V3 }> = ({ position }) => {
  const rows: React.ReactNode[] = [];
  for (let z = -19.5; z <= 19.6; z += 3) {
    rows.push(
      <mesh key={`a${z}`} position={[DECKHOUSE_X + 7.4, DALI.freeboard + 14.8, z]}>
        <boxGeometry args={[0.2, 24, 0.55]} />
        <meshBasicMaterial color="#1b1e26" />
      </mesh>,
    );
  }
  for (let z = -22; z <= 22.1; z += 2.75) {
    rows.push(
      <mesh key={`b${z}`} position={[DECKHOUSE_X + 7.6, DALI.freeboard + 30.5, z]}>
        <boxGeometry args={[0.2, 2, 0.45]} />
        <meshBasicMaterial color="#1b1e26" />
      </mesh>,
    );
  }
  return <group position={position}>{rows}</group>;
};

/**
 * Approach spans drawn locally, flat. (The shared KeyBridge approach uses `beam` with the deck width on the
 * box's first axis, which turns into height: the approaches come out as 24 m tall walls. Shots here pass
 * `approaches: false` and draw these instead.)
 */
const Approaches: React.FC = () => {
  const concrete = useMat(colors.concrete);
  const parts: React.ReactNode[] = [];
  for (const s of [-1, 1]) {
    for (let a = BRIDGE.side; a < BRIDGE.approachEnd; a += 50) {
      const b = Math.min(BRIDGE.approachEnd, a + 50);
      const ya = deckY(a);
      const yb = deckY(b);
      const len = Math.hypot(b - a, yb - ya);
      const ang = Math.atan2(yb - ya, s * (b - a));
      const cx = (s * (a + b)) / 2;
      const cy = (ya + yb) / 2;
      parts.push(
        <mesh key={`d${s}${a}`} position={[cx, cy - 0.4, 0]} rotation={[0, 0, ang]} material={concrete}>
          <boxGeometry args={[len, 2.2, BRIDGE.deckW]} />
        </mesh>,
        <mesh key={`g${s}${a}`} position={[cx, cy - 2.6, 0]} rotation={[0, 0, ang]} material={concrete}>
          <boxGeometry args={[len, 2.4, BRIDGE.deckW - 4]} />
        </mesh>,
      );
      if (b < BRIDGE.approachEnd) {
        const top = yb - 3.6;
        for (const z of [-7, 7])
          parts.push(
            <mesh key={`c${s}${a}${z}`} position={[s * b, top / 2 - 0.3, z]} material={concrete}>
              <boxGeometry args={[2.4, top + 0.6, 2.4]} />
            </mesh>,
          );
        parts.push(
          <mesh key={`k${s}${a}`} position={[s * b, top - 0.6, 0]} material={concrete}>
            <boxGeometry args={[2.8, 1.6, 18]} />
          </mesh>,
        );
      }
    }
  }
  return <group>{parts}</group>;
};
const NO_APPROACH = { approaches: false };

// ---------------------------------------------------------------------
// 70–72: departure (3D, night, at the berth)
// ---------------------------------------------------------------------

const BerthScene: React.FC<{ camera: CameraSpec; children: React.ReactNode }> = ({ camera, children }) => (
  <HarborScene mood="night" bridge={false} camera={camera}>
    <Terminal zEdge={0} cranes={4} x0={-420} x1={420} />
    <QuayLamps />
    {children}
  </HarborScene>
);

/** Dali's distance off the quay (center z) over shots 70–72, as one continuous move. */
const berthZ = (g: number) => 36 + 0.05 * g + 0.012 * Math.max(0, g - 200) ** 1.35;

/** 70: Dali leaves the berth, lights on; date and clock tag. */
const Shot70: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-215, 44, 245], target: [20, 20, 36], fov: 40 }, { position: [-190, 40, 222], target: [20, 20, 40], fov: 40 }, shotLen(70), f);
  return (
    <FadeIn n={12}>
      <BerthScene camera={cam}>
        <Dali position={[0, 0, berthZ(f)]} heading={0} lit={1} />
      </BerthScene>
      <ClockTag text="TUESDAY · ~00:40" from={at(70, "S79:tuesday") - 2} sub="DEPARTS" subFrom={at(70, "S79:leaves")} />
    </FadeIn>
  );
};

/** 71: the bridge wing's lit windows, close; no faces, nobody visible. */
const Shot71: React.FC = () => {
  const f = useCurrentFrame();
  const g = 115 + f;
  const z = berthZ(g);
  const cam = camAt({ position: [150, 50, z + 78], target: [57, 40, z + 2], fov: 34 }, { position: [128, 47, z + 62], target: [57, 40, z + 2], fov: 32 }, shotLen(71), f);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <BerthScene camera={cam}>
        <Dali position={[0, 0, z]} heading={0} lit={1} />
        <Mullions position={[0, 0, z]} />
      </BerthScene>
      <Label from={at(71, "S80:pilots")}>2 HARBOR PILOTS ABOARD</Label>
    </AbsoluteFill>
  );
};

/** 72: two tugs ease Dali off the berth, then cast off and peel away. */
const Shot72: React.FC = () => {
  const f = useCurrentFrame();
  const g = 254 + f;
  const z = berthZ(g);
  const rel = at(72, "S81:tugs");
  const peel = ramp(f, rel, shotLen(72), 0, 1);
  const rope = 1 - ramp(f, rel + 4, at(72, "S81:let") + 4);
  const cam = camAt({ position: [-250, 150, 330], target: [0, 0, 80], fov: 42 }, { position: [-235, 150, 380], target: [-20, 0, 150], fov: 42 }, shotLen(72), f);
  const tugs = [1, -1].map((s) => {
    const x = s * (110 + 70 * peel);
    const tz = z + 64 + 12 * peel;
    const heading = -Math.PI / 2 + s * 1.2 * peel;
    const stern: V3 = [x - Math.cos(heading) * 14, 3, tz + Math.sin(heading) * 14];
    return { s, x, tz, heading, stern, bitt: [s * 110, DALI.freeboard, z + DALI.B / 2] as V3 };
  });
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <BerthScene camera={cam}>
        <Dali position={[0, 0, z]} heading={0} lit={1} />
        {tugs.map((t) => (
          <group key={t.s}>
            <Tug position={[t.x, 0, t.tz]} heading={t.heading} lit={1} />
            <Rope a={t.stern} b={t.bitt} opacity={rope} />
          </group>
        ))}
      </BerthScene>
      <Label from={at(72, "S81:tugboats")}>
        2 TUGS<Later from={at(72, "S81:let")}> · THEN RELEASED</Later>
      </Label>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 73: channel map, three ship lengths out, 8.9 knots
// ---------------------------------------------------------------------

/** Channel samples with arc length, berth (t = 0) to the bay. */
const TRACK = (() => {
  const pts: { t: number; x: number; y: number; s: number }[] = [];
  let s = 0;
  let prev = channelAt(0);
  for (let i = 0; i <= 600; i++) {
    const t = i / 600;
    const p = channelAt(t);
    s += Math.hypot(p[0] - prev[0], p[1] - prev[1]);
    pts.push({ t, x: p[0], y: p[1], s });
    prev = p;
  }
  return pts;
})();
/** Arc length where the channel crosses the bridge line (MAP.bridge). */
const S_BRIDGE = (() => {
  const [ax, ay, bx, by] = [1478, 472, 1372, 868];
  const side = (x: number, y: number) => (bx - ax) * (y - ay) - (by - ay) * (x - ax);
  for (let i = 1; i < TRACK.length; i++) if (Math.sign(side(TRACK[i].x, TRACK[i].y)) !== Math.sign(side(TRACK[i - 1].x, TRACK[i - 1].y))) return TRACK[i].s;
  return TRACK[300].s;
})();
const atS = (s: number) => {
  const i = Math.max(1, TRACK.findIndex((p) => p.s >= s));
  const a = TRACK[i - 1];
  const b = TRACK[i] ?? a;
  const u = b.s > a.s ? (s - a.s) / (b.s - a.s) : 0;
  return { x: a.x + (b.x - a.x) * u, y: a.y + (b.y - a.y) * u, ang: Math.atan2(b.y - a.y, b.x - a.x) };
};
const SHIP_PX = 38; // ship length on the (zoomed) map, in map units
const S_FIRST = S_BRIDGE - 3 * SHIP_PX; // bow position at the first blackout

const ShipMark: React.FC<{ s: number; color?: string }> = ({ s, color = colors.gold }) => {
  const p = atS(s);
  return (
    <g transform={`translate(${p.x} ${p.y}) rotate(${(p.ang * 180) / Math.PI})`}>
      <path d={`M 0 0 L -8 -5.5 L ${-SHIP_PX} -5.5 L ${-SHIP_PX} 5.5 L -8 5.5 Z`} fill={color} stroke={OUTC} strokeWidth={1.5} />
    </g>
  );
};

/** Speedometer: 0–15 knots, needle to v. */
const SpeedGauge: React.FC<{ x: number; y: number; v: number; p: number; mph: number }> = ({ x, y, v, p, mph }) => {
  const r = 120;
  const a0 = -Math.PI * 0.75;
  const a1 = Math.PI * 0.75;
  const ang = (k: number) => a0 + ((a1 - a0) * k) / 15;
  const a = ang(v);
  return (
    <div style={{ position: "absolute", left: x - 190, top: y - 175, width: 380, height: 420, background: "rgba(0,0,0,0.78)", border: "2px solid rgba(255,255,255,0.3)", opacity: p }}>
      <svg width={380} height={420} viewBox={`${x - 190} ${y - 175} 380 420`}>
        <circle cx={x} cy={y} r={r} fill="none" stroke={INK} strokeWidth={4} opacity={0.6} />
        {Array.from({ length: 16 }, (_, k) => {
          const b = ang(k);
          return <line key={k} x1={x + Math.sin(b) * (r - (k % 5 ? 12 : 22))} y1={y - Math.cos(b) * (r - (k % 5 ? 12 : 22))} x2={x + Math.sin(b) * r} y2={y - Math.cos(b) * r} stroke={INK} strokeWidth={k % 5 ? 3 : 5} />;
        })}
        {[0, 5, 10, 15].map((k) => (
          <text key={k} x={x + Math.sin(ang(k)) * (r - 44)} y={y - Math.cos(ang(k)) * (r - 44) + 8} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={20} fill={INK} opacity={0.8}>
            {k}
          </text>
        ))}
        <line x1={x} y1={y} x2={x + Math.sin(a) * (r - 18)} y2={y - Math.cos(a) * (r - 18)} stroke={colors.gold} strokeWidth={7} strokeLinecap="round" />
        <circle cx={x} cy={y} r={10} fill={colors.gold} />
        <text x={x} y={y + 172} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={40} fill={colors.gold} letterSpacing={2}>
          {`${v.toFixed(1)} KN`}
        </text>
        <text x={x} y={y + 212} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={26} fill={colors.white} letterSpacing={2} opacity={mph}>
          (~10 MPH)
        </text>
      </svg>
    </div>
  );
};

const Shot73: React.FC = () => {
  const f = useCurrentFrame();
  const travel = ramp(f, 2, 44);
  const s = interpolate(travel, [0, 1], [0, S_FIRST]);
  const minutes = Math.round(interpolate(travel, [0, 1], [40, 85]));
  const clock = `${String(Math.floor(minutes / 60)).padStart(2, "0")}:${String(minutes % 60).padStart(2, "0")}`;
  const tTicks = at(73, "S82:three");
  const ticks = [1, 2, 3].map((k) => ramp(f, tTicks + (k - 1) * 6, tTicks + (k - 1) * 6 + 10));
  const gp = ramp(f, at(73, "S82:doing") - 6, at(73, "S82:doing") + 6);
  const v = interpolate(ramp(f, at(73, "S82:doing"), at(73, "S82:knots")), [0, 1], [0, 8.9]);
  const trackD = TRACK.filter((p) => p.s <= s)
    .map((p, i) => `${i ? "L" : "M"} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`)
    .join(" ");
  const Z = 1.6;
  const [ox, oy] = [1290, 640];
  const lab = atS(S_FIRST + 1.5 * SHIP_PX);
  return (
    <FadeIn n={10}>
      <AbsoluteFill style={{ transform: `translate(${ox * (1 - Z)}px, ${oy * (1 - Z)}px) scale(${Z})`, transformOrigin: "0 0" }}>
        <HarborMap bridge={1} channel={1} labels={0.8}>
          {trackD ? <path d={trackD} fill="none" stroke={colors.gold} strokeWidth={4} strokeLinecap="round" /> : null}
          {[1, 2, 3].map((k) => {
            const p = atS(S_FIRST + k * SHIP_PX);
            const n = p.ang + Math.PI / 2;
            return (
              <g key={k} opacity={ticks[k - 1]}>
                <line x1={p.x - Math.cos(n) * 12} y1={p.y - Math.sin(n) * 12} x2={p.x + Math.cos(n) * 12} y2={p.y + Math.sin(n) * 12} stroke={colors.white} strokeWidth={3} />
                <text x={p.x + Math.cos(n) * 26} y={p.y + Math.sin(n) * 26 + 6} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={16} fill={colors.white}>
                  {k}
                </text>
              </g>
            );
          })}
          <g opacity={ticks[2]}>
            <rect x={lab.x - 118} y={lab.y - 70} width={190} height={30} fill="rgba(0,0,0,0.8)" stroke="rgba(255,255,255,0.3)" />
            <text x={lab.x - 23} y={lab.y - 49} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={16} fill={colors.white} letterSpacing={1.5}>
              ~3 SHIP LENGTHS
            </text>
          </g>
          <ShipMark s={s} />
          <text x={1520} y={560} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={16} fill={colors.gold} letterSpacing={2}>
            KEY BRIDGE
          </text>
        </HarborMap>
      </AbsoluteFill>
      <ClockTag text={clock} from={2} />
      <SpeedGauge x={330} y={560} v={v} p={gp} mph={ramp(f, at(73, "S82:ten"), at(73, "S82:ten") + 8)} />
    </FadeIn>
  );
};

// ---------------------------------------------------------------------
// 74: the one-line diagram; TR2's breaker opens; blackout
// ---------------------------------------------------------------------

const Shot74: React.FC = () => {
  const f = useCurrentFrame();
  const trip = at(74, "S83:trips");
  const open = ramp(f, trip, trip + 12);
  const dark = f >= beatAt(74, 0); // the blackout is a snap
  const ring = ramp(f, at(74, "S83:second") - 4, at(74, "S83:second") + 8) * (dark ? 0 : 1);
  return (
    <FadeIn n={10} bg={colors.navy}>
      <Navy>
        <AbsoluteFill style={{ opacity: dark ? 0.5 : 1 }}>
          <OneLine gens={ALL("on")} hv="on" t1="off" t2="on" t2Open={open} lv={dark ? "off" : "on"} loads={dark ? ALL("off") : ALL("on")}>
            {ring > 0 ? <rect x={1160 - 56} y={410 - 56} width={112} height={610 - 410 + 112} fill="none" stroke={colors.gold} strokeWidth={5} strokeDasharray="12 10" opacity={ring} /> : null}
          </OneLine>
        </AbsoluteFill>
        {dark ? <AbsoluteFill style={{ background: "rgba(2,4,10,0.35)" }} /> : null}
        <Svg>
          <ShipSide x={1730} y={820} len={260} kind="dali" dark={dark} color={dark ? "#3a4258" : colors.gold} label="DALI" />
        </Svg>
      </Navy>
      <Label from={trip} until={beatAt(74, 0) - 1}>
        BREAKER TRIPS
      </Label>
      <Label from={beatAt(74, 0)} color="#ff8a7a" border={colors.redBright}>
        BLACKOUT #1 · 01:25
      </Label>
    </FadeIn>
  );
};

// ---------------------------------------------------------------------
// 75: cooling pumps stop; 8 s; main engine shuts down
// ---------------------------------------------------------------------

const Shot75: React.FC = () => {
  const f = useCurrentFrame();
  const stop = at(75, "S85:stop");
  const t8 = at(75, "S85:eight");
  const shut = at(75, "S85:shuts");
  const secs = Math.floor(interpolate(f, [t8, shut], [0, 8], C));
  const on = 1 - ramp(f, stop - 10, stop + 4);
  const eng = f >= shut;
  return (
    <FadeIn n={8} bg={colors.navy}>
      <Navy>
        <Svg>
          {/* cooling water pipes */}
          <path d="M 560 380 L 900 380 L 900 500 L 1060 500 M 560 680 L 900 680 L 900 560 L 1060 560" fill="none" stroke={interpolateColors(on, [0, 1], [GRAY, "#5fa8d3"])} strokeWidth={10} strokeDasharray={on > 0.05 ? "26 14" : undefined} strokeDashoffset={-spin(f, stop, 4)} />
          <Pump x={480} y={380} angle={spin(f, stop)} on={on} />
          <Pump x={480} y={680} angle={spin(f, stop) + 40} on={on} label="ENGINE COOLING PUMPS" />
          {/* the main engine */}
          <rect x={1060} y={400} width={480} height={280} rx={10} fill="#0b1329" stroke={eng ? colors.redBright : INK} strokeWidth={6} />
          {[0, 1, 2, 3, 4, 5].map((k) => (
            <rect key={k} x={1090 + k * 74} y={340} width={52} height={60} fill="#0b1329" stroke={eng ? colors.redBright : INK} strokeWidth={4} />
          ))}
          <T x={1300} y={560} size={40} color={eng ? "#ff8a7a" : INK}>
            MAIN ENGINE
          </T>
          <circle cx={1300} cy={620} r={16} fill={eng ? colors.redBright : colors.ok} />
          {eng ? (
            <g opacity={ramp(f, shut, shut + 6)}>
              <rect x={1080} y={700} width={440} height={64} fill={colors.redBright} />
              <T x={1300} y={745} size={36} color={colors.white}>
                SHUTDOWN
              </T>
            </g>
          ) : null}
        </Svg>
        <Timer x={1300} y={230} text={`${secs} S`} label="AFTER COOLING LOST" p={ramp(f, t8 - 4, t8 + 4)} color={eng ? colors.redBright : colors.gold} size={72} />
      </Navy>
      <Label from={stop - 2}>
        <span style={{ color: "#ff8a7a" }}>ENGINE COOLING LOST</span>
        <Later from={shut}> → ENGINE STOPS</Later>
      </Label>
    </FadeIn>
  );
};

// ---------------------------------------------------------------------
// 76: steering pumps stop; the wheel turns, the rudder doesn't
// ---------------------------------------------------------------------

const Shot76: React.FC = () => {
  const f = useCurrentFrame();
  const stop = at(76, "S86:stop");
  const b = beatAt(76, 0);
  const on = 1 - ramp(f, stop - 10, stop + 2);
  const show = 0.3 + 0.7 * ramp(f, b - 6, b + 6);
  const wheel = f > b ? 70 * Math.sin(((f - b) / 34) * Math.PI) * ramp(f, b, b + 10) : 0;
  const cmd = wheel * 0.45; // the rudder angle the wheel asks for
  // stern seen from above: hull end at the bottom, rudder below it
  const sx = 1480;
  const sy = 360;
  return (
    <FadeIn n={8} bg={colors.navy}>
      <Navy>
        <Svg>
          <Pump x={330} y={360} angle={spin(f, stop, 16)} on={on} />
          <Pump x={330} y={640} angle={spin(f, stop, 16) + 50} on={on} label="STEERING PUMPS" />
          <g opacity={show}>
            <Wheel x={850} y={500} angle={wheel} />
            <T x={850} y={720} size={26}>
              WHEEL
            </T>
            <path d={`M ${sx - 150} ${sy - 200} L ${sx - 150} ${sy + 160} Q ${sx - 140} ${sy + 230} ${sx} ${sy + 240} Q ${sx + 140} ${sy + 230} ${sx + 150} ${sy + 160} L ${sx + 150} ${sy - 200}`} fill="rgba(212,162,58,0.08)" stroke={colors.gold} strokeWidth={5} strokeLinejoin="round" />
            <T x={sx - 172} y={sy - 150} size={22} anchor="end" color={colors.gold} opacity={0.8}>
              STERN (FROM ABOVE)
            </T>
            {/* commanded rudder (ghost) */}
            <line x1={sx} y1={sy + 250} x2={sx + Math.sin((cmd * Math.PI) / 180) * 150} y2={sy + 250 + Math.cos((cmd * Math.PI) / 180) * 150} stroke={colors.gold} strokeWidth={8} strokeDasharray="12 10" opacity={0.75 * ramp(f, b + 6, b + 14)} strokeLinecap="round" />
            {/* actual rudder, stays put */}
            <line x1={sx} y1={sy + 250} x2={sx} y2={sy + 400} stroke={colors.redBright} strokeWidth={16} strokeLinecap="round" />
            <circle cx={sx} cy={sy + 250} r={10} fill={INK} />
            <T x={sx + 40} y={sy + 380} size={26} anchor="start" color="#ff8a7a">
              RUDDER
            </T>
          </g>
        </Svg>
      </Navy>
      <Label from={6} until={b - 1}>
        STEERING PUMPS STOP
      </Label>
      <Label from={b} color="#ff8a7a" border={colors.redBright}>
        NO STEERING
      </Label>
    </FadeIn>
  );
};

// ---------------------------------------------------------------------
// 77: breaker panel, closed by hand
// ---------------------------------------------------------------------

/** A pointing hand (an icon, not a person). Fingertip at (0, 0). */
const Hand: React.FC<{ x: number; y: number }> = ({ x, y }) => (
  <g transform={`translate(${x} ${y})`} fill={colors.parchment} stroke={OUTC} strokeWidth={4} strokeLinejoin="round">
    <rect x={-12} y={0} width={24} height={70} rx={12} />
    <path d="M -38 56 Q -40 40 -26 40 L 30 40 Q 46 40 46 60 L 46 120 Q 46 150 16 150 L -18 150 Q -44 150 -44 120 Z" />
    <path d="M -44 92 Q -70 80 -66 62 Q -60 52 -44 66" />
    <rect x={-32} y={150} width={66} height={40} fill="#5a6b8c" />
  </g>
);

const Shot77: React.FC = () => {
  const f = useCurrentFrame();
  const c1 = at(77, "S88:closes");
  const c2 = at(77, "S88:hand") - 2;
  const px = [760, 1160];
  const close = [ramp(f, c1, c1 + 8), ramp(f, c2, c2 + 8)];
  // hand path: in from below, to breaker 1, push up, over to breaker 2, push up
  const hx = interpolate(f, [c1 - 30, c1 - 6, c1 + 10, c2 - 6, c2 + 14], [600, px[0], px[0], px[1], px[1]], C);
  const lift = (i: number) => (1 - close[i]) * 60; // lever tip offset (down = open)
  const knob = (i: number) => 485 - 60 + lift(i) * 2 + 20; // fingertip just under the lever knob
  const hy =
    f < c1 - 6
      ? interpolate(f, [c1 - 30, c1 - 6], [1000, knob(0)], C)
      : f < c1 + 10
        ? knob(0)
        : f < c2 - 6
          ? interpolate(f, [c1 + 10, c2 - 6], [knob(0), knob(1)], C)
          : knob(1);
  return (
    <FadeIn n={8} bg={colors.navy}>
      <Navy>
        <Svg>
          <rect x={460} y={190} width={1000} height={560} rx={12} fill="#0f1830" stroke={INK} strokeWidth={5} />
          <T x={960} y={250} size={28} opacity={0.75}>
            ENGINE CONTROL ROOM · SWITCHBOARD
          </T>
          {px.map((x, i) => {
            const col = close[i] > 0.5 ? colors.ok : colors.redBright;
            return (
              <g key={x}>
                <rect x={x - 110} y={320} width={220} height={330} rx={8} fill="#0b1329" stroke={INK} strokeWidth={4} />
                <rect x={x - 22} y={400} width={44} height={170} rx={20} fill="#1c2640" stroke={INK} strokeWidth={3} />
                <line x1={x} y1={485} x2={x} y2={485 - 60 + lift(i) * 2} stroke={INK} strokeWidth={14} strokeLinecap="round" />
                <circle cx={x} cy={485 - 60 + lift(i) * 2} r={18} fill={col} stroke={OUTC} strokeWidth={3} />
                <T x={x} y={370} size={26} color={col}>
                  {close[i] > 0.5 ? "CLOSED" : "OPEN"}
                </T>
                <T x={x} y={700} size={26}>
                  {i === 0 ? "HV BREAKER" : "LV BREAKER"}
                </T>
              </g>
            );
          })}
          {f > c1 - 30 ? <Hand x={hx} y={Math.min(hy, 1000)} /> : null}
        </Svg>
      </Navy>
      <Label from={c1}>BREAKERS CLOSED BY HAND</Label>
    </FadeIn>
  );
};

// ---------------------------------------------------------------------
// 78: the lights come back, dimly (3D)
// ---------------------------------------------------------------------

const Shot78: React.FC = () => {
  const f = useCurrentFrame();
  const on = at(78, "S89:lights");
  const lit = f < on ? 0 : ramp(f, on, on + 5);
  const z = -980 + f * 0.14;
  const cam = camAt({ position: [-540, 34, -1320], target: [-90, 26, -820], fov: 34 }, { position: [-530, 33, -1300], target: [-90, 26, -810], fov: 34 }, shotLen(78), f);
  return (
    <FadeIn n={8}>
      <HarborScene mood="night" camera={cam} bridgeProps={NO_APPROACH}>
        <Approaches />
        <Dali position={[-110, 0, z]} heading={-Math.PI / 2} lit={lit} dim={0.5} nav={lit} />
      </HarborScene>
      <Label from={at(78, "S89:fiftyeight")}>LIGHTS BACK AFTER 58 S</Label>
    </FadeIn>
  );
};

// ---------------------------------------------------------------------
// 79: status panel: main engine still down; flushing pump still off
// ---------------------------------------------------------------------

const Shot79: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(79, 0);
  return (
    <FadeIn n={10} bg={colors.navy}>
      <Navy>
        <StatusPanel
          y={470}
          w={1180}
          title="AFTER 58 S"
          rows={[
            { label: "LIGHTS", state: "ok", text: "BACK ON", p: ramp(f, 2, 12) },
            { label: "MAIN ENGINE", state: "bad", text: "STILL DOWN", p: ramp(f, at(79, "S90:main"), at(79, "S90:main") + 8) },
            { label: "FLUSHING PUMP", state: "off", text: "STILL OFF", p: ramp(f, at(79, "S91:flushing") - 4, at(79, "S91:flushing") + 6) },
          ]}
        />
        <div style={{ position: "absolute", left: 960, top: 740, translate: "-50% 0", ...mono, fontSize: 30, letterSpacing: 3, color: GRAYT, opacity: ramp(f, at(79, "S91:restart"), at(79, "S91:restart") + 8) }}>
          FLUSHING PUMP: NO AUTO-RESTART
        </div>
      </Navy>
      <Label from={at(79, "S90:main")} until={b} color="#ff8a7a">
        MAIN ENGINE: STILL DOWN
      </Label>
      <Label from={b + 2} color={colors.white}>
        FLUSHING PUMP: STILL OFF
      </Label>
    </FadeIn>
  );
};

// ---------------------------------------------------------------------
// 80–81: the radio calls
// ---------------------------------------------------------------------

const Shot80: React.FC = () => {
  const f = useCurrentFrame();
  const call = at(80, "S92:calls");
  const line = ramp(f, call - 6, call + 18);
  return (
    <FadeIn n={8} bg={colors.navy}>
      <Navy>
        <Svg>
          <ShipSide x={560} y={620} len={640} kind="dali" color={colors.gold} label="DALI" />
          <line x1={0} y1={622} x2={1920} y2={622} stroke={INK} strokeWidth={3} opacity={0.35} strokeDasharray="30 18" />
          <Waves x={752} y={420} frame={f} r={110} />
          <path d={`M 800 420 L ${800 + (1300 - 800) * line} ${420 + (500 - 420) * line}`} stroke={colors.gold} strokeWidth={4} strokeDasharray="14 12" fill="none" />
          <TugIcon x={1400} y={600} s={1.1} p={ramp(f, 4, 14)} />
          <TugIcon x={1660} y={600} s={1.1} p={ramp(f, 8, 18)} />
          <T x={1530} y={680} size={26} opacity={ramp(f, 8, 18)}>
            TUGS
          </T>
        </Svg>
      </Navy>
      <Label from={call - 4}>PILOT CALLS FOR TUGS</Label>
    </FadeIn>
  );
};

const ChainBox: React.FC<{ x: number; y: number; w?: number; p: number; title: React.ReactNode; color?: string; fill?: string; dark?: boolean }> = ({ x, y, w = 340, p, title, color = INK, fill = "#0f1830", dark }) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      width: w,
      height: 150,
      translate: `-50% ${-50 + (1 - p) * 10}%`,
      opacity: p,
      background: fill,
      border: `4px solid ${color}`,
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      textAlign: "center",
      ...mono,
      fontSize: 34,
      lineHeight: 1.2,
      letterSpacing: 3,
      color: dark ? OUTC : colors.white,
      boxShadow: "10px 12px 0 rgba(0,0,0,0.4)",
    }}
  >
    {title}
  </div>
);

const Shot81: React.FC = () => {
  const f = useCurrentFrame();
  const t1 = at(81, "S93:dispatcher");
  const t2 = at(81, "S93:asks");
  const t3 = at(81, "S93:closed");
  const xs = [250, 720, 1190, 1660];
  const arrow = (i: number, t: number) => (
    <g key={i} opacity={ramp(f, t - 8, t)}>
      <line x1={xs[i] + 175} y1={460} x2={xs[i + 1] - 195} y2={460} stroke={colors.gold} strokeWidth={8} />
      <path d={`M ${xs[i + 1] - 175} 460 L ${xs[i + 1] - 203} 442 L ${xs[i + 1] - 203} 478 Z`} fill={colors.gold} />
    </g>
  );
  return (
    <FadeIn n={8} bg={colors.navy}>
      <Navy>
        <Svg>
          {arrow(0, t1)}
          {arrow(1, t2)}
          {arrow(2, t3)}
          <T x={(xs[1] + xs[2]) / 2} y={600} size={26} color={colors.gold} opacity={ramp(f, t2, t2 + 8)}>
            01:26:44
          </T>
        </Svg>
        <ChainBox x={xs[0]} y={460} w={300} p={ramp(f, 0, 8)} title="SHIP" />
        <ChainBox x={xs[1]} y={460} p={ramp(f, t1 - 6, t1 + 4)} title={<span>PILOTS&apos;<br />DISPATCHER</span>} />
        <ChainBox x={xs[2]} y={460} p={ramp(f, t2 - 6, t2 + 4)} title={<span>MDTA<br />POLICE</span>} />
        <ChainBox x={xs[3]} y={460} p={ramp(f, t3 - 6, t3 + 4)} title={<span>CLOSE THE<br />BRIDGE</span>} color={colors.gold} fill={colors.gold} dark />
      </Navy>
      <Label from={t3}>REQUEST: CLOSE THE BRIDGE</Label>
    </FadeIn>
  );
};

// ---------------------------------------------------------------------
// 82: 01:27, close to the bridge; the generators starve; second blackout (3D)
// ---------------------------------------------------------------------

const MiniGauge: React.FC<{ x: number; y: number; v: number; label: string }> = ({ x, y, v, label }) => {
  const r = 56;
  const a = -Math.PI / 2 + Math.PI * v;
  const col = v < 0.25 ? colors.redBright : colors.gold;
  return (
    <g>
      <path d={`M ${x - r} ${y} A ${r} ${r} 0 0 1 ${x + r} ${y}`} fill="none" stroke={INK} strokeWidth={4} opacity={0.6} />
      <path d={`M ${x - r} ${y} A ${r} ${r} 0 0 1 ${x - r * Math.cos(0.5)} ${y - r * Math.sin(0.5)}`} fill="none" stroke={colors.redBright} strokeWidth={8} />
      <line x1={x} y1={y} x2={x + Math.sin(a) * (r - 8)} y2={y - Math.cos(a) * (r - 8)} stroke={col} strokeWidth={6} strokeLinecap="round" />
      <circle cx={x} cy={y} r={7} fill={col} />
      <text x={x} y={y + 34} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={22} fill={INK}>
        {label}
      </text>
    </g>
  );
};

const Shot82: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(82, 0);
  const dark = f >= b;
  const drop = ramp(f, at(82, "S94:generators") - 6, b - 2, 0, 1, (t) => t);
  const z = -560 + f * 0.11;
  const cam = camAt({ position: [-560, 70, -1080], target: [-110, 38, -160], fov: 36 }, { position: [-545, 68, -1060], target: [-110, 38, -150], fov: 36 }, shotLen(82), f);
  const gp = ramp(f, at(82, "S94:generators") - 8, at(82, "S94:generators") + 4);
  return (
    <FadeIn n={10}>
      <HarborScene mood="night" camera={cam} bridgeProps={NO_APPROACH}>
        <Approaches />
        <Dali position={[-150, 0, z]} heading={-Math.PI / 2 - 0.08} lit={dark ? 0 : 1} dim={0.5} nav={dark ? 0 : 1} />
      </HarborScene>
      <ClockTag text="01:27" from={2} sub={dark ? "BLACKOUT #2" : "GENERATORS STARVE"} subFrom={at(82, "S94:short")} red={dark} />
      <div style={{ position: "absolute", right: 70, top: 70, width: 560, height: 220, background: "rgba(0,0,0,0.8)", border: "2px solid rgba(255,255,255,0.3)", opacity: gp }}>
        <div style={{ ...mono, fontSize: 24, letterSpacing: 3, color: colors.white, padding: "12px 22px" }}>GENERATOR FUEL</div>
        <svg width={560} height={170} style={{ position: "absolute", left: 0, top: 50 }}>
          {[0, 1, 2, 3].map((k) => (
            <MiniGauge key={k} x={80 + k * 133} y={92} v={Math.max(0.02, 0.78 - drop * (0.74 + 0.02 * k))} label={`G${k + 1}`} />
          ))}
        </svg>
      </div>
    </FadeIn>
  );
};

// ---------------------------------------------------------------------
// 83: anchor windlass; brake stuck
// ---------------------------------------------------------------------

const Shot83: React.FC = () => {
  const f = useCurrentFrame();
  const brake = at(83, "S96:brake");
  const stuck = ramp(f, brake - 2, brake + 8);
  const jig = f > brake ? Math.sin((f - brake) * 1.7) * 3 * (1 - ramp(f, brake + 10, brake + 24)) : 0;
  const dx = 760;
  const dy = 430;
  return (
    <FadeIn n={8} bg={colors.navy}>
      <Navy>
        <Svg>
          {/* forecastle deck and bow */}
          <path d="M 200 560 L 1380 560 Q 1500 560 1560 520 M 1380 560 L 1380 560" fill="none" stroke={INK} strokeWidth={5} />
          <path d="M 1560 520 Q 1500 700 1440 860" fill="none" stroke={INK} strokeWidth={5} />
          <T x={300} y={600} size={22} opacity={0.6} anchor="start">
            FORECASTLE DECK
          </T>
          {/* windlass base and drum */}
          <rect x={dx - 130} y={dy + 70} width={260} height={60} fill="#0b1329" stroke={INK} strokeWidth={5} />
          <circle cx={dx} cy={dy} r={96} fill="#0b1329" stroke={INK} strokeWidth={6} />
          <circle cx={dx} cy={dy} r={26} fill="none" stroke={INK} strokeWidth={5} />
          {[0, 1, 2, 3, 4, 5].map((k) => {
            const a = (k / 6) * Math.PI * 2;
            return <line key={k} x1={dx + Math.cos(a) * 26} y1={dy + Math.sin(a) * 26} x2={dx + Math.cos(a) * 80} y2={dy + Math.sin(a) * 80} stroke={INK} strokeWidth={4} />;
          })}
          {/* brake band around the drum, and its handwheel */}
          <path d={`M ${dx - 108} ${dy + 20} A 110 110 0 1 1 ${dx + 108} ${dy + 20}`} fill="none" stroke={stuck > 0.5 ? colors.redBright : colors.gold} strokeWidth={12} />
          <g transform={`rotate(${jig} ${dx + 150} ${dy - 150})`}>
            <line x1={dx + 90} y1={dy - 80} x2={dx + 150} y2={dy - 150} stroke={INK} strokeWidth={8} />
            <circle cx={dx + 150} cy={dy - 150} r={34} fill="none" stroke={INK} strokeWidth={7} />
          </g>
          {/* chain from the drum to the hawse pipe, anchor stowed at the bow */}
          <path d={`M ${dx + 60} ${dy - 76} L 1300 560 L 1440 700`} fill="none" stroke={GRAYT} strokeWidth={10} strokeDasharray="14 6" />
          <g transform="translate(1450 720)">
            <path d="M 0 -40 L 0 50 M -36 20 Q 0 70 36 20 M -16 -20 L 16 -20" fill="none" stroke={colors.gold} strokeWidth={9} strokeLinecap="round" />
            <circle cx={0} cy={-48} r={9} fill="none" stroke={colors.gold} strokeWidth={6} />
          </g>
          <T x={1450} y={830} size={26} color={colors.gold}>
            ANCHOR
          </T>
          <T x={dx} y={dy + 175} size={26}>
            WINDLASS
          </T>
          {/* red tag */}
          <g opacity={stuck}>
            <line x1={dx - 110} y1={dy - 40} x2={dx - 260} y2={dy - 150} stroke={colors.redBright} strokeWidth={4} />
            <rect x={dx - 470} y={dy - 200} width={260} height={64} fill={colors.redBright} stroke={OUTC} strokeWidth={3} />
            <T x={dx - 340} y={dy - 156} size={32} color={colors.white}>
              BRAKE STUCK
            </T>
          </g>
        </Svg>
      </Navy>
      <Label from={at(83, "S96:orders")}>
        ANCHOR ORDERED<Later from={brake} color="#ff8a7a"> · BRAKE STUCK</Later>
      </Label>
    </FadeIn>
  );
};

// ---------------------------------------------------------------------
// 84–85: the bow thruster
// ---------------------------------------------------------------------

/** The bow from above, pointing up; the thruster tunnel across it. Drawn around (cx, 0) with the tip at y = 200. */
const BowTop: React.FC<{ arrow?: number; gray?: number; ring?: number; label?: number; pumps?: number }> = ({ arrow = 0, gray = 0, ring = 0, label = 0, pumps = 0 }) => {
  const cx = 960;
  const ty = 460; // tunnel y
  const hw = 165; // half width at the tunnel
  const arrowCol = interpolateColors(gray, [0, 1], [colors.gold, GRAY]);
  return (
    <g>
      <path d={`M ${cx} 200 Q ${cx + 150} 260 ${cx + 200} 520 L ${cx + 210} 860 M ${cx} 200 Q ${cx - 150} 260 ${cx - 200} 520 L ${cx - 210} 860`} fill="none" stroke={colors.gold} strokeWidth={6} strokeLinejoin="round" />
      <path d={`M ${cx} 200 Q ${cx + 150} 260 ${cx + 200} 520 L ${cx + 210} 860 L ${cx - 210} 860 L ${cx - 200} 520 Q ${cx - 150} 260 ${cx} 200 Z`} fill="rgba(212,162,58,0.08)" stroke="none" />
      {/* tunnel */}
      <rect x={cx - hw} y={ty - 34} width={hw * 2} height={68} fill="#0b1329" stroke={INK} strokeWidth={4} />
      {/* propeller, edge-on in the tunnel */}
      <g>
        <line x1={cx} y1={ty - 30} x2={cx} y2={ty + 30} stroke={INK} strokeWidth={6} />
        <ellipse cx={cx} cy={ty - 16} rx={10} ry={16} fill={INK} opacity={0.85} />
        <ellipse cx={cx} cy={ty + 16} rx={10} ry={16} fill={INK} opacity={0.85} />
      </g>
      {ring > 0 ? <circle cx={cx} cy={ty} r={70} fill="none" stroke={colors.gold} strokeWidth={5} strokeDasharray="10 8" opacity={ring} /> : null}
      <g opacity={label}>
        <line x1={cx + 70} y1={ty - 20} x2={cx + 330} y2={ty - 120} stroke={INK} strokeWidth={3} />
        <T x={cx + 340} y={ty - 128} size={28} anchor="start">
          BOW THRUSTER
        </T>
      </g>
      <T x={cx} y={840} size={22} opacity={0.55}>
        BOW (FROM ABOVE)
      </T>
      {/* auxiliary pumps of the thruster */}
      {pumps > 0 ? (
        <g opacity={pumps}>
          <rect x={cx - 110} y={600} width={220} height={90} fill="#0b1329" stroke={GRAY} strokeWidth={5} />
          <T x={cx} y={655} size={24} color={GRAYT}>
            ITS PUMPS
          </T>
          <line x1={cx} y1={600} x2={cx} y2={ty + 34} stroke={GRAY} strokeWidth={5} />
        </g>
      ) : null}
      {arrow > 0 ? (
        <g opacity={Math.min(1, arrow * 1.5)}>
          <line x1={cx - hw - 10} y1={ty} x2={cx - hw - 10 - 250 * arrow} y2={ty} stroke={arrowCol} strokeWidth={22} strokeLinecap="round" />
          <path d={`M ${cx - hw - 50 - 250 * arrow} ${ty} L ${cx - hw - 10 - 250 * arrow + 10} ${ty - 34} L ${cx - hw - 10 - 250 * arrow + 10} ${ty + 34} Z`} fill={arrowCol} />
          <T x={cx - hw - 160} y={ty - 50} size={30} color={arrowCol}>
            FULL TO PORT
          </T>
        </g>
      ) : null}
    </g>
  );
};

const Shot84: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(84, 0);
  const full = at(84, "S97:full");
  return (
    <FadeIn n={8} bg={colors.navy}>
      <Navy>
        <Svg>
          <BowTop label={ramp(f, at(84, "S97:thruster") - 4, at(84, "S97:thruster") + 6)} ring={ramp(f, at(84, "S97:propeller") - 4, at(84, "S97:propeller") + 6)} arrow={ramp(f, full - 4, full + 12)} gray={ramp(f, b, b + 10)} />
          {f >= b ? <NoSign x={960 - 165 - 140} y={462} r={40} p={ramp(f, b + 4, b + 12)} /> : null}
        </Svg>
      </Navy>
      <Label from={full - 2} until={b}>
        BOW THRUSTER: FULL TO PORT
      </Label>
      <Label from={b + 1} color="#ff8a7a" border={colors.redBright}>
        NO RESPONSE
      </Label>
    </FadeIn>
  );
};

const Shot85: React.FC = () => {
  const f = useCurrentFrame();
  const move = ramp(f, 0, 16);
  const s = interpolate(move, [0, 1], [1, 0.8]);
  const dxx = interpolate(move, [0, 1], [0, -380]);
  const wire = ramp(f, at(85, "S99:lost") - 4, at(85, "S99:blackout"));
  const bx = 1500;
  const by = 380;
  // pumps box (in the scaled group) at local (960, 645) -> screen
  const px = (960 - 960) * s + 960 + dxx + 110 * s;
  const py = (645 - 540) * s + 540;
  const pathD = `M ${px} ${py} L ${bx - 40} ${py} L ${bx - 40} ${by + 70}`;
  return (
    <AbsoluteFill>
      <Navy>
        <Svg>
          <g transform={`translate(${dxx} 0) translate(960 540) scale(${s}) translate(-960 -540)`}>
            <BowTop arrow={1} gray={1} label={1} pumps={ramp(f, at(85, "S99:pumps") - 4, at(85, "S99:pumps") + 6)} />
          </g>
          <path d={pathD} fill="none" stroke={colors.redBright} strokeWidth={6} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - wire} strokeLinejoin="round" />
        </Svg>
        <div style={{ position: "absolute", left: bx, top: by, translate: "-50% -50%", opacity: ramp(f, at(85, "S99:blackout") - 6, at(85, "S99:blackout") + 4), background: "rgba(0,0,0,0.85)", border: `3px solid ${colors.redBright}`, padding: "18px 30px", ...mono, fontSize: 40, letterSpacing: 3, color: "#ff8a7a", whiteSpace: "nowrap" }}>
          BLACKOUT #1 · 01:25
        </div>
      </Navy>
      <Label from={at(85, "S99:power") - 2} size={40}>
        ITS PUMPS LOST POWER IN BLACKOUT #1
      </Label>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 86: green kinetic card
// ---------------------------------------------------------------------

const Shot86: React.FC = () => {
  const f = useCurrentFrame();
  const p = useEnter(at(86, "S100:part") - 4, 200, 16);
  return (
    <FadeIn n={8} bg={colors.navy}>
      <Navy>
        <div style={{ position: "absolute", left: 960, top: 470, translate: `-50% ${-50 + (1 - p) * 20}%`, opacity: p, ...mono, fontSize: 104, letterSpacing: 8, color: colors.ok, whiteSpace: "nowrap", textShadow: "0 0 40px rgba(60,207,110,0.35)" }}>
          THE PART THAT WORKED
        </div>
        <div style={{ position: "absolute", left: 960 - 330, top: 560, width: 660 * ramp(f, at(86, "S100:worked") - 6, at(86, "S100:worked") + 10), height: 8, background: colors.ok, borderRadius: 4 }} />
      </Navy>
    </FadeIn>
  );
};

// ---------------------------------------------------------------------
// 87: police block both ends (3D, split screen)
// ---------------------------------------------------------------------

/** One end of the bridge: a police car across the inbound lanes; cars stop behind it on the approach. */
const EndView: React.FC<{ side: -1 | 1 }> = ({ side }) => {
  const f = useCurrentFrame();
  const xP = side * 1175;
  const lanes = side < 0 ? [3, 9] : [-3, -9]; // inbound lanes (right-hand traffic)
  const heading = side < 0 ? 0 : Math.PI;
  const stops = [
    [lanes[0], 8],
    [lanes[0], 14.5],
    [lanes[0], 21],
    [lanes[1], 9],
    [lanes[1], 16],
  ];
  const colorsCar = ["#8a96a6", "#a33a32", "#d8d4cb", "#2f5d8a", "#5c6370"];
  const cam = camAt(
    { position: [side * 1218, 18.5, side * 1], target: [side * 1176, 13, -side * 3], fov: 40 },
    { position: [side * 1213, 18.2, side * 1], target: [side * 1176, 13, -side * 3], fov: 40 },
    shotLen(87),
    f,
  );
  return (
    <HarborScene mood="night" camera={cam} bridgeProps={NO_APPROACH}>
        <Approaches />
      <PoliceCar x={xP} z={-side * 6} heading={Math.PI / 2} frame={f} />
      {stops.map(([z, d], i) => {
        const arrive = ramp(f, 0, 50 + i * 8, 0, 1, (t) => 1 - (1 - t) ** 3);
        const x = xP - side * (d + 40 * (1 - arrive));
        return <Car key={i} x={x} z={z} heading={heading} color={colorsCar[i]} lights={1} />;
      })}
    </HarborScene>
  );
};

const Shot87: React.FC = () => {
  return (
    <FadeIn n={10}>
      {([-1, 1] as const).map((side) => (
        <div key={side} style={{ position: "absolute", left: side < 0 ? 0 : 960, top: 0, width: 960, height: 1080, overflow: "hidden" }}>
          <CanvasSize.Provider value={{ width: 960, height: 1080 }}>
            <EndView side={side} />
          </CanvasSize.Provider>
          <div style={{ position: "absolute", top: 150, width: "100%", textAlign: "center" }}>
            <span style={{ ...mono, fontSize: 28, letterSpacing: 4, color: colors.white, background: "rgba(0,0,0,0.7)", padding: "6px 16px" }}>{side < 0 ? "SOUTHWEST END" : "NORTHEAST END"}</span>
          </div>
        </div>
      ))}
      <div style={{ position: "absolute", left: 957, top: 0, width: 6, height: 1080, background: "#05070d" }} />
      <Label from={at(87, "S101:park")}>POLICE BLOCK BOTH ENDS</Label>
    </FadeIn>
  );
};

// ---------------------------------------------------------------------
// 88, 90, 91: top-down bridge
// ---------------------------------------------------------------------

/** Cars on the deck (diagram): lane, start x (bridge m). Lanes 0–1 westbound (−x), 2–3 eastbound (+x). */
const CARS: [number, number][] = [
  [0, -330], [0, -150], [0, 60], [0, 250], [0, 400],
  [1, -390], [1, -230], [1, -110],
  [2, 120], [2, 260], [2, 380],
  [3, -400], [3, -220], [3, -60], [3, 140], [3, 320],
];
const TRUCKS: [number, number][] = [
  [-40, 2],
  [0, 1],
  [40, 2],
];
const POLICE: [number, number][] = [
  [-445, laneY(2) + TD.laneW / 2],
  [445, laneY(0) + TD.laneW / 2],
];

const Shot88: React.FC = () => {
  const f = useCurrentFrame();
  const clear = at(88, "S102:traffic");
  return (
    <FadeIn n={10}>
      <TopDown>
        {POLICE.map(([x, y], i) => (
          <PoliceIcon key={i} x={tx(x)} y={y} frame={f} />
        ))}
        {CARS.map(([l, x0], i) => {
          const dir = l < 2 ? -1 : 1;
          const dist = 460 - dir * x0; // to the end of the deck in its direction
          const x = x0 + dir * dist * ramp(f, 0, clear, 0, 1.05, (t) => t * t * (3 - 2 * t) * 0.5 + t * 0.5);
          const p = 1 - ramp(Math.abs(x), 425, 458);
          return p > 0 ? <CarIcon key={i} x={tx(x)} y={laneY(l)} dir={dir as 1 | -1} p={p} /> : null;
        })}
        {TRUCKS.map(([x, l]) => (
          <TruckIcon key={x} x={tx(x)} y={laneY(l)} frame={f} />
        ))}
        <ShipTop x={-203} bowY={800} lit={false} />
      </TopDown>
      <Timer x={1480} y={730} text="48 S" label="BEFORE THE SHIP ARRIVES" p={ramp(f, 2, 12)} />
      <Label from={at(88, "S102:clear")}>BRIDGE CLEAR OF TRAFFIC · 48 S TO SPARE</Label>
    </FadeIn>
  );
};

const Shot90: React.FC = () => {
  const f = useCurrentFrame();
  const mark = ramp(f, 4, 16);
  const reach = ramp(f, 10, 44);
  const yTr = laneY(1.5);
  return (
    <FadeIn n={10}>
      <TopDown>
        {POLICE.map(([x, y], i) => (
          <PoliceIcon key={i} x={tx(x)} y={y} frame={f} />
        ))}
        {TRUCKS.map(([x, l]) => (
          <TruckIcon key={x} x={tx(x)} y={laneY(l)} frame={f} mark={mark} />
        ))}
        {/* no line reaches them: the dashed lines from the ends stop short */}
        {[-1, 1].map((s) => {
          const x0 = tx(s * 452);
          const x1 = tx(s * 452 - s * 260 * reach);
          return (
            <g key={s}>
              <line x1={x0} y1={yTr - 120} x2={x1} y2={yTr - 120} stroke={colors.gold} strokeWidth={4} strokeDasharray="12 12" opacity={0.8} />
              <line x1={x0} y1={yTr - 120} x2={x0} y2={POLICE[s < 0 ? 0 : 1][1] - 30} stroke={colors.gold} strokeWidth={4} strokeDasharray="12 12" opacity={0.8} />
              <NoSign x={x1 - s * 50} y={yTr - 120} r={28} p={ramp(f, 40, 50)} />
            </g>
          );
        })}
        <ShipTop x={-203} bowY={800} lit={false} />
      </TopDown>
      <Label from={6}>NO QUICK WAY TO REACH THEM</Label>
    </FadeIn>
  );
};

const Shot91: React.FC = () => {
  const f = useCurrentFrame();
  const hit = at(91, "S105:hits");
  const bowY = interpolate(ramp(f, 0, hit, 0, 1, (t) => 1 - (1 - t) ** 2), [0, 1], [860, 562]);
  const ring = ramp(f, hit, hit + 8);
  return (
    <FadeIn n={10}>
      <TopDown label={false}>
        <ShipTop x={-203} bowY={bowY} lit={false} />
        <circle cx={tx(-183)} cy={548} r={48} fill="none" stroke={colors.redBright} strokeWidth={5} opacity={ring} />
        <g opacity={ring}>
          <line x1={tx(-183) + 40} y1={590} x2={tx(-183) + 170} y2={680} stroke={colors.redBright} strokeWidth={3} />
          <T x={tx(-183) + 180} y={700} size={28} anchor="start" color="#ff8a7a">
            SOUTHWEST PIER
          </T>
        </g>
      </TopDown>
      <ClockTag text="01:29:09" from={at(91, "S105:nine") - 2} sub="~6.4 KN (~7 MPH)" subFrom={at(91, "S105:seven")} />
    </FadeIn>
  );
};

// ---------------------------------------------------------------------
// 89: the road crew's trucks, parked, before the impact (3D, distant, held still)
// ---------------------------------------------------------------------

const Shot89: React.FC = () => {
  const f = useCurrentFrame();
  const cam = { position: [-150, 175, -300] as V3, target: [4, 57, 0] as V3, fov: 10 };
  return (
    <FadeIn n={10}>
      <HarborScene mood="night" camera={cam} bridgeProps={NO_APPROACH}>
        <Approaches />
        <pointLight position={[4, 66, 0]} color={colors.amber} intensity={2500} distance={140} decay={2} />
        {TRUCKS.map(([x, l], i) => (
          <WorkTruck key={x} x={x} z={l === 1 ? -4 : 4} heading={i === 1 ? Math.PI : 0} frame={f + i * 7} />
        ))}
      </HarborScene>
      <Label from={at(89, "S103:break")}>ROAD CREW ON A BREAK IN THEIR TRUCKS</Label>
    </FadeIn>
  );
};

// ---------------------------------------------------------------------
// 92–95: the pier and the spans as line drawings (no motion, no vehicles, no people)
// ---------------------------------------------------------------------

/** Pier zoom for 92: elevation scaled s about the southwest pier, placed at (px, py). */
const PIER_Z = { s: 2.2, ox: ex(-EL.pier), oy: ey(25), px: 760, py: 560 };
const pz = (x: number, y: number): [number, number] => [PIER_Z.px + (x - PIER_Z.ox) * PIER_Z.s, PIER_Z.py + (y - PIER_Z.oy) * PIER_Z.s];

const Shot92: React.FC = () => {
  const f = useCurrentFrame();
  const [ax, ay] = pz(ex(-EL.pier) + 14, ey(10));
  return (
    <FadeIn n={10} bg={colors.navy}>
      <Navy>
        <AbsoluteFill style={{ transform: `translate(${PIER_Z.px - PIER_Z.ox * PIER_Z.s}px, ${PIER_Z.py - PIER_Z.oy * PIER_Z.s}px) scale(${PIER_Z.s})`, transformOrigin: "0 0" }}>
          <BridgeElevation highlightPier={0} />
        </AbsoluteFill>
        <Svg>
          <ForceArrow x={ax + 6} y={ay} len={300} color={colors.gold} thick={14} p={ramp(f, 6, 16)} />
          <T x={ax + 200} y={ay - 40} size={30} color={colors.gold} opacity={ramp(f, 6, 16)}>
            DESIGN CAPACITY
          </T>
          <T x={pz(ex(-EL.pier), 0)[0]} y={pz(0, ey(-6))[1] + 40} size={28} opacity={0.75}>
            SOUTHWEST PIER
          </T>
        </Svg>
      </Navy>
      <Label from={at(92, "S106:never") - 2}>NOT DESIGNED FOR THIS</Label>
    </FadeIn>
  );
};

const Shot93: React.FC = () => {
  const f = useCurrentFrame();
  const four = at(93, "S107:four");
  const grow = ramp(f, at(93, "S107:more") - 4, at(93, "S107:times"));
  return (
    <FadeIn n={8} bg={colors.navy}>
      <Navy>
        <Svg>
          {[1, 2, 3, 4].map((k) => (
            <g key={k} opacity={0.5}>
              <line x1={560 + (k / 5) * 1100} y1={380} x2={560 + (k / 5) * 1100} y2={700} stroke={INK} strokeWidth={2} strokeDasharray="8 10" />
              <T x={560 + (k / 5) * 1100} y={735} size={24}>
                {`${k}×`}
              </T>
            </g>
          ))}
        </Svg>
        <HBars
          max={5}
          rows={[
            { label: "PIER CAPACITY", value: 1, text: "1×", p: ramp(f, 2, 14) },
            { label: "IMPACT FORCE", value: 4.3, color: colors.redBright, text: "> 4×", p: grow },
          ]}
        />
      </Navy>
      <Label from={four}>IMPACT &gt; 4× PIER CAPACITY</Label>
    </FadeIn>
  );
};

const Shot94: React.FC = () => {
  const f = useCurrentFrame();
  const pierGo = ramp(f, at(94, "S108:collapses") - 6, at(94, "S108:collapses") + 14);
  const spanGo = ramp(f, at(94, "S108:spans") - 4, at(94, "S108:up") + 6);
  return (
    <FadeIn n={10} bg={colors.navy}>
      <Navy>
        {/* what stays: northeast side, the other piers, approaches, water */}
        <BridgeElevation spans={{ sw: "hidden", main: "hidden", ne: "hidden" }} swPier="hidden" />
        {/* the southwest pier: solid, then a dashed outline in place */}
        <BridgeElevation spans={{ sw: "hidden", main: "hidden", ne: "hidden" }} approaches={false} water={false} opacity={1 - pierGo} />
        {/* the spans it held: solid, then dashed outlines in place */}
        <BridgeElevation swPier="hidden" approaches={false} water={false} opacity={1 - spanGo} />
        <BridgeElevation spans={{ sw: "dashed", main: "dashed", ne: "dashed" }} swPier="hidden" approaches={false} water={false} opacity={spanGo} />
        <BridgeElevation spans={{ sw: "hidden", main: "hidden", ne: "hidden" }} swPier="dashed" approaches={false} water={false} opacity={pierGo} />
        <Svg>
          <ShipBow x={-150} />
        </Svg>
      </Navy>
      <ClockTag text="01:29:22" from={at(94, "S108:collapses") - 4} />
      <Label from={2}>
        13 S LATER<Later from={at(94, "S108:collapses")}> · PIER FAILS</Later>
      </Label>
    </FadeIn>
  );
};

/** A short piece of truss in elevation coordinates, dashed (span outline lying across the bow). */
const spanPiece = (x0: number, x1: number, yb: number, h: number) => {
  const n = Math.round((x1 - x0) / 20);
  let d = `M ${ex(x0)} ${ey(yb)} L ${ex(x1)} ${ey(yb)} M ${ex(x0)} ${ey(yb + h)} L ${ex(x1)} ${ey(yb + h)} `;
  for (let i = 0; i <= n; i++) {
    const x = x0 + ((x1 - x0) * i) / n;
    d += `M ${ex(x)} ${ey(yb)} L ${ex(x)} ${ey(yb + h)} `;
    if (i < n) {
      const xn = x0 + ((x1 - x0) * (i + 1)) / n;
      d += i % 2 === 0 ? `M ${ex(x)} ${ey(yb)} L ${ex(xn)} ${ey(yb + h)} ` : `M ${ex(x)} ${ey(yb + h)} L ${ex(xn)} ${ey(yb)} `;
    }
  }
  return d;
};

const Shot95: React.FC = () => {
  const f = useCurrentFrame();
  const s = 2;
  const [ox, oy] = [ex(-150), ey(18)];
  const p = ramp(f, at(95, "S109:comes") - 6, at(95, "S109:bow"));
  return (
    <FadeIn n={8} bg={colors.navy}>
      <Navy>
        <AbsoluteFill style={{ transform: `translate(${960 - ox * s}px, ${540 - oy * s}px) scale(${s})`, transformOrigin: "0 0" }}>
          <BridgeElevation spans={{ sw: "hidden", main: "hidden", ne: "hidden" }} swPier="hidden" />
          <Svg>
            <ShipBow x={-150} />
            <path d={spanPiece(-250, -40, 30.5, 26)} fill="none" stroke={INK} strokeWidth={2.2} strokeDasharray="7 6" opacity={0.75 * p} strokeLinecap="round" />
          </Svg>
        </AbsoluteFill>
        <Svg>
          <T x={960} y={ 540 + (ey(-4) - oy) * s + 60} size={28} color={colors.gold} opacity={0.85}>
            DALI&apos;S BOW
          </T>
        </Svg>
      </Navy>
      <Label from={at(95, "S109:comes") - 2}>SPAN ACROSS THE BOW</Label>
    </FadeIn>
  );
};

// ---------------------------------------------------------------------
// 96–99: eight gold dots (not people icons); 100: quiet card
// ---------------------------------------------------------------------

const DOT_Y = 450;
const DOT_GAP = 150;
const SURVIVED = [1, 6];
const dotX = (i: number) => 960 + (i - 3.5) * DOT_GAP;

/** The eight dots. appear: 0..1 per dot; dim: 0..1 for the six; hi: which survivor is highlighted (-1 none); ring: survivor rings. */
const Dots: React.FC<{ appear?: number[]; dim?: number; hi?: number; ring?: number }> = ({ appear, dim = 0, hi = -1, ring = 0 }) => (
  <Svg>
    <defs>
      <filter id="kbd-dotglow" x="-1" y="-1" width="3" height="3">
        <feGaussianBlur stdDeviation="12" />
      </filter>
    </defs>
    {Array.from({ length: 8 }, (_, i) => {
      const a = appear ? appear[i] : 1;
      const surv = SURVIVED.includes(i);
      const d = surv ? 0 : dim;
      const col = interpolateColors(d, [0, 1], [colors.gold, "#4a5168"]);
      const h = hi === i ? 1 : 0;
      return (
        <g key={i} opacity={a}>
          <circle cx={dotX(i)} cy={DOT_Y} r={30} fill={colors.gold} opacity={(0.35 + 0.3 * h) * (1 - d)} filter="url(#kbd-dotglow)" />
          <circle cx={dotX(i)} cy={DOT_Y} r={18} fill={col} stroke={OUTC} strokeWidth={3} />
          {surv ? <circle cx={dotX(i)} cy={DOT_Y} r={34} fill="none" stroke={colors.gold} strokeWidth={3} opacity={Math.max(ring * 0.7, h)} /> : null}
        </g>
      );
    })}
  </Svg>
);

/** Quiet serif line under the dots. */
const DotText: React.FC<{ children: React.ReactNode; from: number; y?: number; size?: number }> = ({ children, from, y = 600, size = 54 }) => {
  const p = useEnter(from, 200, 20);
  return (
    <div style={{ position: "absolute", left: 0, width: 1920, top: y, textAlign: "center", opacity: p, fontFamily: fonts.serif, fontWeight: 600, fontSize: size, letterSpacing: 3, color: colors.white }}>
      {children}
    </div>
  );
};

const Shot96: React.FC = () => {
  const f = useCurrentFrame();
  const e = at(96, "S110:eight");
  const surv = at(96, "S110:survive");
  return (
    <FadeIn n={12} bg={colors.navy}>
      <Navy>
        <Dots appear={Array.from({ length: 8 }, (_, i) => ramp(f, e - 6 + i * 2, e + 4 + i * 2))} ring={ramp(f, surv - 4, surv + 8)} />
        <DotText from={e}>
          8 ON THE BRIDGE<Later from={surv}> · 2 SURVIVED</Later>
        </DotText>
      </Navy>
    </FadeIn>
  );
};

const Shot97: React.FC = () => (
  <AbsoluteFill>
    <Navy>
      <Dots ring={1} hi={SURVIVED[0]} />
      <DotText from={at(97, "S111:climbs") - 4}>ONE CLIMBED OUT OF HIS TRUCK</DotText>
    </Navy>
  </AbsoluteFill>
);

const Shot98: React.FC = () => (
  <AbsoluteFill>
    <Navy>
      <Dots ring={1} hi={SURVIVED[1]} />
      <DotText from={at(98, "S112:inspector") - 2}>THE INSPECTOR RAN TO A SPAN THAT STAYED UP</DotText>
    </Navy>
  </AbsoluteFill>
);

const Shot99: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Navy>
        <Dots ring={1 - ramp(f, 0, 20)} dim={ramp(f, 8, at(99, "S113:die") + 4)} />
        <DotText from={4}>6 MEN OF THE ROAD CREW</DotText>
      </Navy>
    </AbsoluteFill>
  );
};

const Shot100: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(100, "S114:mexico");
  const w = at(100, "S114:working");
  const m = at(100, "S114:morning");
  const line = (from: number) => ramp(f, from - 4, from + 14);
  return (
    <FadeIn n={14} bg="#070b18">
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, #121b36 0%, #070b18 75%)" }}>
        <div style={{ position: "absolute", top: 300, width: "100%", textAlign: "center", fontFamily: fonts.serif, fontWeight: 600, fontSize: 68, letterSpacing: 4, color: colors.white, opacity: line(a) }}>FROM MEXICO &amp; CENTRAL AMERICA</div>
        <div style={{ position: "absolute", top: 400, width: "100%", textAlign: "center", ...mono, fontSize: 26, letterSpacing: 6, color: GRAYT, opacity: line(a + 18) }}>MEXICO · GUATEMALA · HONDURAS · EL SALVADOR</div>
        <div style={{ position: "absolute", top: 500, width: "100%", textAlign: "center", fontFamily: fonts.serif, fontWeight: 600, fontSize: 60, letterSpacing: 4, color: colors.gold, opacity: line(w) }}>WORKING OVERNIGHT</div>
        <div style={{ position: "absolute", top: 600, width: "100%", textAlign: "center", ...mono, fontSize: 26, letterSpacing: 5, color: colors.white, opacity: 0.8 * line(m) }}>SO THE MORNING TRAFFIC COULD GET THROUGH</div>
      </AbsoluteFill>
    </FadeIn>
  );
};

/** Shots for this chapter group, by storyboard number. */
export const CHD: Record<number, React.FC> = {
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
  85: Shot85,
  86: Shot86,
  87: Shot87,
  88: Shot88,
  89: Shot89,
  90: Shot90,
  91: Shot91,
  92: Shot92,
  93: Shot93,
  94: Shot94,
  95: Shot95,
  96: Shot96,
  97: Shot97,
  98: Shot98,
  99: Shot99,
  100: Shot100,
};
