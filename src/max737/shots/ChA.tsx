import React, { useMemo } from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { ParchmentCard } from "../../grid/ui";
import * as THREE from "three";
import { toonGradient } from "../../gimli/three/toon";
import { MAXPTS, VANE_X } from "../three/Max737";
import { camAt, fanAt, ON_GROUND, PlaneAt, type V3, World } from "../three/scenes";
import { toScreen } from "../../gimli/three/World";
import { colors, fonts } from "../theme";
import { at, beatAt, ramp, shotLen, Typewriter } from "./common";
import {
  Arrow,
  BlackTag,
  C,
  Chip,
  FadeIn,
  FlightLine,
  GeoMap,
  GRAY,
  HandOutline,
  INKC,
  Layer,
  Line,
  mixView,
  mono,
  Navy,
  OUTC,
  Paper,
  PilotCap,
  PLACES,
  PlaneSide,
  PostMortem,
  PriceTag,
  type Pulse,
  serif,
  Simulator,
  Svg,
  Town,
  TraceChart,
  VIEWS,
  Zoom,
} from "./kit";
import { Stamp } from "../../orbit/ui";

/*
 * Chapter group A: shots 1–22 ("A sensor the size of your hand", the title card, "The race with Airbus").
 * Sensitivity: flights end as map lines that stop and turn dashed; no aircraft, no impact.
 */

export const LNI_PATH: [number, number][] = [PLACES.jakarta, [106.8, -5.97], [106.97, -5.86], PLACES.lni610End];
export const ET_PATH: [number, number][] = [PLACES.addis, [38.92, 8.87], [39.08, 8.83], PLACES.et302End];

/** Date typed in a black box, top-left. */
export const DateType: React.FC<{ text: string; from?: number; y?: number }> = ({ text, from = 4, y = 80 }) => {
  const f = useCurrentFrame();
  const p = ramp(f, from - 4, from + 4);
  return (
    <div style={{ position: "absolute", top: y, left: 80, opacity: p, background: "rgba(0,0,0,0.75)", border: "1px solid rgba(255,255,255,0.25)", padding: "12px 26px", color: colors.white }}>
      <Typewriter text={text} from={from} perChar={2} style={{ fontSize: 44, letterSpacing: 4 }} />
    </div>
  );
};

/** Tag that eases in at frame a. */
export const TagAt: React.FC<{ a: number; text: React.ReactNode; sub?: string; x?: number; y?: number; red?: boolean; color?: string; size?: number; anchor?: "left" | "center" | "right" }> = ({ a, ...r }) => {
  const f = useCurrentFrame();
  return <BlackTag p={ramp(f, a, a + 10)} {...r} />;
};

// =====================================================================
// A sensor the size of your hand (opening v2, 2026-12-28)
// =====================================================================

/** Flight height of the opening's close-ups: the plane sits still at (0, NOSE_Y, 0), nose toward +x. */
const NOSE_Y = 300;
const VANE_AT: [number, number, number] = [VANE_X, NOSE_Y + 0.03, -1.875];

/** Close-up model of the left angle-of-attack vane: a gold fin on a round, screwed-down mount. */
const VaneClose: React.FC<{ deg?: number; k?: number }> = ({ deg = 0, k = 1 }) => {
  const { fin, mat } = useMemo(() => {
    const g = toonGradient();
    const m = (c: string) => new THREE.MeshToonMaterial({ color: c, gradientMap: g });
    // blade planform: x = forward, y = outward from the skin; swept back
    const sh = new THREE.Shape([[0.07, 0.03], [-0.13, 0.03], [-0.25, 0.27], [-0.13, 0.29]].map(([x, y]) => new THREE.Vector2(x, y)));
    return { fin: new THREE.ExtrudeGeometry(sh, { depth: 0.022, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.012, bevelSegments: 3 }), mat: { base: m("#8f979f"), hub: m("#6d757d"), screw: m("#4a5159"), gold: m("#e0a92e") } };
  }, []);
  return (
    <group position={VANE_AT} rotation={[-Math.PI / 2, 0, 0]} scale={k}>
      <mesh material={mat.base}>
        <cylinderGeometry args={[0.19, 0.19, 0.03, 48]} />
      </mesh>
      <mesh material={mat.hub} position={[0, 0.02, 0]}>
        <cylinderGeometry args={[0.1, 0.12, 0.05, 40]} />
      </mesh>
      {Array.from({ length: 8 }, (_, i) => (
        <mesh key={i} material={mat.screw} position={[Math.cos((i * Math.PI) / 4) * 0.155, 0.018, Math.sin((i * Math.PI) / 4) * 0.155]}>
          <cylinderGeometry args={[0.014, 0.014, 0.012, 14]} />
        </mesh>
      ))}
      <group rotation={[0, (deg * Math.PI) / 180, 0]}>
        <mesh geometry={fin} material={mat.gold} position={[0, 0, -0.011]} />
      </group>
    </group>
  );
};

