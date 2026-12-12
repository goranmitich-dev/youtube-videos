import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { MapLabel, Pin, USMap } from "../../grid/shots/common";
import { project } from "../../grid/map";
import { colors, fonts } from "../theme";
import { Calendar, Clock } from "./cards";
import {
  at,
  beatAt,
  Blueprint,
  ramp,
  shotLen,
  Statement,
  TopTag,
} from "./common";
import { JointSection, PLAN, PlanView } from "./diagrams";
import { Dark } from "./kit";

const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Deep-navy night backdrop (never pure black). */
const Night: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill
    style={{
      background:
        "radial-gradient(ellipse at 50% 45%, #121c3a 0%, #0a1124 75%)",
    }}
  >
    {children}
  </AbsoluteFill>
);

/** Plan shots: the plan and its overlays, scaled down a little and moved down so tags fit above it. */
const PlanFrame: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ scale: "0.9", translate: "0px 60px" }}>
    {children}
  </AbsoluteFill>
);

/** A small car icon (plan view) moving along a path. */
const Car: React.FC<{ x: number; y: number; rot?: number; p?: number }> = ({
  x,
  y,
  rot = 0,
  p = 1,
}) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
    <g transform={`translate(${x} ${y}) rotate(${rot})`}>
      <rect
        x={-34}
        y={-18}
        width={68}
        height={36}
        rx={10}
        fill="#c9ccd3"
        stroke="#14161c"
        strokeWidth={4}
      />
      <rect x={4} y={-14} width={20} height={28} rx={4} fill="#4a5570" />
      <circle cx={36} cy={-10} r={5} fill="#ffe7a0" />
      <circle cx={36} cy={10} r={5} fill="#ffe7a0" />
    </g>
  </svg>
);

/** 75: nine minutes before: the last car drives into the garage. Nothing has fallen. */
const Shot75: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(75, 0);
  const t = ramp(f, 20, 100);
  // along Collins Avenue, then east into the garage ramp at the southwest
  const x =
    t < 0.6 ? 110 : interpolate(t, [0.6, 1], [110, PLAN.parking.x0 + 40], C);
  const y = t < 0.6 ? interpolate(t, [0, 0.6], [980, 690], C) : 690;
  const rot = t < 0.6 ? -90 : 0;
  return (
    <Night>
      <PlanFrame>
        <PlanView night glow={1} labels={0.7} />
        <Car x={x} y={y} rot={rot} p={1 - ramp(f, 104, 118)} />
      </PlanFrame>
      <Clock text="−9 MIN" sub="BEFORE THE COLLAPSE" from={4} />
      <TopTag from={b} size={44} top={40}>
        NOTHING HAD FALLEN YET
      </TopTag>
    </Night>
  );
};

/** Sound-wave arcs at a point. */
const Waves: React.FC<{ x: number; y: number; f: number; p: number }> = ({
  x,
  y,
  f,
  p,
}) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
    {[0, 1, 2].map((k) => {
      const ph = ((f / 30) * 0.8 + k / 3) % 1;
      return (
        <circle
          key={k}
          cx={x}
          cy={y}
          r={30 + ph * 110}
          fill="none"
          stroke={colors.garage}
          strokeWidth={5}
          opacity={1 - ph}
        />
      );
    })}
  </svg>
);

/** 76: crackling sounds; some thought it was renovation work. */
const Shot76: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Night>
      <PlanFrame>
        <PlanView night glow={1} labels={0.5} />
        <Waves x={760} y={620} f={f} p={ramp(f, 6, 20)} />
        <Waves x={1180} y={540} f={f + 17} p={ramp(f, 30, 44)} />
      </PlanFrame>
      <Clock text="−8 MIN" sub="BEFORE THE COLLAPSE" />
      <TopTag from={10} size={44} top={40}>
        CRACKLING SOUNDS
      </TopTag>
    </Night>
  );
};

/** 77: six minutes before: the parking area next to the deck drops into the garage. */
const Shot77: React.FC = () => {
  const f = useCurrentFrame();
  const d = at(77, "S110:dropped");
  return (
    <Night>
      <PlanFrame>
        <PlanView
          night
          glow={1}
          labels={0.5}
          parking={ramp(f, d - 4, d + 24)}
        />
      </PlanFrame>
      <Clock text="−6 MIN" sub="BEFORE THE COLLAPSE" />
      <TopTag from={d} size={42} top={40}>
        PARKING AREA DROPS INTO THE GARAGE
      </TopTag>
    </Night>
  );
};

