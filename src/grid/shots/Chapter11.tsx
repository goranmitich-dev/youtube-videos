import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { Bathtub, GamingDesk, Room, Svg, Thermostat, TV } from "../interiors";
import { project } from "../map";
import { ALL_LIT, ControlRoom, Snow, Street, WallClock } from "../scenes";
import { colors, fonts } from "../theme";
import { ClockBox, clamp, GridBackground, lerp, SlowZoom } from "../ui";
import { at, Center, PlantIcon, PowerLine, shotLen, USMap } from "./common";
import { AirMass } from "./Chapter2";
import { Place, ramp } from "./Chapter3";
import { Compressor, SensingLine } from "./Chapter4";
import { Towers } from "./Chapter5";
import { TopTag } from "./Chapter6";
import { StatementCard } from "./Chapter7";
import { At, Badge, ColdWarm } from "./Chapter10";

/** 174: the clock spins back to 6 p.m.: replay. */
export const Shot174: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(174);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <Center style={{ paddingBottom: 80 }}>
          <WallClock hours={lerp(31, 18, ramp(f, 0, d - 8, 0, 1, Easing.inOut(Easing.cubic)))} size={460} />
        </Center>
      </SlowZoom>
      <TopTag from={4} color={colors.window}>
        ⟲ REPLAY
      </TopTag>
    </GridBackground>
  );
};

/** 175: same weather map, same arctic air. */
export const Shot175: React.FC = () => {
  const f = useCurrentFrame();
  return <AirMass f={f} d={shotLen(175)} />;
};

/** 176: Ohio bath; Georgia game; Pennsylvania gamer (callbacks). */
export const Shot176: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(176);
  const b1 = 97;
  const b2 = 148;
  if (f < b1) {
    return (
      <AbsoluteFill>
        <SlowZoom durationInFrames={b1 + 10} from={1.04} to={1.1}>
          <Room wall="#9fc3cf" floor="#8f9aa6" window={[1380, 150]}>
            <Svg>
              <Bathtub x={480} y={600} fill={ramp(f, 0, b1, 0.2, 0.6, Easing.linear)} />
            </Svg>
          </Room>
        </SlowZoom>
        <Place text="OHIO" />
        <ClockBox time="8:00 PM" temp="−8°F" hz="60.00 Hz" hzColor={colors.hzGreen} />
      </AbsoluteFill>
    );
  }
  if (f < b2) {
    return (
      <AbsoluteFill>
        <SlowZoom durationInFrames={b2 - b1 + 10} to={1.06}>
          <Room wall="#6f5a7a" floor="#4a3a32" window={[1450, 160]} glowAt={[800, 400]}>
            <Svg>
              <TV x={420} y={200} volume={0.8} showVolume={0} />
              <path d="M200,1080 L200,880 Q200,840 260,840 L1500,840 Q1560,840 1560,880 L1560,1080Z" fill="#3a3550" stroke="#0b0f1c" strokeWidth={6} />
            </Svg>
          </Room>
        </SlowZoom>
        <Place text="GEORGIA" />
        <ClockBox time="8:00 PM" temp="−8°F" hz="60.00 Hz" hzColor={colors.hzGreen} />
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d - b2} to={1.07}>
        <Room wall="#2b3150" floor="#1f2233" warm={0.45} window={[1440, 150]} glowAt={[700, 420]}>
          <Svg>
            <GamingDesk x={420} y={300} />
            <path d="M560,1080 Q560,860 720,850 Q880,860 880,1080Z" fill="#14161f" />
            <circle cx={720} cy={800} r={70} fill="#14161f" />
            <path d="M640,800 Q640,700 720,700 Q800,700 800,800" stroke="#c0392b" strokeWidth={16} fill="none" />
          </Svg>
        </Room>
      </SlowZoom>
      <Place text="PENNSYLVANIA" />
      <ClockBox time="8:00 PM" temp="−8°F" hz="60.00 Hz" hzColor={colors.hzGreen} />
    </AbsoluteFill>
  );
};

