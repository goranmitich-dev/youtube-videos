import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { cueFrame, shotByNumber } from "../data";
import { colors, fonts } from "../theme";
import { GridBackground, ParchmentCard, useEnter } from "../ui";

const local = (n: number, cue: string) => cueFrame(cue) - shotByNumber(n).from;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Hull profile in SVG (side view), used on the drafting table. */
const HULL_PATH =
  "M 120 300 C 160 380 260 430 420 440 L 900 440 C 1020 430 1080 380 1120 300 L 1160 250 L 1040 270 L 980 300 L 300 300 L 250 230 L 120 210 Z";

/** Shot 5: drafting table; a hull line draws itself, then BUILD · MANAGE · EXPLAIN cards. */
export const Shot5: React.FC = () => {
  const f = useCurrentFrame();
  const draw = interpolate(f, [4, 70], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const cards = [
    { text: "BUILD", cue: "S6:building" },
    { text: "MANAGE", cue: "S6:managing" },
    { text: "EXPLAIN WHY IT'S LATE", cue: "S6:explaining" },
  ];
  const dim = interpolate(f, [local(5, "S6:building") - 6, local(5, "S6:building") + 10], [1, 0.35], clamp);
  // Compass sweeps along the drawn line.
  const angle = interpolate(draw, [0, 1], [-40, 40]);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: dim }}>
        <svg width={1280} height={620} viewBox="0 0 1280 620">
          {/* paper */}
          <rect x={40} y={60} width={1200} height={500} fill={colors.parchment} stroke={colors.ink} strokeWidth={2} />
          {Array.from({ length: 23 }, (_, i) => (
            <line key={i} x1={90 + i * 50} y1={60} x2={90 + i * 50} y2={560} stroke="#b9ad8b" strokeWidth={1} />
          ))}
          <line x1={60} y1={370} x2={1220} y2={370} stroke={colors.swedenBlue} strokeWidth={2} strokeDasharray="10 8" opacity={draw} />
          <path
            d={HULL_PATH}
            fill="none"
            stroke={colors.ink}
            strokeWidth={4}
            pathLength={1}
            strokeDasharray={1}
            strokeDashoffset={1 - draw}
          />
          <text x={70} y={100} fontFamily={fonts.serif} fontSize={30} fontWeight={700} fill={colors.ink}>
            SHIP · SIDE ELEVATION
          </text>
          <text x={1210} y={395} textAnchor="end" fontFamily={fonts.mono} fontSize={20} fill={colors.swedenBlue} opacity={draw}>
            WATERLINE
          </text>
          {/* Compass */}
          <g transform={`translate(640 120) rotate(${angle})`}>
            <line x1={0} y1={0} x2={-60} y2={240} stroke="#555" strokeWidth={6} />
            <line x1={0} y1={0} x2={60} y2={240} stroke="#555" strokeWidth={6} />
            <circle r={14} fill={colors.goldDark} />
          </g>
        </svg>
      </AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "row", gap: 40 }}>
        {cards.map((c, i) => (
          <Card key={c.text} text={c.text} from={local(5, c.cue)} tilt={(i - 1) * 2.5} red={i === 2} />
        ))}
      </AbsoluteFill>
    </GridBackground>
  );
};

const Card: React.FC<{ text: string; from: number; tilt: number; red?: boolean }> = ({ text, from, tilt, red }) => {
  const p = useEnter(from, 14, 24);
  return (
    <div
      style={{
        opacity: Math.min(1, p * 2),
        translate: `0px ${interpolate(p, [0, 1], [-120, 0])}px`,
        rotate: `${tilt}deg`,
      }}
    >
      <ParchmentCard style={{ fontSize: 58, fontWeight: 700, letterSpacing: 4, color: red ? colors.red : colors.ink }}>
        {text}
      </ParchmentCard>
    </div>
  );
};

/** Shot 6: "HISTORY LESSON" gets a red strike-through. */
export const Shot6: React.FC = () => {
  const f = useCurrentFrame();
  const strikeAt = local(6, "S7:lesson") + 8;
  const strike = interpolate(f, [strikeAt, strikeAt + 10], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const shake = f > strikeAt && f < strikeAt + 8 ? Math.sin(f * 3) * 4 : 0;
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ position: "relative", translate: `${shake}px 0px` }}>
          <ParchmentCard from={local(6, "S7:history") - 10} style={{ fontSize: 110, fontWeight: 700, letterSpacing: 8, padding: "30px 70px" }}>
            HISTORY LESSON
          </ParchmentCard>
          <svg style={{ position: "absolute", inset: -20, overflow: "visible" }} width="100%" height="100%">
            <line
              x1="2%"
              y1="62%"
              x2={`${2 + 96 * strike}%`}
              y2={`${62 - 22 * strike}%`}
              stroke={colors.redBright}
              strokeWidth={16}
              strokeLinecap="round"
              opacity={strike > 0 ? 1 : 0}
            />
          </svg>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Shot 7: a case file slides in and opens: PROJECT POST-MORTEM. */
