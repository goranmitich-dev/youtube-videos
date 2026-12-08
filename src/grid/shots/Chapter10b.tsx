import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import { Room, Svg } from "../interiors";
import { project } from "../map";
import { Car, ControlRoom, FreqReadout, Snow, Street } from "../scenes";
import { colors, fonts } from "../theme";
import { clamp, GridBackground, lerp, SlowZoom } from "../ui";
import { at, Center, HouseIcon, shotLen, USMap } from "./common";
import { ramp } from "./Chapter3";
import { TopTag } from "./Chapter6";
import { StatementCard } from "./Chapter7";
import { At, Badge } from "./Chapter10";

/** A small wall battery with a level and a status light. */
const WallBattery: React.FC<{ level: number; size?: number }> = ({ level, size = 1 }) => {
  const f = useCurrentFrame();
  return (
    <svg width={240 * size} height={360 * size} viewBox="0 0 240 360">
      <rect x={10} y={10} width={220} height={340} rx={24} fill="#e9ecef" stroke="#0b0f1c" strokeWidth={8} />
      <rect x={60} y={70} width={120} height={220} rx={10} fill="#16213f" />
      <rect x={68} y={78 + 204 * (1 - level)} width={104} height={204 * level} rx={6} fill={level < 0.25 ? colors.hzRed : colors.hzGreen} />
      <circle cx={120} cy={40} r={10} fill={colors.hzGreen} opacity={0.6 + 0.4 * Math.sin(f / 12)} />
    </svg>
  );
};

/** 154: an electric car in the driveway, cable to the house. */
export const Shot154: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(154);
  const days = at(154, "S213:days");
  const cable = ramp(f, 8, 34);
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#04070f, #121b36)" }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06} origin="45% 60%">
        <At x={1260} y={560}>
          <HouseIcon size={560} lit={1} />
        </At>
        <Svg>
          <rect y={800} width={1920} height={280} fill={colors.snow} opacity={0.85} />
          <path d="M760,760 C900,780 1000,760 1080,700" stroke="#11151f" strokeWidth={14} fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - cable} strokeLinecap="round" />
          <path d="M760,760 C900,780 1000,760 1080,700" stroke={colors.hzGreen} strokeWidth={6} fill="none" strokeDasharray="14 22" strokeDashoffset={f * 2} opacity={ramp(f, 34, 44)} />
        </Svg>
        <Car x={420} y={660} color="#3a6ea5" lights={0} />
        <Snow opacity={0.6} />
      </SlowZoom>
      <TopTag from={6} color={colors.hzGreen}>
        VEHICLE-TO-HOME
      </TopTag>
      <At x={960} y={250}>
        <Badge p={ramp(f, days - 4, days + 8)} color={colors.window} size={40}>
          RUNS A HOUSE FOR DAYS
        </Badge>
      </At>
    </AbsoluteFill>
  );
};

/** 155: thousands of home batteries pulse together like one power plant; at the peak, they push power back. */
export const Shot155: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(155);
  const thousands = at(155, "S214:thousands");
  const push = 182;
  const dots = React.useMemo(() => {
    const out: [number, number][] = [];
    let s = 7;
    const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
    while (out.length < 260) {
      const lon = -122 + r() * 52;
      const lat = 27 + r() * 20;
      if (lon > -108 && lat < 31) continue;
      out.push(project(lon, lat));
    }
    return out;
  }, []);
  const sync = ramp(f, thousands, thousands + 60);
  const pulse = 0.5 + 0.5 * Math.sin(f / 9);
  const pushing = ramp(f, push - 6, push + 14);
  const [gx, gy] = project(-92, 39);
  return (
    <AbsoluteFill style={{ background: "#050915" }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06}>
        <USMap>
          <g clipPath="url(#us-clip)">
          {dots.map(([x, y], i) => {
            const own = 0.5 + 0.5 * Math.sin(f / 9 + i * 1.7);
            const a = lerp(own, pulse, sync);
            const p = ramp(f, 4 + (i % 40), 14 + (i % 40));
            return (
              <g key={i} opacity={p}>
                {pushing > 0 ? <line x1={x} y1={y} x2={lerp(x, gx, 0.12 * pushing)} y2={lerp(y, gy, 0.12 * pushing)} stroke={colors.gold} strokeWidth={3} opacity={0.7 * pushing} /> : null}
                <circle cx={x} cy={y} r={6 + 3 * a} fill={colors.hzGreen} opacity={0.45 + 0.5 * a} />
              </g>
            );
          })}
          </g>
        </USMap>
      </SlowZoom>
      <TopTag from={thousands + 20} color={colors.hzGreen}>
        VIRTUAL POWER PLANT
      </TopTag>
      <At x={960} y={860}>
        <Badge p={pushing} color={colors.gold} size={38}>
          PUSHING POWER BACK · WORST HOUR
        </Badge>
      </At>
    </AbsoluteFill>
  );
};

