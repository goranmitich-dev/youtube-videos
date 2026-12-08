import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { Room, Svg } from "../interiors";
import { Snow } from "../scenes";
import { colors, fonts } from "../theme";
import { clamp, GridBackground, lerp, SlowZoom, useEnter } from "../ui";
import { at, Center, shotLen } from "./common";
import { ramp } from "./Chapter3";
import { TopTag } from "./Chapter6";

/* ---------------- dependency web ---------------- */

const WEB: [string, number, number][] = [
  ["WATER", 960, 250],
  ["FUEL", 1400, 380],
  ["HOSPITALS", 1440, 720],
  ["PHONES", 960, 860],
  ["GAS", 480, 720],
  ["HEAT", 520, 380],
];
const CENTER: [number, number] = [960, 560];

/** Power in the middle, everything else around it. */
const DepWeb: React.FC<{ show: number; backups?: number; linkGlow?: number; dark?: number; shatter?: number }> = ({ show, backups = 0, linkGlow = 0, dark = 0, shatter = 0 }) => {
  const nodeColor = dark > 0 ? `rgb(${Math.round(lerp(212, 60, dark))},${Math.round(lerp(162, 66, dark))},${Math.round(lerp(58, 80, dark))})` : colors.gold;
  return (
    <AbsoluteFill>
      <Svg>
        {WEB.map(([, x, y], i) => {
          const p = clamp(show * 7 - i);
          const [cx, cy] = CENTER;
          const sx = shatter * (x - cx) * 0.35;
          const sy = shatter * (y - cy) * 0.35;
          const mx = (x + cx) / 2;
          const my = (y + cy) / 2;
          return (
            <g key={i} opacity={p}>
              <line x1={cx} y1={cy} x2={mx - sx * 0.2} y2={my - sy * 0.2} stroke={linkGlow > 0 ? colors.hzRed : "#5a6a92"} strokeWidth={8} opacity={1 - shatter * 0.3} />
              <line x1={mx + sx * 0.6} y1={my + sy * 0.6} x2={x + sx} y2={y + sy} stroke={linkGlow > 0 ? colors.hzRed : "#5a6a92"} strokeWidth={8} opacity={1 - shatter * 0.3} />
              {linkGlow > 0 ? (
                <line x1={x} y1={y} x2={cx} y2={cy} stroke={colors.hzAmber} strokeWidth={4} strokeDasharray="14 12" opacity={linkGlow * (1 - dark)} />
              ) : null}
            </g>
          );
        })}
      </Svg>
      {WEB.map(([label, x, y], i) => {
        const p = clamp(show * 7 - i);
        const sx = shatter * (x - CENTER[0]) * 0.35;
        const sy = shatter * (y - CENTER[1]) * 0.35;
        return (
          <div
            key={label}
            style={{
              position: "absolute",
              left: x + sx,
              top: y + sy,
              translate: "-50% -50%",
              opacity: p * (1 - dark * 0.55),
              scale: String(interpolate(p, [0, 1], [0.7, 1])),
              fontFamily: fonts.mono,
              fontWeight: 600,
              fontSize: 38,
              letterSpacing: 3,
              color: colors.white,
              background: "#16213f",
              border: `3px solid ${colors.white}`,
              padding: "10px 22px",
              rotate: `${shatter * (i % 2 ? 8 : -8)}deg`,
            }}
          >
            {label}
            {backups > 0 ? (
              <span style={{ marginLeft: 14, fontSize: 24, color: colors.hzGreen, opacity: clamp(backups * 7 - i) }}>+BACKUP</span>
            ) : null}
          </div>
        );
      })}
      <div
        style={{
          position: "absolute",
          left: CENTER[0],
          top: CENTER[1],
          translate: "-50% -50%",
          fontFamily: fonts.mono,
          fontWeight: 600,
          fontSize: 50,
          color: "#0b1329",
          background: nodeColor,
          border: "4px solid #0b0f1c",
          padding: "16px 34px",
          opacity: clamp(show * 3),
        }}
      >
        POWER
      </div>
    </AbsoluteFill>
  );
};

