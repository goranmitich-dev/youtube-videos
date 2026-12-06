import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { cueFrame, shotByNumber } from "../data";
import { Crown3D, Person, Quay, Shipyard, YARD_SHIP_Y } from "../three/Props";
import { Ship } from "../three/Ship";
import { CameraSpec, Harbor, Scene3D, toScreen, Water, waveHeight } from "../three/World";
import { colors, fonts } from "../theme";
import { DataBox, GridBackground, Label, ParchmentCard, useEnter } from "../ui";

const local = (n: number, cue: string) => cueFrame(cue) - shotByNumber(n).from;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.inOut(Easing.cubic);
const ramp = (f: number, a: number, b: number, e = ease) => interpolate(f, [a, b], [0, 1], { ...clamp, easing: e });
type V3 = [number, number, number];
const mix3 = (p: number, a: V3, b: V3): V3 => [a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p, a[2] + (b[2] - a[2]) * p];
/** Camera on a circle around a target. */
const orbit = (target: V3, radius: number, height: number, angle: number): V3 => [
  target[0] + Math.cos(angle) * radius,
  target[1] + height,
  target[2] + Math.sin(angle) * radius,
];

const STUDIO_SKY = "radial-gradient(ellipse at 50% 40%, #1c2a4f 0%, #0b1329 70%)";

/** Chapter title card used at the start of each chapter. */
export const ChapterCard: React.FC<{ number: number; title: string; outAt: number }> = ({ number, title, outAt }) => {
  const f = useCurrentFrame();
  const p = useEnter(0, 200, 16);
  const out = interpolate(f, [outAt, outAt + 10], [1, 0], clamp);
  if (out <= 0) return null;
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <GridBackground>
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
          <div style={{ opacity: p, scale: String(interpolate(p, [0, 1], [0.94, 1])) }}>
            <ParchmentCard style={{ textAlign: "center", padding: "30px 80px" }}>
              <div style={{ fontFamily: fonts.mono, fontSize: 34, letterSpacing: 8, opacity: 0.7 }}>CHAPTER {number}</div>
              <div style={{ fontSize: 96, fontWeight: 700, letterSpacing: 6, marginTop: 6 }}>{title}</div>
            </ParchmentCard>
          </div>
        </AbsoluteFill>
      </GridBackground>
    </AbsoluteFill>
  );
};

/** Shot 9: chapter card, then a crown on a stand, slow orbit. */
export const Shot9: React.FC = () => {
  const f = useCurrentFrame();
  const cam: CameraSpec = { position: orbit([0, 0.3, 0], 6.2, 1.6, 0.9 + f * 0.006), target: [0, 0.3, 0], fov: 38 };
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky={STUDIO_SKY} fog="#0b1329" studio>
        <spotLight position={[3, 8, 4]} angle={0.5} penumbra={0.6} intensity={60} color="#ffe2a8" />
        <Crown3D spin={f * 0.01} />
      </Scene3D>
      <Label
        text="GUSTAV II ADOLF"
        sub="King of Sweden 1611–1632"
        x={1380}
        y={300}
        pinX={1060}
        pinY={430}
        from={Math.max(30, local(9, "S11:gustav"))}
        fontSize={50}
      />
      <ChapterCard number={1} title="A KING IN A HURRY" outAt={26} />
    </AbsoluteFill>
  );
};

/** Shot 15: the shipyard; keel on the slipway; labels on the two men named. */
export const Shot15: React.FC = () => {
  const f = useCurrentFrame();
  const t = (f + shotByNumber(15).from) / 30;
  const cam: CameraSpec = {
    position: mix3(ramp(f, 0, 219), [15, 5.5, 17], [12, 4.6, 14]),
    target: [1.5, 2, 1.5],
    fov: 40,
  };
  const henrik: V3 = [6.2, 0.15, 5.2];
  const arend: V3 = [8.0, 0.15, 4.2];
  const ph = toScreen(cam, [henrik[0], 1.9, henrik[2]]);
  const pa = toScreen(cam, [arend[0], 1.9, arend[2]]);
  return (
    <AbsoluteFill>
      <Scene3D camera={cam}>
        <Water t={t} />
        <Harbor />
        <Shipyard />
        <group position={[0, YARD_SHIP_Y, 0]}>
          <Ship build={0.2} sailsSet={0} />
        </group>
        <Person position={henrik} coat="#2c2a3a" rotY={-0.6} />
        <Person position={arend} coat="#5b2c2a" rotY={-2.2} />
      </Scene3D>
      <Label text="HENRIK HYBERTSSON" sub="Dutch master shipwright" x={ph[0] - 330} y={ph[1] - 200} pinX={ph[0]} pinY={ph[1]} from={local(15, "S20:henrik")} fontSize={40} />
      <Label text="AREND DE GROOT" sub="Businessman" x={pa[0] + 170} y={pa[1] - 260} pinX={pa[0]} pinY={pa[1]} from={local(15, "S20:arend")} fontSize={40} />
      <DataBox from={10} rows={[{ label: "YARD", value: "STOCKHOLM" }, { label: "KEEL LAID", value: "1626" }]} />
    </AbsoluteFill>
  );
};

