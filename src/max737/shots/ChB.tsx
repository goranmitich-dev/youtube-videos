import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { toScreen } from "../../gimli/three/World";
import { MAXPTS } from "../three/Max737";
import { CameraSpec, camAt, fanAt, ON_GROUND, PlaneAt, World } from "../three/scenes";
import { colors } from "../theme";
import { at, beatAt, ramp, shotLen, Typewriter } from "./common";
import { DateType, TagAt } from "./ChA";
import { Arrow, Box, Chip, FadeIn, GRAY, INKC, Layer, Line, mono, Navy, OUTC, PlaneSide, serif, Svg, TrimGauge, VaneDial, VaneIcon, Zoom } from "./kit";

/*
 * Chapter group B: shots 23–36 ("Bigger engines, same short legs").
 */

type V3 = [number, number, number];
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];

/** Side view on the ground, low camera, looking at the left engine (the plane faces +x; the camera is on +z). */
const GROUND_CAM = (f: number, L: number): CameraSpec => camAt({ position: [-0.5, 1.8, 58], target: [-0.5, 3.2, 0], fov: 36 }, { position: [0.5, 1.5, 52], target: [0.5, 2.8, 0], fov: 35 }, L, f);
const P0: V3 = [0, ON_GROUND, 0];

/** A dimension line between two screen points with a label. */
const Dim: React.FC<{ a: [number, number]; b: [number, number]; text: string; color: string; p: number }> = ({ a, b, text, color, p }) => (
  <g opacity={p}>
    <line x1={a[0] - 40} y1={a[1]} x2={a[0] + 40} y2={a[1]} stroke={color} strokeWidth={4} />
    <line x1={b[0] - 40} y1={b[1]} x2={b[0] + 40} y2={b[1]} stroke={color} strokeWidth={4} />
    <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={color} strokeWidth={5} />
    <text x={a[0] + 60} y={(a[1] + b[1]) / 2 + 12} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={44} fill={color} stroke={OUTC} strokeWidth={8} paintOrder="stroke" letterSpacing={2}>
      {text}
    </text>
  </g>
);

/** 23: the old 737 on the ground, low side view; beat: the clearance dimension under the engine. */
const Shot23: React.FC = () => {
  const f = useCurrentFrame();
  const cam = GROUND_CAM(f, shotLen(23));
  const b = beatAt(23, 0);
  const top = toScreen(cam, add(P0, MAXPTS.engineBottomOld));
  const bot = toScreen(cam, add(P0, [1.7, -3.35, 4.9]));
  return (
    <FadeIn n={8}>
      <World mood="studio" ground="apron" camera={cam} frame={f}>
        <PlaneAt position={P0} oldEngines />
      </World>
      <Svg>
        <Dim a={[top[0], top[1] - 4]} b={[bot[0], bot[1]]} text="LOW" color={colors.gold} p={ramp(f, b, b + 10)} />
      </Svg>
      <TagAt a={4} text="THE PHYSICS" />
      <TagAt a={b} text="LOW TO THE GROUND" y={180} color={INKC} />
    </FadeIn>
  );
};

/** 24: 1960s jet at a ramp with airstairs and skinny engines (line drawing). */
const Shot24: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <PlaneSide x={900} y={580} s={1.05} old ground airstairs p={ramp(f, 0, 12)} color="#e8d9b0" fill="#2a2416" />
        <g opacity={ramp(f, at(24, "S32:jet") - 6, at(24, "S32:jet") + 6)}>
          <rect x={1520} y={600} width={160} height={130} fill="none" stroke="#e8d9b0" strokeWidth={4} strokeDasharray="10 8" />
          <text x={1600} y={680} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={26} fill="#e8d9b0">NO JET</text>
          <text x={1600} y={712} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={26} fill="#e8d9b0">BRIDGE</text>
        </g>
      </Svg>
      <DateType text="DESIGNED IN THE 1960s" from={4} />
      <TagAt a={at(24, "S32:skinny")} text="AIRSTAIRS, SKINNY ENGINES" y={180} color={INKC} />
    </Navy>
  );
};