/** 92: DAY 2 on a calendar; then the web of dependencies. */
export const Shot92: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(92);
  const b = 37;
  const cal = useEnter(0);
  if (f < b) {
    return (
      <GridBackground>
        <SlowZoom durationInFrames={b + 10} to={1.05}>
          <Center>
            <div style={{ width: 460, background: "#f4efe2", border: `4px solid ${colors.ink}`, boxShadow: "10px 12px 0 rgba(0,0,0,0.4)", opacity: cal, scale: String(lerp(0.9, 1, cal)) }}>
              <div style={{ background: colors.redBright, color: "#fff", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, letterSpacing: 8, textAlign: "center", padding: "12px 0" }}>DAY</div>
              <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 260, textAlign: "center", color: colors.ink, lineHeight: 1.2 }}>2</div>
            </div>
          </Center>
        </SlowZoom>
      </GridBackground>
    );
  }
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d - b} to={1.04}>
        <DepWeb show={ramp(f, b, d - 6, 0, 1, Easing.linear)} />
      </SlowZoom>
    </GridBackground>
  );
};

/** Water treatment plant with tanks. `run` 0..1 = pumps turning. */
const WaterPlant: React.FC<{ run: number }> = ({ run }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#1a2240, #3a4868)" }}>
      <Svg>
        <rect y={760} width={1920} height={320} fill="#7d8aa3" />
        <rect y={754} width={1920} height={20} fill={colors.snow} />
        {[300, 760, 1220].map((x) => (
          <g key={x}>
            <ellipse cx={x + 180} cy={620} rx={200} ry={50} fill="#5a7a92" stroke="#0b0f1c" strokeWidth={5} />
            <rect x={x - 20} y={620} width={400} height={140} fill="#9aa6b6" stroke="#0b0f1c" strokeWidth={5} />
            <ellipse cx={x + 180} cy={620} rx={180} ry={40} fill="#6a8ca6" />
          </g>
        ))}
        <rect x={160} y={460} width={1600} height={26} fill="#8a8f98" stroke="#0b0f1c" strokeWidth={4} />
        {[480, 940, 1400].map((x) => (
          <g key={x} transform={`rotate(${f * 8 * run},${x},473)`}>
            <circle cx={x} cy={473} r={40} fill="#c9ced6" stroke="#0b0f1c" strokeWidth={4} />
            <line x1={x - 30} y1={473} x2={x + 30} y2={473} stroke="#0b0f1c" strokeWidth={6} />
          </g>
        ))}
      </Svg>
      <Snow opacity={0.5} />
    </AbsoluteFill>
  );
};

/** 93: the water treatment plant, pumps silent. */
export const Shot93: React.FC = () => (
  <AbsoluteFill>
    <SlowZoom durationInFrames={shotLen(93)} to={1.06}>
      <WaterPlant run={0} />
    </SlowZoom>
    <TopTag from={6}>WATER PLANT</TopTag>
  </AbsoluteFill>
);

/** Diesel generator; `run` 0..1 (shake and exhaust). */
export const Generator: React.FC<{ run: number }> = ({ run }) => {
  const f = useCurrentFrame();
  const shake = run * Math.sin(f * 2.1) * 3;
  return (
    <Svg>
      <g transform={`translate(${shake},${Math.abs(shake) * 0.4})`}>
        <rect x={560} y={420} width={800} height={360} rx={16} fill={colors.gold} stroke="#0b0f1c" strokeWidth={6} />
        {Array.from({ length: 9 }, (_, i) => (
          <rect key={i} x={620 + i * 50} y={470} width={22} height={160} rx={6} fill="#9a7224" />
        ))}
        <rect x={1100} y={470} width={200} height={140} fill="#2a3142" />
        <text x={1200} y={555} textAnchor="middle" fill={colors.hzGreen} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={40} opacity={run > 0.3 ? 1 : 0.2}>
          RUN
        </text>
        <rect x={1240} y={300} width={50} height={130} fill="#5a6270" stroke="#0b0f1c" strokeWidth={5} />
      </g>
      {[0, 1, 2].map((i) => {
        const t = ((f + i * 12) % 36) / 36;
        return <circle key={i} cx={1265 + t * 70} cy={290 - t * 160} r={20 + t * 40} fill="#5a5e66" opacity={0.6 * Math.sin(t * Math.PI) * run} />;
      })}
      <rect y={780} width={1920} height={300} fill="#3a4252" />
    </Svg>
  );
};

