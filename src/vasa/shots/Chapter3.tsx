import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { cueFrame, shotByNumber } from "../data";
import { ChoppyWater, GunportWall, SILL, WardrobeOnSkateboard } from "../three/Closeups";
import { DECKS, HullSection, SECTION } from "../three/Section";
import { CameraSpec, Scene3D, toScreen, Water } from "../three/World";
import { colors, fonts } from "../theme";
import { DataBox, GridBackground, Label, ParchmentCard, useEnter } from "../ui";
import { ChapterCard } from "./Chapter1_3D";
import { Stamp } from "./Chapter2";

const local = (n: number, cue: string) => cueFrame(cue) - shotByNumber(n).from;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ramp = (f: number, a: number, b: number, e = Easing.inOut(Easing.cubic)) =>
  interpolate(f, [a, b], [0, 1], { ...clamp, easing: e });
type V3 = [number, number, number];
const STUDIO_SKY = "radial-gradient(ellipse at 50% 40%, #1c2a4f 0%, #0b1329 70%)";
const DEG = Math.PI / 180;
const BLUE = "#4a90d9";
const GREEN = "#3fa34d";

/* ---------- The physics diagram (shots 36–42) ---------- */

export const PHYS_CAM: CameraSpec = { position: [0, 0.7, 11.6], target: [0, 0.55, 0], fov: 38 };
export const FRONT = 0.78; // just in front of the section's face
/** G stays low in a normal ship; Vasa-style top weight lifts it. */
export const G_LOW = 0.1;

export type Phys = { heel: number; sink?: number; gY: number };

const gWorld = ({ heel, sink = 0, gY }: Phys): V3 => [-gY * Math.sin(heel), gY * Math.cos(heel) - sink, FRONT];
/** The center of buoyancy slides toward the low (−x) side as she heels. */
const bWorld = ({ heel, sink = 0 }: Phys): V3 => [-1.8 * Math.sin(heel), -0.65 - sink * 0.5, FRONT];
/** Positive: the couple rolls her back upright. */
const rightingArm = (p: Phys) => gWorld(p)[0] - bWorld(p)[0];

const Arrow: React.FC<{ x: number; y: number; dy: number; color: string; width?: number }> = ({ x, y, dy, color, width = 9 }) => {
  if (Math.abs(dy) < 2) return null;
  const dir = Math.sign(dy);
  const head = Math.min(26, Math.abs(dy));
  return (
    <g>
      <line x1={x} y1={y} x2={x} y2={y + dy - dir * head * 0.8} stroke={color} strokeWidth={width} strokeLinecap="round" />
      <path d={`M ${x - 17} ${y + dy - dir * head} L ${x + 17} ${y + dy - dir * head} L ${x} ${y + dy} Z`} fill={color} />
    </g>
  );
};

const Dot: React.FC<{ x: number; y: number; color: string; letter: string; p: number }> = ({ x, y, color, letter, p }) =>
  p <= 0 ? null : (
    <g opacity={Math.min(1, p * 2)}>
      <circle cx={x} cy={y} r={20 * p} fill={color} stroke={colors.white} strokeWidth={4} />
      <text x={x - 34} y={y + 12} textAnchor="end" fontFamily={fonts.mono} fontWeight={600} fontSize={40} fill={colors.white}>
        {letter}
      </text>
    </g>
  );

/** G and B with their force arrows, and optionally the arm between their lines of action. */
export const PhysicsOverlay: React.FC<{
  phys: Phys;
  g?: number;
  b?: number;
  gArrow?: number;
  bArrow?: number;
  arm?: number;
}> = ({ phys, g = 1, b = 1, gArrow = 1, bArrow = 1, arm = 0 }) => {
  const gs = toScreen(PHYS_CAM, gWorld(phys));
  const bs = toScreen(PHYS_CAM, bWorld(phys));
  const ra = rightingArm(phys);
  const armColor = ra > 0.02 ? GREEN : ra < -0.02 ? colors.redBright : colors.orange;
  const armY = Math.max(gs[1], bs[1]) + 110;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      {arm > 0 ? (
        <g opacity={arm}>
          {[gs, bs].map(([x, y], i) => (
            <line key={i} x1={x} y1={y} x2={x} y2={armY + 20} stroke={colors.white} strokeWidth={2.5} strokeDasharray="10 8" opacity={0.8} />
          ))}
          <line x1={gs[0]} y1={armY} x2={bs[0]} y2={armY} stroke={armColor} strokeWidth={7} />
        </g>
      ) : null}
      <Arrow x={gs[0]} y={gs[1]} dy={150 * gArrow * g} color={colors.redBright} />
      <Arrow x={bs[0]} y={bs[1]} dy={-150 * bArrow * b} color={BLUE} />
      <Dot x={gs[0]} y={gs[1]} color={colors.redBright} letter="G" p={g} />
      <Dot x={bs[0]} y={bs[1]} color={BLUE} letter="B" p={b} />
    </svg>
  );
};

