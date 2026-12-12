import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { cueFrame, shotByNumber } from "../data";
import { BeachScene, camAt } from "../three/Beach";
import { colors, fonts } from "../theme";
import { Doc, Stamp, TimelineBar } from "./cards";
import { at, beatAt, Blueprint, ramp, shotLen, TopTag } from "./common";

const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const OUT = "#14161c";

/** 120: Florida passes a new law in 2022. */
const Shot120: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <Doc
        title="Florida Condominium Safety Law"
        sub="SENATE BILL 4-D · SIGNED MAY 2022"
        p={ramp(f, 0, 12)}
        w={1300}
        size={34}
        rows={[
          { text: "Milestone inspections", at: 20 },
          { text: "Structural reserve studies", at: 32 },
        ]}
      />
      <TopTag from={4} size={46} top={60}>
        FLORIDA · 2022
      </TopTag>
    </Blueprint>
  );
};

/** 121: inspection at 30 years, then every 10. */
const Shot121: React.FC = () => {
  const f = useCurrentFrame();
  const t = at(121, "S173:thirty");
  const e = at(121, "S173:ten");
  return (
    <Blueprint>
      {/* a building, three stories and up */}
      <svg
        width={1920}
        height={1080}
        style={{ position: "absolute", opacity: ramp(f, 2, 12) }}
      >
        <rect
          x={160}
          y={150}
          width={170}
          height={250}
          fill={colors.concrete}
          stroke={OUT}
          strokeWidth={5}
        />
        {[0, 1, 2, 3, 4].map((r) =>
          [0, 1, 2].map((c) => (
            <rect
              key={`${r}-${c}`}
              x={180 + c * 52}
              y={170 + r * 44}
              width={30}
              height={28}
              fill="#3d5a80"
            />
          )),
        )}
        <text
          x={245}
          y={440}
          textAnchor="middle"
          fontFamily={fonts.mono}
          fontWeight={600}
          fontSize={28}
          fill={colors.white}
        >
          3+ STORIES
        </text>
      </svg>
      <TimelineBar
        x0={220}
        x1={1700}
        y={620}
        p={ramp(f, 4, 24)}
        ticks={[
          { at: 0, label: "BUILT", color: colors.white },
          {
            at: 0.5,
            label: "30 YRS · INSPECT",
            color: colors.gold,
            p: ramp(f, t, t + 10),
          },
          {
            at: 0.667,
            label: "40",
            color: colors.gold,
            p: ramp(f, e, e + 10),
            above: true,
          },
          {
            at: 0.833,
            label: "50",
            color: colors.gold,
            p: ramp(f, e + 8, e + 18),
          },
          {
            at: 1,
            label: "60",
            color: colors.gold,
            p: ramp(f, e + 16, e + 26),
            above: true,
          },
        ]}
      />
      <TopTag from={t} size={44} top={60}>
        INSPECTION AT 30 YEARS · THEN EVERY 10
      </TopTag>
    </Blueprint>
  );
};

/** 122: the reserve jar fills; the engineer's report arrives and is paid. */
const Shot122: React.FC = () => {
  const f = useCurrentFrame();
  const r = at(122, "S174:report");
  const fill = ramp(f, 6, r - 6);
  const pay = ramp(f, r + 12, r + 30);
  const level = fill * (1 - pay * 0.6);
  return (
    <Blueprint>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {/* jar */}
        <rect
          x={560}
          y={380 + (1 - level) * 380}
          width={320}
          height={level * 380}
          fill="#5fae6e"
          opacity={0.85}
        />
        {Array.from({ length: Math.round(level * 9) }, (_, i) => (
          <ellipse
            key={i}
            cx={720}
            cy={740 - i * 40}
            rx={130}
            ry={14}
            fill="#e5b84c"
            stroke={OUT}
            strokeWidth={3}
          />
        ))}
        <path
          d="M 540 320 L 540 780 Q 540 800 560 800 L 880 800 Q 900 800 900 780 L 900 320"
          fill="none"
          stroke={colors.white}
          strokeWidth={8}
        />
        <rect
          x={520}
          y={300}
          width={400}
          height={30}
          fill="#8e9399"
          stroke={OUT}
          strokeWidth={4}
        />
        <text
          x={720}
          y={860}
          textAnchor="middle"
          fontFamily={fonts.mono}
          fontWeight={600}
          fontSize={32}
          fill={colors.white}
        >
          RESERVES
        </text>
      </svg>
      <Doc
        title="Engineer's Report"
        sub="STRUCTURAL REPAIRS"
        x={1320}
        y={500}
        w={640}
        size={30}
        p={ramp(f, r - 4, r + 10)}
        rot={2}
        rows={[{ text: "Repairs: funded", at: r + 10 }]}
      />
      <Stamp
        text="PAID"
        at={r + 12}
        x={1320}
        y={720}
        size={70}
        color="#1f7a4a"
      />
      <TopTag from={4} size={44} top={60}>
        RESERVES FOR STRUCTURAL REPAIRS
      </TopTag>
    </Blueprint>
  );
};

/** 123: NIST's final report, still being written. */
const Shot123: React.FC = () => {
  const f = useCurrentFrame();
  const c = at(123, "S175:codes");
  const i = at(123, "S175:inspect");
  return (
    <Blueprint>
      <Doc
        title="NIST Final Report"
        sub="CHAMPLAIN TOWERS SOUTH · RECOMMENDATIONS"
        p={ramp(f, 0, 12)}
        w={1300}
        size={34}
        rows={[
          { text: "Building codes", at: c },
          { text: "Inspecting older buildings", at: i },
        ]}
      />
      <Stamp
        text="IN PROGRESS"
        at={14}
        x={960}
        y={700}
        size={64}
        color={colors.gold}
      />
    </Blueprint>
  );
};

