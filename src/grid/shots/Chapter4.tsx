import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import { Svg } from "../interiors";
import { project } from "../map";
import { ControlRoom, Snow, Street } from "../scenes";
import { colors, fonts } from "../theme";
import { ClockBox, clamp, GridBackground, HappenedTag, lerp, SlowZoom } from "../ui";
import { at, BalanceScale, Center, PlantIcon, PowerLine, settle, shotLen, Tag, USMap, weights } from "./common";
import { Frost, ramp } from "./Chapter3";

const TopTag: React.FC<{ children: React.ReactNode; from?: number; color?: string; size?: number }> = ({ children, from = 4, color = colors.white, size = 50 }) => (
  <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center" }}>
    <Tag from={from} size={size} color={color}>
      {children}
    </Tag>
  </div>
);

/** Snowy night landscape backdrop for outdoor industrial shots. */
const NightField: React.FC<{ children?: React.ReactNode; horizon?: number }> = ({ children, horizon = 700 }) => (
  <AbsoluteFill style={{ background: "linear-gradient(#04070f, #121b36)" }}>
    <Svg>
      <rect y={horizon} width={1920} height={1080 - horizon} fill="#7d8aa3" />
      <path d={`M0,${horizon} Q480,${horizon - 14} 960,${horizon + 6} T1920,${horizon}`} fill={colors.snow} stroke="none" />
      <rect y={horizon + 4} width={1920} height={20} fill={colors.snow} opacity={0.8} />
    </Svg>
    {children}
    <Snow opacity={0.7} />
  </AbsoluteFill>
);

/** 43: 11 p.m.: frost creeps in; then the balance scale starts losing supply. */
export const Shot43: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(43);
  const b = 38;
  if (f < b) {
    return (
      <AbsoluteFill>
        <SlowZoom durationInFrames={b + 20} from={1.05} to={1.1}>
          <Street lit={(h, w) => ((h + w) % 3 === 0 ? 0 : 1)} lamps={1} />
        </SlowZoom>
        <Frost amount={ramp(f, 0, b, 0.3, 0.8, Easing.linear)} />
        <ClockBox time="11:00 PM" temp="−12°F" hz="59.98 Hz" hzColor={colors.hzGreen} />
      </AbsoluteFill>
    );
  }
  const g = f - b;
  // three plants lift off the supply pan, one by one; the beam tips toward demand each time
  let supply = 7;
  let tilt = 0;
  for (let k = 0; k < 3; k++) {
    supply -= weights(g, 0, 1, 14 + k * 24);
    tilt -= 4 * settle(g, 18 + k * 24);
  }
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d - b} to={1.05} origin="50% 60%">
        <BalanceScale tilt={tilt} supply={supply} demand={8} y={540} />
      </SlowZoom>
      <TopTag from={b + 4} color={colors.hzAmber}>
        SUPPLY STARTS TO FALL
      </TopTag>
    </GridBackground>
  );
};

/** 44: a gas wellhead in the snow; ice forms on the pipes and the valve. */
export const Shot44: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(44);
  const ice = ramp(f, 10, d - 10, 0, 1, Easing.linear);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} to={1.1} origin="50% 55%">
        <NightField>
          <Svg>
            {/* wellhead "christmas tree" */}
            <rect x={900} y={360} width={120} height={360} fill="#c8a640" stroke="#0b0f1c" strokeWidth={6} />
            {[420, 520, 620].map((y) => (
              <rect key={y} x={870} y={y} width={180} height={30} fill="#9a7f30" stroke="#0b0f1c" strokeWidth={5} />
            ))}
            <rect x={1020} y={500} width={420} height={50} fill="#8a8f98" stroke="#0b0f1c" strokeWidth={5} />
            <circle cx={1200} cy={470} r={44} fill="none" stroke="#c0392b" strokeWidth={14} />
            <rect x={1194} y={470} width={12} height={40} fill="#c0392b" />
            {/* ice */}
            <g opacity={ice}>
              <rect x={1020} y={494} width={420} height={14} fill={colors.frost} />
              <rect x={894} y={356} width={132} height={16} fill={colors.frost} />
              {Array.from({ length: 10 }, (_, i) => (
                <polygon key={i} points={`${1040 + i * 40},550 ${1052 + i * 40},${550 + 20 + (i % 3) * 14 * ice} ${1064 + i * 40},550`} fill={colors.frost} />
              ))}
              <circle cx={1200} cy={470} r={44} fill="none" stroke={colors.frost} strokeWidth={8} opacity={ice} />
            </g>
          </Svg>
        </NightField>
      </SlowZoom>
      <TopTag from={at(44, "S58:freezes")} color={colors.frost}>
        GAS WELLS FREEZE
      </TopTag>
    </AbsoluteFill>
  );
};

