import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import { Room, Svg } from "../interiors";
import { Snow, Street } from "../scenes";
import { colors, fonts } from "../theme";
import { ClockBox, clamp, GridBackground, lerp, SlowZoom } from "../ui";
import { at, Center, HouseIcon, shotLen, Tag } from "./common";
import { Frost, ramp } from "./Chapter3";

export const TopTag: React.FC<{ children: React.ReactNode; from?: number; color?: string; size?: number }> = ({ children, from = 4, color = colors.white, size = 50 }) => (
  <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center" }}>
    <Tag from={from} size={size} color={color}>
      {children}
    </Tag>
  </div>
);

/** Cold, dark room lit only by blue moonlight. */
export const ColdRoom: React.FC<{ children?: React.ReactNode; wall?: string }> = ({ children, wall = "#5f6f8a" }) => (
  <AbsoluteFill>
    <Room wall={wall} floor="#3a4252" warm={0.55} window={[1380, 150]} glowAt={[1570, 330]}>
      {children}
    </Room>
    <AbsoluteFill style={{ background: "rgba(20,40,90,0.35)", mixBlendMode: "multiply" }} />
  </AbsoluteFill>
);

/** A breath puff that rises and fades, looping. */
const Breath: React.FC<{ x: number; y: number }> = ({ x, y }) => {
  const f = useCurrentFrame();
  const t = (f % 60) / 60;
  return <ellipse cx={x + t * 60} cy={y - t * 40} rx={30 + t * 50} ry={18 + t * 26} fill="#e8eef5" opacity={0.35 * Math.sin(t * Math.PI)} />;
};

/** 80: a dark living room, moonlight, breath visible. */
export const Shot80: React.FC = () => (
  <AbsoluteFill>
    <SlowZoom durationInFrames={shotLen(80)} to={1.05}>
      <ColdRoom>
        <Svg>
          <path d="M300,1080 L300,820 Q300,760 380,760 L1000,760 Q1080,760 1080,820 L1080,1080Z" fill="#2c3346" stroke="#0b0f1c" strokeWidth={6} />
          <circle cx={700} cy={640} r={60} fill="#1b2030" />
          <path d="M600,780 Q600,700 700,700 Q800,700 800,780Z" fill="#1b2030" />
          <Breath x={760} y={610} />
        </Svg>
      </ColdRoom>
    </SlowZoom>
    <ClockBox time="3:20 AM" temp="−25°F" hz="NO POWER" hzColor={colors.hzRed} />
  </AbsoluteFill>
);

const Fridge: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    <rect x={0} y={0} width={360} height={680} rx={18} fill="#cdd3da" stroke="#0b0f1c" strokeWidth={6} />
    <line x1={0} y1={240} x2={360} y2={240} stroke="#0b0f1c" strokeWidth={5} />
    <rect x={300} y={60} width={16} height={120} rx={8} fill="#8a9098" />
    <rect x={300} y={290} width={16} height={180} rx={8} fill="#8a9098" />
    <rect x={40} y={60} width={80} height={60} rx={6} fill="#1c2430" />
    <circle cx={80} cy={90} r={8} fill="#3a4250" />
    <rect x={60} y={300} width={120} height={160} fill="#f4efe2" stroke="#0b0f1c" strokeWidth={3} rotate={-3} />
  </g>
);