/** The preheat-and-ease-off temperature curve (reveal 0..1). */
const SmartCurve: React.FC<{ reveal: number }> = ({ reveal }) => {
  const X = (h: number) => 380 + ((h - 12) / 12) * 1200;
  const Y = (t: number) => 720 - (t - 64) * 40;
  const smart = (h: number) => (h < 14 ? 68 : h < 18 ? lerp(68, 71, (h - 14) / 4) : h < 20 ? 71 : h < 22 ? lerp(71, 67.5, (h - 20) / 2) : 67.5);
  const pts = Array.from({ length: 121 }, (_, i) => 12 + (i / 120) * 12)
    .filter((h) => h <= 12 + 12 * reveal)
    .map((h) => `${X(h)},${Y(smart(h))}`)
    .join(" ");
  return (
    <Svg>
      <line x1={X(12)} y1={760} x2={X(24)} y2={760} stroke={colors.white} strokeWidth={4} />
      {[12, 15, 18, 20, 24].map((h) => (
        <text key={h} x={X(h)} y={805} textAnchor="middle" fontFamily="IBM Plex Mono" fontSize={30} fill={h === 20 ? colors.window : "rgba(244,239,226,0.7)"}>
          {h === 12 ? "NOON" : h === 24 ? "12 AM" : h === 20 ? "8 PM" : `${h - 12} PM`}
        </text>
      ))}
      <rect x={X(19.5)} y={300} width={X(21) - X(19.5)} height={460} fill={colors.hzRed} opacity={0.12} />
      <polyline points={pts} fill="none" stroke={colors.window} strokeWidth={8} strokeLinejoin="round" />
    </Svg>
  );
};

/** 177: smarter thermostats: the curve draws. */
export const Shot177: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(177);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04}>
        <SmartCurve reveal={ramp(f, 0, d, 0.1, 0.75, Easing.inOut(Easing.quad))} />
      </SlowZoom>
      <TopTag from={4} color={colors.window}>
        SMARTER THERMOSTATS
      </TopTag>
    </GridBackground>
  );
};

/** 178: afternoon sun as the thermostat preheats; then 8 p.m., easing off a degree. */
export const Shot178: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(178);
  const ease = at(178, "S248:ease") - 4;
  // 3 PM dissolves into 8 PM over 14 frames: no hard switch of the labels.
  const x = ramp(f, ease - 7, ease + 7);
  const layer = (sun: boolean) => {
    const setpoint = sun ? (f < 30 ? 70 : 71) : f < ease + 24 ? 71 : 70;
    return (
      <AbsoluteFill style={{ opacity: sun ? 1 - x : x }}>
        <SlowZoom durationInFrames={d} from={1.0} to={1.09}>
          <Room wall={sun ? "#d8b07a" : "#a07a52"} window={[1380, 150]} warm={1} glowAt={[960, 420]} sky={sun ? "#9fb6d2" : "#16204a"}>
            {sun ? <AbsoluteFill style={{ background: "linear-gradient(115deg, rgba(255,230,160,0.0) 40%, rgba(255,230,160,0.35) 55%, rgba(255,230,160,0) 70%)" }} /> : null}
            <At x={700} y={480}>
              <Thermostat setpoint={setpoint} size={360} click={sun ? ramp(f, 28, 32) * (1 - ramp(f, 32, 40)) : ramp(f, ease + 22, ease + 26) * (1 - ramp(f, ease + 26, ease + 34))} />
            </At>
          </Room>
        </SlowZoom>
        <ClockBox time={sun ? "3:00 PM" : "8:00 PM"} temp={sun ? "2°F" : "−8°F"} hz="60.00 Hz" hzColor={colors.hzGreen} />
        <At x={960} y={860}>
          <Badge p={1} color={sun ? colors.window : colors.ice} size={40}>
            {sun ? "PREHEATED" : "EASING OFF"}
          </Badge>
        </At>
      </AbsoluteFill>
    );
  };
  return (
    <AbsoluteFill>
      {x < 1 ? layer(true) : null}
      {x > 0 ? layer(false) : null}
    </AbsoluteFill>
  );
};

/** 179: 11 p.m.: the plant in the cold, sensing lines warm with heat tracing. */
export const Shot179: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(179);
  const pulse = 0.75 + 0.25 * Math.sin(f / 6);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.1} to={1.16} origin="40% 45%">
        <SensingLine ice={0} haywire={0} trip={0} />
        <Svg>
          <path d="M520,600 L520,380 L1180,380" stroke="#ff7a3a" strokeWidth={8} fill="none" strokeDasharray="18 12" opacity={ramp(f, 2, 14) * pulse} style={{ filter: "drop-shadow(0 0 14px #ff7a3a)" }} />
        </Svg>
      </SlowZoom>
      <ClockBox time="11:00 PM" temp="−18°F" hz="60.00 Hz" hzColor={colors.hzGreen} />
    </GridBackground>
  );
};