/** 45: pipelines across the map; the flow thins as everyone pulls harder. */
export const Shot45: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(45);
  const flow = ramp(f, 20, d - 20, 1, 0.15);
  const routes: [number, number][][] = [
    [[-97, 31], [-92, 33], [-87, 36], [-84, 39], [-80, 40.5], [-75, 40.7]],
    [[-95, 30], [-90, 31], [-85, 33], [-81, 34.5], [-78, 36]],
    [[-80.5, 39.5], [-78, 40.5], [-75, 41], [-73, 41.5]],
    [[-97, 35], [-93, 38.5], [-88, 41.5], [-85, 42.5]],
  ];
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.05} to={1.12} origin="62% 50%">
        <USMap>
          {routes.map((r, i) => {
            const pts = r.map(([lo, la]) => project(lo, la));
            const dpath = pts.map((p, k) => `${k ? "L" : "M"}${p[0]},${p[1]}`).join("");
            return (
              <g key={i}>
                <path d={dpath} stroke="#3a4766" strokeWidth={14} fill="none" strokeLinejoin="round" />
                <path
                  d={dpath}
                  stroke={flow > 0.5 ? "#5fb3ff" : colors.hzAmber}
                  strokeWidth={14 * (0.4 + 0.6 * flow)}
                  fill="none"
                  strokeDasharray={`${8 + 30 * flow} ${30 - 10 * flow}`}
                  strokeDashoffset={-f * 3 * flow}
                  strokeLinejoin="round"
                />
              </g>
            );
          })}
        </USMap>
      </SlowZoom>
      {/* pressure gauge */}
      <div style={{ position: "absolute", left: 160, top: 640 }}>
        <svg width={260} height={260} viewBox="-130 -130 260 260">
          <circle r={120} fill="#f1ede4" stroke="#0b0f1c" strokeWidth={8} />
          <path d="M-85,85 A120,120 0 1,1 85,85" stroke="#c7c0ae" strokeWidth={14} fill="none" transform="scale(0.8)" />
          <line x1={0} y1={0} x2={0} y2={-90} stroke={colors.redBright} strokeWidth={8} strokeLinecap="round" transform={`rotate(${lerp(70, -120, 1 - flow)})`} />
          <circle r={10} fill="#0b0f1c" />
          <text y={70} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={26} fill="#0b0f1c">
            PSI
          </text>
        </svg>
      </div>
      <TopTag from={at(45, "S59:drops")} color={colors.hzAmber}>
        PRESSURE DROPS
      </TopTag>
    </GridBackground>
  );
};

/** 46: a power plant at night, steam and floodlights. */
export const Shot46: React.FC = () => {
  const d = shotLen(46);
  return (
    <SlowZoom durationInFrames={d} to={1.08} origin="50% 55%">
      <NightField>
        <Svg>
          <defs>
            <radialGradient id="flood">
              <stop offset="0" stopColor="#ffe9b8" stopOpacity="0.5" />
              <stop offset="1" stopColor="#ffe9b8" stopOpacity="0" />
            </radialGradient>
          </defs>
          <ellipse cx={600} cy={420} rx={260} ry={200} fill="url(#flood)" />
          <ellipse cx={1340} cy={420} rx={260} ry={200} fill="url(#flood)" />
        </Svg>
        <div style={{ position: "absolute", left: 560, top: 140 }}>
          <PlantIcon size={760} />
        </div>
      </NightField>
    </SlowZoom>
  );
};