/** 94: a backup generator runs, then sputters. */
export const Shot94: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(94);
  const b = 50;
  const run = f < b ? 1 : clamp(1 - (f - b) / 30) * (0.6 + 0.4 * Math.sin((f - b) / 3) ** 2);
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#141b30, #222c48)" }}>
      <SlowZoom durationInFrames={d} to={1.06}>
        <Generator run={run} />
      </SlowZoom>
      {f >= b ? (
        <TopTag from={b} color={colors.hzAmber}>
          NOT ENOUGH OF THEM
        </TopTag>
      ) : (
        <TopTag from={4} color={colors.hzGreen}>
          BACKUP GENERATOR
        </TopTag>
      )}
    </AbsoluteFill>
  );
};

/** 95: a faucet trickles and stops; a boil-water notice. */
export const Shot95: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(95);
  const flow = ramp(f, 0, 40, 1, 0);
  const alert = useEnter(at(95, "S135:boil") - 4);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} to={1.05}>
        <Room wall="#9fb3c8" floor="#5a6270" warm={0.6} window={[1400, 150]}>
          <Svg>
            <rect x={300} y={760} width={900} height={60} fill="#cfd5dc" stroke="#0b0f1c" strokeWidth={5} />
            <path d="M560,770 Q560,900 700,900 L900,900 Q1040,900 1040,770Z" fill="#b8c0ca" stroke="#0b0f1c" strokeWidth={5} />
            <path d="M760,760 L760,560 Q760,500 820,500 L900,500 L900,540" stroke="#9aa1a8" strokeWidth={34} fill="none" strokeLinecap="round" />
            {flow > 0.05 ? <rect x={892} y={556} width={16 * flow} height={260} fill="#9fd4f0" opacity={0.8} /> : null}
            {flow <= 0.05 ? <circle cx={900} cy={570 + ((f % 40) / 40) * 200} r={8} fill="#9fd4f0" opacity={0.8 * Math.sin(((f % 40) / 40) * Math.PI)} /> : null}
          </Svg>
        </Room>
      </SlowZoom>
      <div style={{ position: "absolute", left: 130, top: 200, width: 560, padding: 28, background: "#f4efe2", border: `4px solid ${colors.ink}`, borderRadius: 18, boxShadow: "8px 10px 0 rgba(0,0,0,0.4)", opacity: alert, translate: `0px ${lerp(-30, 0, alert)}px`, fontFamily: fonts.mono }}>
        <div style={{ color: colors.redBright, fontWeight: 600, fontSize: 40, letterSpacing: 2 }}>⚠ BOIL-WATER NOTICE</div>
        <div style={{ marginTop: 12, fontSize: 28, color: colors.ink }}>Boil all tap water before drinking.</div>
      </div>
    </AbsoluteFill>
  );
};

