import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { cueFrame, shotByNumber } from "../data";
import { Person, Shipyard, YARD_SHIP_Y } from "../three/Props";
import { DECKS, HullSection, SECTION } from "../three/Section";
import { Ship } from "../three/Ship";
import { CameraSpec, Harbor, Scene3D, toScreen, Water } from "../three/World";
import { colors, fonts } from "../theme";
import { DataBox, DateBox, GridBackground, Label, ParchmentCard, useEnter } from "../ui";
import { ChapterCard } from "./Chapter1_3D";

const local = (n: number, cue: string) => cueFrame(cue) - shotByNumber(n).from;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ramp = (f: number, a: number, b: number, e = Easing.inOut(Easing.cubic)) =>
  interpolate(f, [a, b], [0, 1], { ...clamp, easing: e });
type V3 = [number, number, number];
const mix3 = (p: number, a: V3, b: V3): V3 => [a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p, a[2] + (b[2] - a[2]) * p];
const STUDIO_SKY = "radial-gradient(ellipse at 50% 40%, #1c2a4f 0%, #0b1329 70%)";

/** Red rubber stamp that slams down. */
const Stamp: React.FC<{ text: string; from: number; size?: number; rotate?: number; style?: React.CSSProperties }> = ({
  text,
  from,
  size = 64,
  rotate = -8,
  style,
}) => {
  const p = useEnter(from, 12, 12);
  return (
    <div
      style={{
        opacity: p,
        scale: String(interpolate(p, [0, 1], [2, 1])),
        rotate: `${rotate}deg`,
        border: `7px solid ${colors.redBright}`,
        color: colors.redBright,
        fontFamily: fonts.mono,
        fontWeight: 600,
        fontSize: size,
        letterSpacing: 4,
        padding: "6px 28px",
        background: "rgba(220, 211, 184, 0.88)",
        width: "fit-content",
        whiteSpace: "nowrap",
        ...style,
      }}
    >
      {text}
    </div>
  );
};

const Centered: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", ...style }}>{children}</AbsoluteFill>
);

/** Shot 22: chapter card, then an empty blueprint sheet: BLUEPRINT NOT FOUND. */
export const Shot22: React.FC = () => {
  const f = useCurrentFrame();
  const sheet = useEnter(36, 200, 24);
  const stampAt = local(22, "S30:blueprints");
  return (
    <AbsoluteFill>
      <GridBackground>
        <Centered>
          <div
            style={{
              position: "relative",
              width: 1240,
              height: 720,
              background: "#1f4e8c",
              border: `3px solid ${colors.white}`,
              boxShadow: "10px 14px 0 rgba(0,0,0,0.4)",
              backgroundImage:
                "linear-gradient(rgba(255,255,255,0.13) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.13) 1px, transparent 1px)",
              backgroundSize: "40px 40px",
              opacity: sheet,
              translate: `0px ${interpolate(sheet, [0, 1], [80, 0])}px`,
              rotate: "-1.5deg",
            }}
          >
            <div style={{ position: "absolute", inset: 24, border: "2px solid rgba(255,255,255,0.6)" }} />
            {/* Empty title block */}
            <div
              style={{
                position: "absolute",
                right: 24,
                bottom: 24,
                width: 440,
                border: "2px solid rgba(255,255,255,0.8)",
                color: colors.white,
                fontFamily: fonts.mono,
                fontSize: 24,
                lineHeight: 2,
                padding: "6px 16px",
              }}
            >
              <div>SHIP: VASA</div>
              <div>DRAWN BY: ________</div>
              <div>STABILITY CALC: ____</div>
              <div>SCALE: ________</div>
            </div>
            <Centered style={{ paddingBottom: 60 }}>
              <Stamp text="BLUEPRINT: NOT FOUND" from={stampAt} size={70} />
            </Centered>
          </div>
        </Centered>
      </GridBackground>
      <ChapterCard number={2} title="NO BLUEPRINTS" outAt={34 + 0 * f} />
    </AbsoluteFill>
  );
};

