import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { toScreen } from "../../gimli/three/World";
import { Label } from "../../grid/ui";
import { cueFrame, shotByNumber } from "../data";
import { camAt, TANK, useToon, Waterfront } from "../three/Waterfront";
import { colors, fonts } from "../theme";
import { Stamp } from "./cards";
import { at, beatAt, Blueprint, PhotoPrint, ramp, shotLen, TopTag } from "./common";
import { ChapterOpen } from "./kit";

const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const W = colors.white;
const PLAQUE = "molasses/photos/Molasses_Flood_Historical_Marker.jpg";
export const CREDIT_PLAQUE = "Photo: MLHalsey · CC BY-SA 3.0";

/** An engineer's seal. */
const Seal: React.FC<{ x: number; y: number; p: number; size?: number }> = ({ x, y, p, size = 260 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: size, height: size, translate: "-50% -50%", opacity: p, scale: String(1.6 - 0.6 * p), rotate: "-10deg" }}>
    <svg width={size} height={size} viewBox="0 0 200 200">
      <circle cx={100} cy={100} r={92} fill="none" stroke="#8a1c14" strokeWidth={8} />
      <circle cx={100} cy={100} r={66} fill="none" stroke="#8a1c14" strokeWidth={4} />
      <text x={100} y={92} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={22} fill="#8a1c14">
        REGISTERED
      </text>
      <text x={100} y={122} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={22} fill="#8a1c14">
        ENGINEER
      </text>
    </svg>
  </div>
);

/** The plan sheet with calculations attached. */
const PlanSheet: React.FC<{ seal: number; sign: number; filed: number }> = ({ seal, sign, filed }) => (
  <>
    <div style={{ position: "absolute", left: 860, top: 470, width: 1100, translate: "-50% -50%", background: colors.parchment, padding: "34px 50px", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", fontFamily: fonts.mono, fontWeight: 600, color: colors.ink, fontSize: 34, lineHeight: 1.7 }}>
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 56, borderBottom: "3px solid #1a1a1a", marginBottom: 12 }}>Storage tank · plans</div>
      <div>CALCULATIONS: ATTACHED</div>
      <div>SHELL STRESS: CHECKED</div>
      <div>FACTOR OF SAFETY: STATED</div>
      <div style={{ display: "flex", alignItems: "flex-end", gap: 20, marginTop: 20 }}>
        SIGNED:
        <svg width={420} height={80}>
          <path d="M10 60 C 50 10, 80 80, 130 36 S 210 20, 250 54 S 340 26, 410 44" fill="none" stroke="#1d2c6b" strokeWidth={5} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - sign} />
          <line x1={0} y1={74} x2={420} y2={74} stroke={colors.ink} strokeWidth={3} />
        </svg>
      </div>
    </div>
    <Seal x={1260} y={640} p={seal} />
    <div style={{ position: "absolute", left: 1560, top: 300, opacity: filed, translate: `0px ${(1 - filed) * -30}px`, background: "#101830", border: `3px solid ${colors.safe}`, padding: "14px 26px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: colors.safe, letterSpacing: 3, textAlign: "center" }}>
      FILED WITH
      <br />
      THE CITY
    </div>
  </>
);

/** 112: chapter card; then plans with a seal stamped on. */
const Shot112: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <ChapterOpen title="WHAT CHANGED" until={30}>
      <Blueprint>
        <PlanSheet seal={ramp(f, 46, 54)} sign={0} filed={0} />
      </Blueprint>
    </ChapterOpen>
  );
};

/** 113: checked and signed by an engineer; filed with the city. */
const Shot113: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <PlanSheet seal={1} sign={ramp(f, at(113, "S163:signed") - 4, at(113, "S163:signed") + 16)} filed={ramp(f, at(113, "S163:city") - 6, at(113, "S163:city") + 6)} />
      <TopTag from={at(113, "S163:checked") - 4} top={60}>
        CHECKED AND SIGNED BY AN ENGINEER
      </TopTag>
    </Blueprint>
  );
};