/** A phone icon. */
const Phone: React.FC<{ x: number; y: number; p: number; f: number }> = ({
  x,
  y,
  p,
  f,
}) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
    <g
      transform={`translate(${x} ${y}) rotate(${Math.sin(f / 2) * 4 * (f % 40 < 16 ? 1 : 0)})`}
    >
      <rect
        x={-60}
        y={-110}
        width={120}
        height={220}
        rx={18}
        fill="#1c2236"
        stroke={colors.white}
        strokeWidth={6}
      />
      <rect x={-46} y={-86} width={92} height={150} rx={6} fill="#2a3352" />
      <text
        x={0}
        y={0}
        textAnchor="middle"
        fontFamily={fonts.mono}
        fontWeight={600}
        fontSize={34}
        fill={colors.white}
      >
        911
      </text>
    </g>
  </svg>
);

/** 78: 1:16:27 A.M., the first 911 call; the caller thought it was an earthquake. */
const Shot78: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(78, 0);
  return (
    <Night>
      <AbsoluteFill style={{ opacity: 0.35 }}>
        <PlanFrame>
          <PlanView night glow={1} labels={0} parking={1} />
        </PlanFrame>
      </AbsoluteFill>
      <Phone x={960} y={470} p={ramp(f, 4, 16)} f={f} />
      <Clock text="1:16:27 A.M." sub="FIRST 911 CALL" red from={2} />
      {f > b - 4 ? (
        <div
          style={{
            position: "absolute",
            left: 960,
            top: 690,
            translate: "-50% 0",
            fontFamily: fonts.serif,
            fontStyle: "italic",
            fontWeight: 600,
            fontSize: 64,
            color: colors.white,
            opacity: ramp(f, b, b + 12),
          }}
        >
          “an earthquake”
        </div>
      ) : null}
    </Night>
  );
};

/** 79: the pool deck goes, section after section, south to north. */
const Shot79: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(79, 0);
  const s = at(79, "S113:collapsed");
  return (
    <Night>
      <PlanFrame>
        <PlanView
          night
          glow={1}
          labels={0.5}
          parking={1}
          deck={ramp(f, s, s + 120, 0, PLAN.rows)}
        />
        <svg
          width={1920}
          height={1080}
          style={{ position: "absolute", opacity: ramp(f, s + 10, s + 24) }}
        >
          <line
            x1={1540}
            y1={820}
            x2={1540}
            y2={430}
            stroke={colors.garage}
            strokeWidth={8}
          />
          <path d="M 1516 450 L 1540 410 L 1564 450 Z" fill={colors.garage} />
          <text
            x={1570}
            y={640}
            fontFamily={fonts.mono}
            fontWeight={600}
            fontSize={28}
            fill={colors.garage}
            letterSpacing={2}
          >
            S → N
          </text>
        </svg>
      </PlanFrame>
      {f > b - 4
        ? [0, 1, 2, 3, 4].map((i) => {
            const q = ramp(f, b + i * 5, b + i * 5 + 10);
            return (
              <div
                key={i}
                style={{
                  position: "absolute",
                  left: 1530 + i * 60,
                  top: 120,
                  width: 26,
                  height: 64,
                  background: colors.white,
                  border: "3px solid #14161c",
                  rotate: `${q * 60}deg`,
                  transformOrigin: "bottom right",
                  opacity: ramp(f, b - 4, b + 4),
                }}
              />
            );
          })
        : null}
      <TopTag from={s} size={42} top={40}>
        {f < b ? "POOL DECK: SOUTH → NORTH" : "WITNESSES: “DOMINOES”"}
      </TopTag>
    </Night>
  );
};

/** 80: at the tower, the deck tears away from two joints. */
const Shot80: React.FC = () => {
  const f = useCurrentFrame();
  const t = at(80, "S115:tore");
  return (
    <Night>
      <JointSection tear={ramp(f, t - 4, t + 30)} />
      <TopTag from={t} size={44}>
        DECK TEARS FROM 2 JOINTS AT THE TOWER
      </TopTag>
    </Night>
  );
};

/** 81: the joints carry thirteen stories; they had weaknesses of their own. */
const Shot81: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Night>
      <JointSection tear={1} stack={ramp(f, 4, 60)} />
      <TopTag from={10} size={46}>
        CARRYING 13 STORIES
      </TopTag>
    </Night>
  );
};

/** 82: weaker floor concrete; no ties inside the joint. */
const Shot82: React.FC = () => {
  const f = useCurrentFrame();
  const w = at(82, "S118:weaker");
  const t = at(82, "S118:ties");
  return (
    <Night>
      <JointSection
        tear={1}
        stack={1}
        weak={ramp(f, w - 4, w + 14)}
        ties={ramp(f, t - 4, t + 14)}
      />
      <div
        style={{
          position: "absolute",
          left: 1020,
          top: 560,
          fontFamily: fonts.mono,
          fontWeight: 600,
          fontSize: 32,
          color: colors.white,
          opacity: ramp(f, w, w + 12),
        }}
      >
        WEAKER FLOOR CONCRETE
      </div>
      <div
        style={{
          position: "absolute",
          left: 1020,
          top: 610,
          fontFamily: fonts.mono,
          fontWeight: 600,
          fontSize: 32,
          color: colors.redBright,
          opacity: ramp(f, t, t + 12),
        }}
      >
        - - - NO TIES IN THE JOINT
      </div>
    </Night>
  );
};