/** 81: silence: the fridge; a still furnace vent ribbon; the fridge again. */
export const Shot81: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(81);
  const b1 = 32;
  const b2 = 68;
  if (f >= b1 && f < b2) {
    return (
      <SlowZoom durationInFrames={b2 - b1} from={1.0} to={1.05}>
        <ColdRoom wall="#6a7894">
          <Svg>
            <rect x={760} y={360} width={400} height={220} rx={10} fill="#b8bec6" stroke="#0b0f1c" strokeWidth={6} />
            {Array.from({ length: 7 }, (_, i) => (
              <rect key={i} x={790} y={385 + i * 26} width={340} height={12} rx={4} fill="#5a6270" />
            ))}
            {/* ribbon hanging straight down: no air */}
            <path d="M960,580 L950,760 L972,760 L970,580Z" fill={colors.redBright} />
          </Svg>
          <div style={{ position: "absolute", left: 300, top: 440 }}>
            <Tag from={b1 + 2} size={40}>
              NO FURNACE FAN
            </Tag>
          </div>
        </ColdRoom>
      </SlowZoom>
    );
  }
  const close = f >= b2;
  return (
    <SlowZoom durationInFrames={close ? d - b2 : b1 + 10} from={close ? 1.5 : 1.0} to={close ? 1.6 : 1.06} origin="45% 30%">
      <ColdRoom wall="#6a7894">
        <Svg>
          <Fridge x={700} y={160} />
        </Svg>
        {close ? (
          <div style={{ position: "absolute", left: 1120, top: 560 }}>
            <Tag from={b2 + 2} size={34}>
              NO FRIDGE HUM
            </Tag>
          </div>
        ) : null}
      </ColdRoom>
    </SlowZoom>
  );
};

/** Plug icon, optionally crossed out. */
export const Plug: React.FC<{ size?: number; off?: number }> = ({ size = 90, off = 1 }) => (
  <svg width={size} height={size} viewBox="0 0 100 100">
    <rect x={25} y={30} width={50} height={40} rx={8} fill={colors.white} stroke="#0b0f1c" strokeWidth={4} />
    <rect x={35} y={10} width={8} height={22} fill={colors.white} stroke="#0b0f1c" strokeWidth={3} />
    <rect x={57} y={10} width={8} height={22} fill={colors.white} stroke="#0b0f1c" strokeWidth={3} />
    <path d="M50,70 L50,95" stroke={colors.white} strokeWidth={8} />
    <line x1={10} y1={90} x2={90} y2={10} stroke={colors.hzRed} strokeWidth={10} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - off} />
  </svg>
);

/** 82: a gas furnace needs power too: igniter, controls, fan. */
export const Shot82: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(82);
  const parts: [string, string][] = [
    ["IGNITER", "S116:igniter"],
    ["CONTROLS", "S116:controls"],
    ["FAN", "S116:fan"],
  ];
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        <Svg>
          <rect x={380} y={230} width={520} height={680} rx={14} fill="#9aa1a8" stroke="#0b0f1c" strokeWidth={6} />
          <rect x={420} y={280} width={440} height={160} fill="#2a3142" />
          {[0, 1, 2, 3, 4].map((i) => (
            <path key={i} d={`M${470 + i * 80},420 q-14,-30 0,-60 q14,-30 0,-60`} stroke="#4a5060" strokeWidth={10} fill="none" />
          ))}
          <rect x={420} y={480} width={440} height={140} fill="#2a3142" />
          <rect x={460} y={510} width={160} height={80} fill="#1c2430" />
          <circle cx={640} cy={760} r={110} fill="#2a3142" stroke="#0b0f1c" strokeWidth={5} />
          {[0, 60, 120, 180, 240, 300].map((a) => (
            <ellipse key={a} cx={640} cy={700} rx={24} ry={52} fill="#5a6270" transform={`rotate(${a},640,760)`} />
          ))}
        </Svg>
        {parts.map(([label, cue], i) => {
          const t = at(82, cue) - 4;
          return (
            <div key={label} style={{ position: "absolute", left: 1040, top: 290 + i * 210, display: "flex", alignItems: "center", gap: 26, opacity: ramp(f, t, t + 8) }}>
              <Plug size={110} off={ramp(f, t + 8, t + 20)} />
              <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 54, color: colors.white, letterSpacing: 4 }}>{label}</div>
            </div>
          );
        })}
      </SlowZoom>
      <TopTag from={4} color={colors.hzAmber}>
        GAS FURNACES NEED POWER TOO
      </TopTag>
    </GridBackground>
  );
};

