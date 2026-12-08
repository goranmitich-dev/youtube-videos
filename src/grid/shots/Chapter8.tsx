import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import { LightSwitch, Room, Svg } from "../interiors";
import { project } from "../map";
import { ControlRoom, FreqReadout, Street } from "../scenes";
import { colors, fonts } from "../theme";
import { clamp, GridBackground, lerp, SlowZoom } from "../ui";
import { at, Center, PlantIcon, PowerLine, shotLen, Tag, USMap } from "./common";
import { ramp } from "./Chapter3";
import { Plug, TopTag } from "./Chapter6";
import { StatementCard } from "./Chapter7";

/** 107: day 3: the control room at dawn; the big map is completely black. */
export const Shot107: React.FC = () => {
  const d = shotLen(107);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.0} to={1.3} origin="50% 38%">
        <ControlRoom hz={0} reserves={0} alarm={0.3} operatorLook={0.3}>
          <Svg>
            {/* coffee cups */}
            {[420, 600, 1240, 1430].map((x) => (
              <g key={x}>
                <rect x={x} y={770} width={44} height={50} rx={6} fill="#e9e2cf" stroke="#0b0f1c" strokeWidth={3} />
                <path d={`M${x + 44},780 q16,0 16,14 q0,14 -16,14`} stroke="#e9e2cf" strokeWidth={5} fill="none" />
              </g>
            ))}
          </Svg>
        </ControlRoom>
      </SlowZoom>
      <AbsoluteFill style={{ background: "linear-gradient(rgba(255,170,110,0.10), rgba(0,0,0,0))", pointerEvents: "none" }} />
      <TopTag from={4} color={colors.window}>
        DAY 3
      </TopTag>
    </AbsoluteFill>
  );
};

/** 108: flip the grid back on? Nothing happens. */
export const Shot108: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(108);
  return (
    <SlowZoom durationInFrames={d} to={1.06}>
      <Room wall="#3a4560" warm={0.25} window={[1380, 160]}>
        <Center>
          <div style={{ scale: "1.3" }}>
            <LightSwitch on={ramp(f, 14, 20, 0, 1, Easing.linear)} />
          </div>
        </Center>
      </Room>
    </SlowZoom>
  );
};

/** 109: a power plant needs power to start: pumps, fans, controls. */
export const Shot109: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(109);
  const parts: [string, string][] = [
    ["PUMPS", "S152:pumps"],
    ["FANS", "S152:fans"],
    ["CONTROLS", "S152:controls"],
  ];
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        <div style={{ position: "absolute", left: 160, top: 40, scale: "1.45", transformOrigin: "0 0" }}>
          <PlantIcon size={560} steam={false} />
        </div>
        {parts.map(([label, cue], i) => {
          const t = at(109, cue) - 4;
          return (
            <div key={label} style={{ position: "absolute", left: 1240, top: 270 + i * 200, display: "flex", alignItems: "center", gap: 26, opacity: ramp(f, t, t + 8) }}>
              <Plug size={110} off={0} />
              <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 54, color: colors.white, letterSpacing: 4 }}>{label}</div>
            </div>
          );
        })}
      </SlowZoom>
    </GridBackground>
  );
};

/** 110: a big plant needs a lot of power just to wake up. */
export const Shot110: React.FC = () => {
  const d = shotLen(110);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.08}>
        <Center style={{ flexDirection: "column", gap: 150, paddingBottom: 170 }}>
          <div style={{ scale: "1.45" }}>
            <PlantIcon size={460} steam={false} />
          </div>
          <Tag from={8} size={52} color={colors.hzAmber}>
            NEEDS POWER TO START
          </Tag>
        </Center>
      </SlowZoom>
    </GridBackground>
  );
};

const BLACKSTART: [number, number][] = [
  [-85, 36], [-80, 41.5], [-76, 43], [-90, 34], [-82, 33],
];

/** A star marker for a black-start unit. */
const Star: React.FC<{ x: number; y: number; p: number }> = ({ x, y, p }) => {
  const pts = Array.from({ length: 10 }, (_, i) => {
    const r = i % 2 ? 9 : 22;
    const a = (i * Math.PI) / 5 - Math.PI / 2;
    return `${x + Math.cos(a) * r},${y + Math.sin(a) * r}`;
  }).join(" ");
  return (
    <g opacity={p}>
      <circle cx={x} cy={y} r={40 * p} fill={colors.window} opacity={0.25} />
      <polygon points={pts} fill={colors.window} stroke="#0b0f1c" strokeWidth={3} />
    </g>
  );
};