export const ArmLabel: React.FC<{ phys: Phys; from: number; text: string; color: string }> = ({ phys, from, text, color }) => {
  const p = useEnter(from, 200, 14);
  const gs = toScreen(PHYS_CAM, gWorld(phys));
  const bs = toScreen(PHYS_CAM, bWorld(phys));
  const y = Math.max(gs[1], bs[1]) + 110;
  return (
    <div
      style={{
        position: "absolute",
        left: (gs[0] + bs[0]) / 2,
        top: y + 22,
        translate: "-50% 0",
        fontFamily: fonts.mono,
        fontWeight: 600,
        fontSize: 32,
        letterSpacing: 2,
        color,
        opacity: p,
        whiteSpace: "nowrap",
        textShadow: "0 2px 6px rgba(0,0,0,0.8)",
      }}
    >
      {text}
    </div>
  );
};

const PhysicsScene: React.FC<{ phys: Phys; topWeight?: number; children?: React.ReactNode }> = ({ phys, topWeight = 0, children }) => (
  <AbsoluteFill>
    <Scene3D camera={PHYS_CAM} sky={STUDIO_SKY} fog="#0b1329" studio>
      <HullSection gunDecks={1} heel={phys.heel} sink={phys.sink} topWeight={topWeight} />
    </Scene3D>
    {children}
  </AbsoluteFill>
);

/** Curved arrow over the hull: dir +1 = clockwise on screen (rolling back upright), −1 = rolling further over. */
const RollArrow: React.FC<{ p: number; dir: 1 | -1; color: string }> = ({ p, dir, color }) => {
  if (p <= 0) return null;
  const c = toScreen(PHYS_CAM, [0, 0.2, FRONT]);
  const r = 400;
  const [a0, a1] = dir === 1 ? [-118, -62] : [-62, -118];
  const pt = (a: number) => [c[0] + r * Math.cos(a * DEG), c[1] + r * Math.sin(a * DEG)];
  const s0 = pt(a0);
  const e = pt(a1);
  const ae = a1 * DEG;
  const tx = -Math.sin(ae) * dir;
  const ty = Math.cos(ae) * dir;
  const nx = Math.cos(ae);
  const ny = Math.sin(ae);
  const tip = [e[0] + tx * 30, e[1] + ty * 30];
  return (
    <svg width={1920} height={1080} style={{ position: "absolute" }} opacity={p}>
      <path d={`M ${s0[0]} ${s0[1]} A ${r} ${r} 0 0 ${dir === 1 ? 1 : 0} ${e[0]} ${e[1]}`} fill="none" stroke={color} strokeWidth={9} />
      <path d={`M ${tip[0]} ${tip[1]} L ${e[0] + nx * 22} ${e[1] + ny * 22} L ${e[0] - nx * 22} ${e[1] - ny * 22} Z`} fill={color} />
    </svg>
  );
};

/** Shot 36: chapter card, then the plain section floating upright: why does a ship stay upright? */
export const Shot36: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const phys: Phys = { heel: 0.012 * Math.sin(t * 1.4), gY: G_LOW };
  const pointsAt = local(36, "S51:points");
  return (
    <AbsoluteFill>
      <PhysicsScene phys={phys} />
      <AbsoluteFill style={{ alignItems: "center", top: 90 }}>
        <div style={{ height: "fit-content", opacity: 1 - ramp(f, pointsAt - 6, pointsAt + 4) }}>
          <ParchmentCard from={42} style={{ fontSize: 54, fontWeight: 700, letterSpacing: 3, padding: "14px 40px" }}>
            WHY DOES A SHIP STAY UPRIGHT?
          </ParchmentCard>
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ alignItems: "center", top: 90 }}>
        <div style={{ height: "fit-content" }}>
          <ParchmentCard from={pointsAt} style={{ fontSize: 54, fontWeight: 700, letterSpacing: 3, padding: "14px 40px" }}>
            TWO POINTS MATTER
          </ParchmentCard>
        </div>
      </AbsoluteFill>
      <ChapterCard number={3} title="THE PHYSICS" outAt={34} />
    </AbsoluteFill>
  );
};