/** 156: more and more houses on the street stay lit. */
export const Shot156: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(156);
  const n = ramp(f, 10, d - 30, 1, 5, Easing.inOut(Easing.quad));
  const order = [2, 0, 4, 1, 3];
  return (
    <SlowZoom durationInFrames={d} from={1.08} to={1.0} origin="50% 60%">
      <Street lamps={0} lit={(h) => clamp(n - order.indexOf(h))} />
    </SlowZoom>
  );
};

/** 157: a small wall-mounted battery, not a giant one. */
export const Shot157: React.FC = () => {
  const d = shotLen(157);
  return (
    <SlowZoom durationInFrames={d} from={1.0} to={1.06}>
      <Room wall="#6a5a48" warm={0.8} window={[1350, 160]}>
        <At x={760} y={480}>
          <WallBattery level={0.9} />
        </At>
      </Room>
    </SlowZoom>
  );
};

/** 158: the battery gauge with four essentials lighting up. */
export const Shot158: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(158);
  const day = at(158, "S217:day");
  const items: [string, string][] = [
    ["FURNACE FAN", "S217:furnace"],
    ["FRIDGE", "S217:fridge"],
    ["LIGHTS", "S217:lights"],
    ["PHONES", "S217:phones"],
  ];
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <At x={560} y={500}>
          <WallBattery level={ramp(f, day, d, 0.95, 0.55, Easing.linear)} size={1.3} />
        </At>
        <div style={{ position: "absolute", left: 900, top: 260, display: "flex", flexDirection: "column", gap: 34 }}>
          {items.map(([label, cue]) => {
            const p = ramp(f, at(158, cue) - 4, at(158, cue) + 10);
            return (
              <div key={label} style={{ display: "flex", alignItems: "center", gap: 26, opacity: 0.25 + 0.75 * p }}>
                <div style={{ width: 70, height: 70, borderRadius: 35, background: p > 0.5 ? colors.window : "#16213f", border: "4px solid #0b0f1c", boxShadow: p > 0.5 ? `0 0 ${30 * p}px ${colors.window}` : undefined }} />
                <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 52, color: colors.white, letterSpacing: 3 }}>{label}</div>
              </div>
            );
          })}
        </div>
      </SlowZoom>
      <TopTag from={day - 2} color={colors.hzGreen}>
        1–2 DAYS OF ESSENTIALS
      </TopTag>
    </GridBackground>
  );
};

/** 159: a lit living room on a dark street: the stretch that matters. */
export const Shot159: React.FC = () => {
  const d = shotLen(159);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.0} to={1.12} origin="51% 58%">
        <Street lamps={0} lit={(h) => (h === 2 ? 1 : 0)} />
      </SlowZoom>
      <TopTag from={6} color={colors.window}>
        THE STRETCH THAT MATTERS
      </TopTag>
    </AbsoluteFill>
  );
};

/** A price tag. */
const PriceTag: React.FC<{ text: string; color?: string }> = ({ text, color = colors.ink }) => (
  <div style={{ position: "relative", background: colors.parchment, border: `5px solid ${colors.ink}`, borderRadius: "16px 60px 60px 16px", padding: "24px 80px 24px 40px", boxShadow: "8px 10px 0 rgba(0,0,0,0.35)", fontFamily: fonts.mono, fontWeight: 600, fontSize: 84, color, whiteSpace: "nowrap" }}>
    {text}
    <div style={{ position: "absolute", right: 28, top: "50%", translate: "0 -50%", width: 26, height: 26, borderRadius: 13, border: `5px solid ${colors.ink}`, background: "#0b1329" }} />
  </div>
);

