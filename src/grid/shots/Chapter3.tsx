import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { Bathtub, Dishwasher, Dryer, GamingDesk, LaptopTable, LightSwitch, Room, Svg, Thermostat, TV } from "../interiors";
import { project } from "../map";
import { ALL_LIT, ControlRoom, Street, WallClock } from "../scenes";
import { colors, fonts } from "../theme";
import { ClockBox, clamp, GridBackground, lerp, SlowZoom, useEnter } from "../ui";
import { at, Center, shotLen, Tag, USMap } from "./common";

const ease = Easing.inOut(Easing.cubic);
export const ramp = (f: number, a: number, b: number, from = 0, to = 1, easing = ease) =>
  interpolate(f, [a, b], [from, to], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing });

/** State label for the montage, top-center. */
export const Place: React.FC<{ text: string }> = ({ text }) => (
  <div style={{ position: "absolute", top: 90, width: "100%", display: "flex", justifyContent: "center" }}>
    <Tag from={2} size={50} color={colors.window}>
      {text}
    </Tag>
  </div>
);

/** 24: eight o'clock, every window lit; the camera cranes up over the rooftops. */
export const Shot24: React.FC = () => {
  const d = shotLen(24);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.0} to={1.12} origin="50% 75%" pan={[0, 70]}>
        <Street lit={ALL_LIT} lamps={1} />
      </SlowZoom>
      <ClockBox time="8:00 PM" temp="2°F" hz="60.00 Hz" />
    </AbsoluteFill>
  );
};

/** 25: Ohio: the dishwasher door closes, then the bath runs. */
export const Shot25: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(25);
  const bath = at(25, "S36:runs");
  if (f < bath - 4) {
    return (
      <AbsoluteFill>
        <SlowZoom durationInFrames={d} to={1.06}>
          <Room window={[1300, 160]}>
            <Svg>
              <Dishwasher x={300} y={480} door={ramp(f, 6, 26)} />
            </Svg>
          </Room>
        </SlowZoom>
        <Place text="OHIO" />
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d - bath} from={1.04} to={1.1}>
        <Room wall="#9fc3cf" floor="#8f9aa6" window={[1380, 150]}>
          <Svg>
            <Bathtub x={480} y={600} fill={ramp(f, bath, d, 0.1, 0.7, Easing.linear)} />
          </Svg>
        </Room>
      </SlowZoom>
      <Place text="OHIO" />
    </AbsoluteFill>
  );
};

/** 26: Georgia: the game gets turned up. */
export const Shot26: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(26);
  const up = at(26, "S37:louder") - 16;
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} to={1.06}>
        <Room wall="#6f5a7a" floor="#4a3a32" window={[1450, 160]} glowAt={[800, 400]}>
          <Svg>
            <TV x={420} y={200} volume={ramp(f, up, up + 24, 0.45, 0.8)} showVolume={ramp(f, up - 6, up)} />
            {/* sofa back */}
            <path d="M200,1080 L200,880 Q200,840 260,840 L1500,840 Q1560,840 1560,880 L1560,1080Z" fill="#3a3550" stroke="#0b0f1c" strokeWidth={6} />
          </Svg>
        </Room>
      </SlowZoom>
      <Place text="GEORGIA" />
    </AbsoluteFill>
  );
};

/** 27: Pennsylvania: a teenager three hours into a video game; the clock spins. */
export const Shot27: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(27);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} to={1.07}>
        <Room wall="#2b3150" floor="#1f2233" warm={0.45} window={[1440, 150]} glowAt={[700, 420]}>
          <Svg>
            <GamingDesk x={420} y={300} />
            {/* teenager from behind, headphones */}
            <path d="M560,1080 Q560,860 720,850 Q880,860 880,1080Z" fill="#14161f" />
            <circle cx={720} cy={800} r={70} fill="#14161f" />
            <path d="M640,800 Q640,700 720,700 Q800,700 800,800" stroke="#c0392b" strokeWidth={16} fill="none" />
          </Svg>
          <div style={{ position: "absolute", left: 1170, top: 190, scale: "0.5", transformOrigin: "0 0" }}>
            <WallClock hours={20 + ramp(f, 10, d, 0, 3, Easing.linear)} size={460} />
          </div>
        </Room>
      </SlowZoom>
      <Place text="PENNSYLVANIA" />
    </AbsoluteFill>
  );
};

/** 28: laptop at the kitchen table. */
export const Shot28: React.FC = () => {
  const d = shotLen(28);
  return (
    <SlowZoom durationInFrames={d} to={1.07} origin="45% 50%">
      <Room wall="#b88f5e" window={[1400, 140]} glowAt={[600, 420]}>
        <Svg>
          <LaptopTable x={520} y={430} />
        </Svg>
      </Room>
    </SlowZoom>
  );
};