/** Pipe, thin sensing tube and sensor box (shots 47–48). */
export const SensingLine: React.FC<{ ice: number; haywire: number; trip: number }> = ({ ice, haywire, trip }) => {
  const f = useCurrentFrame();
  const r = Math.sin(f * 12.9898) * 43758.5453;
  const noise = r - Math.floor(r);
  const reading = haywire > 0 ? Math.round(noise * 9999) : 1042;
  return (
    <Svg>
      <rect x={120} y={600} width={1680} height={150} fill="#7d858c" stroke="#0b0f1c" strokeWidth={6} />
      <rect x={120} y={600} width={1680} height={30} fill="#9aa1a8" />
      <path d="M520,600 L520,380 L1180,380" stroke="#c9ced6" strokeWidth={22} fill="none" />
      <path d="M520,600 L520,380 L1180,380" stroke="#3a4250" strokeWidth={10} fill="none" />
      {/* ice inside the tube */}
      <path d="M520,600 L520,380 L1180,380" stroke={colors.frost} strokeWidth={12} fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ice} />
      {ice > 0.2
        ? [620, 760, 900, 1040].map((x, i) => (
            <g key={x} stroke={colors.frost} strokeWidth={5} opacity={clamp(ice * 2 - i * 0.2)}>
              <line x1={x - 20} y1={340} x2={x + 20} y2={340} />
              <line x1={x - 10} y1={322} x2={x + 10} y2={358} />
              <line x1={x + 10} y1={322} x2={x - 10} y2={358} />
            </g>
          ))
        : null}
      <rect x={1180} y={260} width={420} height={260} rx={14} fill="#2a3142" stroke="#0b0f1c" strokeWidth={6} />
      <rect x={1210} y={290} width={360} height={110} fill="#081022" />
      <text x={1390} y={368} textAnchor="middle" fill={haywire > 0 ? colors.hzRed : colors.hzGreen} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={64}>
        {String(reading).padStart(4, "0")}
      </text>
      <circle cx={1390} cy={460} r={36} fill={trip > 0 ? colors.hzRed : "#4a2222"} stroke="#0b0f1c" strokeWidth={5} style={{ filter: trip > 0 ? "drop-shadow(0 0 24px #ff4b3e)" : undefined }} />
    </Svg>
  );
};

/** 47: thin tubes carry pressure readings; they freeze. */
export const Shot47: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(47);
  const b = 88;
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.06} origin="45% 40%">
        <SensingLine ice={ramp(f, b - 8, b + 24)} haywire={0} trip={0} />
      </SlowZoom>
      <div style={{ position: "absolute", left: 560, top: 230 }}>
        <Tag from={10} size={44}>
          SENSING LINE
        </Tag>
      </div>
      {f >= b ? (
        <TopTag from={b} color={colors.frost} size={60}>
          FROZEN
        </TopTag>
      ) : null}
    </GridBackground>
  );
};

/** 48: the sensor reports nonsense; the plant trips. */
export const Shot48: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(48);
  const trip = at(48, "S63:shut");
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.06} to={1.14} origin="70% 35%">
        <SensingLine ice={1} haywire={1} trip={f >= trip ? 1 : 0} />
      </SlowZoom>
      {f >= trip ? (
        <TopTag from={trip} color={colors.hzRed} size={60}>
          SAFETY TRIP
        </TopTag>
      ) : null}
    </GridBackground>
  );
};