/** 114: a modern permit, rubber-stamped: routine. */
const Shot114: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <div style={{ position: "absolute", left: 960, top: 460, width: 1000, translate: "-50% -50%", opacity: ramp(f, 0, 10), background: "#f7f7f2", padding: "34px 50px", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", fontFamily: fonts.mono, fontWeight: 600, color: colors.ink, fontSize: 32, lineHeight: 1.7 }}>
        <div style={{ fontSize: 44, borderBottom: "3px solid #1a1a1a", marginBottom: 12 }}>BUILDING PERMIT</div>
        <div>ENGINEER OF RECORD: ✓</div>
        <div>STRUCTURAL CALCULATIONS: ✓</div>
        <div>PLAN REVIEW: ✓</div>
      </div>
      <Stamp text="APPROVED" at={at(114, "S164:normal") - 4} x={1180} y={560} size={90} rot={-8} color="#1f7a4a" />
      <TopTag from={at(114, "S164:normal")} top={130}>
        NORMAL TODAY
      </TopTag>
    </Blueprint>
  );
};

/** A small playground near the ball field. */
const Playground: React.FC = () => {
  const red = useToon("#c0392b");
  const yellow = useToon("#e3b23c");
  const blue = useToon("#3b6ea5");
  const x = TANK.x - 30;
  const z = TANK.z + 6;
  return (
    <group position={[x, 0, z]}>
      {[-2, 2].map((dx) => (
        <mesh key={dx} position={[dx, 1.5, 0]} material={red}>
          <boxGeometry args={[0.25, 3, 0.25]} />
        </mesh>
      ))}
      <mesh position={[0, 3, 0]} material={red}>
        <boxGeometry args={[4.4, 0.25, 0.25]} />
      </mesh>
      <mesh position={[5, 1, 0]} material={blue}>
        <boxGeometry args={[2, 2, 2]} />
      </mesh>
      <mesh position={[7.2, 1, 0]} rotation={[0, 0, -0.5]} material={yellow}>
        <boxGeometry args={[3.2, 0.2, 1.4]} />
      </mesh>
    </group>
  );
};

/** Park trees. */
const Trees: React.FC = () => {
  const leaf = useToon("#4f8a3c");
  const trunk = useToon("#6a4a2e");
  const spots: [number, number][] = [
    [-44, 14], [-40, 40], [24, 12], [30, 42], [-16, 46], [14, 46], [-52, 28], [36, 28],
  ];
  return (
    <group>
      {spots.map(([x, z], i) => (
        <group key={i} position={[x, 0, z]}>
          <mesh position={[0, 1.2, 0]} material={trunk}>
            <cylinderGeometry args={[0.3, 0.4, 2.4, 8]} />
          </mesh>
          <mesh position={[0, 3.6, 0]} material={leaf}>
            <icosahedronGeometry args={[2.2, 0]} />
          </mesh>
        </group>
      ))}
    </group>
  );
};

const Park: React.FC<{ camera: React.ComponentProps<typeof Waterfront>["camera"] }> = ({ camera }) => (
  <Waterfront camera={camera} tank={false} el={false} park mood="summer" steamer={false}>
    <Playground />
    <Trees />
  </Waterfront>
);

const PARK_A = { position: [-50, 30, -40] as [number, number, number], target: [0, 2, 25] as [number, number, number], fov: 40 };
const PARK_B = { position: [-40, 26, -34] as [number, number, number], target: [-4, 2, 26] as [number, number, number], fov: 40 };

/** 115: the waterfront today: a park. */
const Shot115: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Park camera={camAt(PARK_A, PARK_B, shotLen(115) + shotLen(116), f)} />
      <TopTag from={4}>NEVER REBUILT</TopTag>
    </AbsoluteFill>
  );
};

/** The plaque photo, from frame `from` of the current shot. */
const PlaquePhoto: React.FC<{ g: number; out?: number }> = ({ g, out = 1 }) => {
  const p = interpolate(g, [0, 10], [0, 1], C) * out;
  return (
    <div style={{ opacity: p }}>
      <PhotoPrint src={PLAQUE} x={1380} y={470} w={560} h={500} credit={CREDIT_PLAQUE} rot={3} />
      <div style={{ position: "absolute", left: 1380, top: 760, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: W, letterSpacing: 4, background: "rgba(0,0,0,0.7)", padding: "8px 20px" }}>THE PLAQUE</div>
    </div>
  );
};