/** 180: compressor lights on, CRITICAL; then wide: the plant's steam keeps rising. */
export const Shot180: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(180);
  const b = 188;
  if (f < b) {
    const wrapped = at(180, "S250:wrapped");
    const list = at(180, "S250:list");
    return (
      <AbsoluteFill style={{ background: "linear-gradient(#05070f, #121b36)" }}>
        <SlowZoom durationInFrames={b + 10} from={1.0} to={1.06} origin="50% 55%">
          <Svg>
            <Compressor lights={1} x={650} y={480} s={1} />
            <rect x={350} y={692} width={1280 * ramp(f, wrapped - 6, wrapped + 20)} height={56} rx={14} fill="#e9a23b" stroke="#0b0f1c" strokeWidth={4} opacity={0.95} />
          </Svg>
          <At x={960} y={300}>
            <div style={{ rotate: "-4deg" }}>
              <Badge p={ramp(f, list - 6, list + 8)} color={colors.hzGreen} size={52}>
                CRITICAL · KEEP ON
              </Badge>
            </div>
          </At>
          <Snow opacity={0.6} />
        </SlowZoom>
        <ClockBox time="11:00 PM" temp="−18°F" hz="60.00 Hz" hzColor={colors.hzGreen} />
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#060a18, #1d2a4a)" }}>
      <SlowZoom durationInFrames={d - b} from={1.0} to={1.05}>
        <At x={960} y={500}>
          <PlantIcon size={640} />
        </At>
        <Svg>
          <rect y={800} width={1920} height={280} fill={colors.snow} opacity={0.85} />
        </Svg>
        <Snow opacity={0.7} />
      </SlowZoom>
      <TopTag from={b} color={colors.hzGreen}>
        THE PLANTS KEEP RUNNING
      </TopTag>
    </AbsoluteFill>
  );
};

/** 181: 3:04 a.m.: the line sags into the tree again; an arc. */
export const Shot181: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(181);
  const hit = at(181, "S252:tree") + 4;
  const arc = f >= hit ? Math.max(0, Math.sin(clamp((f - hit) / 14) * Math.PI)) : 0;
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.15} to={1.22} origin="50% 50%">
        <Towers sag={ramp(f, 0, hit, 0.45, 0.62)} ice={1} tree dead={f >= hit + 6 ? 1 : 0} arc={arc} />
      </SlowZoom>
      <ClockBox time="3:04 AM" temp="−24°F" hz="59.96 Hz" hzColor={colors.hzGreen} />
    </AbsoluteFill>
  );
};

/** 182: ice on the line, close. */
export const Shot182: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(182);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.6} to={1.72} origin="50% 45%">
        <Towers sag={0.4} ice={ramp(f, 0, d, 0.8, 1)} />
      </SlowZoom>
    </AbsoluteFill>
  );
};

/** Home-battery dots in the eastern grid, all pulsing; `push` 0..1 sends power inward. */
const BatteryDots: React.FC<{ push: number }> = ({ push }) => {
  const f = useCurrentFrame();
  const dots = React.useMemo(() => {
    const out: [number, number][] = [];
    let s = 11;
    const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
    while (out.length < 220) out.push(project(-97 + r() * 28, 30 + r() * 15));
    return out;
  }, []);
  const [gx, gy] = project(-84, 39);
  const pulse = 0.5 + 0.5 * Math.sin(f / 9);
  return (
    <g clipPath="url(#us-clip)">
      {dots.map(([x, y], i) => (
        <g key={i}>
          {push > 0 ? <line x1={x} y1={y} x2={lerp(x, gx, 0.12 * push)} y2={lerp(y, gy, 0.12 * push)} stroke={colors.gold} strokeWidth={3} opacity={0.7 * push} /> : null}
          <circle cx={x} cy={y} r={6 + 3 * pulse} fill={colors.hzGreen} opacity={0.45 + 0.5 * pulse} />
        </g>
      ))}
    </g>
  );
};

/** 183: thousands of home batteries push power back into the grid. */
export const Shot183: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(183);
  const push = at(183, "S254:push");
  return (
    <AbsoluteFill style={{ background: "#050915" }}>
      <SlowZoom durationInFrames={d} from={1.15} to={1.22} origin="65% 45%">
        <USMap>
          <BatteryDots push={ramp(f, push - 6, push + 14)} />
        </USMap>
      </SlowZoom>
      <ClockBox time="3:05 AM" temp="−24°F" hz="59.94 Hz" hzColor={colors.hzGreen} />
    </AbsoluteFill>
  );
};