/** 49: a nuclear cooling tower; inset of a frozen tube next to a pencil. */
export const Shot49: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(49);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} to={1.06}>
        <NightField horizon={760}>
          <Svg>
            {[0, 1, 2].map((i) => {
              const t = ((f + i * 30) % 90) / 90;
              return <ellipse key={i} cx={620 + t * 40} cy={260 - t * 200} rx={160 + t * 120} ry={80 + t * 50} fill="#dfe6ef" opacity={0.5 * Math.sin(t * Math.PI)} />;
            })}
            <path d="M420,770 Q500,520 470,300 L770,300 Q740,520 820,770Z" fill="#b9c0ca" stroke="#0b0f1c" strokeWidth={6} />
            <rect x={900} y={560} width={260} height={210} fill="#8794a8" stroke="#0b0f1c" strokeWidth={6} />
            <path d="M920,560 Q1030,440 1140,560Z" fill="#a9b3c2" stroke="#0b0f1c" strokeWidth={6} />
          </Svg>
        </NightField>
      </SlowZoom>
      {/* inset */}
      <div style={{ position: "absolute", right: 140, top: 230, width: 620, height: 330, background: colors.parchment, border: `4px solid ${colors.ink}`, boxShadow: "8px 10px 0 rgba(0,0,0,0.4)" }}>
        <svg width={620} height={330}>
          <rect x={60} y={110} width={500} height={26} rx={13} fill="#9aa1a8" stroke="#0b0f1c" strokeWidth={4} />
          <rect x={60} y={116} width={500} height={14} fill={colors.frost} />
          <polygon points="60,220 470,220 520,232 470,244 60,244" fill="#f2c230" stroke="#0b0f1c" strokeWidth={4} />
          <polygon points="470,220 520,232 470,244" fill="#e6c9a0" stroke="#0b0f1c" strokeWidth={4} />
          <text x={310} y={300} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} fill="#1a1a1a">
            FROZEN TUBE ≈ PENCIL
          </text>
        </svg>
      </div>
      <div style={{ position: "absolute", right: 170, top: 600 }}>
        <HappenedTag text="THIS HAPPENED: TEXAS, 2021" from={at(49, "S64:pencil")} />
      </div>
    </AbsoluteFill>
  );
};

/** 50: a frozen coal pile and a bulldozer; then iced wind turbines slowing down. */
export const Shot50: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(50);
  const b = 90;
  if (f < b) {
    const scrape = Math.sin(f / 6) * 20;
    return (
      <SlowZoom durationInFrames={b + 20} to={1.07}>
        <NightField>
          <Svg>
            <path d="M300,720 Q700,300 1200,720Z" fill="#1b1b22" stroke="#0b0f1c" strokeWidth={6} />
            <path d="M380,640 Q700,330 1120,640 Q700,400 380,640Z" fill={colors.frost} opacity={0.7} />
            {Array.from({ length: 8 }, (_, i) => (
              <line key={i} x1={500 + i * 70} y1={520 + (i % 2) * 40} x2={540 + i * 70} y2={600} stroke={colors.frost} strokeWidth={4} opacity={0.6} />
            ))}
            <g transform={`translate(${1230 + scrape},560)`}>
              <rect x={40} y={40} width={260} height={110} fill="#e0a526" stroke="#0b0f1c" strokeWidth={5} />
              <rect x={130} y={-30} width={130} height={80} fill="#e0a526" stroke="#0b0f1c" strokeWidth={5} />
              <rect x={150} y={-14} width={90} height={50} fill="#26324a" />
              <rect x={30} y={140} width={290} height={50} rx={25} fill="#333" />
              <path d="M40,60 L-40,40 L-60,170 L40,170" fill="#9a7f30" stroke="#0b0f1c" strokeWidth={5} />
            </g>
          </Svg>
        </NightField>
      </SlowZoom>
    );
  }
  const g = f - b;
  const speed = lerp(5, 0.2, clamp(g / (d - b - 5)));
  const angle = g * speed - g * g * 0.02;
  return (
    <SlowZoom durationInFrames={d - b} from={1.02} to={1.08}>
      <NightField horizon={780}>
        <Svg>
          {[520, 1000, 1480].map((x, i) => (
            <g key={x}>
              <polygon points={`${x - 14},780 ${x + 14},780 ${x + 6},300 ${x - 6},300`} fill="#d5dbe3" stroke="#0b0f1c" strokeWidth={4} />
              <g transform={`rotate(${angle * (1 - i * 0.12) + i * 40},${x},300)`}>
                {[0, 120, 240].map((a) => (
                  <g key={a} transform={`rotate(${a},${x},300)`}>
                    <path d={`M${x - 12},300 L${x - 6},90 L${x + 10},100 L${x + 12},300Z`} fill="#eef1f5" stroke="#0b0f1c" strokeWidth={4} />
                    <path d={`M${x - 8},280 L${x - 4},110 L${x + 2},112 L${x + 2},280Z`} fill={colors.frost} />
                  </g>
                ))}
              </g>
              <circle cx={x} cy={300} r={16} fill="#c9ced6" stroke="#0b0f1c" strokeWidth={4} />
            </g>
          ))}
        </Svg>
      </NightField>
    </SlowZoom>
  );
};