/** Shot 37: the center of gravity, G, with its weight arrow. */
export const Shot37: React.FC = () => {
  const f = useCurrentFrame();
  const phys: Phys = { heel: 0.012 * Math.sin((f + 98) / 30 * 1.4), gY: G_LOW };
  const gs = toScreen(PHYS_CAM, gWorld(phys));
  const at = local(37, "S52:gravity") - 10;
  return (
    <PhysicsScene phys={phys}>
      <PhysicsOverlay phys={phys} g={ramp(f, 2, 14, Easing.out(Easing.back(2)))} gArrow={ramp(f, 12, 30)} b={0} />
      <Label text="CENTER OF GRAVITY (G)" sub="where all the weight acts" x={gs[0] + 520} y={gs[1] - 230} pinX={gs[0] + 22} pinY={gs[1] - 14} from={at} fontSize={40} />
    </PhysicsScene>
  );
};

/** Shot 38: the center of buoyancy, B, with the water's push. */
export const Shot38: React.FC = () => {
  const f = useCurrentFrame();
  const phys: Phys = { heel: 0.012 * Math.sin((f + 176) / 30 * 1.4), gY: G_LOW };
  const bs = toScreen(PHYS_CAM, bWorld(phys));
  const at = local(38, "S53:buoyancy") - 10;
  return (
    <PhysicsScene phys={phys}>
      <PhysicsOverlay phys={phys} b={ramp(f, at - 6, at + 6, Easing.out(Easing.back(2)))} bArrow={ramp(f, at + 4, at + 22)} />
      <Label text="CENTER OF BUOYANCY (B)" sub="where the water pushes up" x={bs[0] + 560} y={bs[1] - 40} pinX={bs[0] + 22} pinY={bs[1]} from={at} fontSize={40} />
    </PhysicsScene>
  );
};

/** Shot 39: she heels 15°, B slides to the low side, the couple rolls her back. */
export const Shot39: React.FC = () => {
  const f = useCurrentFrame();
  const leans = local(39, "S54:leans");
  const shifts = local(39, "S54:shifts");
  const back = local(39, "S54:rolls");
  const lean = ramp(f, leans - 14, leans + 14);
  // Roll back with a small overshoot
  const r = interpolate(f, [back - 2, back + 34], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.4)) });
  const heel = 15 * DEG * lean * (1 - r);
  const phys: Phys = { heel, gY: G_LOW };
  const arm = ramp(f, shifts + 6, shifts + 20) * (1 - ramp(f, back + 10, back + 24));
  return (
    <PhysicsScene phys={phys}>
      <PhysicsOverlay phys={phys} arm={arm} />
      {arm > 0 ? <ArmLabel phys={phys} from={shifts + 14} text="RIGHTING ARM" color={GREEN} /> : null}
      <RollArrow p={ramp(f, back - 8, back + 2) * (1 - ramp(f, back + 30, back + 40))} dir={1} color={GREEN} />
      <DataBox from={leans} rows={[{ label: "HEEL", value: `${Math.round(heel / DEG)}°` }]} />
    </PhysicsScene>
  );
};

/** Shot 40: back upright; stable as long as the weight sits low. */
export const Shot40: React.FC = () => {
  const f = useCurrentFrame();
  const phys: Phys = { heel: -1.2 * DEG * Math.exp(-f / 25) * Math.sin(f / 6), gY: G_LOW };
  const gs = toScreen(PHYS_CAM, gWorld(phys));
  const lowAt = local(40, "S55:low");
  return (
    <PhysicsScene phys={phys}>
      <PhysicsOverlay phys={phys} />
      <svg width={1920} height={1080} style={{ position: "absolute" }} opacity={ramp(f, lowAt - 8, lowAt + 4)}>
        <rect x={gs[0] - 60} y={gs[1] - 60} width={120} height={120} rx={60} fill="none" stroke={GREEN} strokeWidth={6} strokeDasharray="14 10" />
        <text x={gs[0] + 80} y={gs[1] - 30} fontFamily={fonts.mono} fontWeight={600} fontSize={34} fill={GREEN}>
          WEIGHT LOW
        </text>
      </svg>
      <DataBox from={local(40, "S55:stable") - 4} rows={[{ label: "STATUS", value: "STABLE ✓", color: GREEN }]} />
    </PhysicsScene>
  );
};