/** 83: every kind of heat with a plug, crossed out. */
export const Shot83: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(83);
  const kinds = ["GAS", "OIL", "HEAT PUMP", "ELECTRIC"];
  const off = at(83, "S118:off") - 6;
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        <Center style={{ flexDirection: "row", gap: 70, paddingTop: 40 }}>
          {kinds.map((k, i) => (
            <div key={k} style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 16, opacity: ramp(f, i * 6, i * 6 + 10) }}>
              <HouseIcon size={230} lit={1 - ramp(f, off, off + 12)} />
              <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, color: colors.white, letterSpacing: 3 }}>{k}</div>
              <Plug size={100} off={ramp(f, off + i * 3, off + i * 3 + 12)} />
            </div>
          ))}
        </Center>
      </SlowZoom>
      <TopTag from={off} color={colors.hzRed}>
        IF IT NEEDS A PLUG, IT'S OFF
      </TopTag>
    </GridBackground>
  );
};

const CellTower: React.FC<{ battery: number; gen?: boolean; fuel?: number }> = ({ battery, gen, fuel = 1 }) => {
  const f = useCurrentFrame();
  return (
    <Svg>
      <path d="M900,760 L945,280 L975,280 L1020,760" stroke="#c9ced6" strokeWidth={8} fill="none" />
      {Array.from({ length: 5 }, (_, i) => (
        <path key={i} d={`M${905 + i * 4},${740 - i * 100} L${1015 - i * 4},${640 - i * 100} M${1015 - i * 4},${740 - i * 100} L${905 + i * 4},${640 - i * 100}`} stroke="#c9ced6" strokeWidth={4} />
      ))}
      {[[-1, 300], [1, 300], [-1, 390], [1, 390]].map(([s, y], i) => (
        <rect key={i} x={960 + s * 40 - 12} y={y} width={24} height={70} fill="#e9ecef" stroke="#0b0f1c" strokeWidth={3} />
      ))}
      <rect x={1080} y={600} width={260} height={160} fill="#8a8f98" stroke="#0b0f1c" strokeWidth={5} />
      <rect x={1080} y={592} width={260} height={14} fill={colors.snow} />
      <rect x={1110} y={640} width={100} height={60} rx={6} fill="#0e1528" stroke={colors.white} strokeWidth={4} />
      <rect x={1116} y={646} width={88 * battery} height={48} fill={battery < 0.3 ? colors.hzRed : colors.hzGreen} />
      {gen ? (
        <g>
          <rect x={620} y={640} width={220} height={120} rx={10} fill="#d4a23a" stroke="#0b0f1c" strokeWidth={5} />
          <rect x={650} y={666} width={100} height={50} fill="#2a3142" />
          <line x1={700} y1={710} x2={700 + 40 * Math.cos(Math.PI * (1 + fuel))} y2={710 + 40 * Math.sin(Math.PI * (1 + fuel))} stroke={colors.hzRed} strokeWidth={5} />
          <text x={700} y={700} textAnchor="middle" fontFamily="IBM Plex Mono" fontSize={18} fill={colors.white}>
            FUEL
          </text>
          {fuel > 0.1 ? <circle cx={600 - ((f % 30) / 30) * 50} cy={630 - ((f % 30) / 30) * 60} r={14 + ((f % 30) / 30) * 20} fill="#9aa1a8" opacity={0.5 * Math.sin(((f % 30) / 30) * Math.PI)} /> : null}
        </g>
      ) : null}
    </Svg>
  );
};

const SnowGround: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ background: "linear-gradient(#04070f, #121b36)" }}>
    <Svg>
      <rect y={760} width={1920} height={320} fill="#7d8aa3" />
      <rect y={754} width={1920} height={20} fill={colors.snow} />
    </Svg>
    {children}
    <Snow opacity={0.7} />
  </AbsoluteFill>
);