const PLANTS: [number, number, boolean][] = [
  [-90, 37, false], [-86, 40, true], [-83, 41.5, false], [-80, 39, true], [-77, 41, false], [-75, 39.5, false],
  [-84, 34, false], [-81, 35.5, true], [-88, 34, false], [-93, 33, false], [-91, 41.5, false], [-78, 37.5, false],
];

/** 51: plants on the map; three won't start. */
export const Shot51: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(51);
  const fail = at(51, "S67:don't") - 30;
  let k = 0;
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.1} to={1.16} origin="66% 50%">
        <USMap west={0.12} texas={0.12} east={0.3}>
          {PLANTS.map(([lo, la, bad], i) => {
            const [x, y] = project(lo, la);
            const t = bad ? fail + 10 * k++ : 0;
            const failed = bad && f >= t;
            return (
              <g key={i} transform={`translate(${x},${y})`}>
                <rect x={-20} y={-16} width={40} height={32} fill={failed ? "#4a5060" : colors.gold} stroke="#0b0f1c" strokeWidth={3} />
                <rect x={-14} y={-34} width={10} height={20} fill={failed ? "#4a5060" : colors.gold} stroke="#0b0f1c" strokeWidth={3} />
                {failed ? (
                  <g stroke={colors.hzRed} strokeWidth={7} strokeLinecap="round">
                    <line x1={-26} y1={-26} x2={26} y2={26} />
                    <line x1={26} y1={-26} x2={-26} y2={26} />
                  </g>
                ) : null}
              </g>
            );
          })}
        </USMap>
      </SlowZoom>
      <TopTag from={fail} color={colors.hzRed}>
        FAILED TO START
      </TopTag>
    </GridBackground>
  );
};

/** 52: 1 a.m.: reserves at zero; amber alarm. */
export const Shot52: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(52);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.05} to={1.15} origin="20% 45%">
        <ControlRoom hz={59.93} reserves={ramp(f, 6, d - 30, 0.8, 0.03)} alarm={ramp(f, d - 40, d - 20)} />
      </SlowZoom>
      <AbsoluteFill style={{ background: colors.hzAmber, opacity: 0.06 + 0.06 * Math.sin(f / 5) * ramp(f, d - 40, d - 20), pointerEvents: "none" }} />
      <ClockBox time="1:00 AM" temp="−18°F" hz="RESERVES 0%" hzColor={colors.hzRed} />
    </AbsoluteFill>
  );
};