/** G climbs with the stacked weight (blocks land one by one). */
const gForWeight = (w: number) => interpolate(w, [0, 0.66, 1], [G_LOW, 1.65, 2.6]);

/** Shot 41: weight stacks up high, G climbs, the righting arm shrinks. */
export const Shot41: React.FC = () => {
  const f = useCurrentFrame();
  const highAt = local(41, "S56:high");
  const weight = interpolate(f, [highAt - 16, highAt + 40], [0, 0.66], clamp);
  const heel = 10 * DEG * ramp(f, 0, 24);
  const phys: Phys = { heel, gY: gForWeight(weight) };
  const ra = rightingArm(phys);
  const weakAt = local(41, "S56:weaker");
  return (
    <PhysicsScene phys={phys} topWeight={weight}>
      <PhysicsOverlay phys={phys} arm={ramp(f, 16, 30)} />
      <ArmLabel phys={phys} from={20} text={ra > 0.06 ? "RIGHTING ARM" : "ARM: ALMOST GONE"} color={ra > 0.06 ? GREEN : colors.orange} />
      <AbsoluteFill style={{ alignItems: "center", top: 90 }}>
        <div style={{ height: "fit-content" }}>
          <ParchmentCard from={highAt} style={{ fontSize: 50, fontWeight: 700, letterSpacing: 3, padding: "12px 36px" }}>
            WEIGHT UP HIGH
          </ParchmentCard>
        </div>
      </AbsoluteFill>
      <DataBox
        from={weakAt - 8}
        rows={[{ label: "SELF-RIGHTING", value: ra > 0.06 ? "WEAKER" : "≈ 0", color: colors.orange }]}
      />
    </PhysicsScene>
  );
};

/** Shot 42: pile on enough and the arrows push her over; she keeps rolling. */
export const Shot42: React.FC = () => {
  const f = useCurrentFrame();
  const weight = interpolate(f, [0, 22], [0.66, 1], clamp);
  const leans = local(42, "S57:leans");
  // From 10°, slowly at first, then she goes
  const over = interpolate(f, [leans - 20, 122], [0, 1], { ...clamp, easing: Easing.in(Easing.quad) });
  const heel = (10 + 32 * over) * DEG;
  const phys: Phys = { heel, gY: gForWeight(weight) };
  const nothingAt = local(42, "S57:nothing");
  return (
    <PhysicsScene phys={phys} topWeight={weight}>
      <PhysicsOverlay phys={phys} arm={1} />
      <ArmLabel phys={phys} from={leans} text="OVERTURNING" color={colors.redBright} />
      <RollArrow p={ramp(f, nothingAt - 6, nothingAt + 6)} dir={-1} color={colors.redBright} />
      <DataBox
        from={nothingAt - 4}
        rows={[
          { label: "HEEL", value: `${Math.round(heel / DEG)}°`, color: colors.redBright },
          { label: "STATUS", value: "UNSTABLE ✗", color: colors.redBright },
        ]}
      />
    </PhysicsScene>
  );
};

/* ---------- Vasa's own section (shots 43–46) ---------- */

const vasaCam = (f: number, dur: number): CameraSpec => {
  const p = ramp(f, 0, dur);
  return { position: [1.6 - 0.6 * p, 1.9, 11.8 - 0.4 * p], target: [0, 1.25, -0.8], fov: 40 };
};