/** 25: fan sizes compared; beat: the big engine under the old wing position hits the ground line (red). */
const Shot25: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(25, 0);
  const g = ramp(f, 4, 30);
  return (
    <Navy>
      <Layer o={1 - ramp(f, b - 8, b)}>
        <Svg>
          <circle cx={620} cy={520} r={150} fill="#16213f" stroke={INKC} strokeWidth={6} />
          <text x={620} y={760} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={36} fill={INKC} letterSpacing={3}>OLD</text>
          <circle cx={1260} cy={520} r={150 + 75 * g} fill="#16213f" stroke={colors.gold} strokeWidth={6} />
          <text x={1260} y={820} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={36} fill={colors.gold} letterSpacing={3}>NEW</text>
        </Svg>
      </Layer>
      <Layer o={ramp(f, b - 6, b + 4)}>
        <Svg>
          <PlaneSide x={960} y={540} s={1.25} bigLow ground engineColor={colors.redBright} />
          <circle cx={960 + 40 * 1.25} cy={540 + 160 * 1.25} r={70} fill="none" stroke={colors.redBright} strokeWidth={6} opacity={ramp(f, b + 6, b + 14)} />
        </Svg>
      </Layer>
      <TagAt a={at(25, "S33:bigger")} text="NEW ENGINES: MUCH WIDER" />
      <TagAt a={b} text="NO ROOM UNDER THE WING" y={180} red />
    </Navy>
  );
};

/** 26: the new nacelle slides forward and up; beat: the clearance dimension turns green. */
const Shot26: React.FC = () => {
  const f = useCurrentFrame();
  const cam = GROUND_CAM(f, shotLen(26));
  const b = beatAt(26, 0);
  const s = ramp(f, 8, 70);
  const ny = -2.75 + 0.9 * s - 1.08;
  const nx = 1.7 + 1.6 * s;
  const top = toScreen(cam, add(P0, [nx, Math.max(ny, -3.35), 4.9]));
  const bot = toScreen(cam, add(P0, [nx, -3.35, 4.9]));
  const ok = ramp(f, b, b + 8);
  return (
    <FadeIn n={6}>
      <World mood="studio" ground="apron" camera={cam} frame={f}>
        <PlaneAt position={P0} engineSlide={s} nacelleColor={s < 0.5 ? "#d9a29b" : undefined} />
      </World>
      <Svg>
        <Dim a={top} b={bot} text={ok > 0.5 ? "CLEARANCE OK" : ""} color={ok > 0.5 ? colors.ok : colors.redBright} p={ramp(f, 60, 70)} />
      </Svg>
      <TagAt a={at(26, "S35:forward")} text="MOVED FORWARD AND UP" />
      <TagAt a={b} text="CLEARANCE: FIXED" y={180} color={colors.ok} />
    </FadeIn>
  );
};

/** In-flight side view (the camera on +z, level with the plane). */
const FLY_CAM = (f: number, L: number, d = 48): CameraSpec => camAt({ position: [0, 1, d], target: [0, 0, 0], fov: 40 }, { position: [-2, 1.5, d - 3], target: [-0.5, 0, 0], fov: 40 }, L, f);

/** 27: the MAX in flight; a question mark over the tail. */
const Shot27: React.FC = () => {
  const f = useCurrentFrame();
  const cam = FLY_CAM(f, shotLen(27));
  const q = toScreen(cam, [-9, 8, 0]);
  return (
    <FadeIn n={6}>
      <World mood="studio" ground="none" camera={cam} frame={f}>
        <PlaneAt gear={0} fan={fanAt(f)} />
      </World>
      <Svg>
        <text x={q[0]} y={q[1]} textAnchor="middle" fontFamily="EB Garamond" fontWeight={700} fontSize={140} fill={colors.gold} stroke={OUTC} strokeWidth={6} paintOrder="stroke" opacity={ramp(f, 14, 26)}>
          ?
        </text>
      </Svg>
      <TagAt a={4} text="BUT THE HANDLING CHANGED" />
    </FadeIn>
  );
};