/** 29: a dryer spinning. */
export const Shot29: React.FC = () => {
  const d = shotLen(29);
  return (
    <SlowZoom durationInFrames={d} from={1.02} to={1.1}>
      <Room wall="#8aa0a8" floor="#6c7378" window={[1300, 150]}>
        <Svg>
          <Dryer x={620} y={300} />
        </Svg>
      </Room>
    </SlowZoom>
  );
};

/** 30: a thermostat clicks 70 → 71, then three more click up. */
export const Shot30: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(30);
  const c1 = at(30, "S41:clicks");
  const split = c1 + 26;
  if (f < split) {
    const click = f >= c1 ? 1 : 0;
    return (
      <SlowZoom durationInFrames={d} to={1.08}>
        <Room wall="#d9b27a" window={[1350, 160]}>
          <Center>
            <Thermostat setpoint={70 + click} size={460} click={ramp(f, c1, c1 + 3) - ramp(f, c1 + 6, c1 + 14)} />
          </Center>
        </Room>
      </SlowZoom>
    );
  }
  const walls = ["#c99b62", "#9fb3c8", "#b9a3c4"];
  return (
    <AbsoluteFill style={{ flexDirection: "row" }}>
      {walls.map((w, i) => {
        const t = split + 8 + i * 12;
        return (
          <div key={w} style={{ flex: 1, background: w, display: "flex", justifyContent: "center", alignItems: "center", borderRight: i < 2 ? "8px solid #0b0f1c" : undefined }}>
            <Thermostat setpoint={(i === 1 ? 68 : 71) + (f >= t ? 1 : 0)} size={300} click={ramp(f, t, t + 3) - ramp(f, t + 6, t + 14)} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/** 31: back to the street; nobody thinks twice. */
export const Shot31: React.FC = () => {
  const d = shotLen(31);
  return (
    <SlowZoom durationInFrames={d} from={1.15} to={1.25} origin="30% 55%">
      <Street lit={ALL_LIT} lamps={1} />
    </SlowZoom>
  );
};

/** 32: a light switch flips on; the room glows. */
export const Shot32: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(32);
  const on = ramp(f, 8, 12, 0, 1, Easing.linear);
  return (
    <SlowZoom durationInFrames={d} to={1.06}>
      <Room wall="#d6ae76" warm={lerp(0.25, 1, on)} window={[1350, 160]} glowAt={[960, 300]}>
        <Center>
          <LightSwitch on={on} />
        </Center>
      </Room>
    </SlowZoom>
  );
};

/** Frost creeping in from the corners of the frame. */
export const Frost: React.FC<{ amount: number }> = ({ amount }) =>
  amount <= 0 ? null : (
    <AbsoluteFill
      style={{
        pointerEvents: "none",
        background: `radial-gradient(ellipse at center, rgba(191,231,242,0) ${lerp(95, 45, amount)}%, rgba(191,231,242,${0.75 * amount}) 100%)`,
      }}
    />
  );

/** 33: a porch thermometer drops; frost spreads on the glass. */
export const Shot33: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(33);
  const temp = Math.round(ramp(f, 6, d - 10, 2, -5, Easing.linear));
  const level = (temp + 20) / 60;
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#0b1430, #1b2550)" }}>
      <SlowZoom durationInFrames={d} to={1.08}>
        <Svg>
          <rect x={0} y={760} width={1920} height={320} fill="#7d8aa3" />
          <rect x={0} y={740} width={1920} height={30} fill={colors.snow} />
          {/* house siding */}
          {Array.from({ length: 12 }, (_, i) => (
            <line key={i} x1={1100} y1={120 + i * 55} x2={1920} y2={120 + i * 55} stroke="#2a3550" strokeWidth={4} />
          ))}
          <rect x={1100} y={100} width={820} height={660} fill="#3a4766" opacity={0.6} />
          {/* thermometer */}
          <rect x={860} y={160} width={140} height={600} rx={70} fill="#f1ede4" stroke="#0b0f1c" strokeWidth={6} />
          <rect x={915} y={220} width={30} height={460} rx={15} fill="#dfe4ea" />
          <rect x={915} y={220 + 460 * (1 - level)} width={30} height={460 * level} rx={15} fill={colors.hzRed} />
          <circle cx={930} cy={700} r={44} fill={colors.hzRed} stroke="#0b0f1c" strokeWidth={5} />
          {[-20, -10, 0, 10, 20, 30, 40].map((t) => {
            const y = 220 + 460 * (1 - (t + 20) / 60);
            return (
              <g key={t}>
                <line x1={955} y1={y} x2={980} y2={y} stroke="#0b0f1c" strokeWidth={4} />
                <text x={1010} y={y + 10} fill={colors.white} fontFamily="IBM Plex Mono" fontSize={28}>
                  {t}
                </text>
              </g>
            );
          })}
        </Svg>
      </SlowZoom>
      <Frost amount={ramp(f, 0, d, 0.2, 0.9, Easing.linear)} />
      <div style={{ position: "absolute", left: 380, top: 420, fontFamily: fonts.mono, fontWeight: 600, fontSize: 140, color: colors.frost, textShadow: "0 4px 20px #000" }}>
        {temp === 0 ? "0" : temp < 0 ? `−${-temp}` : temp}°F
      </div>
    </AbsoluteFill>
  );
};

/** Heat pump box with a fan; the backup element glows red. */
const HeatPump: React.FC<{ backup: number; toaster?: number }> = ({ backup, toaster = 0 }) => {
  const f = useCurrentFrame();
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <g opacity={1 - toaster}>
        <rect x={360} y={330} width={560} height={480} rx={16} fill="#c9ced6" stroke="#0b0f1c" strokeWidth={6} />
        <circle cx={640} cy={570} r={180} fill="#8a9098" stroke="#0b0f1c" strokeWidth={5} />
        <g transform={`rotate(${f * 12 * (1 - backup * 0.7)},640,570)`}>
          {[0, 120, 240].map((a) => (
            <ellipse key={a} cx={640} cy={490} rx={42} ry={80} fill="#4a525c" transform={`rotate(${a},640,570)`} />
          ))}
        </g>
        <text x={640} y={300} textAnchor="middle" fill={colors.white} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={40}>
          HEAT PUMP
        </text>
      </g>
      {/* backup heater coil */}
      <g transform={`translate(${lerp(1120, 760, toaster)},${lerp(420, 380, toaster)})`}>
        <rect x={0} y={0} width={440} height={300} rx={20} fill={toaster > 0.5 ? "#c9ced6" : "#2a3142"} stroke="#0b0f1c" strokeWidth={6} />
        {toaster > 0 ? (
          <g opacity={toaster}>
            <rect x={60} y={-30} width={140} height={40} rx={10} fill="#2a3142" />
            <rect x={240} y={-30} width={140} height={40} rx={10} fill="#2a3142" />
            <rect x={440} y={140} width={30} height={20} fill="#555" />
          </g>
        ) : null}
        {Array.from({ length: 7 }, (_, i) => (
          <path
            key={i}
            d={`M${50 + i * 55},40 q20,30 0,60 q-20,30 0,60 q20,30 0,60 q-20,30 0,60`}
            stroke={`rgb(${Math.round(lerp(90, 255, backup))},${Math.round(lerp(90, 80, backup))},${Math.round(lerp(100, 40, backup))})`}
            strokeWidth={10}
            fill="none"
            style={{ filter: backup > 0.5 ? `drop-shadow(0 0 ${12 * backup}px #ff5a2a)` : undefined }}
          />
        ))}
      </g>
    </svg>
  );
};

/** 34: heat pump; the backup heater switches on. */
export const Shot34: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(34);
  const on = at(34, "S46:backup");
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        <HeatPump backup={ramp(f, on, on + 16)} />
      </SlowZoom>
      <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center" }}>
        <Tag from={on} size={50} color={colors.hzRed}>
          BACKUP HEAT: ON
        </Tag>
      </div>
    </GridBackground>
  );
};