type Cam = { position: V3; target: V3; fov: number };
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const camLerp = (a: Cam, b: Cam, t: number): Cam => {
  const v = (p: V3, q: V3): V3 => [lerp(p[0], q[0], t), lerp(p[1], q[1], t), lerp(p[2], q[2], t)];
  return { position: v(a.position, b.position), target: v(a.target, b.target), fov: lerp(a.fov, b.fov, t) };
};
const CLOSE0: Cam = { position: [VANE_X + 0.6, NOSE_Y + 1.02, -3.2], target: [VANE_X - 0.08, NOSE_Y, -1.98], fov: 34 };
const CLOSE1: Cam = { position: [VANE_X + 0.55, NOSE_Y + 0.95, -3.05], target: [VANE_X - 0.1, NOSE_Y, -1.98], fov: 34 };
const NOSE_CAM: Cam = { position: [23, NOSE_Y + 2.2, -13], target: [15, NOSE_Y + 0.3, 0], fov: 36 };

/** 1: the left vane up close, a gold fin on its mount; a dashed hand outline draws beside it. */
const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camLerp(CLOSE0, CLOSE1, ramp(f, 0, shotLen(1), 0, 1));
  return (
    <AbsoluteFill>
      <World mood="day" ground="none" camera={cam} frame={f}>
        <PlaneAt position={[0, NOSE_Y, 0]} gear={0} vaneLeft="none" />
        <VaneClose />
      </World>
      <Svg>
        <HandOutline x={385} y={590} s={2.45} p={ramp(f, at(1, "S1:your") - 4, at(1, "S1:hand") + 2)} color={OUTC} />
      </Svg>
      <TagAt a={at(1, "S1:size") - 2} text="THE SIZE OF YOUR HAND" />
    </AbsoluteFill>
  );
};

/** 2: straight back from the vane until the whole nose is in frame; then the air tilts to come from below and the vane follows it. */
const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(2, 0);
  // the distance grows evenly in log space, so the pull-back reads smooth from 2 m to 16 m
  const t = ramp(f, 0, at(2, "S2:nose"));
  const k = (Math.pow(8, t) - 1) / 7;
  const cam = camLerp(CLOSE1, NOSE_CAM, k);
  const tilt = ramp(f, at(2, "S3:measures"), at(2, "S3:angle") + 8);
  const [vx, vy] = toScreen(cam, VANE_AT);
  const air = ramp(f, b - 4, b + 8);
  return (
    <AbsoluteFill>
      <World mood="day" ground="none" camera={cam} frame={f}>
        <PlaneAt position={[0, NOSE_Y, 0]} gear={0} vaneLeft="none" />
        <VaneClose k={lerp(1, 1.6, k)} deg={20 * tilt} />
      </World>
      <Svg>
        <g opacity={air} transform={`rotate(${-10 * tilt} ${vx} ${vy})`} stroke="#eef6ff" strokeWidth={5} strokeLinecap="round" fill="none">
          {[-170, -85, 0, 85, 170].map((dy, i) => (
            <line key={i} x1={vx - 980} x2={vx - 95 - Math.abs(dy) * 0.25} y1={vy + dy} y2={vy + dy} strokeDasharray="46 30" strokeDashoffset={-f * 11 + i * 23} opacity={0.75} />
          ))}
        </g>
        <circle cx={vx} cy={vy} r={lerp(230, 76, k)} fill="none" stroke={colors.gold} strokeWidth={7} opacity={ramp(f, 26, 44)} />
      </Svg>
      {f < b ? <TagAt a={at(2, "S2:airliner's")} text="ON THE NOSE" /> : <TagAt a={at(2, "S3:measures") - 4} text="MEASURES THE ANGLE OF THE AIR" />}
    </AbsoluteFill>
  );
};

/** 3: dawn over a calm sea; the white MAX climbs, side-on, flying left as in shot 2. */
const Shot3: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(3);
  const x = f * 2.2;
  const y = 300 + f * 0.35;
  const cam = camAt({ position: [x - 6, y + 3, -62], target: [x + 2, y + 1, 0], fov: 38 }, { position: [x + 4, y + 2, -56], target: [x + 1, y + 1.5, 0], fov: 37 }, L, f);
  return (
    <FadeIn n={6}>
      <World mood="dawn" ground="sea" camera={cam} frame={f}>
        <PlaneAt position={[x, y, 0]} pitch={0.12} gear={0} fan={fanAt(f)} />
      </World>
      <DateType text="OCTOBER 2018" from={at(3, "S4:October")} />
      <TagAt a={at(3, "S4:brand-new") - 2} text="A BRAND-NEW 737 MAX" y={180} color={INKC} />
    </FadeIn>
  );
};