/** World point in the plane's frame after pitching by `pitch` (radians) about the origin. */
const pitched = (p: V3, pitch: number): V3 => [p[0] * Math.cos(pitch) - p[1] * Math.sin(pitch), p[0] * Math.sin(pitch) + p[1] * Math.cos(pitch), p[2]];

/** Lift arrows (screen) at a point. */
const LiftArrow: React.FC<{ at: [number, number]; len: number; color: string; p: number; w?: number }> = ({ at: a, len, color, p, w = 12 }) => (
  <g opacity={p}>
    <Arrow a={a} b={[a[0], a[1] - len * p]} color={color} w={w} head={30} />
  </g>
);

/** 28: flaps up, nose high (angle-of-attack arc); lift arrows appear on the nacelles. */
const Shot28: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(28);
  const cam = FLY_CAM(f, L, 52);
  const fl = 1 - ramp(f, at(28, "S38:flaps"), at(28, "S38:flaps") + 20);
  const pitch = 0.26 * ramp(f, at(28, "S38:nose") - 4, at(28, "S38:nose") + 24);
  const lift = ramp(f, at(28, "S38:lift") - 4, at(28, "S38:lift") + 12);
  const nac = toScreen(cam, pitched(MAXPTS.nacelleNew, pitch));
  const nose = toScreen(cam, pitched([19, 0, 0], pitch));
  const c = toScreen(cam, [0, 0, 0]);
  const arcR = 340;
  return (
    <FadeIn n={6}>
      <World mood="studio" ground="none" camera={cam} frame={f}>
        <PlaneAt gear={0} fan={fanAt(f)} flaps={fl} pitch={pitch} />
      </World>
      <Svg>
        <g opacity={ramp(f, at(28, "S38:nose"), at(28, "S38:nose") + 14)}>
          <line x1={c[0]} y1={c[1]} x2={c[0] + arcR + 120} y2={c[1]} stroke={INKC} strokeWidth={4} strokeDasharray="12 10" />
          <line x1={c[0]} y1={c[1]} x2={nose[0]} y2={nose[1]} stroke={INKC} strokeWidth={4} strokeDasharray="12 10" />
          <path d={`M ${c[0] + arcR} ${c[1]} A ${arcR} ${arcR} 0 0 0 ${c[0] + arcR * Math.cos(pitch)} ${c[1] - arcR * Math.sin(pitch)}`} fill="none" stroke={colors.gold} strokeWidth={7} />
          <text x={c[0] + arcR + 30} y={c[1] - 40} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={36} fill={colors.gold} stroke={OUTC} strokeWidth={6} paintOrder="stroke">ANGLE OF ATTACK</text>
        </g>
        <LiftArrow at={nac} len={150} color={colors.orange} p={lift} />
      </Svg>
      <TagAt a={at(28, "S38:flaps")} text="FLAPS UP · NOSE HIGH" />
      <TagAt a={at(28, "S38:hand")} text="HAND-FLOWN" y={180} color={INKC} />
    </FadeIn>
  );
};

/** 29: callout on the nacelle lift, ahead of the wing's center of lift; beat: the nose wants to keep coming up. */
const Shot29: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(29, 0);
  const pitch = 0.26 + 0.05 * ramp(f, b, shotLen(29));
  const cam: CameraSpec = { position: [0, 1, 46], target: [0, 0, 0], fov: 40 };
  const nac = toScreen(cam, pitched(MAXPTS.nacelleNew, pitch));
  const wing = toScreen(cam, pitched(MAXPTS.wingCenterOfLift, pitch));
  const nose = toScreen(cam, pitched([19, 2, 0], pitch));
  return (
    <AbsoluteFill>
      <World mood="studio" ground="none" camera={cam} frame={f}>
        <PlaneAt gear={0} fan={fanAt(f)} pitch={pitch} />
      </World>
      <Svg>
        <LiftArrow at={wing} len={260} color={INKC} p={1} w={14} />
        <LiftArrow at={nac} len={160} color={colors.orange} p={1} />
        <text x={wing[0] - 20} y={wing[1] - 280} textAnchor="end" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={36} fill={INKC} stroke={OUTC} strokeWidth={6} paintOrder="stroke">WING LIFT</text>
        <text x={nac[0] + 20} y={nac[1] - 175} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={36} fill={colors.orange} stroke={OUTC} strokeWidth={6} paintOrder="stroke">ENGINE HOUSINGS</text>
        <g opacity={ramp(f, b, b + 12)}>
          <path d={`M ${nose[0] - 60} ${nose[1] + 120} A 150 150 0 0 0 ${nose[0] + 40} ${nose[1] - 60}`} fill="none" stroke={colors.redBright} strokeWidth={12} />
          <Arrow a={[nose[0] + 20, nose[1] - 20]} b={[nose[0] + 40, nose[1] - 70]} color={colors.redBright} w={12} head={36} />
        </g>
      </Svg>
      <TagAt a={4} text="LIFT AHEAD OF THE WING" />
      <TagAt a={b} text="THE NOSE KEEPS COMING UP" y={180} red />
    </AbsoluteFill>
  );
};