/** Shot 23: the stability formula writes on, then the timeline shows it came 118 years later. */
export const Shot23: React.FC = () => {
  const f = useCurrentFrame();
  const formula = "GM = KB + BM − KG";
  const chars = Math.floor(interpolate(f, [6, 50], [0, formula.length], clamp));
  const mathAt = local(23, "S32:math");
  const fade = interpolate(f, [mathAt - 4, mathAt + 12], [1, 0.3], clamp);
  const line = ramp(f, mathAt - 10, mathAt + 24);
  const x0 = 360;
  const x1 = 1560;
  return (
    <GridBackground>
      <AbsoluteFill style={{ alignItems: "center", top: 170 }}>
        <div style={{ opacity: fade, textAlign: "center" }}>
          <div style={{ fontFamily: fonts.mono, fontSize: 120, fontWeight: 600, color: colors.white, letterSpacing: 4, height: 150 }}>
            {formula.slice(0, chars)}
            <span style={{ opacity: f % 30 < 15 && chars < formula.length ? 1 : 0 }}>▌</span>
          </div>
          <div style={{ fontFamily: fonts.serif, fontStyle: "italic", fontSize: 40, color: colors.parchment, opacity: ramp(f, 40, 60) }}>
            metacentric height: the math of why a ship stays upright
          </div>
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ top: 420, alignItems: "center" }}>
        <div style={{ height: "fit-content" }}>
          <Stamp text="NOT INVENTED YET" from={mathAt} size={64} />
        </div>
      </AbsoluteFill>
      {/* Timeline 1628 → 1746 */}
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g opacity={ramp(f, mathAt - 14, mathAt)}>
          <line x1={x0} y1={700} x2={x0 + (x1 - x0) * line} y2={700} stroke={colors.parchment} strokeWidth={6} />
          <circle cx={x0} cy={700} r={14} fill={colors.redBright} />
          <text x={x0} y={660} textAnchor="middle" fontFamily={fonts.mono} fontSize={40} fill={colors.white}>
            1628
          </text>
          <text x={x0} y={760} textAnchor="middle" fontFamily={fonts.serif} fontSize={34} fill={colors.parchment}>
            Vasa sails
          </text>
          <g opacity={line > 0.98 ? 1 : 0}>
            <circle cx={x1} cy={700} r={14} fill={colors.gold} />
            <text x={x1} y={660} textAnchor="middle" fontFamily={fonts.mono} fontSize={40} fill={colors.white}>
              1746
            </text>
            <text x={x1} y={760} textAnchor="middle" fontFamily={fonts.serif} fontSize={34} fill={colors.parchment}>
              Bouguer's stability theory
            </text>
            <text x={(x0 + x1) / 2} y={680} textAnchor="middle" fontFamily={fonts.mono} fontSize={36} fill={colors.orange}>
              118 YEARS LATER
            </text>
          </g>
        </g>
      </svg>
    </GridBackground>
  );
};

/** A simple side-elevation hull, used for the rules-of-thumb sketch and the silhouettes. */
const OLD_SHIP =
  "M 0 60 C 30 120 90 150 200 155 L 520 155 C 600 150 650 120 680 60 L 700 40 L 620 50 L 580 60 L 120 60 L 80 30 L 0 20 Z";
const VASA_SHIP =
  "M 0 40 C 30 130 90 165 200 170 L 520 170 C 600 165 650 130 680 60 L 700 30 L 620 45 L 580 55 L 160 55 L 140 -40 L 20 -55 L 0 -50 Z";

/** Shot 24: rules of thumb sketched by hand, with a ghost of the last ship. */
export const Shot24: React.FC = () => {
  const f = useCurrentFrame();
  const draw = ramp(f, 0, 50);
  const dims = ramp(f, 30, 70);
  const ghost = ramp(f, local(24, "S33:last") - 6, local(24, "S33:last") + 14);
  const cards = [
    { text: "EXPERIENCE", cue: "S33:experience" },
    { text: "RULES OF THUMB", cue: "S33:rules" },
    { text: "THE LAST SHIP", cue: "S33:last" },
  ];
  return (
    <GridBackground>
      <Centered style={{ paddingBottom: 140 }}>
        <svg width={1440} height={560} viewBox="-160 -180 1220 420">
          <rect x={-140} y={-170} width={1180} height={400} fill={colors.parchment} stroke={colors.ink} strokeWidth={2} />
          <g transform="translate(60 0)">
            <path d={OLD_SHIP} fill="none" stroke="#6b5f44" strokeWidth={3} strokeDasharray="10 8" opacity={ghost} transform="translate(0 0)" />
            <path d={OLD_SHIP} fill="none" stroke={colors.ink} strokeWidth={4} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
            <g opacity={dims} fontFamily={fonts.mono} fontSize={22} fill={colors.swedenBlue}>
              <line x1={0} y1={190} x2={700} y2={190} stroke={colors.swedenBlue} strokeWidth={2} />
              <text x={350} y={215} textAnchor="middle">LENGTH = L</text>
              <line x1={730} y1={60} x2={730} y2={155} stroke={colors.swedenBlue} strokeWidth={2} />
              <text x={745} y={115}>DEPTH ≈ B/2</text>
              <text x={350} y={-20} textAnchor="middle">BEAM B ≈ L/4</text>
            </g>
            <text x={-120} y={-120} fontFamily={fonts.serif} fontSize={26} fontWeight={700} fill={colors.ink}>
              SHIPWRIGHT'S PROPORTIONS
            </text>
          </g>
        </svg>
      </Centered>
      <AbsoluteFill style={{ flexDirection: "row", justifyContent: "center", alignItems: "flex-end", gap: 36, paddingBottom: 210 }}>
        {cards.map((c, i) => (
          <DropCard key={c.text} text={c.text} from={local(24, c.cue)} tilt={(i - 1) * 2} />
        ))}
      </AbsoluteFill>
    </GridBackground>
  );
};