/** 160: the price tag starts to fall. */
export const Shot160: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(160);
  const drop = ramp(f, 20, d, 0, 1, Easing.inOut(Easing.quad));
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <Center style={{ paddingBottom: 80 }}>
          <div style={{ translate: `0px ${drop * 120}px`, rotate: `${-8 + drop * 14}deg` }}>
            <PriceTag text={drop < 0.5 ? "$$$$$" : "$$$$"} />
          </div>
        </Center>
        <Svg>
          <path d="M1400,300 L1400,700 M1360,650 L1400,700 L1440,650" stroke={colors.hzGreen} strokeWidth={14} fill="none" strokeLinecap="round" strokeLinejoin="round" opacity={ramp(f, 26, 40)} />
        </Svg>
      </SlowZoom>
    </GridBackground>
  );
};

/** 161: power company + battery maker + government program; the tag drops to a few hundred dollars. */
export const Shot161: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(161);
  const parts: [string, string, string][] = [
    ["POWER COMPANY", "S220:companies", "⚡"],
    ["BATTERY MAKER", "S220:makers", "🔋"],
    ["GOVERNMENT PROGRAM", "S220:government", "🏛"],
  ];
  const hundred = at(161, "S220:hundred");
  const tag = ramp(f, hundred - 14, hundred + 6, 0, 1, Easing.out(Easing.back(1.4)));
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04}>
        <div style={{ position: "absolute", top: 220, width: "100%", display: "flex", justifyContent: "center", alignItems: "center", gap: 30 }}>
          {parts.map(([label, cue], i) => {
            const p = ramp(f, at(161, cue) - 4, at(161, cue) + 10, 0, 1, Easing.out(Easing.cubic));
            return (
              <React.Fragment key={label}>
                {i > 0 ? <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 64, color: colors.window, opacity: p }}>+</div> : null}
                <div style={{ width: 400, height: 170, display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center", border: `4px solid ${colors.white}`, borderRadius: 18, background: "rgba(255,255,255,0.05)", fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, letterSpacing: 2, color: colors.white, opacity: p, translate: `0px ${(1 - p) * 30}px` }}>
                  {label}
                </div>
              </React.Fragment>
            );
          })}
        </div>
        <At x={960} y={640}>
          <div style={{ opacity: clamp(tag), scale: String(lerp(1.3, 1, clamp(tag))) }}>
            <PriceTag text="A FEW HUNDRED $" color="#1f7a44" />
          </div>
        </At>
      </SlowZoom>
    </GridBackground>
  );
};