/** Column force vs pull: the required line, the MAX curve (lighter at the top), and the fixed curve. */
const ForceChart: React.FC<{ req: number; max: number; fixed?: number; p?: number }> = ({ req, max, fixed = 0, p = 1 }) => {
  const x0 = 460;
  const y0 = 820;
  const W = 1000;
  const H = 520;
  const X = (u: number) => x0 + u * W;
  const Y = (v: number) => y0 - v * H;
  const n = 60;
  const reqPts = Array.from({ length: n + 1 }, (_, i) => i / n).filter((u) => u <= req);
  const maxCurve = (u: number) => (u < 0.62 ? u * 0.9 : 0.558 + (u - 0.62) * 0.3 - Math.pow(Math.max(0, u - 0.75), 2) * 2.2);
  const maxPts = Array.from({ length: n + 1 }, (_, i) => i / n).filter((u) => u <= max);
  const fixPts = Array.from({ length: n + 1 }, (_, i) => i / n).filter((u) => u <= fixed);
  const blend = (u: number) => maxCurve(u) + (u * 0.9 - maxCurve(u)) * Math.min(1, fixed * 1.5);
  return (
    <g opacity={p}>
      <line x1={x0} y1={y0} x2={x0 + W + 30} y2={y0} stroke={INKC} strokeWidth={5} />
      <line x1={x0} y1={y0} x2={x0} y2={y0 - H - 30} stroke={INKC} strokeWidth={5} />
      <text x={x0 + W / 2} y={y0 + 60} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={INKC} letterSpacing={3}>HOW HIGH THE NOSE (ANGLE OF ATTACK) →</text>
      <text x={x0 - 30} y={y0 - H / 2} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={INKC} letterSpacing={3} transform={`rotate(-90 ${x0 - 30} ${y0 - H / 2})`}>PULL NEEDED →</text>
      <polyline points={reqPts.map((u) => `${X(u)},${Y(u * 0.9)}`).join(" ")} fill="none" stroke={colors.ok} strokeWidth={8} strokeDasharray="18 10" />
      {reqPts.length > 50 ? <text x={X(1) - 10} y={Y(0.9) - 24} textAnchor="end" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={colors.ok}>RULE: STEADILY HEAVIER</text> : null}
      <polyline points={maxPts.map((u) => `${X(u)},${Y(maxCurve(u))}`).join(" ")} fill="none" stroke={colors.redBright} strokeWidth={8} />
      {maxPts.length > 50 ? <text x={X(1) + 10} y={Y(maxCurve(1)) + 10} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill="#ff8a7a">MAX</text> : null}
      {fixed > 0 ? <polyline points={fixPts.map((u) => `${X(u)},${Y(blend(u))}`).join(" ")} fill="none" stroke={colors.gold} strokeWidth={9} /> : null}
      {fixed > 0.9 ? <text x={X(1) + 10} y={Y(0.9) + 50} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={colors.gold}>MAX + MCAS</text> : null}
    </g>
  );
};