/** A low sun on the horizon (half disc above the waterline). */
const SunDisc: React.FC<{ rise: number }> = ({ rise }) => (
  <div
    style={{
      position: "absolute",
      left: 0,
      top: 0,
      width: 1920,
      height: 588,
      overflow: "hidden",
      pointerEvents: "none",
    }}
  >
    <div
      style={{
        position: "absolute",
        left: 1180 - 260,
        top: 588 - 260 - rise,
        width: 520,
        height: 520,
        borderRadius: "50%",
        background:
          "radial-gradient(circle, rgba(255,214,150,0.55) 0%, rgba(255,190,130,0.18) 35%, rgba(255,190,130,0) 70%)",
      }}
    />
    <div
      style={{
        position: "absolute",
        left: 1180 - 62,
        top: 588 - 62 - rise,
        width: 124,
        height: 124,
        borderRadius: "50%",
        background: "#ffd9a0",
      }}
    />
  </div>
);

/** The empty beach at sunrise, looking out to sea. */
const Sunrise: React.FC<{ d: number; f: number }> = ({ d, f }) => (
  <>
    <BeachScene
      mood="sunrise"
      tower={false}
      deck={false}
      neighbors={false}
      camera={camAt(
        { position: [36, 6, 5], target: [400, 16, 0], fov: 42 },
        { position: [52, 5, 5], target: [400, 16, 0], fov: 42 },
        d,
        f,
      )}
    />
    <SunDisc rise={Math.min(1, f / d) * 30} />
  </>
);

/** 124: every year on June 24, families gather to remember. */
const Shot124: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Sunrise d={shotLen(124) + shotLen(125)} f={f} />
      <TopTag from={10} size={44} top={60}>
        JUNE 24 · REMEMBERED EVERY YEAR
      </TopTag>
    </AbsoluteFill>
  );
};

/** 125: the name card at sunrise. */
const Shot125: React.FC = () => {
  const f = useCurrentFrame();
  const d = at(125, "S178");
  return (
    <AbsoluteFill>
      <Sunrise d={shotLen(124) + shotLen(125)} f={f + shotLen(124)} />
      <div
        style={{
          position: "absolute",
          left: 960,
          top: 420,
          translate: "-50% -50%",
          opacity: ramp(f, 2, 14),
          background: colors.parchment,
          padding: "40px 80px",
          textAlign: "center",
          boxShadow: "16px 18px 0 rgba(0,0,0,0.35)",
          border: "2px solid #b8ab84",
        }}
      >
        <div
          style={{
            fontFamily: fonts.serif,
            fontWeight: 700,
            fontSize: 72,
            color: colors.ink,
            letterSpacing: 3,
            whiteSpace: "nowrap",
          }}
        >
          CHAMPLAIN TOWERS SOUTH
        </div>
        <div
          style={{
            fontFamily: fonts.mono,
            fontWeight: 600,
            fontSize: 34,
            color: "#5a4a30",
            letterSpacing: 5,
            marginTop: 14,
          }}
        >
          SURFSIDE, FLORIDA
        </div>
        <div
          style={{
            fontFamily: fonts.mono,
            fontWeight: 600,
            fontSize: 40,
            color: colors.ink,
            letterSpacing: 5,
            marginTop: 20,
            opacity: ramp(f, d - 2, d + 10),
          }}
        >
          JUNE 24, 2021
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** 126: like and subscribe; thanks; quiet end-screen space with a fade. */
const Shot126: React.FC = () => {
  const f = useCurrentFrame();
  const s = shotByNumber(126);
  const b = beatAt(126, 0);
  const clickAt = (cue: string) => cueFrame(cue) - s.from;
  const end = shotLen(126);
  const demoOut = ramp(f, b + 40, b + 60);
  const fadeOut = interpolate(f, [end - 60, end - 10], [1, 0], C);
  return (
    <AbsoluteFill style={{ opacity: fadeOut }}>
      <BeachScene
        mood="sunrise"
        tower={false}
        deck={false}
        neighbors={false}
        camera={{ position: [52, 5, 5], target: [400, 16, 0], fov: 42 }}
      />
      <SunDisc rise={30} />
      <AbsoluteFill style={{ background: "rgba(5,8,20,0.5)" }} />
      <AbsoluteFill style={{ opacity: 1 - demoOut }}>
        <LikeSubscribe
          g={f}
          clicks={[
            clickAt("S179:like"),
            clickAt("S179:subscribe"),
            clickAt("S180:help"),
          ]}
          title="THANKS FOR WATCHING"
        />
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          justifyContent: "center",
          alignItems: "center",
          paddingBottom: 380,
          opacity: demoOut,
        }}
      >
        <div
          style={{
            fontFamily: fonts.serif,
            fontWeight: 700,
            fontSize: 90,
            color: colors.white,
            letterSpacing: 3,
          }}
        >
          THANKS FOR WATCHING
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const CH10: Record<number, React.FC> = {
  120: Shot120,
  121: Shot121,
  122: Shot122,
  123: Shot123,
  124: Shot124,
  125: Shot125,
  126: Shot126,
};