/** 162: the deal card: your backup, their help; then EVERYBODY WINS. */
export const Shot162: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(162);
  const b1 = 35;
  const b2 = 268;
  const borrow = at(162, "S222:borrow");
  const outage = at(162, "S222:outage");
  const card = ramp(f, 4, 18);
  const flow = ramp(f, borrow - 4, borrow + 12);
  const stamp = ramp(f, b2, b2 + 10, 0, 1, Easing.out(Easing.back(1.5)));
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <Center style={{ paddingBottom: 70 }}>
          <div style={{ position: "relative", width: 1500, height: 600, display: "flex", background: colors.parchment, border: `5px solid ${colors.ink}`, borderRadius: 18, boxShadow: "10px 12px 0 rgba(0,0,0,0.35)", opacity: card, overflow: "hidden" }}>
            {/* left: your backup */}
            <div style={{ flex: 1, borderRight: `4px dashed ${colors.ink}`, display: "flex", flexDirection: "column", alignItems: "center", paddingTop: 40, gap: 10 }}>
              <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, letterSpacing: 3, color: colors.ink }}>YOUR BACKUP</div>
              <div style={{ opacity: ramp(f, b1, b1 + 12), marginTop: 30, display: "flex", alignItems: "flex-end", gap: 20 }}>
                <div style={{ background: "#0b1329", borderRadius: 16, padding: 10 }}>
                  <HouseIcon size={260} lit={f < outage ? 0.4 : 1} />
                </div>
                <svg width={90} height={150} viewBox="0 0 240 360">
                  <rect x={10} y={10} width={220} height={340} rx={24} fill="#e9ecef" stroke="#0b0f1c" strokeWidth={10} />
                  <rect x={60} y={90} width={120} height={200} rx={10} fill={colors.hzGreen} />
                </svg>
              </div>
              <div style={{ fontFamily: fonts.sans, fontSize: 36, color: colors.ink, opacity: ramp(f, outage - 4, outage + 8) }}>Lights on in an outage</div>
            </div>
            {/* right: their help */}
            <div style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", paddingTop: 40, gap: 10 }}>
              <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, letterSpacing: 3, color: colors.ink }}>THEIR HELP</div>
              <svg width={620} height={300} viewBox="0 0 620 300" style={{ marginTop: 30 }}>
                <g opacity={ramp(f, b1 + 10, b1 + 22)}>
                  <rect x={40} y={70} width={110} height={170} rx={14} fill="#e9ecef" stroke="#0b0f1c" strokeWidth={6} />
                  <rect x={66} y={110} width={58} height={100} rx={6} fill={colors.hzGreen} />
                  <path d="M470,240 L510,60 L530,60 L570,240 M480,110 L560,110 M490,160 L550,160" stroke="#0b0f1c" strokeWidth={8} fill="none" />
                  <line x1={170} y1={155} x2={lerp(170, 440, flow)} y2={155} stroke={colors.gold} strokeWidth={14} strokeLinecap="round" />
                  <path d={`M${lerp(170, 440, flow) - 10},125 L${lerp(170, 440, flow) + 25},155 L${lerp(170, 440, flow) - 10},185`} stroke={colors.gold} strokeWidth={14} fill="none" strokeLinecap="round" strokeLinejoin="round" opacity={flow} />
                </g>
              </svg>
              <div style={{ fontFamily: fonts.sans, fontSize: 36, color: colors.ink, opacity: ramp(f, borrow + 6, borrow + 18) }}>A little energy on the toughest nights</div>
            </div>
            {/* stamp */}
            <div style={{ position: "absolute", left: "50%", top: "50%", translate: "-50% -50%", rotate: "-8deg", opacity: clamp(stamp), scale: String(lerp(1.6, 1, clamp(stamp))), border: `10px solid ${colors.hzGreen}`, color: "#1f7a44", background: "rgba(244,239,226,0.92)", fontFamily: fonts.mono, fontWeight: 600, fontSize: 100, letterSpacing: 8, padding: "10px 40px", borderRadius: 14, whiteSpace: "nowrap" }}>
              EVERYBODY WINS
            </div>
          </div>
        </Center>
      </SlowZoom>
      <TopTag from={8} color={colors.window}>
        THE DEAL
      </TopTag>
    </GridBackground>
  );
};

/** 163: a small program icon grows larger. */
export const Shot163: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(163);
  const g = ramp(f, 4, d - 6, 0.5, 1.25, Easing.inOut(Easing.quad));
  return (
    <GridBackground>
      <Center style={{ paddingBottom: 80 }}>
        <div style={{ scale: String(g), border: `6px solid ${colors.hzGreen}`, borderRadius: 24, padding: "30px 50px", background: "rgba(60,207,110,0.08)", fontFamily: fonts.mono, fontWeight: 600, fontSize: 64, letterSpacing: 4, color: colors.hzGreen, opacity: ramp(f, 0, 8) }}>
          HOME BATTERY PROGRAM
        </div>
      </Center>
    </GridBackground>
  );
};