/** 30: the rule (pull more, feel more); beat: the MAX curve flattens and dips at the top. */
const Shot30: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(30, 0);
  return (
    <Navy>
      <Svg>
        <ForceChart req={ramp(f, at(30, "S41:steadily") - 20, at(30, "S41:steadily") + 20)} max={ramp(f, b, b + 50)} p={ramp(f, 0, 10)} />
      </Svg>
      <TagAt a={at(30, "S41:rules")} text="THE RULE: PULL MORE, FEEL MORE" />
      <TagAt a={b} text="THE MAX, IN THAT CORNER: LIGHTER" y={180} red />
    </Navy>
  );
};

/** A fix card. */
const FixCard: React.FC<{ x: number; title: string; sub: string; cost: string; p: number; check?: number; cross?: number; children: React.ReactNode }> = ({ x, title, sub, cost, p, check = 0, cross = 0, children }) => (
  <g opacity={p} transform={`translate(${x} 540)`}>
    <rect x={-330} y={-300} width={660} height={580} rx={14} fill={colors.parchment} stroke="#b8ab84" strokeWidth={3} />
    <text x={0} y={-230} textAnchor="middle" fontFamily="EB Garamond" fontWeight={700} fontSize={56} fill={colors.ink}>{title}</text>
    <text x={0} y={-180} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} fill="#5a4a30" letterSpacing={2}>{sub}</text>
    {children}
    <text x={0} y={240} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={64} fill={colors.redBright}>{cost}</text>
    <g opacity={check}>
      <circle cx={280} cy={-260} r={64} fill={colors.ok} stroke={OUTC} strokeWidth={5} />
      <path d="M 248 -262 L 272 -236 L 314 -290" stroke={OUTC} strokeWidth={14} fill="none" strokeLinecap="round" />
    </g>
    <line x1={-330} y1={280} x2={330} y2={-300} stroke={GRAY} strokeWidth={10} opacity={cross} />
  </g>
);

/** 31: fix A (change the airframe: $$$, years) vs fix B (software: $); B gets the check. */
const Shot31: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(31, 0);
  return (
    <Navy>
      <Svg>
        <FixCard x={560} title="FIX A" sub="CHANGE THE AIRFRAME" cost="$$$ · YEARS" p={ramp(f, 0, 12)} cross={ramp(f, b + 30, b + 40) * 0.6}>
          <PlaneSide x={0} y={10} s={0.5} color={colors.ink} fill="#c9bd99" />
        </FixCard>
        <FixCard x={1360} title="FIX B" sub="SOFTWARE" cost="$" p={ramp(f, b, b + 12)} check={ramp(f, b + 24, b + 32)}>
          <Chip x={0} y={20} s={1.2} color={colors.ink} />
        </FixCard>
      </Svg>
    </Navy>
  );
};

/** 32: the long name types on; beat: it collapses into MCAS. */
const Shot32: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(32, 0);
  const words = ["Maneuvering", "Characteristics", "Augmentation", "System"];
  const c = ramp(f, b - 4, b + 10);
  return (
    <Navy>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 120 }}>
        <div style={{ opacity: 1 - c, display: "flex", flexDirection: "column", alignItems: "flex-start" }}>
          {words.map((w, i) => (
            <div key={w} style={{ ...serif, fontSize: 96, color: INKC, lineHeight: 1.1 }}>
              <span style={{ color: colors.gold }}>{w[0]}</span>
              <Typewriter text={w.slice(1)} from={at(32, "S45:maneuvering") + i * 14} perChar={1.2} style={{ display: "inline-block", fontFamily: "EB Garamond", fontWeight: 700, fontSize: 96 }} />
            </div>
          ))}
        </div>
      </AbsoluteFill>
      <Line text="MCAS" p={c} size={220} color={colors.gold} font="mono" y={480} />
    </Navy>
  );
};