/** 84: a phone lights a dark room; then the cell tower and its battery. */
export const Shot84: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(84);
  const b = 36;
  if (f < b) {
    return (
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 55%, #2a3a66, #05070f 60%)" }}>
        <SlowZoom durationInFrames={b + 10} to={1.06}>
          <Center>
            <div style={{ width: 330, height: 640, borderRadius: 46, background: "#111", border: "6px solid #333", padding: 20 }}>
              <div style={{ height: "100%", borderRadius: 30, background: "linear-gradient(#e8f0ff, #b8c8ea)", padding: 24, fontFamily: fonts.mono, color: "#1a1a1a" }}>
                <div style={{ display: "flex", justifyContent: "space-between", fontSize: 26, fontWeight: 600 }}>
                  <span>3:41</span>
                  <span>
                    ▂<span style={{ opacity: 0.25 }}>▄▆█</span> 41%
                  </span>
                </div>
                <div style={{ marginTop: 160, fontSize: 40, textAlign: "center", fontWeight: 600 }}>NO SERVICE?</div>
                <div style={{ marginTop: 14, fontSize: 28, textAlign: "center" }}>1 bar · searching…</div>
              </div>
            </div>
          </Center>
        </SlowZoom>
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d - b} from={1.05} to={1.12} origin="60% 65%">
        <SnowGround>
          <CellTower battery={ramp(f, b, d, 0.9, 0.35, Easing.linear)} />
        </SnowGround>
      </SlowZoom>
      <TopTag from={b + 4} color={colors.hzAmber}>
        BACKUP: A FEW HOURS
      </TopTag>
    </AbsoluteFill>
  );
};

/** 85: a generator at the tower base, fuel gauge falling. */
export const Shot85: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(85);
  return (
    <SlowZoom durationInFrames={d} from={1.25} to={1.35} origin="40% 70%">
      <SnowGround>
        <CellTower battery={0.3} gen fuel={ramp(f, 0, d, 0.7, 0.15, Easing.linear)} />
      </SnowGround>
    </SlowZoom>
  );
};

/** 86: sunrise over the frozen street; nothing lit, no smoke. */
export const Shot86: React.FC = () => (
  <AbsoluteFill>
    <SlowZoom durationInFrames={shotLen(86)} from={1.02} to={1.08} origin="50% 65%">
      <Street lit={() => 0} dusk={0.75} lamps={0} snow={0.3} />
    </SlowZoom>
    <ClockBox time="7:10 AM" temp="−20°F" hz="NO POWER" hzColor={colors.hzRed} />
  </AbsoluteFill>
);

const Thermo: React.FC<{ label: string; temp: number; color: string }> = ({ label, temp, color }) => {
  const level = clamp((temp + 30) / 110);
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 18 }}>
      <div style={{ fontFamily: fonts.mono, fontSize: 40, letterSpacing: 6, color: "rgba(244,239,226,0.8)" }}>{label}</div>
      <svg width={140} height={460} viewBox="0 0 140 460">
        <rect x={40} y={10} width={60} height={380} rx={30} fill="#f1ede4" stroke="#0b0f1c" strokeWidth={5} />
        <rect x={58} y={30 + 340 * (1 - level)} width={24} height={340 * level + 20} fill={color} />
        <circle cx={70} cy={400} r={48} fill={color} stroke="#0b0f1c" strokeWidth={5} />
      </svg>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 80, color }}>{temp < 0 ? `−${-temp}` : temp}°F</div>
    </div>
  );
};

/** 87: outside −20; inside falling. */
export const Shot87: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(87);
  const inside = Math.round(ramp(f, 0, d, 62, 55, Easing.linear));
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        <Center style={{ flexDirection: "row", gap: 240, paddingTop: 60 }}>
          <Thermo label="OUTSIDE" temp={-20} color={colors.ice} />
          <Thermo label="INSIDE" temp={inside} color={colors.hzAmber} />
        </Center>
      </SlowZoom>
    </GridBackground>
  );
};