/** 35: the backup heater becomes a giant toaster. */
export const Shot35: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(35);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.05} to={1.12}>
        <HeatPump backup={1} toaster={ramp(f, 2, 22)} />
      </SlowZoom>
    </GridBackground>
  );
};

/** Little toaster icon at (x, y). */
const Toaster: React.FC<{ x: number; y: number; s?: number; o?: number }> = ({ x, y, s = 1, o = 1 }) => (
  <g transform={`translate(${x},${y}) scale(${s})`} opacity={o}>
    <rect x={-22} y={-14} width={44} height={30} rx={6} fill="#c9ced6" stroke="#0b0f1c" strokeWidth={3} />
    <rect x={-14} y={-20} width={10} height={8} fill="#ff6a3a" />
    <rect x={4} y={-20} width={10} height={8} fill="#ff6a3a" />
  </g>
);

const TOASTERS = (() => {
  const out: [number, number][] = [];
  let s = 5;
  const r = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  while (out.length < 140) {
    const lon = -97 + r() * 28;
    const lat = 29 + r() * 17;
    if (lon > -82 && lat < 31) continue;
    if (lon > -75 && lat < 39) continue;
    out.push(project(lon, lat));
  }
  return out;
})();

/** 36: toasters multiply across the eastern US. */
export const Shot36: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(36);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06} origin="65% 45%">
        <USMap west={0.15} texas={0.15} east={0.35}>
          {TOASTERS.map(([x, y], i) => {
            const t = (i / TOASTERS.length) * (d - 16);
            const p = clamp((f - t) / 6);
            return p > 0 ? <Toaster key={i} x={x} y={y} s={0.6 + 0.4 * p} o={p} /> : null;
          })}
        </USMap>
      </SlowZoom>
      <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center" }}>
        <Tag from={6} size={56} color="#ff8a5a">
          × MILLIONS
        </Tag>
      </div>
    </GridBackground>
  );
};