/** 33: nose high; the stabilizer turns leading-edge up (nose-down trim); the nose eases down; trim gauge inset. */
const Shot33: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(33);
  const cam = camAt({ position: [-4, 2, 50], target: [-3, 0, 0], fov: 40 }, { position: [-7, 2, 46], target: [-5, 0.5, 0], fov: 40 }, L, f);
  const m = at(33, "S47:moved");
  const trim = ramp(f, m, m + 30);
  const pitch = 0.28 - 0.14 * ramp(f, m + 16, m + 70);
  return (
    <FadeIn n={6}>
      <World mood="studio" ground="none" camera={cam} frame={f}>
        <PlaneAt gear={0} fan={fanAt(f)} pitch={pitch} stabDeg={6 * trim} stabColor={trim > 0.05 ? colors.mcas : undefined} />
      </World>
      <Svg>
        <TrimGauge x={1580} y={640} s={0.75} nd={0.5 * trim} p={ramp(f, m - 10, m)} />
      </Svg>
      <TagAt a={m} text="MCAS MOVES THE TAIL" />
      <TagAt a={at(33, "S47:pushed")} text="→ NOSE DOWN" y={180} color={colors.mcas} />
    </FadeIn>
  );
};

/** 34: the column-force chart: with MCAS the MAX curve matches the rule. */
const Shot34: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <ForceChart req={1} max={1} fixed={ramp(f, 4, 50)} />
      </Svg>
      <TagAt a={at(34, "S48:normal")} text="FEELS LIKE A NORMAL 737" />
    </Navy>
  );
};

/** 35: the camera pushes in to the nose; two small vanes; beat: vane close-up with its readout. */
const Shot35: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(35, 0);
  const cam = camAt({ position: [6, 2, 34], target: [10, 0, 0], fov: 40 }, { position: [15.6, 0.6, 8], target: [16.4, 0.15, 0], fov: 34 }, b, f);
  return (
    <AbsoluteFill>
      <World mood="studio" ground="none" camera={cam} frame={f}>
        <PlaneAt gear={0} vaneLeft={colors.gold} vaneRight={colors.gold} />
      </World>
      <Layer o={ramp(f, b - 6, b + 4)}>
        <Navy>
          <Svg>
            <VaneIcon x={520} y={540} s={1.6} deg={12} color={colors.gold} />
            <VaneDial x={1040} y={720} r={360} deg={4 + 4 * Math.sin(f / 14)} />
          </Svg>
        </Navy>
      </Layer>
      <TagAt a={4} text="HOW DID IT KNOW?" />
      <TagAt a={b} text="ANGLE-OF-ATTACK VANE" y={180} color={INKC} />
    </AbsoluteFill>
  );
};

/** 36: top view of the nose: two vanes; beat: a wire from the left vane only to the MCAS box. */
const Shot36: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(36, 0);
  const w = ramp(f, b, b + 20);
  return (
    <Navy>
      <Svg>
        <path d="M 180 380 L 1300 380 C 1560 380 1700 460 1760 540 C 1700 620 1560 700 1300 700 L 180 700" fill="#16213f" stroke={INKC} strokeWidth={6} />
        <VaneIcon x={1500} y={372} s={0.6} deg={-90} color={colors.gold} />
        <g transform="translate(1500 708) scale(1 -1)">
          <VaneIcon x={0} y={0} s={0.6} deg={-90} color={w > 0.1 ? GRAY : colors.gold} />
        </g>
        <text x={1500} y={300} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={32} fill={colors.gold} opacity={ramp(f, 6, 16)}>LEFT VANE</text>
        <text x={1500} y={810} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={32} fill={w > 0.1 ? GRAY : colors.gold} opacity={ramp(f, 12, 22)}>RIGHT VANE</text>
        <Box x={600} y={540} w={300} h={130} text="MCAS" color={colors.gold} p={ramp(f, b - 10, b)} size={54} />
        <path d="M 1500 400 L 1500 470 L 760 470 L 760 520 L 750 520" fill="none" stroke={colors.gold} strokeWidth={8} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - w} />
      </Svg>
      <TagAt a={4} text="TWO VANES" />
      <TagAt a={b} text="MCAS READ ONLY ONE" y={180} red />
    </Navy>
  );
};

export const CHB: Record<number, React.FC> = {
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
  36: Shot36,
};

export { interpolate, mono, Zoom };