/** Shot 43: two gun decks, a towering carved stern, and a hull too narrow for it all. */
export const Shot43: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(43);
  const cam = vasaCam(f, shot.durationInFrames);
  const gunsAt = local(43, "S58:guns");
  const sternAt = local(43, "S58:towering");
  const narrowAt = shot.beats[0].at;
  const upper = 1 - ramp(f, gunsAt - 10, gunsAt + 10, Easing.out(Easing.bounce));
  const stern = ramp(f, sternAt - 8, sternAt + 26, Easing.out(Easing.cubic));
  const half = SECTION.half(DECKS.lower + 0.3);
  const yDim = SECTION.keel - 0.45;
  const pl = toScreen(cam, [-half, yDim, FRONT]);
  const pr = toScreen(cam, [half, yDim, FRONT]);
  const dim = ramp(f, narrowAt - 4, narrowAt + 18);
  const pg = toScreen(cam, [SECTION.half(DECKS.upper) - 0.2, DECKS.upper + 0.2, FRONT]);
  const ps = toScreen(cam, [-0.9, SECTION.rail + 1.9, -1.05]);
  const narrow = toScreen(cam, [0, yDim, FRONT]);
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky={STUDIO_SKY} fog="#0b1329" studio>
        <HullSection gunDecks={2} upperDrop={upper} stern={stern} />
      </Scene3D>
      <Label text="HEAVY GUNS · 2 DECKS" x={pg[0] + 420} y={pg[1] - 60} pinX={pg[0]} pinY={pg[1]} from={gunsAt} fontSize={38} />
      <Label text="TOWERING STERN" sub="covered in carved oak" x={ps[0] - 380} y={ps[1] + 40} pinX={ps[0]} pinY={ps[1]} from={sternAt + 10} fontSize={38} />
      <svg width={1920} height={1080} style={{ position: "absolute" }} opacity={dim}>
        {[pl, pr].map(([x, y], i) => (
          <line key={i} x1={x} y1={y - 26} x2={x} y2={y + 26} stroke={colors.orange} strokeWidth={4} />
        ))}
        <line x1={narrow[0] - (narrow[0] - pl[0]) * dim} y1={pl[1]} x2={narrow[0] + (pr[0] - narrow[0]) * dim} y2={pr[1]} stroke={colors.orange} strokeWidth={5} />
      </svg>
      <div
        style={{
          position: "absolute",
          left: narrow[0],
          top: narrow[1] + 20,
          translate: "-50% 0",
          opacity: ramp(f, narrowAt + 6, narrowAt + 18),
          fontFamily: fonts.mono,
          fontWeight: 600,
          fontSize: 34,
          color: colors.orange,
          whiteSpace: "nowrap",
          textShadow: "0 2px 6px rgba(0,0,0,0.8)",
        }}
      >
        BEAM 38 ft (11.7 m) · TOO NARROW
      </div>
    </AbsoluteFill>
  );
};

const BALLAST_CAM: CameraSpec = { position: [0.9, 0.9, 8.4], target: [0, 0.15, 0], fov: 40 };

/** Shot 44: the hold fills with stone ballast: about 120 tons. Not enough. */
export const Shot44: React.FC = () => {
  const f = useCurrentFrame();
  const beat = shotByNumber(44).beats[0].at;
  const fill = ramp(f, 8, local(44, "S59:tons") + 10, Easing.linear);
  const ps = toScreen(BALLAST_CAM, [0.5, DECKS.hold + 0.25, FRONT]);
  return (
    <AbsoluteFill>
      <Scene3D camera={BALLAST_CAM} sky={STUDIO_SKY} fog="#0b1329" studio>
        <HullSection gunDecks={2} ballastFill={fill} />
      </Scene3D>
      <Label text="BALLAST ≈ 120 TONS" sub="stone, in the bottom of the hold" x={ps[0] + 560} y={ps[1] - 120} pinX={ps[0]} pinY={ps[1]} from={local(44, "S59:120") - 4} fontSize={42} />
      <div style={{ position: "absolute", left: ps[0] - 160, top: ps[1] - 330, translate: "-50% -50%" }}>
        <Stamp text="NOT ENOUGH" from={beat} size={64} rotate={-6} />
      </div>
    </AbsoluteFill>
  );
};