const DropCard: React.FC<{ text: string; from: number; tilt?: number; red?: boolean }> = ({ text, from, tilt = 0, red }) => {
  const p = useEnter(from, 14, 20);
  return (
    <div style={{ opacity: Math.min(1, p * 2), translate: `0px ${interpolate(p, [0, 1], [-80, 0])}px`, rotate: `${tilt}deg` }}>
      <ParchmentCard style={{ fontSize: 48, fontWeight: 700, letterSpacing: 3, color: red ? colors.red : colors.ink, padding: "16px 34px" }}>
        {text}
      </ParchmentCard>
    </div>
  );
};

/** Shot 25: the old ship's silhouette, then Vasa's taller one slides over it: they don't match. */
export const Shot25: React.FC = () => {
  const f = useCurrentFrame();
  const beat = shotByNumber(25).beats[0].at;
  const slide = ramp(f, 30, 95);
  const old = useEnter(0, 200, 20);
  const mismatch = ramp(f, beat - 4, beat + 10);
  return (
    <GridBackground>
      <Centered>
        <svg width={1500} height={700} viewBox="-100 -260 900 500">
          <g opacity={old}>
            <path d={OLD_SHIP} fill="rgba(220,211,184,0.25)" stroke={colors.parchment} strokeWidth={4} />
            <text x={350} y={215} textAnchor="middle" fontFamily={fonts.serif} fontSize={28} fill={colors.parchment}>
              THE LAST SHIP
            </text>
          </g>
          <g transform={`translate(${interpolate(slide, [0, 1], [900, 0])} 0)`} opacity={Math.min(1, slide * 3)}>
            <path d={VASA_SHIP} fill="rgba(217,119,6,0.18)" stroke={colors.orange} strokeWidth={5} />
            {[0, 1].map((row) =>
              Array.from({ length: 11 }, (_, i) => (
                <rect key={`${row}-${i}`} x={150 + i * 38} y={70 + row * 40} width={16} height={16} fill={colors.orange} />
              )),
            )}
            <text x={70} y={-70} textAnchor="middle" fontFamily={fonts.serif} fontSize={30} fontWeight={700} fill={colors.orange}>
              VASA
            </text>
          </g>
          {/* Where they differ: the extra height */}
          <g opacity={mismatch}>
            <path d="M 0 20 L 80 30 L 120 60 L 160 55 L 140 -40 L 20 -55 L 0 -50 Z" fill="rgba(192,57,43,0.55)" />
            <rect x={150} y={150} width={420} height={20} fill="rgba(192,57,43,0.55)" />
          </g>
        </svg>
      </Centered>
      <AbsoluteFill style={{ alignItems: "center", top: 120 }}>
        <div style={{ height: "fit-content" }}>
          <Stamp text="NEW SHIP ≠ OLD SHIP" from={beat} size={60} rotate={-3} />
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Camera for the cross-section diagrams: three-quarter front view with a slow drift. */
const sectionCam = (f: number, dur: number, closer = 0): CameraSpec => ({
  position: mix3(ramp(f, 0, dur), [3.4 - closer, 1.6, 7.2 - closer * 2], [2.4 - closer, 1.4, 6.6 - closer * 2]),
  target: [0, 0.35, 0],
  fov: 38,
});

/** Shot 26: one gun deck, then Vasa's second deck drops in on top. */
export const Shot26: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(26);
  const beat = shot.beats[0].at;
  const cam = sectionCam(f, shot.durationInFrames);
  const second = f >= beat - 2;
  const drop = 1 - ramp(f, beat - 2, beat + 18, Easing.out(Easing.bounce));
  const lowerGlow = ramp(f, 10, 30) * (f < beat ? 1 : 1 - ramp(f, beat, beat + 10));
  const upperGlow = second ? ramp(f, beat + 10, beat + 24) : 0;
  const pl = toScreen(cam, [SECTION.half(DECKS.lower) - 0.3, DECKS.lower, 0.7]);
  const pu = toScreen(cam, [SECTION.half(DECKS.upper) - 0.3, DECKS.upper, 0.7]);
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky={STUDIO_SKY} fog="#0b1329" studio>
        <HullSection gunDecks={second ? 2 : 1} upperDrop={drop} lowerGlow={lowerGlow} upperGlow={upperGlow} />
      </Scene3D>
      <AbsoluteFill style={{ opacity: f < beat ? 1 : 1 - ramp(f, beat, beat + 8) }}>
        <Label text="1 GUN DECK" sub="the usual design" x={pl[0] + 420} y={pl[1] + 120} pinX={pl[0]} pinY={pl[1]} from={14} fontSize={46} />
      </AbsoluteFill>
      {second ? (
        <Label text="2 GUN DECKS" sub="Vasa" x={pu[0] + 420} y={pu[1] - 160} pinX={pu[0]} pinY={pu[1]} from={beat + 14} fontSize={50} />
      ) : null}
    </AbsoluteFill>
  );
};