/** 4: two needles, no scale: SENSOR SAYS swings up; then the dashed ACTUAL needle, 21° lower. */
const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(4, 0);
  const O: [number, number] = [600, 730];
  const R = 760;
  const TRUE_DEG = 5;
  const deg = TRUE_DEG + 21 * ramp(f, at(4, "S4:nose") - 6, at(4, "S4:high") + 4);
  const pt = (d: number, r: number): [number, number] => [O[0] + r * Math.cos((d * Math.PI) / 180), O[1] - r * Math.sin((d * Math.PI) / 180)];
  const real = ramp(f, b, b + 14);
  const gap = ramp(f, b + 8, b + 20);
  const [sx, sy] = pt(deg, R);
  const [tx, ty] = pt(TRUE_DEG, R);
  const w = pt(deg, 500), v = pt(TRUE_DEG, 500), m = pt(TRUE_DEG + 10.5, 585);
  const label = { fontFamily: "IBM Plex Mono", fontWeight: 600, letterSpacing: 3 } as const;
  return (
    <FadeIn n={6}>
      <Navy>
        <Svg>
          <path d={`M ${O[0]} ${O[1]} L ${w[0]} ${w[1]} A 500 500 0 0 1 ${v[0]} ${v[1]} Z`} fill={colors.redBright} opacity={0.28 * gap} />
          <g opacity={real}>
            <line x1={O[0]} y1={O[1]} x2={lerp(O[0], tx, real)} y2={lerp(O[1], ty, real)} stroke={colors.ok} strokeWidth={14} strokeDasharray="28 18" />
            <text x={tx + 26} y={ty + 14} {...label} fontSize={42} fill={colors.ok}>
              ACTUAL
            </text>
          </g>
          <line x1={O[0]} y1={O[1]} x2={sx} y2={sy} stroke={colors.redBright} strokeWidth={18} strokeLinecap="round" />
          <circle cx={O[0]} cy={O[1]} r={26} fill={colors.redBright} />
          <text x={sx + 26} y={sy + 10} {...label} fontSize={42} fill="#ff8a7a">
            SENSOR SAYS
          </text>
          <text x={m[0]} y={m[1] + 34} {...label} fontSize={100} letterSpacing={0} fill="#ff8a7a" opacity={gap}>
            21°
          </text>
        </Svg>
        <TagAt a={at(4, "S4:nose") - 2} text={'"NOSE TOO HIGH"'} red />
        <TagAt a={at(4, "S5:wasn't") - 4} text="IT WASN'T" y={180} color={INKC} />
      </Navy>
    </FadeIn>
  );
};

/** The plane's software as a glowing block of code. */
const CodeBlock: React.FC<{ x: number; y: number; glow: number }> = ({ x, y, glow }) => {
  const f = useCurrentFrame();
  return (
    <g transform={`translate(${x} ${y})`}>
      <rect x={-170} y={-90} width={340} height={180} rx={18} fill={colors.gold} opacity={0.3 * glow * (0.8 + 0.2 * Math.sin(f / 6))} />
      <rect x={-150} y={-70} width={300} height={140} rx={10} fill="#0a1020" stroke={colors.gold} strokeWidth={5} />
      {[0, 1, 2, 3].map((i) => (
        <rect key={i} x={-120 + (i % 2) * 30} y={-48 + i * 26} width={[180, 120, 200, 90][i]} height={10} rx={4} fill={colors.gold} opacity={0.4 + 0.6 * glow} />
      ))}
    </g>
  );
};

/** 5: a pulse runs from the vane to the software, then to the tail; the tail tilts on "pushed" and the nose goes down. */
const Shot5: React.FC = () => {
  const f = useCurrentFrame();
  const soft = at(5, "S6:software"), push = at(5, "S6:pushed");
  const cx = 960, cy = 510, s = 1.6;
  // nose to the left, as in the shots before
  const vane: [number, number] = [cx - 466 * s, cy - 5 * s], tail: [number, number] = [cx + 432 * s, cy - 50 * s];
  const bx = 640, by = 505;
  const p1 = ramp(f, soft - 22, soft + 2, 0, 1, (t) => t);
  const glow = ramp(f, soft, soft + 12);
  const p2 = ramp(f, push - 22, push, 0, 1, (t) => t);
  const stab = 16 * ramp(f, push - 2, push + 12);
  const drop = ramp(f, push + 8, shotLen(5) + 8);
  const wire = (a: [number, number], c: [number, number], p: number) =>
    p > 0 ? (
      <g>
        <line x1={a[0]} y1={a[1]} x2={lerp(a[0], c[0], p)} y2={lerp(a[1], c[1], p)} stroke={colors.gold} strokeWidth={8} strokeLinecap="round" />
        {p < 1 ? <circle cx={lerp(a[0], c[0], p)} cy={lerp(a[1], c[1], p)} r={17} fill="#ffe08a" stroke={colors.gold} strokeWidth={4} /> : null}
      </g>
    ) : null;
  const arrow = ramp(f, at(5, "S6:nose") - 4, at(5, "S6:down") + 6);
  return (
    <Navy>
      <Svg>
        <g transform={`rotate(${-5 * drop} ${cx} ${cy})`} opacity={ramp(f, 0, 8)}>
          <g transform={`translate(${2 * cx} 0) scale(-1 1)`}>
            <PlaneSide x={cx} y={cy} s={s} vane stab={stab} gear={false} />
          </g>
          <circle cx={vane[0]} cy={vane[1]} r={44} fill="none" stroke={colors.gold} strokeWidth={6} opacity={ramp(f, 4, 14)} />
          {wire([vane[0] + 44, vane[1]], [bx - 152, by], p1)}
          {wire([bx + 152, by], [tail[0] - 70, tail[1] + 8], p2)}
          <CodeBlock x={bx} y={by} glow={glow} />
        </g>
        <g opacity={arrow} fill="none" stroke={colors.redBright} strokeWidth={14} strokeLinecap="round">
          <path d="M 250 330 Q 90 420 104 640" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - arrow} />
          <path d="M 68 640 L 106 700 L 142 638 Z" fill={colors.redBright} stroke="none" opacity={ramp(arrow, 0.8, 1)} />
        </g>
      </Svg>
      <TagAt a={at(5, "S6:believed") - 4} text="THE SOFTWARE BELIEVED IT" />
    </Navy>
  );
};