/** 53: an operator picks up the phone. */
export const Shot53: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(53);
  const lift = ramp(f, 4, 26);
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#0d1428, #070a14)" }}>
      <SlowZoom durationInFrames={d} to={1.06}>
        <Svg>
          <rect x={0} y={760} width={1920} height={320} fill="#1d2944" />
          <rect x={680} y={600} width={560} height={200} rx={20} fill="#2a2f3a" stroke="#0b0f1c" strokeWidth={6} />
          {Array.from({ length: 12 }, (_, i) => (
            <rect key={i} x={900 + (i % 3) * 70} y={630 + Math.floor(i / 3) * 40} width={54} height={28} rx={6} fill="#4a5160" />
          ))}
          <rect x={720} y={640} width={140} height={60} fill="#3ccf6e" opacity={0.6} />
          <g transform={`translate(${lerp(0, -120, lift)},${lerp(0, -260, lift)}) rotate(${lerp(0, -25, lift)},900,580)`}>
            <path d="M700,560 Q700,520 740,520 L1180,520 Q1220,520 1220,560 L1220,600 L1140,600 L1120,570 L800,570 L780,600 L700,600Z" fill="#5a6274" stroke="#c9ced6" strokeWidth={4} />
          </g>
          {/* ring lines */}
          {[0, 1, 2].map((i) => (
            <path key={i} d={`M${640 - i * 30},${420 - i * 30} q-30,60 0,120`} stroke={colors.white} strokeWidth={8} fill="none" strokeLinecap="round" opacity={(1 - lift) * (0.55 + 0.25 * Math.sin((f / 30) * Math.PI * 4))} />
          ))}
        </Svg>
      </SlowZoom>
    </AbsoluteFill>
  );
};

/** 54: a city split into blocks that blink off and on. */
export const Shot54: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(54);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.06}>
        <Center>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(6, 150px)", gap: 18 }}>
            {Array.from({ length: 24 }, (_, i) => {
              const group = (i * 7) % 3;
              // one group at a time fades out, then back in (smooth, no blinking)
              const ph = (f - 6) / 22 - group;
              const off = f > 6 ? clamp(Math.sin(clamp(ph, 0, 1) * Math.PI) * 1.4) : 0;
              return (
                <div key={i} style={{ height: 110, background: "#141a2c", border: "3px solid #0b0f1c", position: "relative" }}>
                  <div style={{ position: "absolute", inset: 0, background: colors.window, opacity: 0.9 * (1 - off) }} />
                  <div style={{ position: "absolute", left: 18, right: 18, top: 18, height: 74, background: "#ffd590", opacity: 0.6 * (1 - off) }} />
                </div>
              );
            })}
          </div>
        </Center>
      </SlowZoom>
      <TopTag from={2} color={colors.hzAmber}>
        ROLLING BLACKOUTS
      </TopTag>
    </GridBackground>
  );
};

/** 55: blocks of the street go dark in turn, 15 minutes each. */
export const Shot55: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(55);
  const phase = Math.floor(f / (d / 3));
  const darkHouses = [[0, 1], [2], [3, 4]][Math.min(2, phase)];
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} to={1.06}>
        <Street lit={(h) => (darkHouses.includes(h) ? 0 : 1)} lamps={1} />
      </SlowZoom>
      <TopTag from={4} color={colors.hzAmber} size={46}>
        15 MIN OFF · 15 MIN ON
      </TopTag>
      <ClockBox time="1:30 AM" temp="−19°F" hz="59.95 Hz" hzColor={colors.hzGreen} />
    </AbsoluteFill>
  );
};

/** Compressor station building with pipes; `lights` 0..1. */
export const Compressor: React.FC<{ lights: number; x?: number; y?: number; s?: number }> = ({ lights, x = 560, y = 420, s = 1 }) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    <rect x={0} y={0} width={620} height={300} fill="#5b6478" stroke="#0b0f1c" strokeWidth={6} />
    <polygon points="-20,0 310,-90 640,0" fill="#3a4152" stroke="#0b0f1c" strokeWidth={6} />
    <polygon points="-20,0 310,-90 640,0 620,-6 310,-76 0,-6" fill={colors.snow} />
    {[60, 200, 340, 480].map((wx) => (
      <rect key={wx} x={wx} y={70} width={80} height={60} fill={lights > 0.5 ? colors.window : colors.windowDark} stroke="#0b0f1c" strokeWidth={4} />
    ))}
    <rect x={-300} y={220} width={300} height={40} fill="#8a8f98" stroke="#0b0f1c" strokeWidth={5} />
    <rect x={620} y={220} width={360} height={40} fill="#8a8f98" stroke="#0b0f1c" strokeWidth={5} />
    <rect x={120} y={-140} width={40} height={110} fill="#8a8f98" stroke="#0b0f1c" strokeWidth={5} />
  </g>
);