/** 164: subsidy coins flow to an older couple, a rural farmhouse and an apartment. */
export const Shot164: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(164);
  const homes: [string, string, number][] = [
    ["OLDER PEOPLE", "S225:older", 420],
    ["RURAL HOMES", "S225:rural", 960],
    ["LOW-INCOME FAMILIES", "S225:families", 1500],
  ];
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04}>
        <At x={960} y={200}>
          <div style={{ width: 150, height: 150, borderRadius: 75, background: colors.gold, border: "6px solid #0b0f1c", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 80, color: "#0b1329", opacity: ramp(f, 2, 12) }}>
            $
          </div>
        </At>
        {homes.map(([label, cue, x], i) => {
          const t = at(164, cue);
          const p = ramp(f, t - 4, t + 10);
          return (
            <React.Fragment key={label}>
              {Array.from({ length: 4 }, (_, k) => {
                const c = ramp(f, t - 4 + k * 7, t + 22 + k * 7, 0, 1, Easing.inOut(Easing.quad));
                return c > 0 && c < 1 ? (
                  <At key={k} x={lerp(960, x, c)} y={lerp(240, 560, c) - Math.sin(c * Math.PI) * 80}>
                    <div style={{ width: 46, height: 46, borderRadius: 23, background: colors.gold, border: "4px solid #0b0f1c", opacity: Math.sin(c * Math.PI) * 1.4 }} />
                  </At>
                ) : null;
              })}
              <At x={x} y={600}>
                <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 10, opacity: 0.3 + 0.7 * p }}>
                  {i === 2 ? (
                    <svg width={220} height={240} viewBox="0 0 220 240">
                      <rect x={30} y={10} width={160} height={226} fill="#4a5670" stroke="#1a1a1a" strokeWidth={5} />
                      {[0, 1, 2, 3].map((r) => [0, 1].map((c2) => <rect key={`${r}${c2}`} x={55 + c2 * 70} y={30 + r * 50} width={40} height={32} fill={p > 0.5 ? colors.window : colors.windowDark} />))}
                    </svg>
                  ) : (
                    <HouseIcon size={240} lit={p} />
                  )}
                  <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, letterSpacing: 2, color: colors.white, whiteSpace: "nowrap" }}>{label}</div>
                </div>
              </At>
            </React.Fragment>
          );
        })}
      </SlowZoom>
    </GridBackground>
  );
};

/** 165: the street at night: more windows stay lit. */
export const Shot165: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(165);
  const n = ramp(f, 6, d - 30, 0, 1, Easing.inOut(Easing.quad));
  return (
    <SlowZoom durationInFrames={d} from={1.0} to={1.08} origin="50% 60%">
      <Street lamps={0.4} lit={(h, w) => clamp(n * 4 - ((h * 3 + w * 2) % 7) * 0.5)} />
    </SlowZoom>
  );
};

/* ---------------- energy mix ---------------- */

/** One half of the energy-mix comparison: sources on the left, a town on the right. */
const MixPanel: React.FC<{ x: number; title: string; color: string; children: React.ReactNode; lights: number; p: number }> = ({ x, title, color, children, lights, p }) => (
  <div style={{ position: "absolute", left: x, top: 150, width: 860, height: 640, border: `4px solid ${color}`, borderRadius: 18, background: "rgba(255,255,255,0.03)", opacity: p }}>
    <div style={{ position: "absolute", top: -34, left: 30, background: "#0b1329", padding: "4px 18px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, letterSpacing: 4, color }}>{title}</div>
    <svg width={860} height={640} viewBox="0 0 860 640" style={{ position: "absolute", inset: 0 }}>
      {children}
      {/* town */}
      {[0, 1, 2].map((i) => (
        <g key={i} transform={`translate(${590 + (i % 2) * 110},${170 + i * 140})`}>
          <rect x={0} y={30} width={100} height={80} fill="#3c4a66" stroke="#0b0f1c" strokeWidth={4} />
          <polygon points="-10,34 50,-10 110,34" fill="#2c3344" stroke="#0b0f1c" strokeWidth={4} />
          <rect x={18} y={50} width={26} height={24} fill={colors.windowDark} />
          <rect x={18} y={50} width={26} height={24} fill={colors.window} opacity={lights} />
          <rect x={58} y={50} width={26} height={24} fill={colors.windowDark} />
          <rect x={58} y={50} width={26} height={24} fill={colors.window} opacity={lights} />
        </g>
      ))}
    </svg>
  </div>
);

/** 166: the comparison begins: two empty panels. */
export const Shot166: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <GridBackground>
      <SlowZoom durationInFrames={shotLen(166)} from={1.0} to={1.03}>
        <MixPanel x={80} title="ONE FUEL" color={colors.hzAmber} lights={1} p={ramp(f, 6, 22)}>
          {null}
        </MixPanel>
        <MixPanel x={980} title="MANY SOURCES" color={colors.hzGreen} lights={1} p={ramp(f, 16, 32)}>
          {null}
        </MixPanel>
      </SlowZoom>
    </GridBackground>
  );
};