/** One push already drawn, the pilots' answer, then the software again, and again. A shape, not data. */
const OPEN_PULSES: Pulse[] = [0, 1, 2].flatMap((i) => [
  { t: 0.12 + i * 0.28, kind: "mcas" as const, len: 0.09, amt: 1.2 },
  { t: 0.26 + i * 0.28, kind: "pilot" as const, len: 0.09, amt: 1.0 },
]);

/** 6: the trim trace: pilots up; beat: the software pushes again, and it keeps repeating. */
const Shot6: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(6, 0);
  const u = interpolate(f, [0, at(6, "S7:pulled") - 2, at(6, "S7:up") + 6, b + 4, at(6, "S8:again") + 4, shotLen(6)], [0.22, 0.255, 0.355, 0.395, 0.5, 0.72], C);
  return (
    <FadeIn n={6}>
      <Navy>
        <Svg>
          <TraceChart pulses={OPEN_PULSES} u={u} k={2} y={585} h={510} />
        </Svg>
        <TagAt a={at(6, "S7:pulled") - 2} text="PILOTS: UP" color={colors.pilot} />
        <TagAt a={at(6, "S8:software") - 2} text="SOFTWARE: DOWN, AGAIN" y={180} red />
      </Navy>
    </FadeIn>
  );
};

/** 7: the flight line over the Java Sea stops and turns dashed. No aircraft, no impact, no sound. */
const Shot7: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <FadeIn n={6}>
      <GeoMap view={VIEWS.javaClose}>
        {(vv) => (
          <>
            <FlightLine id="lni7" v={vv} pts={LNI_PATH} p={ramp(f, -6, 30)} dash={ramp(f, 36, 56)} />
            <Town v={vv} at={PLACES.jakarta} text="JAKARTA" dy={44} dx={-20} anchor="end" />
          </>
        )}
      </GeoMap>
      <TagAt a={at(7, "S9:hundred")} text="189 PEOPLE" color={INKC} />
    </FadeIn>
  );
};

/** 8: the map slides from Java to Ethiopia; a second line stops and turns dashed. No sound. */
const Shot8: React.FC = () => {
  const f = useCurrentFrame();
  const v = f < 28 ? mixView(VIEWS.javaClose, VIEWS.wide, ramp(f, 0, 28)) : mixView(VIEWS.wide, VIEWS.addisClose, ramp(f, 28, 58));
  return (
    <AbsoluteFill>
      <GeoMap view={v}>
        {(vv) => (
          <>
            <FlightLine id="lni8" v={vv} pts={LNI_PATH} p={1} dash={1} w={vv.scale > 100 ? 7 : 4} />
            <FlightLine id="et8" v={vv} pts={ET_PATH} p={ramp(f, 56, 84)} dash={ramp(f, 88, 106)} />
            <Town v={vv} at={PLACES.addis} text="ADDIS ABABA" p={ramp(f, 50, 60)} dy={-26} dx={-20} anchor="end" />
          </>
        )}
      </GeoMap>
      <TagAt a={at(8, "S10:four")} text="4½ MONTHS LATER · ETHIOPIA" />
    </AbsoluteFill>
  );
};