/** Pipe cross-section; `ice` 0..1 fills the bore; `burst` 0..1 splits it. */
export const Pipe: React.FC<{ ice: number; burst: number }> = ({ ice, burst }) => {
  const f = useCurrentFrame();
  return (
    <Svg>
      <rect x={160} y={440} width={1600} height={200} fill="#b87333" stroke="#0b0f1c" strokeWidth={6} />
      <rect x={160} y={470} width={1600} height={140} fill="#5fa8d3" />
      <rect x={160} y={470} width={1600 * ice} height={140} fill={colors.frost} />
      {ice > 0.2
        ? Array.from({ length: Math.floor(ice * 14) }, (_, i) => (
            <g key={i} stroke="#ffffff" strokeWidth={4} opacity={0.8}>
              <line x1={220 + i * 110} y1={540} x2={260 + i * 110} y2={540} />
              <line x1={240 + i * 110} y1={520} x2={240 + i * 110} y2={560} />
            </g>
          ))
        : null}
      {burst > 0 ? (
        <g>
          <polygon points={`940,440 980,${440 - 50 * burst} 1010,440`} fill="#b87333" stroke="#0b0f1c" strokeWidth={5} />
          <polygon points="930,440 1020,440 975,520" fill="#0b1329" />
          {Array.from({ length: 12 }, (_, i) => {
            const a = -Math.PI / 2 + (i - 5.5) * 0.12;
            const t = ((f * 1.4 + i * 9) % 30) / 30;
            const r = 40 + t * 380 * burst;
            return <circle key={i} cx={975 + Math.cos(a) * r} cy={440 + Math.sin(a) * r + t * t * 120} r={10 - t * 4} fill="#7fc4e6" opacity={Math.sin(t * Math.PI)} />;
          })}
        </g>
      ) : null}
    </Svg>
  );
};

/** 96: pipes freeze. */
export const Shot96: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(96);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        <Pipe ice={ramp(f, 0, d, 0.15, 1, Easing.linear)} burst={0} />
      </SlowZoom>
      <TopTag from={4} color={colors.frost}>
        PIPES FREEZE
      </TopTag>
    </GridBackground>
  );
};

/** 97: thaw, and they burst. */
export const Shot97: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(97);
  const pop = at(97, "S137:burst") - 4;
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.05} to={1.12} origin="50% 45%">
        <Pipe ice={ramp(f, 0, pop, 1, 0.7)} burst={ramp(f, pop, pop + 8)} />
      </SlowZoom>
    </GridBackground>
  );
};

/** 98: a plumber's calendar, fully booked. */
export const Shot98: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(98);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        <Center style={{ paddingTop: 60 }}>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(7, 120px)", gap: 8, background: "#f4efe2", padding: 20, border: `4px solid ${colors.ink}` }}>
            {Array.from({ length: 35 }, (_, i) => {
              const on = f > 2 + i * 1.2;
              return (
                <div key={i} style={{ height: 80, border: "2px solid #8a8070", position: "relative", fontFamily: fonts.mono, fontSize: 20, color: "#6a6050", padding: 4 }}>
                  {i + 1}
                  {on ? <div style={{ position: "absolute", inset: 8, top: 26, background: colors.redBright, opacity: 0.85, borderRadius: 4 }} /> : null}
                </div>
              );
            })}
          </div>
        </Center>
      </SlowZoom>
      <TopTag from={8} color={colors.hzRed}>
        BOOKED FOR MONTHS
      </TopTag>
    </GridBackground>
  );
};