/** 184: power flows in from a warmer region along the new lines. */
export const Shot184: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(184);
  const links: [number, number, number, number][] = [
    [-104, 33, -88, 41],
    [-100, 30, -84, 36],
    [-110, 36, -94, 44],
  ];
  return (
    <AbsoluteFill style={{ background: "#050915" }}>
      <SlowZoom durationInFrames={d} from={1.06} to={1.12}>
        <USMap>
          <ColdWarm p={1} />
          {links.map(([a, b, c, e], i) => {
            const [x1, y1] = project(a, b);
            const [x2, y2] = project(c, e);
            return <PowerLine key={i} x1={x1} y1={y1} x2={x2} y2={y2} flow={ramp(f, 4 + i * 6, 16 + i * 6)} width={8} />;
          })}
        </USMap>
      </SlowZoom>
      <ClockBox time="3:05 AM" temp="−24°F" hz="59.92 Hz" hzColor={colors.hzGreen} />
    </AbsoluteFill>
  );
};

/** 185: the readout dips to 59.90, holds, climbs back to 60.00; operators exhale. */
export const Shot185: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(185);
  const b1 = 58;
  const b2 = 111;
  const hz = f < b1 ? lerp(60, 59.9, ramp(f, 6, b1 - 4)) : f < b2 ? 59.9 : lerp(59.9, 60, ramp(f, b2, b2 + 24));
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.05} to={1.2} origin="50% 30%">
        <ControlRoom hz={Math.round(hz * 100) / 100} operatorLook={f < b2 ? 0.6 : lerp(0.6, 0, ramp(f, b2 + 10, b2 + 30))} />
      </SlowZoom>
      {f >= b1 ? (
        <TopTag from={f < b2 ? b1 : b2} color={f < b2 ? colors.hzAmber : colors.hzGreen}>
          {f < b2 ? "59.90 Hz · HOLDING" : "60.00 Hz"}
        </TopTag>
      ) : null}
    </AbsoluteFill>
  );
};

/** 186: a neighbor knocks; the door opens; warm light spills out. */
export const Shot186: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(186);
  const open = ramp(f, at(186, "S260") - 10, at(186, "S260") + 16, 0, 1, Easing.inOut(Easing.quad));
  const knocks = [12, 24, 36];
  return (
    <AbsoluteFill style={{ background: "#3a4766" }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.08} origin="50% 45%">
        <Svg>
          {Array.from({ length: 22 }, (_, i) => (
            <line key={i} x1={0} y1={40 + i * 50} x2={1920} y2={40 + i * 50} stroke="#2e3a55" strokeWidth={4} />
          ))}
          {/* warm doorway behind the door */}
          <rect x={760} y={160} width={400} height={700} fill="#ffd590" />
          <polygon points={`760,860 1160,860 ${1160 + 300 * open},1080 ${760 - 300 * open},1080`} fill="#ffd590" opacity={0.45 * open} />
          {/* the door swings inward (narrows) */}
          <rect x={760} y={160} width={400 * (1 - 0.85 * open)} height={700} fill="#6b2a24" stroke="#1a0f0c" strokeWidth={10} />
          <circle cx={760 + 400 * (1 - 0.85 * open) - 50} cy={540} r={14} fill={colors.gold} opacity={1 - open} />
          {knocks.map((k, i) => {
            const t = ramp(f, k, k + 16);
            return t > 0 && t < 1 ? <circle key={i} cx={900} cy={420} r={30 + t * 120} fill="none" stroke="#f4efe2" strokeWidth={6} opacity={0.7 * (1 - t)} /> : null;
          })}
          {/* the visitor's hand */}
          {(() => {
            const k = knocks.reduce((acc, kk) => acc + Math.max(0, 1 - Math.abs(f - kk) / 5), 0);
            const away = ramp(f, 44, 60);
            return (
              <g transform={`translate(${560 + clamp(k) * 30 - away * 200},${380 + away * 200})`} opacity={1 - away}>
                <rect x={-200} y={10} width={210} height={70} rx={30} fill="#3c5a8a" />
                <rect x={0} y={0} width={110} height={90} rx={36} fill="#e8c9a0" stroke="#0b0f1c" strokeWidth={4} />
              </g>
            );
          })()}
        </Svg>
        <Snow opacity={0.6} />
      </SlowZoom>
    </AbsoluteFill>
  );
};

/** 187: sunrise over the street, every window warm. */
export const Shot187: React.FC = () => {
  const d = shotLen(187);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06} origin="50% 60%">
        <Street dusk={1} lamps={0} lit={ALL_LIT} snow={0.3} />
        <AbsoluteFill style={{ background: "linear-gradient(rgba(255,170,110,0.25), rgba(0,0,0,0) 60%)" }} />
      </SlowZoom>
      <ClockBox time="7:10 AM" temp="−20°F" hz="60.00 Hz" hzColor={colors.hzGreen} />
    </AbsoluteFill>
  );
};