/** 83: the damaged joints held for several minutes; then they crushed. */
const Shot83: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(83, 0);
  return (
    <Night>
      <JointSection tear={1} stack={1} weak={1} crush={ramp(f, b, b + 24)} />
      <TopTag from={4} size={46}>
        {f < b ? "HELD FOR SEVERAL MINUTES" : "CRUSHED"}
      </TopTag>
    </Night>
  );
};

/** 84: about 1:22 A.M.: the middle part. */
const Shot84: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Night>
      <PlanFrame>
        <PlanView
          night
          labels={0.5}
          parking={1}
          deck={PLAN.rows}
          middle={ramp(
            f,
            at(84, "S121:middle") - 6,
            at(84, "S121:middle") + 40,
          )}
        />
      </PlanFrame>
      <Clock text="~1:22 A.M." from={2} red />
      <TopTag from={20} size={44} top={40}>
        THE MIDDLE OF THE TOWER
      </TopTag>
    </Night>
  );
};

/** 85: the east part sways and falls; the west part stands. */
const Shot85: React.FC = () => {
  const f = useCurrentFrame();
  const s = at(85, "S122:swayed");
  const sway = interpolate(f, [s - 10, s + 6, s + 14], [0, 3, 3], C);
  const lost = ramp(f, s + 10, s + 50);
  return (
    <Night>
      <PlanFrame>
        <PlanView
          night
          labels={0.5}
          parking={1}
          deck={PLAN.rows}
          middle={1}
          east={lost}
          sway={sway * (1 - lost)}
          hlWest={ramp(f, s + 40, s + 70) * 0.5}
        />
      </PlanFrame>
      <Clock text="~1:22 A.M." red />
      <TopTag from={s + 40} size={44} top={40}>
        THE WEST PART STOOD
      </TopTag>
    </Night>
  );
};

/** 86: music only: the outline alone, fading. */
const Shot86: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Night>
      <AbsoluteFill style={{ opacity: 1 - ramp(f, 20, shotLen(86)) }}>
        <PlanFrame>
          <PlanView
            night
            labels={0}
            parking={1}
            deck={PLAN.rows}
            middle={1}
            east={1}
            outline={ramp(f, 0, 30)}
          />
        </PlanFrame>
      </AbsoluteFill>
    </Night>
  );
};

// ---------- The search ----------

/** 87: about 35 people rescued from the part still standing. */
const Shot87: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <PlanFrame>
        <PlanView
          labels={0.5}
          parking={1}
          deck={PLAN.rows}
          middle={1}
          east={1}
          hlWest={ramp(f, 4, 24)}
        />
      </PlanFrame>
      <TopTag from={10} size={44} top={40}>
        ~35 RESCUED FROM THE STANDING PART
      </TopTag>
    </Blueprint>
  );
};

/** 88: rescue teams from across the country, and from Israel and Mexico. */
const Shot88: React.FC = () => {
  const f = useCurrentFrame();
  const [sx, sy] = project(-80.12, 25.87);
  const isr = at(88, "S124:israel");
  const mex = at(88, "S124:mexico");
  const cities: [number, number][] = [
    [-77.3, 38.85],
    [-118.2, 34.05],
    [-84.4, 33.75],
    [-87.6, 41.9],
    [-95.4, 29.8],
    [-74.0, 40.7],
    [-90.1, 29.95],
  ];
  const arrow = (x0: number, y0: number, p: number, color: string) => {
    const x = x0 + (sx - x0) * p;
    const y = y0 + (sy - y0) * p;
    return (
      <line
        x1={x0}
        y1={y0}
        x2={x}
        y2={y}
        stroke={color}
        strokeWidth={6}
        strokeDasharray="18 10"
        opacity={p > 0 ? 1 : 0}
      />
    );
  };
  return (
    <AbsoluteFill style={{ background: colors.navy }}>
      <USMap>
        {cities.map(([lon, lat], i) => {
          const [x, y] = project(lon, lat);
          const p = ramp(f, 8 + i * 6, 40 + i * 6);
          return (
            <line
              key={i}
              x1={x}
              y1={y}
              x2={x + (sx - x) * p}
              y2={y + (sy - y) * p}
              stroke={colors.ice}
              strokeWidth={4}
              opacity={0.7}
            />
          );
        })}
        {arrow(1900, 520, ramp(f, isr - 4, isr + 30), colors.gold)}
        {arrow(520, 860, ramp(f, mex - 4, mex + 30), colors.gold)}
        <Pin lon={-80.12} lat={25.87} from={2} color={colors.redBright} />
      </USMap>
      <MapLabel lon={-80.12} lat={25.87} from={6} dx={-160} dy={-60}>
        SURFSIDE
      </MapLabel>
      <div
        style={{
          position: "absolute",
          left: 1660,
          top: 470,
          fontFamily: fonts.mono,
          fontWeight: 600,
          fontSize: 40,
          color: colors.gold,
          opacity: ramp(f, isr, isr + 10),
        }}
      >
        ISRAEL →
      </div>
      <div
        style={{
          position: "absolute",
          left: 330,
          top: 820,
          fontFamily: fonts.mono,
          fontWeight: 600,
          fontSize: 40,
          color: colors.gold,
          opacity: ramp(f, mex, mex + 10),
        }}
      >
        MEXICO →
      </div>
      <TopTag from={10} size={42}>
        SEARCH TEAMS · AROUND THE CLOCK
      </TopTag>
    </AbsoluteFill>
  );
};