/** Shot 45: the obvious fix: more ballast; she sits deeper and the water creeps up. */
export const Shot45: React.FC = () => {
  const f = useCurrentFrame();
  const fixAt = local(45, "S61");
  const deeperAt = local(45, "S62:deeper");
  const more = ramp(f, fixAt + 20, deeperAt + 6, Easing.linear);
  const sink = 0.08 * ramp(f, fixAt + 40, deeperAt + 20);
  const wl = toScreen(BALLAST_CAM, [SECTION.half(0) + 0.5, 0, FRONT]);
  return (
    <AbsoluteFill>
      <Scene3D camera={BALLAST_CAM} sky={STUDIO_SKY} fog="#0b1329" studio>
        <HullSection gunDecks={2} moreBallast={more} sink={sink} />
      </Scene3D>
      <AbsoluteFill style={{ alignItems: "center", top: 90 }}>
        <div style={{ height: "fit-content" }}>
          <ParchmentCard from={fixAt + 6} style={{ fontSize: 50, fontWeight: 700, letterSpacing: 3, padding: "12px 36px" }}>
            FIX: MORE BALLAST?
          </ParchmentCard>
        </div>
      </AbsoluteFill>
      <div
        style={{
          position: "absolute",
          left: wl[0] + 20,
          top: wl[1] - 60,
          opacity: ramp(f, deeperAt - 6, deeperAt + 8),
          fontFamily: fonts.mono,
          fontWeight: 600,
          fontSize: 34,
          color: colors.white,
          textShadow: "0 2px 6px rgba(0,0,0,0.8)",
        }}
      >
        ▼ SITS DEEPER
      </div>
    </AbsoluteFill>
  );
};

/** Shot 46: lower gunport sill to the waterline: about a meter, and shrinking. Push in on the starboard side. */
export const Shot46: React.FC = () => {
  const f = useCurrentFrame();
  const k = ramp(f, 0, 60);
  const cam: CameraSpec = {
    position: [0.9 + 1.4 * k, 0.9 - 0.3 * k, 8.4 - 3.0 * k],
    target: [0.0 + 1.3 * k, 0.15 + 0.1 * k, 0],
    fov: 40,
  };
  const sink = 0.08 + 0.04 * ramp(f, 20, 105);
  const sillY = DECKS.lower + 0.1;
  const x = SECTION.half(sillY) + 0.35;
  const top = toScreen(cam, [x, sillY - sink, FRONT]);
  const bot = toScreen(cam, [x, 0, FRONT]);
  const port = toScreen(cam, [SECTION.half(sillY) - 0.02, sillY - sink, FRONT]);
  const p = ramp(f, 40, 56);
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky={STUDIO_SKY} fog="#0b1329" studio>
        <HullSection gunDecks={2} moreBallast={1} sink={sink} />
      </Scene3D>
      <svg width={1920} height={1080} style={{ position: "absolute" }} opacity={p}>
        <line x1={port[0]} y1={port[1]} x2={top[0] + 24} y2={top[1]} stroke={colors.white} strokeWidth={3} strokeDasharray="8 6" />
        {[top, bot].map(([sx, sy], i) => (
          <line key={i} x1={sx - 28} y1={sy} x2={sx + 28} y2={sy} stroke={colors.orange} strokeWidth={6} />
        ))}
        <line x1={top[0]} y1={top[1]} x2={bot[0]} y2={bot[1]} stroke={colors.orange} strokeWidth={6} />
      </svg>
      <Label
        text="GUNPORT TO WATERLINE"
        sub="≈ 3 ft (1 m)"
        x={Math.min(1500, top[0] + 330)}
        y={top[1] - 220}
        pinX={top[0]}
        pinY={(top[1] + bot[1]) / 2}
        from={Math.max(44, local(46, "S62:meter") - 6)}
        fontSize={42}
      />
    </AbsoluteFill>
  );
};

/* ---------- Shots 47–49 ---------- */