/** Shot 16: time-lapse of the build; camera rises to the stern; the name lands. */
export const Shot16: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(16);
  const t = (f + shot.from) / 30;
  const build = interpolate(f, [0, shot.durationInFrames - 20], [0.2, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const p = ramp(f, 0, shot.durationInFrames);
  const cam: CameraSpec = {
    // Near-static camera with a gentle rise: a fast move past the thin frames and
    // scaffolding judders at 30 fps (reads as strobing). The build itself is the motion.
    position: mix3(p, [13, 4.5, 15.5], [11.5, 6, 14]),
    target: mix3(p, [0.5, 2.2, 0], [-0.5, 3.6, 0]),
    fov: 42,
  };
  const year = Math.round(interpolate(build, [0.2, 1], [1626, 1628]));
  const pin = toScreen(cam, [-6.2, YARD_SHIP_Y + 3.4, 0]);
  return (
    <AbsoluteFill>
      <Scene3D camera={cam}>
        <Water t={t} />
        <Harbor />
        <Shipyard scaffold={1 - ramp(f, shot.durationInFrames - 30, shot.durationInFrames - 10)} />
        <group position={[0, YARD_SHIP_Y, 0]}>
          <Ship
            build={build}
            sailsSet={0}
            wave={t * 3}
            // The stern flag unfurls as the build completes, and stays up in every later shot.
            ensign={interpolate(f, [shot.durationInFrames - 20, shot.durationInFrames - 2], [0.02, 1], {
              ...clamp,
              easing: Easing.out(Easing.back(1.2)),
            })}
          />
        </group>
      </Scene3D>
      <DataBox from={0} rows={[{ label: "YEAR", value: String(year) }, { label: "BUILT", value: `${Math.round(build * 100)}%` }]} />
      <Label text="VASA" sub="Named after the royal house" x={pin[0] + 380} y={pin[1] - 180} pinX={pin[0]} pinY={pin[1]} from={local(16, "S21:vasa")} fontSize={58} />
    </AbsoluteFill>
  );
};

/** The finished ship at the quay (shots 17–21 share this). */
export const AtQuay: React.FC<{ cam: CameraSpec; t: number; ensign?: number; highlight?: number; children?: React.ReactNode }> = ({
  cam,
  t,
  ensign = 1,
  highlight = 0,
  children,
}) => {
  const bob = waveHeight(0, 0, t, 0.5) * 0.6;
  return (
    <Scene3D camera={cam}>
      <Water t={t} amp={0.5} />
      <Harbor />
      <Quay />
      <group position={[0, bob, 0]} rotation={[Math.sin(t * 0.6) * 0.008, 0, 0]}>
        <Ship sailsSet={0} wave={t * 3} ensign={ensign} highlight={highlight} />
      </group>
      {children}
    </Scene3D>
  );
};

/** Shot 17: finished Vasa at the quay, slow orbit. */
export const Shot17: React.FC = () => {
  const f = useCurrentFrame();
  const t = (f + shotByNumber(17).from) / 30;
  const cam: CameraSpec = { position: orbit([0, 2.5, 0], 21, 3.5, 0.55 + f * 0.0035), target: [0, 3.2, 0], fov: 40 };
  return <AtQuay cam={cam} t={t} />;
};

/** Shot 18: the Swedish flag flying on the stern (it was raised at the end of the build, shot 16). */
export const Shot18: React.FC = () => {
  const f = useCurrentFrame();
  const t = (f + shotByNumber(18).from) / 30;
  const cam: CameraSpec = {
    position: mix3(ramp(f, 0, 119), [-15, 3.2, 9], [-13, 2.6, 7.5]),
    target: [-6.5, 4.6, 0],
    fov: 40,
  };
  return <AtQuay cam={cam} t={t} />;
};

/** Shot 19: close orbit of the stern carvings, red and gold. */
export const Shot19: React.FC = () => {
  const f = useCurrentFrame();
  const t = (f + shotByNumber(19).from) / 30;
  const glow = ramp(f, local(19, "S25:hundreds"), local(19, "S25:hundreds") + 20) * (0.6 + 0.4 * Math.sin(f / 6));
  const cam: CameraSpec = { position: orbit([-6.2, 2.7, 0], 5.6, 0.4, Math.PI * 0.82 + f * 0.004), target: [-6.2, 2.7, 0], fov: 42 };
  const pin = toScreen(cam, [-6.4, 2.42, 0.46]);
  return (
    <AbsoluteFill>
      <AtQuay cam={cam} t={t} highlight={glow} />
      <Label text="HUNDREDS OF CARVED SCULPTURES" x={960} y={170} pinX={pin[0]} pinY={pin[1]} from={local(19, "S25:hundreds")} fontSize={44} />
      <DataBox from={local(19, "S25:hundreds") + 20} rows={[{ label: "SCULPTURES", value: "~500" }]} />
    </AbsoluteFill>
  );
};

const FigureCard: React.FC<{ from: number; title: string; children: React.ReactNode }> = ({ from, title, children }) => {
  const p = useEnter(from, 14, 16);
  return (
    <div style={{ opacity: Math.min(1, p * 2), translate: `0px ${interpolate(p, [0, 1], [80, 0])}px` }}>
      <ParchmentCard style={{ padding: "18px 24px 14px", textAlign: "center", width: 310 }}>
        <svg width={200} height={200} viewBox="0 0 100 100">
          {children}
        </svg>
        <div style={{ fontSize: 36, fontWeight: 700, letterSpacing: 2 }}>{title}</div>
      </ParchmentCard>
    </div>
  );
};

const G = colors.goldDark;
const KingIcon = () => (
  <g fill={G} stroke={colors.ink} strokeWidth={2}>
    <path d="M32 26 L34 12 L42 20 L50 8 L58 20 L66 12 L68 26 Z" />
    <circle cx={50} cy={38} r={12} />
    <path d="M26 92 Q28 56 50 52 Q72 56 74 92 Z" />
  </g>
);
const WarriorIcon = () => (
  <g fill={G} stroke={colors.ink} strokeWidth={2}>
    <path d="M36 34 Q36 16 50 16 Q64 16 64 34 L62 44 L38 44 Z" />
    <path d="M50 16 L50 6" strokeWidth={4} />
    <path d="M28 92 Q30 54 50 50 Q70 54 72 92 Z" />
    <path d="M78 30 L78 90" strokeWidth={4} />
    <path d="M72 34 L84 34" strokeWidth={4} />
  </g>
);
const MermaidIcon = () => (
  <g fill={G} stroke={colors.ink} strokeWidth={2}>
    <circle cx={44} cy={22} r={10} />
    <path d="M34 36 Q44 30 54 36 L56 56 Q58 72 70 80 L86 74 L80 92 L62 90 Q44 84 40 62 Z" />
  </g>
);

/** Shot 20: the lion figurehead from a low angle; then kings, warriors, mermaids. */
export const Shot20: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(20);
  const t = (f + shot.from) / 30;
  const cam: CameraSpec = {
    position: mix3(ramp(f, 0, shot.durationInFrames), [10.5, 0.6, 4.2], [10.2, 0.9, 3.2]),
    target: [6.6, 2.0, 0],
    fov: 40,
  };
  const pin = toScreen(cam, [6.95, 1.9, 0]);
  const beat = shot.beats[0].at;
  const dim = ramp(f, beat - 6, beat + 8);
  return (
    <AbsoluteFill>
      <AtQuay cam={cam} t={t} />
      <AbsoluteFill style={{ opacity: 1 - dim }}>
        <Label text="FIGUREHEAD" sub="A leaping lion" x={pin[0] - 420} y={pin[1] - 220} pinX={pin[0]} pinY={pin[1]} from={10} fontSize={48} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: `rgba(11,19,41,${0.6 * dim})` }} />
      <AbsoluteFill style={{ flexDirection: "row", justifyContent: "center", alignItems: "center", gap: 60, paddingBottom: 80 }}>
        <FigureCard from={local(20, "S27:kings")} title="KINGS">
          <KingIcon />
        </FigureCard>
        <FigureCard from={local(20, "S27:warriors")} title="WARRIORS">
          <WarriorIcon />
        </FigureCard>
        <FigureCard from={local(20, "S27:mermaids")} title="MERMAIDS">
          <MermaidIcon />
        </FigureCard>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Shot 21: the whole ship, carvings glowing gold: a 1600s press release. */