/** 89: ten days later, ahead of a tropical storm, the standing part was demolished. */
const Shot89: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <PlanFrame>
        <PlanView
          labels={0.5}
          parking={1}
          deck={PLAN.rows}
          middle={1}
          east={1}
          west={ramp(f, 40, 100)}
        />
      </PlanFrame>
      <svg
        width={1920}
        height={1080}
        style={{ position: "absolute", opacity: ramp(f, 10, 26) }}
      >
        {/* weather card: Tropical Storm Elsa approaching from the southeast */}
        <g transform="translate(1562 150)">
          <defs>
            <clipPath id="stormCard">
              <rect x={0} y={0} width={330} height={250} rx={18} />
            </clipPath>
          </defs>
          <rect x={0} y={0} width={330} height={250} rx={18} fill="#0e1a2e" stroke={colors.white} strokeOpacity={0.35} strokeWidth={2} />
          <g clipPath="url(#stormCard)">
          <g transform="translate(165 92)">
            {/* rain streaks, falling at a slant */}
            {Array.from({ length: 9 }, (_, k) => {
              const ph = ((f * 2.2 + k * 23) % 60) / 60;
              const x = -78 + k * 19 - ph * 14;
              const y = 18 + ph * 70;
              return <line key={k} x1={x} y1={y} x2={x - 8} y2={y + 18} stroke="#8fc3ef" strokeWidth={4} strokeLinecap="round" opacity={Math.sin(ph * Math.PI)} />;
            })}
            {/* the cloud */}
            <g fill="#e9eef5" transform={`translate(${Math.sin(f / 18) * 4} 0)`}>
              <circle cx={-48} cy={4} r={30} />
              <circle cx={-8} cy={-18} r={42} />
              <circle cx={40} cy={-2} r={32} />
              <rect x={-78} y={0} width={150} height={34} rx={17} />
            </g>
            {/* wind lines */}
            {[0, 1].map((k) => {
              const dx = ((f * 3 + k * 40) % 80) - 40;
              return (
                <path key={`w${k}`} d={`M ${-140 + dx} ${-34 + k * 26} q 22 -8 44 0`} stroke={colors.white} strokeWidth={5} strokeLinecap="round" fill="none" opacity={0.7 - Math.abs(dx) / 80} />
              );
            })}
          </g>
          </g>
          <text x={165} y={200} textAnchor="middle" fill={colors.white} fontFamily={fonts.sans} fontWeight={800} fontSize={26} letterSpacing={1}>
            TROPICAL STORM ELSA
          </text>
          <text x={165} y={232} textAnchor="middle" fill="#8fc3ef" fontFamily={fonts.sans} fontWeight={600} fontSize={20} letterSpacing={2}>
            APPROACHING · JULY 2021
          </text>
        </g>
      </svg>
      <TopTag from={10} size={44} top={40}>
        DAY 10 · DEMOLISHED AHEAD OF A STORM
      </TopTag>
    </Blueprint>
  );
};

/** 90: the search went on for a month. */
const Shot90: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <Calendar
        month="JULY 2021"
        first={4}
        days={31}
        scale={0.8}
        y={520}
        p={ramp(f, 0, 10)}
      />
      <TopTag from={6} size={46} top={30}>
        ~1 MONTH OF SEARCHING
      </TopTag>
    </Blueprint>
  );
};

/** 91: the number. */
const Shot91: React.FC = () => (
  <Dark>
    <Statement text="98" size={260} from={0} />
  </Dark>
);

/** 92: one of the deadliest structural failures in U.S. history. */
const Shot92: React.FC = () => (
  <Dark>
    <Statement
      text={
        <>
          One of the deadliest structural
          <br />
          failures in U.S. history
        </>
      }
      size={84}
      from={4}
    />
  </Dark>
);

export const CH7: Record<number, React.FC> = {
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
};