/** Shot 47: close-up of an open lower gunport; one wave surges right up to the sill. */
export const Shot47: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(47);
  const t = (f + shot.from) / 30;
  const p = ramp(f, 0, shot.durationInFrames);
  const cam: CameraSpec = { position: [2.6 - 0.6 * p, 0.75 - 0.1 * p, 3.2 - 0.6 * p], target: [0, SILL + 0.05, 0], fov: 42 };
  const waveAt = local(47, "S63:wave");
  const drainAt = local(47, "S63:drain");
  // The surge builds on "drain" and slides back on "running the wrong way"
  const surge = ramp(f, drainAt - 14, drainAt + 8, Easing.out(Easing.quad)) * (1 - ramp(f, drainAt + 26, drainAt + 60));
  return (
    <AbsoluteFill>
      <Scene3D camera={cam}>
        <group position={[0, -0.02 * Math.sin(t * 1.3), 0]}>
          <GunportWall lidOpen={1} />
        </group>
        <ChoppyWater t={t} surge={surge} />
        <group position={[0, -0.25, 0]}>
          <Water t={t} color="#4f8090" />
        </group>
      </Scene3D>
      <AbsoluteFill style={{ alignItems: "center", top: 90 }}>
        <div style={{ height: "fit-content" }}>
          <Stamp text="ONE WAVE AWAY" from={waveAt} size={64} rotate={-4} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const SpecRow: React.FC<{ label: string; value: string; from: number; hot?: number }> = ({ label, value, from, hot = 0 }) => {
  const p = useEnter(from, 200, 12);
  return (
    <div
      style={{
        display: "flex",
        justifyContent: "space-between",
        gap: 60,
        padding: "8px 18px",
        opacity: p,
        background: `rgba(192,57,43,${0.85 * hot})`,
        color: hot > 0.5 ? colors.white : colors.ink,
        scale: String(1 + 0.04 * hot),
      }}
    >
      <span>{label}</span>
      <span style={{ fontWeight: 600 }}>{value}</span>
    </div>
  );
};

/** Shot 48: the spec sheet; one line lights up: SAFETY MARGIN 0. */
export const Shot48: React.FC = () => {
  const f = useCurrentFrame();
  const marginAt = local(48, "S64:margin");
  const sheet = useEnter(0, 200, 18);
  const rows = [
    ["GUN DECKS", "2"],
    ["STERN", "TALL · CARVED · HEAVY"],
    ["BEAM", "38 ft (11.7 m)"],
    ["BALLAST", "≈ 120 TONS"],
    ["GUNPORT CLEARANCE", "≈ 3 ft (1 m)"],
  ];
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
        <div style={{ opacity: sheet, translate: `0px ${interpolate(sheet, [0, 1], [60, 0])}px`, rotate: "-1deg" }}>
          <ParchmentCard style={{ padding: "34px 50px 40px", minWidth: 1000, fontFamily: fonts.mono, fontSize: 38 }}>
            <div style={{ fontFamily: fonts.serif, fontSize: 56, fontWeight: 700, letterSpacing: 4 }}>VASA · SPEC SHEET</div>
            <div style={{ height: 3, background: colors.ink, margin: "10px 0 18px" }} />
            {rows.map(([l, v], i) => (
              <SpecRow key={l} label={l} value={v} from={8 + i * 6} />
            ))}
            <SpecRow label="SAFETY MARGIN" value="0" from={40} hot={ramp(f, marginAt - 18, marginAt - 4)} />
          </ParchmentCard>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Shot 49: the gag: a tall wardrobe wobbling on a skateboard. */
export const Shot49: React.FC = () => {
  const f = useCurrentFrame();
  const wardrobeAt = local(49, "S65:wardrobe");
  const skateAt = local(49, "S65:skateboard");
  const x = -1.2 + f * 0.018;
  const wobble = (4 + 6 * ramp(f, 20, 110)) * DEG * Math.sin(f / 5.5);
  const cam: CameraSpec = { position: [x * 0.6 + 0.6, 2.0, 7.6], target: [x * 0.6, 1.5, 0], fov: 38 };
  const top = toScreen(cam, [x, 3.2, 0.4]);
  const board = toScreen(cam, [x + 0.6, 0.3, 0.3]);
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky={STUDIO_SKY} fog="#0b1329" studio>
        <mesh position={[0, -0.05, 0]}>
          <boxGeometry args={[60, 0.1, 30]} />
          <meshStandardMaterial color="#1a2445" />
        </mesh>
        <group position={[x, 0, 0]}>
          <WardrobeOnSkateboard tilt={wobble} roll={-f * 0.18} />
        </group>
      </Scene3D>
      <Label text="THE SHIP" sub="tall · heavy · carved" x={top[0] - 480} y={top[1] + 40} pinX={top[0]} pinY={top[1]} from={wardrobeAt} fontSize={40} />
      <Label text="THE HULL" sub="narrow" x={board[0] + 460} y={board[1] - 140} pinX={board[0]} pinY={board[1]} from={skateAt} fontSize={40} />
    </AbsoluteFill>
  );
};