/** 188: a newspaper with an empty front page; then a video player with nothing to play. */
export const Shot188: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(188);
  const b = 46;
  if (f < b) {
    return (
      <GridBackground>
        <SlowZoom durationInFrames={b + 10} from={1.0} to={1.06}>
          <Center style={{ paddingBottom: 80 }}>
            <div style={{ width: 820, height: 640, background: "#efe9db", border: `5px solid ${colors.ink}`, boxShadow: "10px 12px 0 rgba(0,0,0,0.35)", rotate: "-3deg", padding: "30px 46px", boxSizing: "border-box", display: "flex", flexDirection: "column", gap: 18 }}>
              <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 72, color: colors.ink, textAlign: "center", borderBottom: `4px double ${colors.ink}`, paddingBottom: 10 }}>The Morning Post</div>
              <div style={{ height: 90, border: `3px dashed rgba(27,27,27,0.25)` }} />
              {Array.from({ length: 6 }, (_, i) => (
                <div key={i} style={{ height: 14, width: `${90 - (i % 3) * 12}%`, background: "rgba(27,27,27,0.08)" }} />
              ))}
            </div>
          </Center>
        </SlowZoom>
        <TopTag from={2} color={colors.white}>
          NO HEADLINE
        </TopTag>
      </GridBackground>
    );
  }
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d - b} from={1.0} to={1.05}>
        <Center style={{ paddingBottom: 80 }}>
          <div style={{ width: 960, height: 560, background: "#000", border: "4px solid #2a3142", borderRadius: 14, position: "relative", display: "flex", alignItems: "center", justifyContent: "center" }}>
            <svg width={150} height={150} viewBox="0 0 150 150">
              <circle cx={75} cy={75} r={70} fill="rgba(255,255,255,0.08)" />
              <path d="M58,45 L108,75 L58,105Z" fill="rgba(255,255,255,0.35)" />
            </svg>
            <div style={{ position: "absolute", left: 20, right: 20, bottom: 18, height: 8, background: "rgba(255,255,255,0.2)", borderRadius: 4 }} />
            <div style={{ position: "absolute", left: 24, bottom: 34, fontFamily: fonts.mono, fontSize: 26, color: "rgba(255,255,255,0.6)" }}>0:00 / 0:00</div>
          </div>
        </Center>
      </SlowZoom>
      <TopTag from={b} color={colors.white}>
        NOTHING TO PLAY
      </TopTag>
    </GridBackground>
  );
};

/** 189: slow pull back over the town in morning light. */
export const Shot189: React.FC = () => {
  const d = shotLen(189);
  return (
    <SlowZoom durationInFrames={d} from={1.15} to={1.0} origin="50% 55%">
      <Street dusk={1} lamps={0} lit={() => 0.7} snow={0.25} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(255,190,130,0.2), rgba(0,0,0,0) 60%)" }} />
    </SlowZoom>
  );
};

/** 190: BORING IS THE GOAL. */
export const Shot190: React.FC = () => <StatementCard text="BORING IS THE GOAL" color={colors.hzGreen} d={shotLen(190)} />;

/** 191: end card: title over a lit night street; stay warm; like and subscribe; then quiet end-screen space. */
export const Shot191: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(191);
  const b = 36;
  const clickAt = (cue: string) => at(191, cue) - b;
  const outAt = at(191, "S269") + 40;
  const demo = f >= b - 6 && f < outAt + 12;
  const demoOp = ramp(f, b - 6, b + 4) * (1 - ramp(f, outAt, outAt + 12));
  const titleOp = 1 - ramp(f, b - 6, b + 4);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.0} to={1.08} origin="50% 60%">
        <Street lamps={1} lit={ALL_LIT} />
      </SlowZoom>
      <AbsoluteFill style={{ background: "rgba(4,7,15,0.45)", opacity: f < b ? 0 : 1 }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 24, paddingBottom: 200, opacity: titleOp }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 96, color: colors.window, textShadow: "0 4px 30px rgba(0,0,0,0.8)", opacity: ramp(f, 0, 10) }}>Stay warm out there.</div>
      </AbsoluteFill>
      {demo ? (
        <AbsoluteFill style={{ opacity: demoOp }}>
          <LikeSubscribe g={f - b} clicks={[clickAt("S267:like"), clickAt("S267:subscribe"), clickAt("S268:helps")]} title="THANKS FOR WATCHING" />
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