/** Shot 27: the bronze glows, weight arrows push down, high above the waterline. */
export const Shot27: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(27);
  const cam = sectionCam(f + 170, shot.durationInFrames + 170, 0.4);
  const glow = ramp(f, local(27, "S38:bronze") - 6, local(27, "S38:bronze") + 10) * (0.7 + 0.3 * Math.sin(f / 5));
  const arrows = ramp(f, local(27, "S38:high") - 4, local(27, "S38:high") + 12);
  const guns = [1, -1].flatMap((side) =>
    [DECKS.lower, DECKS.upper].map((y) => toScreen(cam, [side * (SECTION.half(y) - 0.2), y + 0.25, 0.7])),
  );
  const wl = toScreen(cam, [SECTION.half(0) + 0.4, 0, 0.7]);
  const up = toScreen(cam, [SECTION.half(DECKS.upper) + 0.4, DECKS.upper, 0.7]);
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky={STUDIO_SKY} fog="#0b1329" studio>
        <HullSection gunDecks={2} gunsGlow={glow} upperGlow={glow * 0.5} />
      </Scene3D>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <defs>
          <marker id="down" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="4" markerHeight="4" orient="auto">
            <path d="M0 0 L10 5 L0 10 Z" fill={colors.redBright} />
          </marker>
        </defs>
        {guns.map(([x, y], i) => (
          <line
            key={i}
            x1={x}
            y1={y - 40}
            x2={x}
            y2={y - 40 + 110 * arrows}
            stroke={colors.redBright}
            strokeWidth={10}
            markerEnd={arrows > 0.2 ? "url(#down)" : undefined}
            opacity={arrows}
          />
        ))}
        {/* Height above the waterline */}
        <g opacity={arrows}>
          <line x1={wl[0] + 40} y1={wl[1]} x2={up[0] + 40} y2={up[1]} stroke={colors.orange} strokeWidth={4} />
          <line x1={wl[0] + 20} y1={wl[1]} x2={wl[0] + 60} y2={wl[1]} stroke={colors.orange} strokeWidth={4} />
          <line x1={up[0] + 20} y1={up[1]} x2={up[0] + 60} y2={up[1]} stroke={colors.orange} strokeWidth={4} />
          <text x={wl[0] + 80} y={wl[1] + 10} fontFamily={fonts.mono} fontSize={28} fill={colors.white}>
            WATERLINE
          </text>
        </g>
      </svg>
      <AbsoluteFill style={{ alignItems: "center", top: 100 }}>
        <div style={{ height: "fit-content" }}>
          <ParchmentCard from={local(27, "S38:bronze")} style={{ fontSize: 50, fontWeight: 700, letterSpacing: 4, padding: "12px 34px" }}>
            BRONZE · HIGH UP
          </ParchmentCard>
        </div>
      </AbsoluteFill>
      <DataBox
        from={local(27, "S38:bronze") + 6}
        rows={[
          { label: "MAIN GUNS", value: "48" },
          { label: "TYPE", value: "24-POUNDER" },
          { label: "METAL", value: "BRONZE", color: colors.orange },
        ]}
      />
    </AbsoluteFill>
  );
};