export const Shot7: React.FC = () => {
  const f = useCurrentFrame();
  const slide = useEnter(0, 200, 22);
  const open = interpolate(f, [local(7, "S8:project") - 4, local(7, "S8:project") + 14], [0, 1], {
    ...clamp,
    easing: Easing.inOut(Easing.cubic),
  });
  const stamp = useEnter(local(7, "S9"), 12, 16);
  const rows = [
    ["PROJECT", "VASA"],
    ["CLIENT", "KING GUSTAV II ADOLF"],
    ["BUILDER", "STOCKHOLM NAVAL YARD"],
    ["STATUS", "SANK"],
  ];
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div
          style={{
            position: "relative",
            width: 1100,
            height: 640,
            translate: `${interpolate(slide, [0, 1], [-1400, 0])}px 0px`,
            rotate: `${interpolate(slide, [0, 1], [-6, -1.5])}deg`,
          }}
        >
          {/* Folder back */}
          <div style={{ position: "absolute", inset: 0, background: "#b8945a", border: `2px solid ${colors.ink}`, boxShadow: "10px 14px 0 rgba(0,0,0,0.35)" }} />
          <div style={{ position: "absolute", top: -44, left: 40, width: 280, height: 46, background: "#b8945a", border: `2px solid ${colors.ink}`, borderBottom: "none" }} />
          {/* Sheet */}
          <div
            style={{
              position: "absolute",
              inset: "40px 50px",
              background: colors.parchment,
              border: `2px solid ${colors.ink}`,
              padding: "40px 56px",
              fontFamily: fonts.serif,
              color: colors.ink,
            }}
          >
            <div style={{ fontSize: 66, fontWeight: 700, letterSpacing: 4 }}>PROJECT POST-MORTEM</div>
            <div style={{ height: 3, background: colors.ink, margin: "14px 0 26px" }} />
            {rows.map(([k, v]) => (
              <div key={k} style={{ display: "flex", fontFamily: fonts.mono, fontSize: 38, lineHeight: 1.6 }}>
                <span style={{ width: 260, opacity: 0.65 }}>{k}:</span>
                <span style={{ fontWeight: 600, color: k === "STATUS" ? colors.red : colors.ink }}>{v}</span>
              </div>
            ))}
            <div
              style={{
                position: "absolute",
                right: 60,
                bottom: 50,
                border: `6px solid ${colors.redBright}`,
                color: colors.redBright,
                fontFamily: fonts.mono,
                fontWeight: 600,
                fontSize: 44,
                padding: "6px 22px",
                rotate: "-12deg",
                opacity: stamp,
                scale: String(interpolate(stamp, [0, 1], [1.8, 1])),
              }}
            >
              LET'S DO ONE
            </div>
          </div>
          {/* Folder cover opening (scaleX toward the spine on the left) */}
          <div
            style={{
              position: "absolute",
              inset: 0,
              background: "#c9a466",
              border: `2px solid ${colors.ink}`,
              transformOrigin: "left center",
              transform: `perspective(2400px) rotateY(${-open * 115}deg)`,
              backfaceVisibility: "hidden",
              display: "flex",
              justifyContent: "center",
              alignItems: "center",
              fontFamily: fonts.mono,
              fontSize: 54,
              fontWeight: 600,
              color: colors.ink,
              letterSpacing: 6,
            }}
          >
            CASE FILE · 1628
          </div>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

export const Crown: React.FC<{ size: number }> = ({ size }) => (
  <svg width={size} height={size * 0.75} viewBox="0 0 120 90">
    <path d="M10 80 L 4 22 L 34 48 L 60 8 L 86 48 L 116 22 L 110 80 Z" fill={colors.gold} stroke={colors.ink} strokeWidth={4} strokeLinejoin="round" />
    <rect x={10} y={72} width={100} height={12} fill={colors.goldDark} stroke={colors.ink} strokeWidth={4} />
    {[4, 60, 116].map((x, i) => (
      <circle key={x} cx={x} cy={i === 1 ? 8 : 22} r={7} fill={colors.redBright} stroke={colors.ink} strokeWidth={3} />
    ))}
  </svg>
);

/** Shot 8: three tabs on their words: PHYSICS · PEOPLE · THE KING (with a crown), then MORE CANNONS. */
export const Shot8: React.FC = () => {
  const tabs = [
    { text: "PHYSICS", cue: "S10:physics" },
    { text: "PEOPLE", cue: "S10:people" },
    { text: "THE KING", cue: "S10:king" },
  ];
  const cannons = useEnter(local(8, "S10:cannons"), 10, 16);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "row", gap: 46, paddingBottom: 60 }}>
        {tabs.map((t, i) => (
          <Tab key={t.text} text={t.text} from={local(8, t.cue)} crown={i === 2} />
        ))}
      </AbsoluteFill>
      <AbsoluteFill style={{ alignItems: "center", top: 690 }}>
        <div
          style={{
            opacity: cannons,
            scale: String(interpolate(cannons, [0, 1], [1.6, 1])),
            rotate: "-3deg",
            background: colors.red,
            color: colors.white,
            fontFamily: fonts.mono,
            fontWeight: 600,
            fontSize: 52,
            padding: "10px 30px",
            border: `3px solid ${colors.white}`,
            letterSpacing: 4,
            height: "fit-content",
          }}
        >
          MORE CANNONS
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

const Tab: React.FC<{ text: string; from: number; crown?: boolean }> = ({ text, from, crown }) => {
  const p = useEnter(from, 14, 20);
  return (
    <div style={{ opacity: Math.min(1, p * 2), translate: `0px ${interpolate(p, [0, 1], [60, 0])}px`, position: "relative" }}>
      {crown ? (
        <div style={{ position: "absolute", top: -112, left: "50%", translate: "-50% 0px" }}>
          <Crown size={130} />
        </div>
      ) : null}
      <ParchmentCard style={{ fontSize: 64, fontWeight: 700, letterSpacing: 5, minWidth: 360, textAlign: "center" }}>
        {text}
      </ParchmentCard>
    </div>
  );
};