/** The left panel's single pipeline (ice 0..1). */
const OnePipe: React.FC<{ ice: number }> = ({ ice }) => (
  <g>
    <rect x={40} y={300} width={500} height={50} fill="#d9b23a" stroke="#0b0f1c" strokeWidth={4} />
    <rect x={40} y={300} width={500 * ice} height={50} fill={colors.frost} />
    {[200, 340, 480].map((y, i) => (
      <path key={i} d={`M540,325 Q570,325 590,${y + 70}`} stroke="#d9b23a" strokeWidth={10} fill="none" opacity={1 - ice * 0.7} />
    ))}
  </g>
);

/** The right panel's many sources; `fail` greys out the ones that drop. */
const ManySources: React.FC<{ show: number[]; fail: number }> = ({ show, fail }) => {
  const f = useCurrentFrame();
  return (
    <g>
      {/* wind turbine (cold-weather kit) */}
      <g opacity={show[0]} transform="translate(120,150)">
        <line x1={0} y1={0} x2={0} y2={110} stroke="#e9ecef" strokeWidth={8} />
        {[0, 120, 240].map((a) => (
          <line key={a} x1={0} y1={0} x2={0} y2={-60} stroke="#e9ecef" strokeWidth={8} strokeLinecap="round" transform={`rotate(${a + f * 3})`} />
        ))}
        <circle r={8} fill="#e9ecef" />
      </g>
      {/* solar */}
      <g opacity={show[1] * (1 - 0.6 * fail)} transform="translate(60,330)">
        {[0, 1, 2].map((i) => (
          <rect key={i} x={i * 60} y={0} width={54} height={40} fill="#1d3f8a" stroke="#9fc4ff" strokeWidth={3} />
        ))}
        {fail > 0 ? <path d="M-10,-10 L190,50 M190,-10 L-10,50" stroke={colors.hzRed} strokeWidth={8} opacity={fail} /> : null}
      </g>
      {/* batteries */}
      <g opacity={show[2]} transform="translate(80,430)">
        {[0, 1, 2].map((i) => (
          <rect key={i} x={i * 50} y={0} width={40} height={70} rx={6} fill="#e9ecef" stroke="#0b0f1c" strokeWidth={3} />
        ))}
      </g>
      {/* dual-fuel plant */}
      <g opacity={show[3]} transform="translate(280,220) scale(1.1)">
        <path d="M20,180 L28,60 L44,60 L52,180Z" fill="#b9c2cf" stroke="#1a1a1a" strokeWidth={4} />
        <rect x={60} y={110} width={90} height={70} fill="#8794a8" stroke="#1a1a1a" strokeWidth={4} />
        <text x={85} y={210} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={20} fill={colors.white}>
          GAS/OIL
        </text>
      </g>
      {/* links to town */}
      {show[3] > 0.5 ? <path d="M200,180 Q400,250 580,250 M240,350 Q420,350 590,380 M220,460 Q420,470 600,520 M440,320 L580,320" stroke={colors.gold} strokeWidth={5} fill="none" strokeDasharray="12 14" strokeDashoffset={-f * 2} opacity={0.8} /> : null}
    </g>
  );
};

/** 167: one fuel through one pipe; the pipe freezes; all the lights go out. */
export const Shot167: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(167);
  const once = at(167, "S228:once");
  const ice = ramp(f, once - 40, once, 0, 1, Easing.inOut(Easing.quad));
  const out = ramp(f, once - 4, once + 10);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04} origin="25% 50%">
        <MixPanel x={80} title="ONE FUEL" color={colors.hzAmber} lights={1 - out} p={1}>
          <OnePipe ice={ice} />
        </MixPanel>
        <MixPanel x={980} title="MANY SOURCES" color={colors.hzGreen} lights={1} p={0.35}>
          {null}
        </MixPanel>
      </SlowZoom>
    </GridBackground>
  );
};