/** Shot 28: the shipyard at dusk; Hybertsson's label greys out. */
export const Shot28: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(28);
  const t = (f + shot.from) / 30;
  const cam: CameraSpec = {
    position: mix3(ramp(f, 0, shot.durationInFrames), [13, 4.2, 15], [11.5, 3.8, 13]),
    target: [3, 1.6, 2],
    fov: 40,
  };
  const henrik: V3 = [6.2, 0.15, 5.2];
  const ph = toScreen(cam, [henrik[0], 1.9, henrik[2]]);
  const diesAt = local(28, "S39:dies");
  const grey = ramp(f, diesAt, diesAt + 18);
  return (
    <AbsoluteFill>
      <Scene3D
        camera={cam}
        sky="linear-gradient(180deg, #2a2f55 0%, #6b5a7a 40%, #d38a5c 64%, #e7a96b 100%)"
        fog="#b98468"
      >
        <Water t={t} color="#3a4a55" />
        <Harbor />
        <Shipyard />
        <group position={[0, YARD_SHIP_Y, 0]}>
          <Ship build={0.55} sailsSet={0} />
        </group>
        <Person position={henrik} coat="#2c2a3a" rotY={-0.6} />
      </Scene3D>
      <AbsoluteFill style={{ background: `rgba(11,19,41,${0.35 * grey})` }} />
      <DateBox text="1627 · STOCKHOLM" from={6} />
      <AbsoluteFill style={{ filter: `grayscale(${grey})`, opacity: 1 - 0.45 * grey }}>
        <Label
          text="HENRIK HYBERTSSON"
          sub={grey > 0.5 ? "Master shipwright · died 1627" : "Master shipwright"}
          x={ph[0] - 420}
          y={ph[1] + 60}
          pinX={ph[0]}
          pinY={ph[1]}
          from={Math.max(10, local(28, "S39:hybertsson") - 4)}
          fontSize={44}
        />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const CheckRow: React.FC<{ text: string; from: number; ok: boolean }> = ({ text, from, ok }) => {
  const p = useEnter(from, 14, 14);
  const mark = useEnter(from + 8, 10, 12);
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 30, opacity: p, translate: `${interpolate(p, [0, 1], [-40, 0])}px 0px` }}>
      <div
        style={{
          width: 70,
          height: 70,
          border: `4px solid ${colors.ink}`,
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          fontSize: 64,
          fontWeight: 700,
          color: ok ? "#2e7d32" : colors.redBright,
          fontFamily: fonts.sans,
        }}
      >
        <span style={{ opacity: mark, scale: String(interpolate(mark, [0, 1], [2, 1])) }}>{ok ? "✓" : "✗"}</span>
      </div>
      <div style={{ fontFamily: fonts.mono, fontSize: 52, fontWeight: 600 }}>{text}</div>
    </div>
  );
};

/** Shot 29: checklist: Hein Jacobsson takes over. */
export const Shot29: React.FC = () => {
  const head = useEnter(local(29, "S40:hein") - 6, 200, 18);
  return (
    <GridBackground>
      <Centered>
        <div style={{ opacity: head, translate: `0px ${interpolate(head, [0, 1], [60, 0])}px`, rotate: "-1deg" }}>
          <ParchmentCard style={{ padding: "40px 70px 50px", minWidth: 1000 }}>
            <div style={{ fontSize: 34, letterSpacing: 8, opacity: 0.7 }}>NEW PROJECT LEAD</div>
            <div style={{ fontSize: 72, fontWeight: 700, letterSpacing: 3 }}>HEIN JACOBSSON TAKES OVER</div>
            <div style={{ height: 3, background: colors.ink, margin: "14px 0 34px" }} />
            <div style={{ display: "flex", flexDirection: "column", gap: 26 }}>
              <CheckRow text="DESIGNED IT" from={local(29, "S40:design")} ok={false} />
              <CheckRow text="CAN CHECK IT" from={local(29, "S40:check")} ok={false} />
              <CheckRow text="KING WAITING" from={local(29, "S40:king")} ok />
            </div>
          </ParchmentCard>
        </div>
      </Centered>
    </GridBackground>
  );
};