/** 111: on the black map, a few special units glow. */
export const Shot111: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(111);
  return (
    <AbsoluteFill style={{ background: "#02040a" }}>
      <SlowZoom durationInFrames={d} from={1.1} to={1.16} origin="66% 48%">
        <USMap land="#0a1124" showNeighbors={false}>
          {BLACKSTART.map(([lo, la], i) => {
            const [x, y] = project(lo, la);
            return <Star key={i} x={x} y={y} p={ramp(f, 20 + i * 10, 32 + i * 10)} />;
          })}
        </USMap>
      </SlowZoom>
      <TopTag from={10} color={colors.window}>
        BLACK-START UNITS
      </TopTag>
    </AbsoluteFill>
  );
};

/** 112: a hydro dam in winter; then a small gas turbine with its battery bank. */
export const Shot112: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(112);
  const b = 38;
  if (f < b) {
    return (
      <SlowZoom durationInFrames={b + 10} to={1.05}>
        <AbsoluteFill style={{ background: "linear-gradient(#141b30, #2a3658)" }}>
          <Svg>
            <path d="M0,300 L560,300 L560,900 L0,900Z" fill="#6a7a8a" />
            <path d="M1360,300 L1920,300 L1920,900 L1360,900Z" fill="#6a7a8a" />
            <path d="M560,280 L1360,280 L1300,900 L620,900Z" fill="#b9c0ca" stroke="#0b0f1c" strokeWidth={6} />
            <rect x={540} y={250} width={840} height={40} fill={colors.snow} />
            {[760, 900, 1040, 1180].map((x, i) => (
              <g key={x}>
                <rect x={x - 30} y={520} width={60} height={120} fill="#2a3142" />
                {Array.from({ length: 5 }, (_, k) => {
                  const t = ((f * 2 + k * 20 + i * 7) % 100) / 100;
                  return <rect key={k} x={x - 26 + (k % 2) * 4} y={640 + t * 260} width={52} height={40} fill="#cfe8f6" opacity={0.8 * Math.sin(t * Math.PI)} />;
                })}
              </g>
            ))}
            <rect x={0} y={900} width={1920} height={180} fill="#3b6a8a" />
          </Svg>
        </AbsoluteFill>
      </SlowZoom>
    );
  }
  return (
    <SlowZoom durationInFrames={d - b} from={1.02} to={1.08}>
      <AbsoluteFill style={{ background: "linear-gradient(#04070f, #121b36)" }}>
        <Svg>
          <rect y={760} width={1920} height={320} fill="#7d8aa3" />
          <rect x={420} y={470} width={620} height={290} rx={20} fill="#c9ced6" stroke="#0b0f1c" strokeWidth={6} />
          <rect x={900} y={360} width={60} height={120} fill="#8a8f98" stroke="#0b0f1c" strokeWidth={5} />
          <text x={730} y={630} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={40} fill="#0b1329">
            GAS TURBINE
          </text>
          {[0, 1, 2, 3].map((i) => (
            <g key={i}>
              <rect x={1140 + i * 100} y={560} width={80} height={200} rx={8} fill="#2a3142" stroke={colors.white} strokeWidth={4} />
              <rect x={1150 + i * 100} y={570 + 180 * (1 - ramp(f, b, d, 0.6, 1))} width={60} height={180 * ramp(f, b, d, 0.6, 1)} fill={colors.hzGreen} />
            </g>
          ))}
          <text x={1290} y={530} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34} fill={colors.hzGreen}>
            BATTERIES
          </text>
        </Svg>
      </AbsoluteFill>
    </SlowZoom>
  );
};

/** 113: A BLACK START. */
export const Shot113: React.FC = () => <StatementCard text="A BLACK START" color={colors.window} d={shotLen(113)} />;