/** 9: the nose from straight ahead: a sensor on each side, wired to the software; then only the plane's left one stays connected. */
const Shot9: React.FC = () => {
  const f = useCurrentFrame();
  const cam: Cam = camLerp({ position: [31.5, NOSE_Y + 0.9, 0], target: [15, NOSE_Y - 0.95, 0], fov: 32 }, { position: [30, NOSE_Y + 0.9, 0], target: [15, NOSE_Y - 0.95, 0], fov: 32 }, ramp(f, 0, shotLen(9), 0, 1));
  const [lx, ly] = toScreen(cam, [VANE_X, NOSE_Y + 0.1, -2.05]); // plane's left: right side of the frame
  const [rx, ry] = toScreen(cam, [VANE_X, NOSE_Y + 0.1, 2.05]);
  const two = at(9, "S11:two");
  const on = ramp(f, two - 6, two + 6);
  const draw = ramp(f, at(9, "S11:sensors") - 6, at(9, "S11:sensors") + 16);
  const off = ramp(f, at(9, "S12:to"), at(9, "S12:one") + 2);
  const mx = 960, my = 795;
  const wire = (x: number, y: number, side: 1 | -1) => `M ${x} ${y + 48} L ${x} ${my} L ${mx + side * 86} ${my}`;
  return (
    <FadeIn n={6}>
      <World mood="day" ground="none" camera={cam} frame={f}>
        <PlaneAt position={[0, NOSE_Y, 0]} gear={0} fan={fanAt(f)} vaneLeft={colors.gold} vaneRight={off > 0.5 ? "#6b7280" : colors.gold} />
      </World>
      <Svg>
        <g fill="none" strokeLinejoin="round">
          <g opacity={on}>
            <circle cx={lx} cy={ly} r={46} stroke={colors.gold} strokeWidth={8} />
            <circle cx={rx} cy={ry} r={46} stroke={colors.gold} strokeWidth={8} opacity={1 - off} />
            <circle cx={rx} cy={ry} r={46} stroke="#5b6474" strokeWidth={7} opacity={off} />
          </g>
          <path d={wire(lx, ly, 1)} stroke={colors.gold} strokeWidth={9} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
          <path d={wire(rx, ry, -1)} stroke={colors.gold} strokeWidth={9} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} opacity={1 - off} />
          <path d={wire(rx, ry, -1)} stroke="#5b6474" strokeWidth={7} strokeDasharray="6 16" opacity={off} />
        </g>
        <Chip x={mx} y={my} s={0.92} p={draw} text="MCAS" />
      </Svg>
      <TagAt a={two - 4} text="TWO SENSORS" />
      <TagAt a={at(9, "S12:one") - 8} text="ONE CONNECTED" y={180} color={INKC} />
    </FadeIn>
  );
};

/** 10: a generic certification form (no seal, no names) gets its stamp. */
const Shot10: React.FC = () => {
  const f = useCurrentFrame();
  const s = at(10, "S13:approved") - 4;
  return (
    <Navy>
      <Zoom s={1 + 0.04 * ramp(f, 0, shotLen(10), 0, 1)}>
        <Paper x={960} y={500} w={720} h={700} title="Certification Form" sub="FLIGHT CONTROLS" lines={11} rot={-1.5} p={ramp(f, 0, 8)} hi={[{ row: 4, text: "SYSTEM: MCAS", p: ramp(f, at(10, "S13:how"), at(10, "S13:how") + 10) }]} />
        <Stamp text="APPROVED" at={s} x={1040} y={680} size={92} rot={-8} color={colors.redBright} />
      </Zoom>
    </Navy>
  );
};

/** 11: title card (music only). */
const Shot11: React.FC = () => (
  <Navy>
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 60 }}>
      <ParchmentCard from={2} style={{ padding: "34px 80px", textAlign: "center" }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 92, color: colors.ink, letterSpacing: 3, lineHeight: 1.05 }}>ONE SENSOR, TWO CRASHES</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: "#5a4a30", letterSpacing: 6, marginTop: 10 }}>THE BOEING 737 MAX</div>
      </ParchmentCard>
    </AbsoluteFill>
  </Navy>
);

// =====================================================================
// The race with Airbus
// =====================================================================

const BOEING_FILL = "#1d3a6e";
const RIVAL_FILL = "#2f5a4f";

/** 12: 2011; a generic jet silhouette. */
const Shot12: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <PlaneSide x={960} y={560} s={1.05} fill={BOEING_FILL} p={ramp(f, 0, 12)} old />
      </Svg>
      <DateType text="2011" from={2} />
      <TagAt a={at(12, "S14:problem")} text="BOEING HAS A PROBLEM" y={180} color={INKC} />
    </Navy>
  );
};