/** 37: demand climbs toward the all-time winter record. */
export const Shot37: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(37);
  const t = ramp(f, 4, d - 6, 0, 1, Easing.out(Easing.quad));
  const pts = Array.from({ length: 61 }, (_, i) => {
    const x = 260 + i * 23;
    const base = 800 - i * 5 - Math.sin(i / 4) * 30;
    return [x, base - Math.max(0, i - 30) ** 1.6 * 1.3] as [number, number];
  });
  const shown = pts.slice(0, Math.max(2, Math.round(t * pts.length)));
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05} origin="80% 40%">
        <Svg>
          <line x1={260} y1={300} x2={1700} y2={300} stroke={colors.hzRed} strokeWidth={5} strokeDasharray="20 14" />
          <text x={1700} y={280} textAnchor="end" fill={colors.hzRed} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34}>
            ALL-TIME WINTER RECORD
          </text>
          <line x1={260} y1={840} x2={1700} y2={840} stroke="rgba(255,255,255,0.3)" strokeWidth={3} />
          <polyline points={shown.map((p) => p.join(",")).join(" ")} fill="none" stroke={colors.window} strokeWidth={9} strokeLinejoin="round" />
          <circle cx={shown[shown.length - 1][0]} cy={shown[shown.length - 1][1]} r={14} fill={colors.window} />
        </Svg>
      </SlowZoom>
      <div style={{ position: "absolute", top: 100, left: 260 }}>
        <Tag from={2} size={46} color={colors.window}>
          DEMAND → RECORD
        </Tag>
      </div>
    </GridBackground>
  );
};

/** 38: the street, quiet, snow falling. */
export const Shot38: React.FC = () => (
  <SlowZoom durationInFrames={shotLen(38)} from={1.12} to={1.04} origin="50% 60%">
    <Street lit={ALL_LIT} lamps={1} />
  </SlowZoom>
);

/** 39: a slow push into the dark sky over the town. */
export const Shot39: React.FC = () => (
  <SlowZoom durationInFrames={shotLen(39)} from={1.3} to={1.42} origin="50% 10%">
    <Street lit={ALL_LIT} lamps={1} snow={0.6} />
  </SlowZoom>
);

/** 40: the temperature falls one degree at a time over the quiet street. */
export const Shot40: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(40);
  const temp = 8 + Math.min(4, Math.floor(ramp(f, 10, d - 20, 0, 4.99, Easing.linear)));
  const tickF = 10 + ((temp - 8) * (d - 30)) / 5;
  const pop = 1 + 0.12 * Math.max(0, 1 - (f - tickF) / 8);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.04} to={1.12} origin="50% 60%">
        <Street lit={ALL_LIT} lamps={1} />
      </SlowZoom>
      <Frost amount={ramp(f, 0, d, 0.1, 0.45, Easing.linear)} />
      <div style={{ position: "absolute", top: 150, width: "100%", display: "flex", justifyContent: "center" }}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 170, color: colors.frost, background: "rgba(2,5,14,0.6)", padding: "0 40px", textShadow: "0 6px 30px #000", scale: String(pop) }}>−{temp}°F</div>
      </div>
    </AbsoluteFill>
  );
};

/** 41: control room, 60.00 on the wall. */
export const Shot41: React.FC = () => (
  <SlowZoom durationInFrames={shotLen(41)} from={1.2} to={1.28} origin="50% 38%">
    <ControlRoom hz={60} />
  </SlowZoom>
);

/** 42: two operators exchange a look; one leans in. */
export const Shot42: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(42);
  return (
    <SlowZoom durationInFrames={d} from={1} to={1.08} origin="50% 70%">
      <ControlRoom hz={f > d * 0.6 ? 59.99 : 60} operatorLook={ramp(f, 14, 40) - ramp(f, 80, 100) * 0.5} />
    </SlowZoom>
  );
};