/** 116: labels on the park; then the plaque photo (carried into 117). */
const Shot116: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + shotLen(115);
  const cam = camAt(PARK_A, PARK_B, shotLen(115) + shotLen(116), g);
  const b = beatAt(116, 0);
  const pin = (p: [number, number, number]) => toScreen(cam, p);
  const [fx, fy] = pin([TANK.x - 4, 0, TANK.z]);
  const [px, py] = pin([TANK.x - 28, 2, TANK.z + 6]);
  return (
    <AbsoluteFill>
      <Park camera={cam} />
      <AbsoluteFill style={{ opacity: 1 - ramp(f, b - 10, b + 2) }}>
        <Label text="BALL FIELDS" x={fx - 260} y={fy - 200} pinX={fx} pinY={fy} from={at(116, "S166:ball") - 4} fontSize={32} />
      <Label text="PLAYGROUND" x={px + 220} y={py - 120} pinX={px} pinY={py} from={at(116, "S166:playground") - 4} fontSize={32} />
      </AbsoluteFill>
      {f >= b - 4 ? <PlaquePhoto g={f - b + 4} /> : null}
    </AbsoluteFill>
  );
};

/** 117: warm summer light; slow drift. The plaque photo stays up a few seconds. */
const Shot117: React.FC = () => {
  const f = useCurrentFrame();
  const carry = shotByNumber(117).from - (shotByNumber(116).from + beatAt(116, 0) - 4);
  const g = f + carry;
  const cam = camAt({ position: [-30, 10, 4], target: [0, 4, 30], fov: 44 }, { position: [-24, 9, 6], target: [2, 4, 30], fov: 44 }, shotLen(117), f);
  return (
    <AbsoluteFill>
      <Park camera={cam} />
      <PlaquePhoto g={g} out={interpolate(g, [95, 110], [1, 0], C)} />
      <TopTag from={at(117, "S167:hot") - 4}>ON A HOT DAY…</TopTag>
    </AbsoluteFill>
  );
};

/** 118: end card: name and date over the park. */
const Shot118: React.FC = () => {
  const f = useCurrentFrame();
  const d = at(118, "S169:boston");
  const cam = camAt({ position: [-60, 34, -48], target: [0, 2, 25], fov: 40 }, { position: [-56, 32, -46], target: [0, 2, 25], fov: 40 }, shotLen(118), f);
  return (
    <AbsoluteFill>
      <Park camera={cam} />
      <AbsoluteFill style={{ background: "rgba(5,8,20,0.35)" }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 120 }}>
        <div style={{ background: colors.parchment, padding: "40px 80px", textAlign: "center", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", opacity: ramp(f, 2, 14) }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 96, color: colors.ink }}>THE GREAT MOLASSES FLOOD</div>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.ink, letterSpacing: 5, marginTop: 20, opacity: ramp(f, d - 2, d + 10) }}>BOSTON · JANUARY 15, 1919</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** 119: like and subscribe; thanks; quiet end-screen space with a fade. */
const Shot119: React.FC = () => {
  const f = useCurrentFrame();
  const s = shotByNumber(119);
  const b = beatAt(119, 0);
  const clickAt = (cue: string) => cueFrame(cue) - s.from;
  const end = shotLen(119);
  const demoOut = ramp(f, b + 40, b + 60);
  const fadeOut = interpolate(f, [end - 60, end - 10], [1, 0], C);
  return (
    <AbsoluteFill style={{ opacity: fadeOut }}>
      <Park camera={{ position: [-56, 32, -46], target: [0, 2, 25], fov: 40 }} />
      <AbsoluteFill style={{ background: "rgba(5,8,20,0.5)" }} />
      <AbsoluteFill style={{ opacity: 1 - demoOut }}>
        <LikeSubscribe g={f} clicks={[clickAt("S170:like"), clickAt("S170:subscribe"), clickAt("S171:help")]} title="THANKS FOR WATCHING" />
      </AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 380, opacity: demoOut }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 90, color: W, letterSpacing: 3 }}>THANKS FOR WATCHING</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const CH6: Record<number, React.FC> = {
  112: Shot112, 113: Shot113, 114: Shot114, 115: Shot115, 116: Shot116, 117: Shot117, 118: Shot118, 119: Shot119,
};