/** 13: the rival rolls in, with a new-engine badge and a fuel gauge dropping. */
const Shot13: React.FC = () => {
  const f = useCurrentFrame();
  const roll = ramp(f, 0, 50);
  const eng = at(13, "S15:engines");
  const fuel = ramp(f, at(13, "S15:fifteen") - 6, at(13, "S15:fifteen") + 30);
  return (
    <Navy>
      <Svg>
        <PlaneSide x={interpolate(roll, [0, 1], [2400, 900])} y={560} s={0.95} fill={RIVAL_FILL} />
        <g opacity={ramp(f, eng, eng + 10)}>
          <circle cx={1010} cy={640} r={88} fill="none" stroke={colors.gold} strokeWidth={6} strokeDasharray="10 8" />
          <text x={1010} y={780} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={32} fill={colors.gold} letterSpacing={3}>
            NEW ENGINES
          </text>
        </g>
        <g opacity={ramp(f, at(13, "S15:fifteen") - 10, at(13, "S15:fifteen"))}>
          <rect x={1560} y={300} width={90} height={400} fill="#0c1326" stroke={INKC} strokeWidth={4} />
          <rect x={1568} y={308 + 392 * 0.15 * fuel} width={74} height={392 * (1 - 0.15 * fuel)} fill={colors.ok} />
          <text x={1605} y={750} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={INKC} letterSpacing={2}>
            FUEL
          </text>
          <text x={1680} y={330} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={44} fill={colors.ok}>
            −15%
          </text>
        </g>
      </Svg>
      <TagAt a={at(13, "S15:airbus")} text="AIRBUS A320neo" />
      <TagAt a={at(13, "S15:fifteen")} text="~15% LESS FUEL" y={180} color={INKC} />
    </Navy>
  );
};

/** 14: an order book: AMERICAN AIRLINES; jet icons slide toward the rival. */
const Shot14: React.FC = () => {
  const f = useCurrentFrame();
  const h = at(14, "S16:hundreds");
  const slide = ramp(f, h, h + 40);
  return (
    <Navy>
      <Paper x={520} y={520} w={600} h={700} title="ORDER BOOK" sub="AMERICAN AIRLINES · 2011" lines={8} p={ramp(f, 0, 12)} rot={-2} />
      <Svg>
        {Array.from({ length: 40 }, (_, i) => {
          const r = Math.floor(i / 8);
          const c = i % 8;
          const x0 = 900 + c * 52;
          const y0 = 360 + r * 70;
          const x = x0 + slide * (560 + r * 8);
          const q = ramp(f, 20 + i * 1.2, 30 + i * 1.2);
          return <g key={i} transform={`translate(${x} ${y0}) rotate(90)`} opacity={q}>
            <path d="M 0 -20 L 3 -8 L 18 4 L 18 7 L 3 3 L 2 14 L 7 18 L 7 20 L 0 18 L -7 20 L -7 18 L -2 14 L -3 3 L -18 7 L -18 4 L -3 -8 Z" fill={INKC} />
          </g>;
        })}
        <g opacity={ramp(f, h, h + 10)}>
          <PlaneSide x={1700} y={900} s={0.32} fill={RIVAL_FILL} />
        </g>
      </Svg>
      <TagAt a={h} text="HUNDREDS OF JETS AT STAKE" x={1840} anchor="right" />
    </Navy>
  );
};

/** A door with a letter. */
const Door: React.FC<{ x: number; label: string; open?: number; p?: number; hi?: number }> = ({ x, label, open = 0, p = 1, hi = 0 }) => (
  <g opacity={p}>
    <rect x={x - 170} y={330} width={340} height={560} fill="none" stroke={hi ? colors.gold : INKC} strokeWidth={hi ? 8 : 6} />
    <path d={`M ${x - 170} 330 L ${x - 170 + 340 * (1 - 0.6 * open)} ${330 + 30 * open} L ${x - 170 + 340 * (1 - 0.6 * open)} ${890 - 30 * open} L ${x - 170} 890 Z`} fill="#1b2440" stroke={INKC} strokeWidth={5} />
    <circle cx={x - 170 + 340 * (1 - 0.6 * open) - 30} cy={620} r={12} fill={colors.gold} />
    <text x={x + 230} y={400} textAnchor="middle" fontFamily="EB Garamond" fontWeight={700} fontSize={80} fill={hi ? colors.gold : INKC}>
      {label}
    </text>
  </g>
);

/** 15: two doors; beat: door A opens on a clean-sheet blueprint and a spinning calendar. */
const Shot15: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(15, 0);
  const o = ramp(f, b, b + 18);
  const yrs = Math.min(10, Math.floor(ramp(f, b + 10, b + 70) * 10));
  return (
    <Navy>
      <Svg>
        <rect x={380} y={330} width={340} height={560} fill="#070b18" />
        <rect x={1200} y={330} width={340} height={560} fill="#070b18" />
        <g opacity={o}>
          <rect x={420} y={370} width={260} height={480} fill="#173a6e" />
          {Array.from({ length: 8 }, (_, i) => (
            <line key={i} x1={420} y1={370 + i * 60} x2={680} y2={370 + i * 60} stroke="rgba(233,241,251,0.2)" strokeWidth={2} />
          ))}
          <path d="M 450 630 L 650 610 L 650 590 L 450 610 Z" fill="none" stroke={INKC} strokeWidth={3} />
          <text x={610} y={730} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={44} fill={colors.gold}>
            +{yrs} YRS
          </text>
        </g>
        <Door x={550} label="A" open={o} p={ramp(f, 0, 12)} />
        <Door x={1370} label="B" p={ramp(f, 6, 18)} />
      </Svg>
      <TagAt a={at(15, "S17:two")} text="TWO CHOICES" x={960} anchor="center" />
      <TagAt a={b} text="A: NEW PLANE · ~10 YEARS" x={960} y={180} anchor="center" color={INKC} />
    </Navy>
  );
};