export const Shot21: React.FC = () => {
  const f = useCurrentFrame();
  const t = (f + shotByNumber(21).from) / 30;
  const glow = 0.5 + 0.5 * Math.sin(f / 7);
  const cam: CameraSpec = { position: orbit([0, 2.5, 0], 24, 4.5, 0.9 + f * 0.003), target: [0, 3.5, 0], fov: 40 };
  const stamp = useEnter(local(21, "S28:press"), 10, 14);
  return (
    <AbsoluteFill>
      <AtQuay cam={cam} t={t} highlight={glow} />
      <AbsoluteFill style={{ alignItems: "center", top: 120 }}>
        <div
          style={{
            opacity: stamp,
            scale: String(interpolate(stamp, [0, 1], [1.8, 1])),
            rotate: "-4deg",
            border: `6px solid ${colors.redBright}`,
            color: colors.redBright,
            background: "rgba(220, 211, 184, 0.92)",
            fontFamily: fonts.mono,
            fontWeight: 600,
            fontSize: 56,
            letterSpacing: 4,
            padding: "8px 30px",
            height: "fit-content",
            textAlign: "center",
          }}
        >
          PRESS RELEASE · 1628
          <div style={{ fontSize: 28, letterSpacing: 3 }}>MOST EXPENSIVE OF THE CENTURY</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