/** Shot 30: handover folder opens empty; the deadline stays pinned. */
export const Shot30: React.FC = () => {
  const f = useCurrentFrame();
  const folder = useEnter(0, 200, 20);
  const open = ramp(f, local(30, "S42:documentation") - 8, local(30, "S42:documentation") + 10);
  const cal = useEnter(local(30, "S42:deadline") - 4, 14, 16);
  const circle = ramp(f, local(30, "S42:deadline") + 10, local(30, "S42:deadline") + 30);
  return (
    <GridBackground>
      {/* Folder */}
      <div
        style={{
          position: "absolute",
          left: 220,
          top: 240,
          width: 760,
          height: 540,
          opacity: folder,
          translate: `${interpolate(folder, [0, 1], [-300, 0])}px 0px`,
          rotate: "-2deg",
        }}
      >
        <div style={{ position: "absolute", inset: 0, background: "#b8945a", border: `2px solid ${colors.ink}` }} />
        <div style={{ position: "absolute", top: -40, left: 30, width: 240, height: 42, background: "#b8945a", border: `2px solid ${colors.ink}`, borderBottom: "none" }} />
        <div
          style={{
            position: "absolute",
            inset: "30px 36px",
            background: colors.parchment,
            border: `2px solid ${colors.ink}`,
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
            fontFamily: fonts.mono,
            fontSize: 48,
            color: "#8c7f5f",
          }}
        >
          (EMPTY)
        </div>
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: "#c9a466",
            border: `2px solid ${colors.ink}`,
            transformOrigin: "left center",
            transform: `perspective(2400px) rotateY(${-open * 120}deg)`,
            backfaceVisibility: "hidden",
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
            fontFamily: fonts.mono,
            fontSize: 50,
            fontWeight: 600,
            letterSpacing: 4,
            color: colors.ink,
          }}
        >
          HANDOVER DOCS
        </div>
      </div>
      {/* Deadline calendar */}
      <div
        style={{
          position: "absolute",
          right: 220,
          top: 230,
          width: 560,
          opacity: cal,
          translate: `0px ${interpolate(cal, [0, 1], [-80, 0])}px`,
          rotate: "2deg",
        }}
      >
        <ParchmentCard style={{ padding: "20px 28px 28px" }}>
          <div style={{ textAlign: "center", fontSize: 44, fontWeight: 700, letterSpacing: 4 }}>AUGUST 1628</div>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(7, 1fr)", gap: 6, marginTop: 14, fontFamily: fonts.mono, fontSize: 28 }}>
            {Array.from({ length: 31 }, (_, i) => (
              <div key={i} style={{ textAlign: "center", position: "relative", padding: 6 }}>
                {i + 1}
                {i === 9 ? (
                  <svg width={70} height={60} style={{ position: "absolute", left: -6, top: -6 }}>
                    <ellipse cx={35} cy={30} rx={30} ry={24} fill="none" stroke={colors.redBright} strokeWidth={5} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - circle} />
                  </svg>
                ) : null}
              </div>
            ))}
          </div>
          {/* Pin */}
          <div style={{ position: "absolute", top: -14, left: "50%", width: 28, height: 28, borderRadius: 14, background: colors.redBright, border: `3px solid ${colors.white}` }} />
        </ParchmentCard>
        <div style={{ marginTop: 26, display: "flex", justifyContent: "center" }}>
          <Stamp text="DEADLINE: UNCHANGED" from={local(30, "S42:inch") - 6} size={42} rotate={-4} />
        </div>
      </div>
    </GridBackground>
  );
};

/* ---------- Rulers (shots 31–35) ---------- */

/** 1600s units: Swedish foot ≈ 29.69 cm (12 inches); Amsterdam foot ≈ 28.31 cm (11 inches). */
const PX_PER_CM = 34;
const RULERS = [
  { name: "SWEDISH FOOT", cm: 29.69, inches: 12 },
  { name: "SWEDISH FOOT", cm: 29.69, inches: 12 },
  { name: "AMSTERDAM FOOT", cm: 28.31, inches: 11 },
  { name: "AMSTERDAM FOOT", cm: 28.31, inches: 11 },
];
/** Where each ruler lies when scattered on the table. */
const SCATTER = [
  { x: 220, y: 300, r: -10 },
  { x: 780, y: 400, r: 7 },
  { x: 300, y: 620, r: 4 },
  { x: 820, y: 730, r: -6 },
];