/** 16: the old 737 shape on a slow turntable; beat 1: CHOSEN stamp; beat 2: card. */
const Shot16: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(16, 0);
  const b2 = beatAt(16, 1);
  const a = -0.5 + f * 0.004;
  const cam = { position: [Math.cos(a) * 62, 12, Math.sin(a) * 62] as [number, number, number], target: [0, 1.5, 0] as [number, number, number], fov: 38 };
  return (
    <AbsoluteFill>
      <World mood="studio" ground="apron" camera={cam} frame={f}>
        <PlaneAt position={[0, ON_GROUND, 0]} oldEngines livery="white" />
      </World>
      <TagAt a={4} text="B: RE-ENGINE THE 737" />
      <TagAt a={at(16, "S19:first")} text="FIRST FLEW 1967" y={180} color={INKC} />
      <Stamp text="CHOSEN" at={b1 + 4} x={1400} y={300} size={90} rot={-8} color={colors.redBright} />
      <Layer o={ramp(f, b2 - 6, b2 + 4)}>
        <Navy>
          <Line text="A SECOND REASON" p={ramp(f, b2, b2 + 10)} />
        </Navy>
      </Layer>
    </AbsoluteFill>
  );
};

/** 17: a grid of pilot-cap icons labeled 737. */
const Shot17: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        {Array.from({ length: 7 * 14 }, (_, i) => {
          const r = Math.floor(i / 14);
          const c = i % 14;
          return <PilotCap key={i} x={170 + c * 120} y={290 + r * 100} s={0.6} p={ramp(f, 4 + (r + c) * 1.2, 14 + (r + c) * 1.2)} />;
        })}
      </Svg>
      <TagAt a={at(17, "S22:thousands")} text="THOUSANDS OF 737 PILOTS" x={960} anchor="center" />
    </Navy>
  );
};

/** A laptop with a course progress bar. */
const Laptop: React.FC<{ x: number; y: number; prog: number; p?: number }> = ({ x, y, prog, p = 1 }) => (
  <g transform={`translate(${x} ${y})`} opacity={p}>
    <rect x={-260} y={-190} width={520} height={330} rx={16} fill="#1b2440" stroke={INKC} strokeWidth={6} />
    <rect x={-230} y={-160} width={460} height={270} fill="#0a1020" />
    <path d="M -320 150 L 320 150 L 290 190 L -290 190 Z" fill="#1b2440" stroke={INKC} strokeWidth={6} strokeLinejoin="round" />
    <text x={0} y={-80} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={INKC} letterSpacing={2}>
      DIFFERENCES COURSE
    </text>
    <rect x={-180} y={-20} width={360} height={44} fill="none" stroke={INKC} strokeWidth={4} />
    <rect x={-174} y={-14} width={348 * prog} height={32} fill={colors.ok} />
    <text x={0} y={76} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={colors.ok} opacity={prog > 0.99 ? 1 : 0}>
      COMPLETE ✓
    </text>
  </g>
);

/** 18: a laptop course fills quickly; beat: simulator crossed out. */
const Shot18: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(18, 0);
  const c = at(18, "S23:short");
  return (
    <Navy>
      <Svg>
        <Laptop x={b > f ? 960 : interpolate(ramp(f, b, b + 16), [0, 1], [960, 560])} y={560} prog={ramp(f, c, c + 40)} p={ramp(f, 0, 12)} />
        <Simulator x={1400} y={560} s={1.1} p={ramp(f, b, b + 12)} cross={ramp(f, b + 14, b + 24)} />
      </Svg>
      <TagAt a={at(18, "S23:same")} text="SAME PLANE → A SHORT COMPUTER COURSE" />
      <TagAt a={b + 10} text="NO SIMULATOR" y={180} red />
    </Navy>
  );
};

/** 19: the simulator with a price tag and a calendar: pilots off the line for days. */
const Shot19: React.FC = () => {
  const f = useCurrentFrame();
  const d = at(19, "S25:days");
  const m = at(19, "S25:millions");
  return (
    <Navy>
      <Svg>
        <Simulator x={720} y={580} s={1.3} />
        <g opacity={ramp(f, d, d + 10)} transform="translate(1340 420)">
          <rect x={-160} y={-120} width={320} height={260} rx={10} fill={colors.parchment} stroke={OUTC} strokeWidth={4} />
          <rect x={-160} y={-120} width={320} height={60} fill={colors.redBright} />
          {Array.from({ length: 12 }, (_, i) => (
            <g key={i}>
              <rect x={-140 + (i % 4) * 72} y={-40 + Math.floor(i / 4) * 56} width={60} height={46} fill="none" stroke={GRAY} strokeWidth={2} />
              {i < Math.floor(ramp(f, d, d + 40) * 9) ? <path d={`M ${-134 + (i % 4) * 72} ${-34 + Math.floor(i / 4) * 56} l 48 34 M ${-86 + (i % 4) * 72} ${-34 + Math.floor(i / 4) * 56} l -48 34`} stroke={colors.redBright} strokeWidth={4} /> : null}
            </g>
          ))}
        </g>
        <PriceTag x={1000} y={300} text="$ MILLIONS" p={ramp(f, m, m + 10)} />
      </Svg>
      <TagAt a={d} text="DAYS OFF THE LINE" />
      <TagAt a={m} text="$ MILLIONS PER SIMULATOR" y={180} color={INKC} />
    </Navy>
  );
};