/** 168: wind built for the cold, solar, batteries, dual-fuel plants; one source drops, the lights stay on. */
export const Shot168: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(168);
  const cues = ["S229:wind", "S229:solar", "S229:batteries", "S229:switch"].map((c) => at(168, c));
  const show = cues.map((c) => ramp(f, c - 4, c + 10));
  const fail = ramp(f, cues[3] + 30, cues[3] + 44);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04} origin="75% 50%">
        <MixPanel x={80} title="ONE FUEL" color={colors.hzAmber} lights={0} p={0.35}>
          <OnePipe ice={1} />
        </MixPanel>
        <MixPanel x={980} title="MANY SOURCES" color={colors.hzGreen} lights={1} p={1}>
          <ManySources show={show} fail={fail} />
        </MixPanel>
      </SlowZoom>
      <At x={1410} y={860}>
        <Badge p={ramp(f, cues[3] + 40, cues[3] + 52)} color={colors.hzGreen} size={36}>
          ONE DROPS · LIGHTS STAY ON
        </Badge>
      </At>
    </GridBackground>
  );
};

/** 169: VARIETY IS RESILIENCE; then clean sky over the town. */
export const Shot169: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(169);
  const b = 64;
  if (f < b) return <StatementCard text="VARIETY IS RESILIENCE" color={colors.hzGreen} d={b} size={110} />;
  return (
    <SlowZoom durationInFrames={d - b} from={1.0} to={1.06} origin="50% 30%">
      <Street dusk={1} lamps={0} lit={() => 0.3} snow={0.2} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(140,190,240,0.35), rgba(0,0,0,0) 55%)" }} />
    </SlowZoom>
  );
};

/** 170: a small kit: blankets, water, a power bank. */
export const Shot170: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(170);
  const items: [string, string][] = [
    ["BLANKETS", "S233:blankets"],
    ["WATER", "S233:water"],
    ["POWER BANK", "S233:power"],
  ];
  const art = (i: number) =>
    i === 0 ? (
      <svg width={220} height={180} viewBox="0 0 220 180">
        {[0, 1, 2].map((k) => (
          <rect key={k} x={10 + k * 6} y={110 - k * 44} width={200 - k * 12} height={44} rx={14} fill={["#a14a4a", "#3c6aa5", "#c9a24a"][k]} stroke="#0b0f1c" strokeWidth={4} />
        ))}
      </svg>
    ) : i === 1 ? (
      <svg width={220} height={180} viewBox="0 0 220 180">
        {[0, 1, 2].map((k) => (
          <g key={k} transform={`translate(${30 + k * 60},20)`}>
            <rect x={0} y={30} width={44} height={130} rx={10} fill="#9fd4f0" stroke="#0b0f1c" strokeWidth={4} />
            <rect x={12} y={10} width={20} height={22} fill="#3c6aa5" stroke="#0b0f1c" strokeWidth={4} />
          </g>
        ))}
      </svg>
    ) : (
      <svg width={220} height={180} viewBox="0 0 220 180">
        <rect x={40} y={40} width={140} height={110} rx={16} fill="#2a3142" stroke="#0b0f1c" strokeWidth={5} />
        {[0, 1, 2, 3].map((k) => (
          <rect key={k} x={62 + k * 26} y={124} width={18} height={10} rx={3} fill={colors.hzGreen} />
        ))}
        <rect x={180} y={80} width={14} height={30} rx={3} fill="#5a6270" />
      </svg>
    );
  return (
    <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
      <Room wall="#7a6a58" warm={0.9} window={[1400, 150]}>
        <div style={{ position: "absolute", top: 380, width: "100%", display: "flex", justifyContent: "center", gap: 90 }}>
          {items.map(([label, cue], i) => {
            const p = ramp(f, at(170, cue) - 6, at(170, cue) + 8, 0, 1, Easing.out(Easing.back(1.5)));
            return (
              <div key={label} style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 14, opacity: clamp(p), scale: String(clamp(p, 0, 1.1)) }}>
                {art(i)}
                <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, letterSpacing: 2, color: colors.white, background: "rgba(5,8,18,0.7)", padding: "4px 14px", borderRadius: 8 }}>{label}</div>
              </div>
            );
          })}
        </div>
      </Room>
      <TopTag from={4} color={colors.window}>
        FOR THE REST OF US
      </TopTag>
    </SlowZoom>
  );
};