const Ruler: React.FC<{ i: number; aligned: number; appear: number; label: number; diff: number }> = ({ i, aligned, appear, label, diff }) => {
  const r = RULERS[i];
  const w = r.cm * PX_PER_CM;
  const s = SCATTER[i];
  const ax = 400;
  const ay = 300 + i * 150;
  const x = interpolate(aligned, [0, 1], [s.x, ax]);
  const y = interpolate(aligned, [0, 1], [s.y, ay]);
  const rot = interpolate(aligned, [0, 1], [s.r, 0]);
  const amsterdam = i >= 2;
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y + interpolate(appear, [0, 1], [-900, 0]),
        width: w,
        height: 80,
        rotate: `${rot}deg`,
        transformOrigin: "left center",
        background: amsterdam ? "#c49a5e" : "#b88a4e",
        border: `2px solid ${colors.ink}`,
        boxShadow: "5px 7px 0 rgba(0,0,0,0.35)",
      }}
    >
      {Array.from({ length: r.inches + 1 }, (_, k) => (
        <div key={k} style={{ position: "absolute", left: (k / r.inches) * (w - 2), top: 0, width: 3, height: k % 6 === 0 ? 40 : 26, background: colors.ink }} />
      ))}
      <div style={{ position: "absolute", left: 18, bottom: 6, fontFamily: fonts.mono, fontSize: 24, fontWeight: 600, color: colors.ink, opacity: label }}>
        {r.name} · {r.inches} INCHES
      </div>
      {amsterdam ? (
        <div
          style={{
            position: "absolute",
            left: w,
            top: -4,
            width: (RULERS[0].cm - r.cm) * PX_PER_CM * diff,
            height: 84,
            background: "rgba(192,57,43,0.75)",
          }}
        />
      ) : null}
    </div>
  );
};

const RulerTable: React.FC<{
  appear?: (i: number) => number;
  aligned?: number;
  labels?: { swedish: number; amsterdam: number };
  diff?: number;
  children?: React.ReactNode;
}> = ({ appear = () => 1, aligned = 0, labels = { swedish: 0, amsterdam: 0 }, diff = 0, children }) => (
  <AbsoluteFill style={{ background: "#4a3324" }}>
    <AbsoluteFill
      style={{
        backgroundImage: "repeating-linear-gradient(90deg, rgba(0,0,0,0.08) 0 3px, transparent 3px 46px)",
      }}
    />
    {RULERS.map((_, i) => (
      <Ruler key={i} i={i} appear={appear(i)} aligned={aligned} label={i < 2 ? labels.swedish : labels.amsterdam} diff={diff} />
    ))}
    {children}
  </AbsoluteFill>
);

/** Shot 31: "one more detail": four rulers slide onto the table. */
export const Shot31: React.FC = () => {
  const f = useCurrentFrame();
  const fourAt = local(31, "S44:four");
  const tag = useEnter(4, 200, 18);
  return (
    <RulerTable appear={(i) => ramp(f, fourAt - 6 + i * 6, fourAt + 12 + i * 6, Easing.out(Easing.cubic))}>
      <div style={{ position: "absolute", left: 80, top: 80, opacity: tag }}>
        <ParchmentCard style={{ fontFamily: fonts.mono, fontSize: 34, padding: "10px 24px" }}>FOUND ON THE WRECK</ParchmentCard>
      </div>
      <DataBox from={fourAt + 20} rows={[{ label: "RULERS", value: "4" }]} />
    </RulerTable>
  );
};

/** Shot 32: they line up: two Swedish feet, two Amsterdam feet, not the same length. */
export const Shot32: React.FC = () => {
  const f = useCurrentFrame();
  const aligned = ramp(f, 0, 40);
  const sw = ramp(f, local(32, "S45:swedish") - 4, local(32, "S45:swedish") + 10);
  const am = ramp(f, local(32, "S45:amsterdam") - 4, local(32, "S45:amsterdam") + 10);
  const diff = ramp(f, local(32, "S45:same") - 4, local(32, "S45:same") + 16);
  return (
    <RulerTable aligned={aligned} labels={{ swedish: sw, amsterdam: am }} diff={diff}>
      <DataBox
        from={local(32, "S45:swedish")}
        rows={[
          { label: "SWEDISH FOOT", value: "≈ 11.7 in" },
          { label: "AMSTERDAM FOOT", value: "≈ 11.1 in", color: am > 0.5 ? colors.orange : undefined },
          { label: "DIFFERENCE", value: diff > 0.5 ? "≈ 0.5 in" : " ", color: colors.redBright },
        ]}
      />
    </RulerTable>
  );
};