/** 56: the compressor station in one of the dark blocks; its lights go out. */
export const Shot56: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(56);
  const out = at(56, "S72:station") + 6;
  const lights = f < out ? 1 : 0;
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} to={1.08}>
        <NightField horizon={720}>
          <Svg>
            <Compressor lights={lights} />
          </Svg>
        </NightField>
      </SlowZoom>
      <TopTag from={at(56, "S72:compressor")}>GAS COMPRESSOR STATION</TopTag>
    </AbsoluteFill>
  );
};

/** 57: the compressor feeds three power plants; the flow stops. */
export const Shot57: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(57);
  const stop = d - 40;
  const flow = f < stop ? 1 : 0;
  const plants: [number, number][] = [
    [1450, 260],
    [1500, 500],
    [1450, 740],
  ];
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        <Svg>
          <Compressor lights={0} x={220} y={470} s={0.6} />
          {plants.map(([x, y]) => (
            <PowerLine key={y} x1={780} y1={610} x2={x} y2={y + 90} flow={flow} color="#5fb3ff" width={14} />
          ))}
        </Svg>
        {plants.map(([x, y]) => (
          <div key={y} style={{ position: "absolute", left: x - 20, top: y - 20, opacity: f < stop + 10 ? 1 : 0.55 }}>
            <PlantIcon size={200} steam={f < stop + 10} />
          </div>
        ))}
      </SlowZoom>
      <TopTag from={4} color="#5fb3ff">
        → 3 POWER PLANTS
      </TopTag>
    </GridBackground>
  );
};

/** 58: the gas ↔ power loop starts spinning, faster and redder. */
export const Shot58: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(58);
  const b = 64;
  const speed = f < b ? 2 : lerp(2, 9, clamp((f - b) / 40));
  // integrate the speed so the rotation never jumps
  const angle = f < b ? f * 2 : b * 2 + (f - b) * 2 + Math.min(f - b, 40) ** 2 * (7 / 80) + Math.max(0, f - b - 40) * 7;
  const red = clamp((f - b) / 30);
  const col = `rgb(${Math.round(lerp(212, 255, red))},${Math.round(lerp(162, 75, red))},${Math.round(lerp(58, 62, red))})`;
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.08}>
        <Center>
          <div style={{ position: "relative", width: 760, height: 760 }}>
            <svg width={760} height={760} viewBox="-380 -380 760 760" style={{ position: "absolute" }}>
              <defs>
                <marker id="loopHead" viewBox="0 0 10 10" refX="3" refY="5" markerWidth="3.2" markerHeight="3.2" orient="auto">
                  <path d="M0,0 L10,5 L0,10Z" fill={col} />
                </marker>
              </defs>
              <g transform={`rotate(${angle})`}>
                {[0, 180].map((a) => (
                  <g key={a} transform={`rotate(${a})`}>
                    <path d="M -290 -76 A 300 300 0 0 1 270 -130" stroke={col} strokeWidth={34} fill="none" markerEnd="url(#loopHead)" />
                  </g>
                ))}
              </g>
            </svg>
            <div style={{ position: "absolute", left: 0, top: 290, width: 760, display: "flex", justifyContent: "space-between", padding: "0 0px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 64 }}>
              <div style={{ background: "#0b1329", padding: "10px 20px", color: "#5fb3ff", border: "3px solid #5fb3ff" }}>GAS</div>
              <div style={{ background: "#0b1329", padding: "10px 20px", color: colors.window, border: `3px solid ${colors.window}` }}>POWER</div>
            </div>
          </div>
        </Center>
      </SlowZoom>
      <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center" }}>
        {f < b ? (
          <Tag from={4} size={46} color={colors.window}>
            LESS POWER → LESS GAS
          </Tag>
        ) : (
          <Tag from={b} size={46} color={colors.hzRed}>
            LESS GAS → LESS POWER
          </Tag>
        )}
      </div>
      <span style={{ display: "none" }}>{speed}</span>
    </GridBackground>
  );
};