/** 88: a cold bedroom: a figure wrapped in blankets in an armchair, a family photo, frost; a slow move to the door. */
export const Shot88: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(88);
  const b = 102;
  const move = ramp(f, b, d, 0, 1, Easing.inOut(Easing.quad));
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.0} to={1.12} origin={`${lerp(40, 15, move)}% 50%`}>
        <ColdRoom wall="#6b6f86">
          <Svg>
            {/* door */}
            <rect x={120} y={300} width={240} height={520} fill="#4a3a32" stroke="#0b0f1c" strokeWidth={6} />
            <circle cx={330} cy={570} r={12} fill="#c8a640" />
            {/* framed photo */}
            <rect x={520} y={250} width={190} height={150} fill="#c8a640" stroke="#0b0f1c" strokeWidth={5} />
            <rect x={538} y={268} width={154} height={114} fill="#d9cfb8" />
            {[0, 1, 2].map((i) => (
              <g key={i}>
                <circle cx={575 + i * 40} cy={310} r={13} fill="#6a5a4a" />
                <path d={`M${557 + i * 40},372 Q${557 + i * 40},330 ${575 + i * 40},330 Q${593 + i * 40},330 ${593 + i * 40},372Z`} fill="#6a5a4a" />
              </g>
            ))}
            {/* armchair with a blanket-wrapped figure */}
            <rect x={760} y={520} width={460} height={320} rx={40} fill="#5a3f3a" stroke="#0b0f1c" strokeWidth={6} />
            <rect x={720} y={600} width={90} height={260} rx={30} fill="#6a4a44" stroke="#0b0f1c" strokeWidth={6} />
            <rect x={1170} y={600} width={90} height={260} rx={30} fill="#6a4a44" stroke="#0b0f1c" strokeWidth={6} />
            <path d="M820,860 Q800,560 990,520 Q1180,560 1160,860Z" fill="#8a6f9a" stroke="#0b0f1c" strokeWidth={6} />
            <path d="M850,860 Q850,700 990,680 Q1130,700 1130,860Z" fill="#7a8fa8" stroke="#0b0f1c" strokeWidth={5} />
            <circle cx={990} cy={500} r={58} fill="#d8b894" stroke="#0b0f1c" strokeWidth={5} />
            <path d="M932,490 Q940,420 990,420 Q1040,420 1048,490 Q1020,460 990,462 Q960,460 932,490Z" fill="#c9ccd2" />
            <path d="M930,520 Q990,560 1050,520 L1052,560 Q990,590 928,560Z" fill="#a33b3b" />
          </Svg>
        </ColdRoom>
      </SlowZoom>
      <Frost amount={0.45} />
    </AbsoluteFill>
  );
};

/** 89: pull back from the house; then the empty driveway, no footprints. */
export const Shot89: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(89);
  const b = 88;
  const lit = () => 0;
  if (f < b) {
    return (
      <SlowZoom durationInFrames={b + 10} from={2.0} to={1.6} origin="55% 62%">
        <Street lit={lit} lamps={0} />
      </SlowZoom>
    );
  }
  return (
    <SlowZoom durationInFrames={d - b} from={2.2} to={2.3} origin="48% 88%">
      <Street lit={lit} lamps={0} />
    </SlowZoom>
  );
};

/** 90: a neighbor's door, closed. */
export const Shot90: React.FC = () => (
  <SlowZoom durationInFrames={shotLen(90)} from={1.0} to={1.05}>
    <AbsoluteFill style={{ background: "#3a4560" }}>
      <Svg>
        {Array.from({ length: 16 }, (_, i) => (
          <line key={i} x1={0} y1={i * 70} x2={1920} y2={i * 70} stroke="#2c3550" strokeWidth={5} />
        ))}
        <rect x={720} y={160} width={480} height={800} fill="#5a2f2a" stroke="#0b0f1c" strokeWidth={8} />
        <rect x={770} y={220} width={380} height={300} fill="#4a2622" stroke="#0b0f1c" strokeWidth={4} />
        <rect x={770} y={580} width={380} height={320} fill="#4a2622" stroke="#0b0f1c" strokeWidth={4} />
        <circle cx={1150} cy={560} r={16} fill="#c8a640" />
        <rect x={1320} y={300} width={60} height={90} rx={10} fill="#2a2f3a" stroke="#0b0f1c" strokeWidth={4} />
        <rect x={600} y={960} width={720} height={120} fill="#8a8f98" />
        <rect x={600} y={950} width={720} height={30} fill={colors.snow} />
      </Svg>
      <Snow opacity={0.6} />
    </AbsoluteFill>
  </SlowZoom>
);

/** 91: the dark house, getting smaller as the camera pulls away. */
export const Shot91: React.FC = () => (
  <SlowZoom durationInFrames={shotLen(91)} from={1.6} to={1.0} origin="55% 62%">
    <Street lit={() => 0} lamps={0} />
  </SlowZoom>
);