/** Chain: plant → line → substation → neighborhood; `lit` 0..4 lights them in turn. */
const Chain: React.FC<{ lit: number; flow?: number }> = ({ lit, flow = 1 }) => {
  const items = ["PLANT", "LINE", "SUBSTATION", "NEIGHBORHOOD"];
  return (
    <AbsoluteFill>
      <Svg>
        <PowerLine x1={340} y1={560} x2={1580} y2={560} flow={lit > 1 ? flow : 0} color={lit > 1 ? colors.gold : "#3a4766"} width={12} />
      </Svg>
      {items.map((label, i) => {
        const on = clamp(lit - i);
        return (
          <div key={label} style={{ position: "absolute", left: 340 + i * 413, top: 560, translate: "-50% -50%", display: "flex", flexDirection: "column", alignItems: "center", gap: 16 }}>
            <div
              style={{
                width: 150,
                height: 150,
                borderRadius: 20,
                background: on > 0 ? colors.window : "#16213f",
                border: "5px solid #0b0f1c",
                boxShadow: on > 0 ? `0 0 ${40 * on}px ${colors.window}` : undefined,
                opacity: 0.4 + 0.6 * Math.max(on, 0.3),
              }}
            />
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: on > 0 ? colors.window : "rgba(244,239,226,0.5)", letterSpacing: 2 }}>{label}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/** 114: each black-start unit lights a small island, one link at a time. */
export const Shot114: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(114);
  const cues = ["S158:power", "S158:line", "S158:substation", "S158:neighborhoods"].map((c) => at(114, c));
  const lit = cues.reduce((n, c) => n + ramp(f, c - 4, c + 8), 0);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        <Chain lit={lit} />
      </SlowZoom>
    </GridBackground>
  );
};

/** 115: customers are added in blocks; the frequency wobbles; one island collapses and starts over. */
export const Shot115: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(115);
  const crash = at(115, "S159:crash");
  // blocks of load added every 26 frames; after the crash, back to zero, then restart
  const blocks = f < crash + 8 ? Math.min(5, Math.floor((f - 6) / 26) + 1) : Math.max(0, Math.floor((f - crash - 40) / 26) + 1);
  const since = f < crash ? (f - 6) % 26 : (f - crash - 40) % 26;
  const wob = since >= 0 && blocks > 0 ? -0.35 * Math.exp(-since / 10) * Math.cos(since / 3) : 0;
  const crashed = f >= crash + 8 && f < crash + 40;
  const fadeOut = f >= crash && f < crash + 8 ? ramp(f, crash, crash + 8) : 0;
  const hz = f >= crash && f < crash + 40 ? lerp(59.95, 57.5, ramp(f, crash, crash + 12)) : 60 + wob;
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        <div style={{ position: "absolute", top: 120, width: "100%", display: "flex", justifyContent: "center" }}>
          <FreqReadout hz={Math.round(hz * 100) / 100} size={120} label={false} />
        </div>
        <Center style={{ flexDirection: "row", gap: 30, paddingTop: 160 }}>
          {Array.from({ length: 5 }, (_, i) => {
            const on = !crashed && i < blocks;
            const lit = on ? 1 - fadeOut : 0;
            return (
              <div key={i} style={{ width: 190, height: 190, background: "#141a2c", border: "4px solid #0b0f1c", position: "relative" }}>
                <div style={{ position: "absolute", inset: 0, background: colors.window, opacity: lit }} />
                <div style={{ position: "relative", margin: 26, height: 138, background: lit > 0 ? "#ffd590" : "#0b0f1c", opacity: 0.6 * Math.max(lit, 0.7) }} />
              </div>
            );
          })}
        </Center>
      </SlowZoom>
      {f >= crash && f < crash + 40 ? (
        <TopTag from={crash} color={colors.hzRed}>
          BACK TO ZERO
        </TopTag>
      ) : null}
    </GridBackground>
  );
};

/** A frequency dial; the needle at `hz`. */
const Dial: React.FC<{ hz: number; label: string }> = ({ hz, label }) => {
  const a = (hz - 60) * 300;
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 10 }}>
      <svg width={320} height={320} viewBox="-160 -160 320 320">
        <circle r={150} fill="#f1ede4" stroke="#0b0f1c" strokeWidth={8} />
        {[-60, -30, 0, 30, 60].map((t) => (
          <line key={t} x1={0} y1={-130} x2={0} y2={-110} stroke="#0b0f1c" strokeWidth={t === 0 ? 8 : 4} transform={`rotate(${t})`} />
        ))}
        <line x1={0} y1={0} x2={0} y2={-120} stroke={colors.redBright} strokeWidth={8} strokeLinecap="round" transform={`rotate(${a})`} />
        <circle r={12} fill="#0b0f1c" />
        <text y={70} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34} fill="#0b0f1c">
          {hz.toFixed(2)}
        </text>
      </svg>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: colors.white, letterSpacing: 3 }}>{label}</div>
    </div>
  );
};

/** 116: two islands' frequencies line up; the switch closes; they merge. */
export const Shot116: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(116);
  const close = at(116, "S160:closing");
  const m = ramp(f, 0, close - 10);
  const a = 60 + lerp(0.12, 0.003, m) * Math.sin(f / 7);
  const b = 60 - lerp(0.1, 0.002, m) * Math.cos(f / 9);
  const shut = ramp(f, close, close + 8);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        <Center style={{ flexDirection: "row", gap: 380, paddingTop: 60 }}>
          <Dial hz={a} label="ISLAND A" />
          <Dial hz={b} label="ISLAND B" />
        </Center>
        <Svg>
          <line x1={760} y1={560} x2={870} y2={560} stroke={colors.gold} strokeWidth={12} />
          <line x1={1050} y1={560} x2={1160} y2={560} stroke={colors.gold} strokeWidth={12} />
          <circle cx={870} cy={560} r={12} fill={colors.white} />
          <circle cx={1050} cy={560} r={12} fill={colors.white} />
          <line x1={870} y1={560} x2={870 + 180 * Math.cos(((-35 * (1 - shut)) * Math.PI) / 180)} y2={560 + 180 * Math.sin(((-35 * (1 - shut)) * Math.PI) / 180)} stroke={shut > 0.95 ? colors.gold : colors.white} strokeWidth={12} strokeLinecap="round" />
        </Svg>
      </SlowZoom>
      <TopTag from={10} color={colors.hzGreen}>
        SYNC TO A FRACTION OF A HERTZ
      </TopTag>
    </GridBackground>
  );
};