/** Shot 33: front-on hull section, one side thicker (exaggerated). */
export const Shot33: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(33);
  const asym = ramp(f, 10, 45);
  const cam: CameraSpec = {
    position: mix3(ramp(f, 0, shot.durationInFrames), [0.6, 0.6, 7.4], [0.2, 0.5, 6.8]),
    target: [0, 0.2, 0],
    fov: 38,
  };
  const pPort = toScreen(cam, [-SECTION.half(0.6) + 0.1, 0.6, 0.7]);
  const pStar = toScreen(cam, [SECTION.half(0.6) - 0.05, 0.6, 0.7]);
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky={STUDIO_SKY} fog="#0b1329" studio>
        <HullSection gunDecks={2} asym={asym} />
      </Scene3D>
      <Label text="THICKER" x={pPort[0] - 140} y={pPort[1] - 260} pinX={pPort[0]} pinY={pPort[1]} from={local(33, "S46:thicker")} fontSize={40} />
      <Label text="THINNER" x={pStar[0] + 140} y={pStar[1] - 260} pinX={pStar[0]} pinY={pStar[1]} from={local(33, "S46:thicker") + 10} fontSize={40} />
      <AbsoluteFill style={{ alignItems: "center", top: 90 }}>
        <div style={{ height: "fit-content", textAlign: "center" }}>
          <ParchmentCard from={local(33, "S46:thicker") + 16} style={{ fontSize: 50, fontWeight: 700, letterSpacing: 4, padding: "12px 34px" }}>
            ASYMMETRIC HULL
            <div style={{ fontSize: 26, fontWeight: 500, fontStyle: "italic", letterSpacing: 1 }}>difference exaggerated for clarity</div>
          </ParchmentCard>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Shot 34: rulers with a question mark: a theory, not proven. */
export const Shot34: React.FC = () => {
  const f = useCurrentFrame();
  const q = useEnter(local(34, "S48:units") - 10, 12, 20);
  return (
    <RulerTable aligned={1} labels={{ swedish: 1, amsterdam: 1 }} diff={1}>
      <AbsoluteFill style={{ background: `rgba(11,19,41,${0.35 * ramp(f, 0, 20)})` }} />
      <div
        style={{
          position: "absolute",
          right: 200,
          top: 180,
          fontFamily: fonts.serif,
          fontWeight: 700,
          fontSize: 520,
          lineHeight: 1,
          color: colors.parchment,
          opacity: q,
          scale: String(interpolate(q, [0, 1], [0.6, 1])),
          textShadow: "10px 12px 0 rgba(0,0,0,0.4)",
        }}
      >
        ?
      </div>
      <AbsoluteFill style={{ alignItems: "center", top: 70 }}>
        <div style={{ height: "fit-content" }}>
          <Stamp text="THEORY · NOT PROVEN" from={local(34, "S47:prove")} size={58} rotate={-3} />
        </div>
      </AbsoluteFill>
    </RulerTable>
  );
};

/** Shot 35: a chill: frost creeps in over the rulers. */
export const Shot35: React.FC = () => {
  const f = useCurrentFrame();
  const frost = ramp(f, 0, 70, Easing.out(Easing.quad));
  return (
    <RulerTable aligned={1} labels={{ swedish: 1, amsterdam: 1 }} diff={1}>
      <AbsoluteFill style={{ background: "rgba(11,19,41,0.35)" }} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <defs>
          <filter id="frost" x="0" y="0" width="100%" height="100%">
            <feTurbulence type="fractalNoise" baseFrequency="0.012 0.02" numOctaves={4} seed={7} />
            <feColorMatrix type="matrix" values="0 0 0 0 0.85  0 0 0 0 0.93  0 0 0 0 1  0 0 0 1.6 -0.55" />
          </filter>
          <radialGradient id="frostMask" cx="50%" cy="50%" r="75%">
            <stop offset={`${interpolate(frost, [0, 1], [100, 30])}%`} stopColor="black" />
            <stop offset="100%" stopColor="white" />
          </radialGradient>
          <mask id="edges">
            <rect width={1920} height={1080} fill="url(#frostMask)" />
          </mask>
        </defs>
        <rect width={1920} height={1080} filter="url(#frost)" mask="url(#edges)" opacity={0.95} />
      </svg>
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse at center, rgba(0,0,0,0) ${interpolate(frost, [0, 1], [60, 32])}%, rgba(5,10,25,0.8) 100%)`,
        }}
      />
    </RulerTable>
  );
};