/** 99: a dark gas station in the snow. */
export const Shot99: React.FC = () => (
  <AbsoluteFill>
    <SlowZoom durationInFrames={shotLen(99)} to={1.06}>
      <AbsoluteFill style={{ background: "linear-gradient(#04070f, #121b36)" }}>
        <Svg>
          <rect y={760} width={1920} height={320} fill="#5b5e60" />
          <rect y={754} width={1920} height={14} fill={colors.snow} />
          <rect x={360} y={330} width={1200} height={80} fill="#2a3142" stroke="#0b0f1c" strokeWidth={6} />
          <rect x={360} y={318} width={1200} height={16} fill={colors.snow} />
          {[520, 1360].map((x) => (
            <rect key={x} x={x} y={410} width={40} height={350} fill="#3a4252" />
          ))}
          {[700, 960, 1220].map((x) => (
            <g key={x}>
              <rect x={x - 50} y={560} width={100} height={200} rx={8} fill="#4a5060" stroke="#0b0f1c" strokeWidth={5} />
              <rect x={x - 34} y={580} width={68} height={50} fill="#141a2c" />
            </g>
          ))}
          {/* underground tank */}
          <rect x={600} y={782} width={720} height={84} rx={42} fill="#3a2a1e" stroke="#c8a640" strokeWidth={4} strokeDasharray="16 10" />
          <text x={960} y={836} textAnchor="middle" fill="#c8a640" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34}>
            FUEL
          </text>
        </Svg>
        <Snow opacity={0.6} />
      </AbsoluteFill>
    </SlowZoom>
    <TopTag from={6} color={colors.hzAmber}>
      FUEL UNDERGROUND · NO POWER TO PUMP
    </TopTag>
  </AbsoluteFill>
);

/** 100: a fuel truck crawling along an icy highway. */
export const Shot100: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(100);
  const x = lerp(-200, 520, f / d);
  return (
    <SlowZoom durationInFrames={d} to={1.05}>
      <AbsoluteFill style={{ background: "linear-gradient(#0a1022, #1b2550)" }}>
        <Svg>
          <rect y={700} width={1920} height={380} fill="#7d8aa3" />
          <rect y={760} width={1920} height={200} fill="#4b5468" />
          <rect y={760} width={1920} height={200} fill={colors.frost} opacity={0.25} />
          {Array.from({ length: 10 }, (_, i) => (
            <rect key={i} x={i * 220 - ((f * 2) % 220)} y={852} width={110} height={10} fill="#d9d9d9" opacity={0.5} />
          ))}
          <g transform={`translate(${x},600)`}>
            <rect x={0} y={60} width={520} height={170} rx={60} fill="#c9ced6" stroke="#0b0f1c" strokeWidth={6} />
            <text x={260} y={165} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={44} fill={colors.redBright}>
              DIESEL
            </text>
            <path d="M540,90 L660,90 L720,160 L720,250 L540,250Z" fill={colors.redBright} stroke="#0b0f1c" strokeWidth={6} />
            <rect x={600} y={104} width={70} height={56} fill="#26324a" />
            {[80, 200, 440, 620].map((cx) => (
              <circle key={cx} cx={cx} cy={250} r={34} fill="#111" />
            ))}
            <polygon points="720,180 1100,130 1100,260" fill="#fff4cf" opacity={0.15} />
          </g>
        </Svg>
        <Snow opacity={0.8} speed={1.8} />
      </AbsoluteFill>
    </SlowZoom>
  );
};

/** 101: a hospital at night, windows lit by generators. */
export const Shot101: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(101);
  return (
    <SlowZoom durationInFrames={d} to={1.06}>
      <AbsoluteFill style={{ background: "linear-gradient(#04070f, #121b36)" }}>
        <Svg>
          <rect y={800} width={1920} height={280} fill="#7d8aa3" />
          <rect x={460} y={220} width={1000} height={580} fill="#c9ced6" stroke="#0b0f1c" strokeWidth={6} />
          {Array.from({ length: 30 }, (_, i) => (
            <rect key={i} x={510 + (i % 10) * 92} y={270 + Math.floor(i / 10) * 140} width={60} height={80} fill={(i * 7) % 5 === 0 ? colors.windowDark : colors.window} stroke="#0b0f1c" strokeWidth={3} />
          ))}
          <rect x={860} y={130} width={200} height={90} fill={colors.redBright} stroke="#0b0f1c" strokeWidth={5} />
          <rect x={940} y={145} width={40} height={60} fill="#fff" />
          <rect x={915} y={160} width={90} height={30} fill="#fff" />
          <rect x={1500} y={680} width={240} height={120} fill={colors.gold} stroke="#0b0f1c" strokeWidth={5} />
          {[0, 1, 2].map((i) => {
            const t = ((f + i * 14) % 42) / 42;
            return <circle key={i} cx={1700 + t * 60} cy={660 - t * 160} r={18 + t * 30} fill="#5a5e66" opacity={0.55 * Math.sin(t * Math.PI)} />;
          })}
        </Svg>
        <Snow opacity={0.6} />
      </AbsoluteFill>
    </SlowZoom>
  );
};