/** Restoration time bars (shots 117–118). */
const Bars: React.FC<{ summer: number; winter: number; f: number }> = ({ summer, winter, f }) => (
  <AbsoluteFill style={{ justifyContent: "center", paddingLeft: 240, gap: 70, display: "flex", flexDirection: "column" }}>
    <div style={{ display: "flex", alignItems: "center", gap: 30 }}>
      <div style={{ width: 230, fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: colors.window }}>SUMMER</div>
      <div style={{ height: 70, width: 260 * summer, background: colors.window, border: "4px solid #0b0f1c" }} />
      <div style={{ fontFamily: fonts.mono, fontSize: 40, color: colors.white, opacity: summer }}>1–2 DAYS</div>
    </div>
    <div style={{ display: "flex", alignItems: "center", gap: 30, opacity: winter > 0 ? 1 : 0 }}>
      <div style={{ width: 230, fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: colors.ice }}>WINTER</div>
      <div style={{ height: 70, width: 260 + 900 * winter, background: colors.ice, border: "4px solid #0b0f1c", position: "relative" }}>
        {winter > 0.3 ? (
          <div style={{ position: "absolute", right: 20, top: 8, fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: "#0b1329" }}>LONGER…</div>
        ) : null}
      </div>
    </div>
    <span style={{ display: "none" }}>{f}</span>
  </AbsoluteFill>
);

/** 117: in summer, a day or two. */
export const Shot117: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <GridBackground>
      <SlowZoom durationInFrames={shotLen(117)} to={1.04}>
        <Bars summer={ramp(f, 4, 30)} winter={0} f={f} />
      </SlowZoom>
    </GridBackground>
  );
};

/** 118: in a deep freeze, longer. */
export const Shot118: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(118);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.04} to={1.08}>
        <Bars summer={1} winter={ramp(f, 6, d - 20)} f={f} />
      </SlowZoom>
      <TopTag from={10} color={colors.ice}>
        FROZEN PLANTS · SHORT OF GAS
      </TopTag>
    </GridBackground>
  );
};

const CITIES: [number, number][] = [
  [-87.6, 41.9], [-74.0, 40.7], [-84.4, 33.75], [-77.0, 38.9], [-75.2, 39.95], [-83.0, 42.3], [-80.0, 40.44], [-86.8, 36.2], [-90.2, 38.6], [-81.7, 41.5],
];

/** 119: cities light up on day 3; patches stay dark. */
export const Shot119: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(119);
  const b = 76;
  return (
    <AbsoluteFill style={{ background: "#02040a" }}>
      <SlowZoom durationInFrames={d} from={1.15} to={1.2} origin="66% 45%">
        <USMap land="#0a1124" showNeighbors={false}>
          {CITIES.map(([lo, la], i) => {
            const [x, y] = project(lo, la);
            const p = ramp(f, 6 + i * 5, 20 + i * 5);
            return <circle key={i} cx={x} cy={y} r={70 * p} fill={colors.window} opacity={0.55} style={{ filter: "blur(14px)" }} />;
          })}
          {f >= b
            ? [
                [-82, 37],
                [-88, 35],
                [-79, 36],
              ].map(([lo, la], i) => {
                const [x, y] = project(lo, la);
                return <circle key={i} cx={x} cy={y} r={60} fill="none" stroke={colors.hzRed} strokeWidth={5} strokeDasharray="12 10" opacity={ramp(f, b + i * 6, b + i * 6 + 10)} />;
              })
            : null}
        </USMap>
      </SlowZoom>
      <TopTag from={f < b ? 4 : b} color={f < b ? colors.window : colors.hzRed}>
        {f < b ? "DAY 3" : "SOME: MORE THAN A WEEK"}
      </TopTag>
    </AbsoluteFill>
  );
};

/** 120: a single street light warms up over the snowy street (music only). */
export const Shot120: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(120);
  // a sodium lamp warming up: a slow, smooth glow (no flicker)
  const warm = ramp(f, 14, d - 20, 0, 1, Easing.inOut(Easing.quad));
  return (
    <SlowZoom durationInFrames={d} from={1.06} to={1.12} origin="22% 55%">
      <Street lit={() => 0} lamps={warm} />
    </SlowZoom>
  );
};