/** 171: someone knocking on an older neighbor's door, snow falling. Check on neighbors; costs nothing. */
export const Shot171: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(171);
  const free = at(171, "S235");
  const knocks = [20, 34, 48];
  return (
    <AbsoluteFill style={{ background: "#3a4766" }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06} origin="50% 45%">
        <Svg>
          {Array.from({ length: 22 }, (_, i) => (
            <line key={i} x1={0} y1={40 + i * 50} x2={1920} y2={40 + i * 50} stroke="#2e3a55" strokeWidth={4} />
          ))}
          <rect x={760} y={160} width={400} height={700} fill="#6b2a24" stroke="#1a0f0c" strokeWidth={10} />
          <rect x={800} y={210} width={320} height={260} fill="none" stroke="#4a1a16" strokeWidth={8} />
          <rect x={800} y={530} width={320} height={280} fill="none" stroke="#4a1a16" strokeWidth={8} />
          <circle cx={1110} cy={540} r={14} fill={colors.gold} />
          <rect x={1240} y={300} width={110} height={150} rx={8} fill="#f4b860" opacity={0.9} />
          {knocks.map((k, i) => {
            const t = ramp(f, k, k + 16);
            return t > 0 && t < 1 ? <circle key={i} cx={900} cy={420} r={30 + t * 120} fill="none" stroke="#f4efe2" strokeWidth={6} opacity={0.7 * (1 - t)} /> : null;
          })}
          {/* the visitor's hand */}
          {(() => {
            const k = knocks.reduce((acc, kk) => acc + Math.max(0, 1 - Math.abs(f - kk) / 5), 0);
            return (
              <g transform={`translate(${560 + clamp(k) * 30},${380})`}>
                <rect x={-200} y={10} width={210} height={70} rx={30} fill="#3c5a8a" />
                <rect x={0} y={0} width={110} height={90} rx={36} fill="#e8c9a0" stroke="#0b0f1c" strokeWidth={4} />
              </g>
            );
          })()}
        </Svg>
        <Snow opacity={0.6} />
      </SlowZoom>
      <TopTag from={4} color={colors.window}>
        CHECK ON NEIGHBORS
      </TopTag>
      <At x={1450} y={700}>
        <Badge p={ramp(f, free - 4, free + 8)} color={colors.hzGreen} size={44}>
          COST: $0
        </Badge>
      </At>
    </AbsoluteFill>
  );
};

/** 172: the control room, calm, 60.00 in green. */
export const Shot172: React.FC = () => {
  const d = shotLen(172);
  return (
    <SlowZoom durationInFrames={d} from={1.0} to={1.06} origin="50% 40%">
      <ControlRoom hz={60} operatorLook={0} />
    </SlowZoom>
  );
};

/** 173: slow push on 60.00 Hz; every second, every night; then the snowy night outside. */
export const Shot173: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(173);
  const b1 = 98;
  const b2 = 169;
  if (f < b2) {
    const tick = f >= b1 ? Math.floor((f - b1) / 30) : 0;
    return (
      <GridBackground>
        <SlowZoom durationInFrames={b2 + 10} from={1.0} to={1.2}>
          <Center style={{ paddingBottom: 80, flexDirection: "column", gap: 30 }}>
            <FreqReadout hz={60} size={260} />
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: "rgba(244,239,226,0.7)", letterSpacing: 4, opacity: ramp(f, b1 - 4, b1 + 8) }}>
              03:04:{String(5 + tick).padStart(2, "0")} · STILL 60.00
            </div>
          </Center>
        </SlowZoom>
      </GridBackground>
    );
  }
  return (
    <SlowZoom durationInFrames={d - b2} from={1.0} to={1.06}>
      <Street lamps={1} lit={(h, w) => ((h + w) % 3 === 0 ? 1 : 0.15)} />
    </SlowZoom>
  );
};