/** 102: the diesel tank falls day by day; when is the next truck? */
export const Shot102: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(102);
  const level = ramp(f, 6, d - 10, 0.85, 0.22, Easing.linear);
  const day = 1 + Math.min(3, Math.floor(ramp(f, 6, d - 10, 0, 3.99, Easing.linear)));
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        <Svg>
          <rect x={420} y={240} width={420} height={520} rx={30} fill="#16213f" stroke={colors.white} strokeWidth={6} />
          <rect x={440} y={260 + 480 * (1 - level)} width={380} height={480 * level} rx={16} fill={level < 0.35 ? colors.hzRed : colors.gold} />
          <text x={630} y={815} textAnchor="middle" fill={colors.white} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={40}>
            DIESEL · DAY {day}
          </text>
          <g transform="translate(1080,440)">
            <rect x={0} y={40} width={300} height={110} rx={40} fill="#c9ced6" stroke="#0b0f1c" strokeWidth={5} />
            <path d="M310,60 L390,60 L430,110 L430,170 L310,170Z" fill={colors.redBright} stroke="#0b0f1c" strokeWidth={5} />
            {[60, 190, 380].map((cx) => (
              <circle key={cx} cx={cx} cy={170} r={26} fill="#111" />
            ))}
            <text x={215} y={-20} textAnchor="middle" fill={colors.hzAmber} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={140}>
              ?
            </text>
          </g>
        </Svg>
      </SlowZoom>
      <TopTag from={at(102, "S143:question")} color={colors.hzAmber}>
        HOW MUCH FUEL? NEXT TRUCK?
      </TopTag>
    </GridBackground>
  );
};

/** 103: every system has a backup. */
export const Shot103: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <GridBackground>
      <SlowZoom durationInFrames={shotLen(103)} from={1.0} to={1.03}>
        <DepWeb show={1} backups={ramp(f, 0, 30, 0, 1, Easing.linear)} />
      </SlowZoom>
    </GridBackground>
  );
};

/** 104: the backups all point back to power, which is down; they go dark together. */
export const Shot104: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(104);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.03} to={1.07}>
        <DepWeb show={1} backups={1} linkGlow={ramp(f, 6, 30)} dark={ramp(f, d - 50, d - 20)} />
      </SlowZoom>
    </GridBackground>
  );
};

/** Kinetic card used for short statements. */
export const StatementCard: React.FC<{ text: string; color?: string; d: number; size?: number }> = ({ text, color = colors.white, d, size = 120 }) => {
  const p = useEnter(2, 200, 16);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        <Center>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: size, letterSpacing: 4, color, opacity: p, scale: String(lerp(0.92, 1, p)), textAlign: "center" }}>{text}</div>
        </Center>
      </SlowZoom>
    </GridBackground>
  );
};

/** 105: THE REAL LESSON. */
export const Shot105: React.FC = () => <StatementCard text="THE REAL LESSON" d={shotLen(105)} />;

/** 106: the web shatters at every link at once. */
export const Shot106: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(106);
  const hit = at(106, "S148:every") - 4;
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.04}>
        <DepWeb show={1} dark={0.7} shatter={ramp(f, hit, hit + 14, 0, 1, Easing.out(Easing.cubic))} />
      </SlowZoom>
      <TopTag from={4} color={colors.white}>
        {f < hit ? "NOT ONE FAILURE" : "EVERY CONNECTION"}
      </TopTag>
    </GridBackground>
  );
};