/** 20: three lines stamp on a promise card. */
const Shot20: React.FC = () => {
  const f = useCurrentFrame();
  const cues = [at(20, "S26:same"), at(20, "S26:same#2"), at(20, "S26:no")];
  return (
    <Navy>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 120 }}>
        <ParchmentCard from={0} style={{ padding: "40px 90px", width: 1000, textAlign: "center" }}>
          <div style={{ ...serif, fontSize: 70, color: colors.ink, borderBottom: "3px solid #1a1a1a", paddingBottom: 10, marginBottom: 20 }}>THE PROMISE</div>
          {["SAME PLANE", "SAME PILOTS", "NO SIMULATOR"].map((t, i) => (
            <div key={t} style={{ ...mono, fontSize: 60, color: i === 2 ? colors.redBright : colors.ink, letterSpacing: 6, lineHeight: 1.5, opacity: ramp(f, cues[i], cues[i] + 4), scale: String(1.3 - 0.3 * ramp(f, cues[i], cues[i] + 6)) }}>
              {t}
            </div>
          ))}
        </ParchmentCard>
      </AbsoluteFill>
    </Navy>
  );
};

/** 21: a contract page; the clause highlights: $1M per plane; source line. */
const Shot21: React.FC = () => {
  const f = useCurrentFrame();
  const m = at(21, "S27:million");
  return (
    <Navy>
      <Zoom s={1 + 0.05 * ramp(f, m, shotLen(21))} ox={960} oy={560}>
        <Paper x={1080} y={560} w={1000} h={560} title="SALES AGREEMENT" sub="ONE AIRLINE · 737 MAX" lines={8} p={ramp(f, 0, 12)} hi={[{ row: 4, text: "IF SIMULATOR TRAINING IS REQUIRED: $1 MILLION PER PLANE BACK", p: ramp(f, m, m + 12) }]} />
      </Zoom>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 870, textAlign: "center", ...mono, fontSize: 26, color: INKC, opacity: 0.85 * ramp(f, m, m + 12), letterSpacing: 2 }}>
        SOURCE: U.S. HOUSE TRANSPORTATION COMMITTEE REPORT (2020)
      </div>
      <TagAt a={at(21, "S27:congressional")} text="PER A CONGRESSIONAL INVESTIGATION" />
      <TagAt a={m} text="$1M PER PLANE" y={180} red />
    </Navy>
  );
};

/** 22: the post-mortem form: REQUIREMENT fills; beat: arrows fan out to blank boxes below. */
const Shot22: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(22, 0);
  return (
    <Navy>
      <PostMortem
        y={330}
        w={1300}
        size={36}
        fields={[
          { label: "PROJECT", value: "Boeing 737 MAX" },
          { label: "REQUIREMENT", value: "Same plane, same pilots, no simulator", p: ramp(f, 6, 40), color: colors.redBright },
        ]}
      />
      <Svg>
        {[360, 760, 1160, 1560].map((x, i) => (
          <g key={x} opacity={ramp(f, b + i * 6, b + 12 + i * 6)}>
            <Arrow a={[960, 480]} b={[x, 700]} p={ramp(f, b + i * 6, b + 16 + i * 6)} color={colors.gold} />
            <rect x={x - 150} y={720} width={300} height={140} rx={10} fill="none" stroke={INKC} strokeWidth={4} strokeDasharray="12 10" />
            <text x={x} y={805} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={60} fill={INKC} opacity={0.5}>
              ?
            </text>
          </g>
        ))}
      </Svg>
      <TagAt a={b + 10} text="IT SHAPED EVERYTHING ELSE" x={960} y={50} anchor="center" />
    </Navy>
  );
};

/** Shots for this chapter group, by storyboard number. */
export const CHA: Record<number, React.FC> = {
  1: Shot1,
  2: Shot2,
  3: Shot3,
  4: Shot4,
  5: Shot5,
  6: Shot6,
  7: Shot7,
  8: Shot8,
  9: Shot9,
  10: Shot10,
  11: Shot11,
  12: Shot12,
  13: Shot13,
  14: Shot14,
  15: Shot15,
  16: Shot16,
  17: Shot17,
  18: Shot18,
  19: Shot19,
  20: Shot20,
  21: Shot21,
  22: Shot22,
};

export { C, mono, toScreen, MAXPTS };
