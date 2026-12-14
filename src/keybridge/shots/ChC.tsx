import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { useEnter } from "../../grid/ui";
import { Dali, HarborScene, Terminal, camAt } from "../three/Harbor";
import { colors, fonts } from "../theme";
import { at, beatAt, ramp, shotLen, TopTag, Typewriter } from "./common";
import { ALL, FuelDiagram, Live, Mark, Navy, OL, OneLine, PinLabel, PostMortem, Svg, T, TB, TerminalBlock, Timer, tbY } from "./kb";

/*
 * Chapter "The day before" (shots 51–69): Dali in port, the two blackouts, the switch to
 * transformer 2, the flushing pump, the manual breakers, and the one loose wire.
 */

const INKC = "#e9f1fb";
const OUTC = "#14161c";
const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;

// ---------------------------------------------------------------------
// Local helpers
// ---------------------------------------------------------------------

/** Fade in from black over n frames (for shots that follow a different look). */
const FadeIn: React.FC<{ n?: number; children: React.ReactNode }> = ({ n = 10, children }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ opacity: ramp(f, 0, n) }}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};

/** The one-line drawing, scaled a little and moved down so it clears the top tag and the captions. */
const DIA = { s: 0.9, dy: 34 };
const diaX = (x: number) => 960 + (x - 960) * DIA.s;
const diaY = (y: number) => 540 + (y - 540) * DIA.s + DIA.dy;
const Dia: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <AbsoluteFill style={{ transform: `translateY(${DIA.dy}px) scale(${DIA.s})`, transformOrigin: "960px 540px", ...style }}>{children}</AbsoluteFill>
);

type OLState = { gens?: Live[]; t1?: Live; t2?: Live; t1Open?: number; t2Open?: number; hv?: Live; lv?: Live; loads?: Live[]; t2Ring?: number };
const LIT: OLState = { gens: ALL("on"), hv: "on", t1: "on", t2: "off", t1Open: 0, t2Open: 1, lv: "on", loads: ALL("on") };
const DARK: OLState = { gens: ALL("off"), hv: "off", t1: "off", t2: "off", t1Open: 0, t2Open: 1, lv: "off", loads: ALL("off") };
const ON_T2: OLState = { gens: ALL("on"), hv: "on", t1: "off", t2: "on", t1Open: 1, t2Open: 0, lv: "on", loads: ALL("on") };

/** Two one-line states crossfaded by k (0 = a, 1 = b); children draw on top of b. */
const OneLineMix: React.FC<{ a: OLState; b?: OLState; k?: number; children?: React.ReactNode; aChildren?: React.ReactNode }> = ({ a, b, k = 0, children, aChildren }) => (
  <>
    {k < 1 ? <OneLine {...a}>{aChildren}</OneLine> : null}
    {b && k > 0 ? <OneLine {...b} p={k}>{children}</OneLine> : null}
    {!b || k <= 0 ? <Svg>{children}</Svg> : null}
  </>
);

/** Tear-off calendar tag: the count runs up to the number at p, then shows "7+". */
const CalTag: React.FC<{ x: number; y: number; p: number; count: number; label?: string; scale?: number }> = ({ x, y, p, count, label = "MONTHS", scale = 1 }) => {
  const n = Math.max(1, Math.min(7, Math.floor(count * 7) + 1));
  const text = count >= 1 ? "7+" : String(n);
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: `-50% ${-50 + (1 - p) * 12}%`, opacity: p, scale: String(scale * (0.9 + 0.1 * p)), width: 190, background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "10px 12px 0 rgba(0,0,0,0.45)", textAlign: "center", rotate: "2deg" }}>
      <div style={{ background: colors.redBright, height: 40, display: "flex", justifyContent: "space-around", alignItems: "center" }}>
        {[0, 1, 2].map((i) => (
          <div key={i} style={{ width: 12, height: 12, borderRadius: 6, background: "#5a1a14" }} />
        ))}
      </div>
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 96, color: colors.ink, lineHeight: 1.05, marginTop: 6 }}>{text}</div>
      <div style={{ ...mono, fontSize: 26, letterSpacing: 4, color: "#5a4a30", paddingBottom: 12 }}>{label}</div>
    </div>
  );
};

/** A pointing hand (finger toward the upper left by default), in parchment with an outline. */
const Hand: React.FC<{ x: number; y: number; p?: number; rot?: number; s?: number; press?: number }> = ({ x, y, p = 1, rot = 0, s = 1, press = 0 }) => (
  <g opacity={p} transform={`translate(${x + press * -6} ${y + press * -6}) rotate(${rot}) scale(${s})`}>
    {/* finger tip at (0, 0), hand extends down-right */}
    <path
      d="M -9 4 Q -9 -6 0 -6 Q 9 -6 9 4 L 9 58 Q 14 50 24 52 Q 33 54 32 64 Q 40 58 48 62 Q 55 66 54 76 Q 62 74 66 80 Q 70 88 68 100 L 64 132 Q 60 150 40 152 L 4 152 Q -16 150 -22 130 L -40 92 Q -46 80 -38 74 Q -30 70 -22 78 L -9 92 Z"
      fill={colors.parchment}
      stroke={OUTC}
      strokeWidth={5}
      strokeLinejoin="round"
    />
    <path d="M 32 64 L 32 84 M 54 76 L 54 92" stroke={OUTC} strokeWidth={4} strokeLinecap="round" />
  </g>
);

/** A small framed box of text in SVG (black, mono). */
const SvgBox: React.FC<{ x: number; y: number; lines: string[]; p?: number; color?: string; size?: number; fill?: string; textColor?: string; w?: number }> = ({ x, y, lines, p = 1, color = colors.gold, size = 24, fill = "rgba(0,0,0,0.82)", textColor = colors.white, w }) => {
  const width = w ?? Math.max(...lines.map((l) => l.length)) * size * 0.62 + 44;
  const h = lines.length * size * 1.35 + 22;
  return (
    <g opacity={p}>
      <rect x={x - width / 2} y={y - h / 2} width={width} height={h} fill={fill} stroke={color} strokeWidth={3} />
      {lines.map((l, i) => (
        <T key={i} x={x} y={y - h / 2 + 11 + size * 1.05 + i * size * 1.35} size={size} color={textColor}>
          {l}
        </T>
      ))}
    </g>
  );
};

// ---------------------------------------------------------------------
// 51: Dali at its berth, daylight; post-mortem tag, then the date box.
// ---------------------------------------------------------------------

const PostMortemTag: React.FC<{ from: number }> = ({ from }) => {
  const f = useCurrentFrame();
  const p = useEnter(from, 200, 16);
  const w = ramp(f, from + 12, from + 34);
  return (
    <div style={{ position: "absolute", right: 80, top: 70, opacity: p, translate: `${(1 - p) * 40}px 0px`, rotate: "1.2deg", background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", padding: "16px 30px 20px", color: colors.ink }}>
      <div style={{ ...mono, fontSize: 20, letterSpacing: 4, color: "#5a4a30" }}>PROJECT POST-MORTEM</div>
      <div style={{ ...mono, fontSize: 28, letterSpacing: 3, marginTop: 8 }}>CONTRIBUTING FACTOR 2:</div>
      <div style={{ fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 700, fontSize: 56, color: "#1d3a8a", whiteSpace: "nowrap", overflow: "hidden", width: `${w * 100}%`, minHeight: 62, lineHeight: 1.1 }}>THE SHIP</div>
    </div>
  );
};

const DateBox: React.FC<{ from: number }> = ({ from }) => {
  const p = useEnter(from);
  return (
    <div style={{ position: "absolute", top: 80, left: 80, opacity: p, translate: `${(1 - p) * -30}px 0px`, background: "rgba(0,0,0,0.75)", border: "1px solid rgba(255,255,255,0.25)", padding: "12px 26px", color: colors.white }}>
      <Typewriter text="MONDAY, MARCH 25" from={from + 2} perChar={1.4} style={{ fontSize: 42, letterSpacing: 4 }} />
      <div style={{ ...mono, fontSize: 32, letterSpacing: 5, color: colors.gold, marginTop: 4, opacity: ramp(useCurrentFrame(), from + 26, from + 38) }}>IN PORT · BALTIMORE</div>
    </div>
  );
};

const Shot51: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-330, 105, 330], target: [10, 22, 0], fov: 40 }, { position: [-270, 92, 285], target: [30, 22, 0], fov: 40 }, shotLen(51), f);
  return (
    <FadeIn n={12}>
      <HarborScene mood="day" bridge={false} camera={cam}>
        <Terminal />
        <Dali position={[0, 0, 40]} heading={0} />
      </HarborScene>
      <PostMortemTag from={at(51, "S56:other") - 4} />
      <DateBox from={beatAt(51, 0)} />
    </FadeIn>
  );
};

// ---------------------------------------------------------------------
// 52–58: the electrical one-line.
// ---------------------------------------------------------------------

/** 52: the one-line draws on, top to bottom (the way the power flows). */
const Shot52: React.FC = () => {
  const f = useCurrentFrame();
  const r = ramp(f, 4, 40);
  return (
    <FadeIn n={10}>
      <Navy>
        <Dia style={{ clipPath: `inset(0 0 ${(1 - r) * 100}% 0)` }}>
          <OneLine {...LIT} />
        </Dia>
        <TopTag from={at(52, "S58:twice") - 6}>2 BLACKOUTS IN PORT</TopTag>
      </Navy>
    </FadeIn>
  );
};

/** Exhaust damper inset, drawn as an edge view: the blade turns from vertical (open) to horizontal (closed). */
const Damper: React.FC<{ p: number; close: number; frame: number; x?: number; y?: number }> = ({ p, close, frame, x = 230, y = 430 }) => {
  const ang = 90 * (1 - close);
  const flow = 1 - close;
  return (
    <g opacity={p}>
      <rect x={x - 150} y={y - 160} width={300} height={310} fill="rgba(0,0,0,0.6)" stroke="rgba(233,241,251,0.35)" strokeWidth={2} />
      <rect x={x - 46} y={y - 130} width={92} height={210} fill="#18223d" stroke={INKC} strokeWidth={5} />
      {[0, 1, 2].map((k) => {
        const t = (frame / 24 + k / 3) % 1;
        return <path key={k} d={`M ${x - 14} ${y + 60 - t * 170} l 14 -16 l 14 16`} fill="none" stroke={INKC} strokeWidth={4} opacity={flow * Math.sin(t * Math.PI) * 0.8} />;
      })}
      <g transform={`translate(${x} ${y - 25}) rotate(${ang})`}>
        <line x1={-42} y1={0} x2={42} y2={0} stroke={close > 0.9 ? colors.redBright : colors.gold} strokeWidth={10} strokeLinecap="round" />
      </g>
      <circle cx={x} cy={y - 25} r={8} fill={INKC} stroke={OUTC} strokeWidth={2} />
      <T x={x} y={y + 125} size={22}>
        EXHAUST DAMPER
      </T>
    </g>
  );
};

/** 53: the damper closes; the whole diagram goes dark (a snap). */
const Shot53: React.FC = () => {
  const f = useCurrentFrame();
  const show = ramp(f, at(53, "S59:exhaust") - 8, at(53, "S59:exhaust") + 6);
  const close = ramp(f, at(53, "S59:closed"), at(53, "S59:closed") + 12);
  const snap = at(53, "S59:damper") + 4;
  const dark = f >= snap;
  return (
    <Navy>
      <Dia style={{ filter: dark ? "brightness(0.75)" : undefined }}>
        <OneLine {...(dark ? DARK : LIT)} />
        <Svg>
          <line x1={380} y1={300} x2={624} y2={OL.genY + 26} stroke={INKC} strokeWidth={3} strokeDasharray="8 8" opacity={show * 0.6} />
          <Damper p={show} close={close} frame={f} x={230} y={430} />
        </Svg>
      </Dia>
      <TopTag from={4}>#1 · DAMPER CLOSED BY MISTAKE</TopTag>
    </Navy>
  );
};

/** Fuel pressure gauge (dial in SVG). v = 0..1. */
const FuelGauge: React.FC<{ x: number; y: number; v: number; p?: number; r?: number }> = ({ x, y, v, p = 1, r = 110 }) => {
  const a0 = -Math.PI * 0.75;
  const a1 = Math.PI * 0.75;
  const a = a0 + (a1 - a0) * v;
  const pt = (b: number, rr: number) => `${x + Math.sin(b) * rr} ${y - Math.cos(b) * rr}`;
  return (
    <g opacity={p}>
      <circle cx={x} cy={y} r={r} fill="#f1ede2" stroke={OUTC} strokeWidth={7} />
      <path d={`M ${pt(a0, r - 26)} A ${r - 26} ${r - 26} 0 0 1 ${pt(a0 + 0.55, r - 26)}`} fill="none" stroke={colors.redBright} strokeWidth={12} />
      {Array.from({ length: 11 }, (_, i) => {
        const b = a0 + ((a1 - a0) * i) / 10;
        return <line key={i} x1={x + Math.sin(b) * (r - 20)} y1={y - Math.cos(b) * (r - 20)} x2={x + Math.sin(b) * (r - 6)} y2={y - Math.cos(b) * (r - 6)} stroke={OUTC} strokeWidth={i % 5 ? 3 : 6} />;
      })}
      <line x1={x} y1={y} x2={x + Math.sin(a) * (r - 28)} y2={y - Math.cos(a) * (r - 28)} stroke={colors.redBright} strokeWidth={7} strokeLinecap="round" />
      <circle cx={x} cy={y} r={11} fill={OUTC} />
      <T x={x} y={y + r + 40} size={22}>
        FUEL PRESSURE
      </T>
    </g>
  );
};

/** 54: the fuel pressure falls, generator 1 stops, and the diagram goes dark. */
const Shot54: React.FC = () => {
  const f = useCurrentFrame();
  const show = ramp(f, at(54, "S60:generator") - 6, at(54, "S60:generator") + 8);
  const v = interpolate(ramp(f, at(54, "S60:fuel") - 2, at(54, "S60:shut")), [0, 1], [0.72, 0.06]);
  const wob = f < at(54, "S60:shut") ? Math.sin(f * 0.9) * 0.015 : 0;
  const stop = at(54, "S60:shut");
  const snap = at(54, "S60:down") + 2;
  const gens: Live[] = f >= stop ? ["red", "on", "on", "on"] : ALL("on");
  const state: OLState = f >= snap ? { ...DARK, gens: ["red", "off", "off", "off"] } : { ...LIT, gens };
  return (
    <Navy>
      <Dia style={{ filter: f >= snap ? "brightness(0.8)" : undefined }}>
        <OneLine {...state} />
        <Svg>
          <line x1={340} y1={340} x2={624} y2={OL.genY + 26} stroke={INKC} strokeWidth={3} strokeDasharray="8 8" opacity={show * 0.6} />
          <FuelGauge x={230} y={440} v={v + wob} p={show} />
          {f >= stop ? (
            <g opacity={ramp(f, stop, stop + 6)}>
              <line x1={OL.gens[0] - 30} y1={OL.genY - 30} x2={OL.gens[0] + 30} y2={OL.genY + 30} stroke={colors.redBright} strokeWidth={8} strokeLinecap="round" />
              <T x={OL.gens[0]} y={OL.genY - 62} size={22} color="#ff8a7a">
                STOPPED
              </T>
            </g>
          ) : null}
        </Svg>
      </Dia>
      <TopTag from={4}>#2 · LOW FUEL PRESSURE</TopTag>
    </Navy>
  );
};

/** 55: the diagram relights (eased). */
const Shot55: React.FC = () => {
  const f = useCurrentFrame();
  const k = ramp(f, at(55, "S61:power") - 4, at(55, "S61:back") + 4);
  return (
    <Navy>
      <Dia style={{ filter: `brightness(${0.8 + 0.2 * k})` }}>
        <OneLineMix a={DARK} b={LIT} k={k} />
      </Dia>
      <TopTag from={at(55, "S61:back") - 4} color={colors.gold}>
        POWER RESTORED
      </TopTag>
    </Navy>
  );
};

/** 56: TRANSFORMER 1 opens and grays; TRANSFORMER 2 closes and lights; power flows down through it. */
const Shot56: React.FC = () => {
  const f = useCurrentFrame();
  const sw = at(56, "S62:switched");
  const t1Open = ramp(f, sw, sw + 14);
  const t2Open = 1 - ramp(f, sw + 18, sw + 32);
  const k = ramp(f, sw + 10, sw + 30);
  const a: OLState = { ...LIT, t1Open, t2Open };
  const b: OLState = { ...ON_T2, t1Open, t2Open };
  const flowP = ramp(f, at(56, "S62:takes") - 4, at(56, "S62:takes") + 10);
  const downP = ramp(f, at(56, "S62:down") - 2, at(56, "S62:down") + 12);
  const x = OL.t2x;
  const dots = Array.from({ length: 6 }, (_, i) => {
    const t = (f / 50 + i / 6) % 1;
    return OL.hvY + t * (OL.lvY - OL.hvY);
  });
  return (
    <Navy>
      <Dia>
        <OneLineMix a={a} b={b} k={k}>
          <g opacity={flowP}>
            {dots.map((y, i) => (
              <circle key={i} cx={x} cy={y} r={9} fill="#fff3c4" opacity={0.9} />
            ))}
          </g>
          <SvgBox x={1330} y={605} lines={["HIGH VOLTAGE", "↓", "SHIP VOLTAGE"]} p={downP} size={22} />
        </OneLineMix>
      </Dia>
      <TopTag from={sw - 2}>SWITCHED TO THE SECOND TRANSFORMER</TopTag>
    </Navy>
  );
};

/** 57: calendar tag on TRANSFORMER 2: unused for 7+ months. */
const Shot57: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, at(57, "S63:transformer") - 4, at(57, "S63:transformer") + 12);
  const count = ramp(f, at(57, "S63:used"), at(57, "S63:months"), 0, 1);
  const lx = diaX(OL.t2x + 70);
  const ly = diaY(OL.trY - 20);
  return (
    <Navy>
      <Dia>
        <OneLine {...ON_T2} t2Ring={p} />
      </Dia>
      <Svg>
        <line x1={lx} y1={ly} x2={1566} y2={540} stroke={colors.gold} strokeWidth={4} opacity={p} strokeDasharray="10 8" />
      </Svg>
      <CalTag x={1660} y={530} p={p} count={count} />
      <TopTag from={at(57, "S63:used") - 6}>UNUSED FOR 7+ MONTHS</TopTag>
    </Navy>
  );
};

/** 58: a maintenance note, ALTERNATE TRANSFORMERS, with a check mark. */
const Shot58: React.FC = () => {
  const f = useCurrentFrame();
  const np = useEnter(at(58, "S64:alternate") - 6, 200, 16);
  const line2 = ramp(f, at(58, "S64:between"), at(58, "S64:anyway"));
  const check = ramp(f, at(58, "S64:nothing"), at(58, "S64:nothing") + 14);
  return (
    <Navy>
      <Dia style={{ opacity: 0.25 }}>
        <OneLine {...ON_T2} labels={0.6} />
      </Dia>
      <div style={{ position: "absolute", left: 960, top: 500, width: 1040, translate: `-50% ${-50 + (1 - np) * 8}%`, rotate: "-1.2deg", opacity: np, background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "30px 50px 40px", color: colors.ink }}>
        <div style={{ ...mono, fontSize: 26, letterSpacing: 5, color: "#5a4a30", borderBottom: "2px solid rgba(26,26,26,0.35)", paddingBottom: 10 }}>MAINTENANCE NOTE · ELECTRICAL</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 76, marginTop: 20, lineHeight: 1.1 }}>ALTERNATE TRANSFORMERS</div>
        <div style={{ ...mono, fontSize: 40, letterSpacing: 4, marginTop: 22, color: "#1d3a8a", whiteSpace: "nowrap", overflow: "hidden", width: `${line2 * 100}%` }}>TRANSFORMER 1 ⇄ TRANSFORMER 2</div>
      </div>
      <Mark kind="check" x={1420} y={590} s={1.6} p={check} />
      <TopTag from={at(58, "S64:nothing") - 4} color={colors.gold}>
        NORMAL PRACTICE
      </TopTag>
    </Navy>
  );
};

// ---------------------------------------------------------------------
// 59: two blank sticky notes on the post-mortem form.
// ---------------------------------------------------------------------

const Sticky: React.FC<{ x: number; y: number; from: number; rot: number; color?: string }> = ({ x, y, from, rot, color = "#f3dc6a" }) => {
  const p = useEnter(from, 14, 16);
  return (
    <div style={{ position: "absolute", left: x, top: y, width: 210, height: 200, translate: "-50% -50%", rotate: `${rot}deg`, scale: String(1.25 - 0.25 * Math.min(1, p)), opacity: Math.min(1, p * 1.6), background: color, boxShadow: "8px 10px 0 rgba(0,0,0,0.35)" }}>
      <div style={{ height: 34, background: "rgba(0,0,0,0.07)" }} />
    </div>
  );
};

const Shot59: React.FC = () => (
  <FadeIn n={10}>
    <Navy>
      <PostMortem
        y={520}
        w={1240}
        underline={1}
        fields={[{ label: "PROJECT", value: "KEY BRIDGE" }, { label: "ROOT CAUSE" }, { label: "CONTRIBUTING FACTORS", value: "1. THE BRIDGE · 2. THE SHIP" }, { label: "LESSONS" }]}
      />
      <Sticky x={1460} y={470} from={at(59, "S65:two")} rot={5} />
      <Sticky x={1640} y={600} from={at(59, "S65:more")} rot={-4} />
      <TopTag from={at(59, "S65:details") - 4}>2 MORE DETAILS</TopTag>
    </Navy>
  </FadeIn>
);

// ---------------------------------------------------------------------
// 60–64: the fuel system.
// ---------------------------------------------------------------------

/** 60: fuel diagram: the flushing pump feeds the generators, the supply pumps sit unused. */
const Shot60: React.FC = () => {
  const f = useCurrentFrame();
  const ring = ramp(f, at(60, "S66:flushing") - 4, at(60, "S66:flushing") + 10);
  return (
    <FadeIn n={10}>
      <Navy>
        <FuelDiagram frame={f} />
        <Svg>
          <circle cx={860} cy={620} r={78} fill="none" stroke={colors.gold} strokeWidth={5} strokeDasharray="12 10" opacity={ring} />
        </Svg>
        <TopTag from={at(60, "S66:fed") - 4}>GENERATORS ON THE FLUSHING PUMP</TopTag>
      </Navy>
    </FadeIn>
  );
};

/** Hanging tag under the flushing pump. */
const MaintTag: React.FC<{ p: number }> = ({ p }) => (
  <g opacity={p}>
    <line x1={900} y1={668} x2={1010} y2={744} stroke={INKC} strokeWidth={3} />
    <g transform={`rotate(${(1 - p) * -6} 1010 744)`}>
      <rect x={900} y={744} width={420} height={96} rx={8} fill={colors.parchment} stroke={OUTC} strokeWidth={3} />
      <circle cx={922} cy={792} r={8} fill="none" stroke={OUTC} strokeWidth={3} />
      <T x={1120} y={782} size={24} color={colors.ink}>
        FOR MAINTENANCE
      </T>
      <T x={1120} y={820} size={22} color="#5a4a30">
        CLEANING FUEL LINES
      </T>
    </g>
  </g>
);

/** 61: the flushing pump's tag: for maintenance, cleaning fuel lines. */
const Shot61: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, at(61, "S67:maintenance") - 6, at(61, "S67:maintenance") + 10);
  return (
    <Navy>
      <FuelDiagram frame={f} />
      <Svg>
        <MaintTag p={p} />
      </Svg>
      <TopTag from={at(61, "S67:pump") - 2}>A MAINTENANCE PUMP</TopTag>
    </Navy>
  );
};

/** 62: calendar tag on the pump: 7+ months like this. */
const Shot62: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, at(62, "S68:running") - 6, at(62, "S68:running") + 10);
  const count = ramp(f, at(62, "S68:for"), at(62, "S68:months"));
  return (
    <Navy>
      <FuelDiagram frame={f} />
      <Svg>
        <g opacity={0.45}>
          <MaintTag p={1} />
        </g>
        <line x1={810} y1={660} x2={680} y2={700} stroke={colors.gold} strokeWidth={4} strokeDasharray="10 8" opacity={p} />
      </Svg>
      <CalTag x={590} y={760} p={p} count={count} scale={0.85} />
      <TopTag from={at(62, "S68:seven") - 8}>7+ MONTHS LIKE THIS</TopTag>
    </Navy>
  );
};

/** 63: supply pumps restart by themselves; the flushing pump does not (it stops at "blackout"). */
const Shot63: React.FC = () => {
  const f = useCurrentFrame();
  const tags = ramp(f, at(63, "S69:supply") - 2, at(63, "S69:supply") + 12);
  const no = at(63, "S69:restart") - 4;
  const stop = ramp(f, at(63, "S69:blackout") - 2, at(63, "S69:blackout") + 10);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: 1 - stop }}>
        <FuelDiagram frame={f} tags={tags} flushTag={f >= no ? "NO AUTO-RESTART" : undefined} />
      </AbsoluteFill>
      {stop > 0 ? (
        <AbsoluteFill style={{ opacity: stop }}>
          <FuelDiagram frame={f} flushing="off" tags={tags} flushTag="NO AUTO-RESTART" />
        </AbsoluteFill>
      ) : null}
      <Svg>
        <g opacity={ramp(f, no, no + 8)}>
          <rect x={860 - 156} y={734} width={312} height={60} fill="none" stroke={colors.redBright} strokeWidth={3} />
        </g>
      </Svg>
      <TopTag from={no}>NO AUTO-RESTART</TopTag>
    </Navy>
  );
};

/** 64: ship cross-section: a dotted path two decks down to the pump; a hand at the start button. */
const Shot64: React.FC = () => {
  const f = useCurrentFrame();
  const draw = ramp(f, at(64, "S70:go") - 4, at(64, "S70:down") + 6);
  const handP = ramp(f, at(64, "S70:start") - 6, at(64, "S70:start") + 6);
  const press = ramp(f, at(64, "S70:hand") - 4, at(64, "S70:hand") + 4) * (1 - ramp(f, at(64, "S70:hand") + 8, at(64, "S70:hand") + 14));
  const lit = f >= at(64, "S70:hand") + 2;
  const decks = [300, 450, 600, 760];
  const hull = "M 180 300 L 1740 300 L 1700 640 Q 1660 800 1500 810 L 330 810 Q 230 800 210 640 Z";
  const route = "M 760 420 L 900 420 L 1000 570 L 860 570 L 960 720 L 1180 720";
  return (
    <FadeIn n={10}>
      <Navy>
        <Svg>
          <path d={hull} fill="rgba(32,63,115,0.35)" stroke={INKC} strokeWidth={5} strokeLinejoin="round" />
          {decks.slice(1, 3).map((y) => (
            <line key={y} x1={196} x2={1724} y1={y} y2={y} stroke={INKC} strokeWidth={3} opacity={0.7} />
          ))}
          <T x={1690} y={decks[0] - 16} size={22} anchor="end" opacity={0.75}>
            MAIN DECK
          </T>
          {/* control room */}
          <rect x={560} y={360} width={200} height={80} fill="#18223d" stroke={colors.gold} strokeWidth={4} />
          <T x={660} y={408} size={20} color={colors.gold}>
            CONTROL ROOM
          </T>
          <T x={250} y={530} size={22} anchor="start" opacity={0.75}>
            1 DECK DOWN
          </T>
          <T x={250} y={690} size={22} anchor="start" opacity={0.75}>
            2 DECKS DOWN
          </T>
          {/* stairs */}
          {[0, 1].map((k) => (
            <path key={k} d={`M ${k ? 1000 : 900} ${450 + k * 150} l ${k ? -140 : 100} 150`} stroke={INKC} strokeWidth={3} opacity={0.4} strokeDasharray="4 8" />
          ))}
          {/* pump */}
          <circle cx={1300} cy={710} r={46} fill="#0b1329" stroke={lit ? colors.gold : "#4a5570"} strokeWidth={6} />
          <path d="M 1280 730 L 1300 684 L 1320 730 Z" fill="none" stroke={lit ? colors.gold : "#4a5570"} strokeWidth={4} transform={lit ? `rotate(${(f * 9) % 360} 1300 710)` : undefined} />
          <T x={1366} y={718} size={22} anchor="start">
            FLUSHING PUMP
          </T>
          {/* start button */}
          <rect x={1184} y={684} width={52} height={52} rx={6} fill="#0b1329" stroke={INKC} strokeWidth={3} />
          <circle cx={1210} cy={710} r={16} fill={lit ? colors.ok : "#2a7a46"} />
          <T x={1210} y={670} size={18}>
            START
          </T>
          <path d={route} fill="none" stroke={colors.gold} strokeWidth={7} strokeDasharray="2 16" strokeLinecap="round" opacity={draw > 0 ? 1 : 0} style={{ clipPath: `inset(0 ${(1 - draw) * 100}% 0 0)` }} />
          <Hand x={1214} y={714} p={handP} rot={-30} s={0.75} press={press} />
        </Svg>
        <TopTag from={at(64, "S70:two") - 4}>RESTART BY HAND · 2 DECKS DOWN</TopTag>
      </Navy>
    </FadeIn>
  );
};

// ---------------------------------------------------------------------
// 65–67: the breaker panel and its mode switch.
// ---------------------------------------------------------------------

/** Steel breaker panel with three breaker handles and an AUTO / MANUAL rotary switch. a = 0 AUTO, 1 MANUAL. */
const BreakerPanel: React.FC<{ x: number; y: number; s?: number; a: number; glow?: number; p?: number; handles?: number }> = ({ x, y, s = 1, a, glow = 0, p = 1, handles = 0 }) => {
  const ang = -45 + 90 * a;
  const sel = a > 0.5 ? "MANUAL" : "AUTO";
  return (
    <g opacity={p} transform={`translate(${x} ${y}) scale(${s})`}>
      <rect x={-300} y={-240} width={600} height={480} rx={10} fill="#5d6878" stroke={OUTC} strokeWidth={5} />
      <rect x={-284} y={-224} width={568} height={448} rx={6} fill="none" stroke="#7c8899" strokeWidth={3} />
      <rect x={-200} y={-214} width={400} height={44} fill="#e9e6de" stroke={OUTC} strokeWidth={3} />
      <T x={0} y={-182} size={24} color={OUTC}>
        MAIN BREAKERS
      </T>
      {[-170, -60, 50].map((bx, i) => (
        <g key={bx}>
          <rect x={bx - 36} y={-140} width={72} height={150} rx={6} fill="#2a313c" stroke={OUTC} strokeWidth={3} />
          <rect x={bx - 14} y={-110 + handles * 60} width={28} height={50} rx={4} fill={i === 0 ? "#e9e6de" : "#c9c4b6"} stroke={OUTC} strokeWidth={3} />
        </g>
      ))}
      {/* rotary mode switch */}
      <g transform="translate(180 -50)">
        <T x={-48} y={-72} size={18} color={sel === "AUTO" ? colors.ok : "#d6dbe3"}>
          AUTO
        </T>
        <T x={60} y={-72} size={18} color={sel === "MANUAL" ? colors.gold : "#d6dbe3"}>
          MANUAL
        </T>
        <circle r={52} fill="#2a313c" stroke={OUTC} strokeWidth={4} />
        {glow > 0 ? <circle r={70} fill="none" stroke={colors.gold} strokeWidth={6} opacity={glow} /> : null}
        <g transform={`rotate(${ang})`}>
          <rect x={-12} y={-46} width={24} height={92} rx={8} fill="#e9e6de" stroke={OUTC} strokeWidth={3} />
          <path d="M 0 -42 L -8 -26 L 8 -26 Z" fill={colors.redBright} />
        </g>
        <T x={0} y={92} size={18} color="#d6dbe3">
          MODE
        </T>
      </g>
      <T x={0} y={150} size={20} color="#d6dbe3" opacity={0.85}>
        AFTER A BLACKOUT:
      </T>
      <T x={0} y={190} size={26} color={sel === "MANUAL" ? colors.gold : colors.ok}>
        {sel === "MANUAL" ? "CLOSE BY HAND" : "CLOSE AUTOMATICALLY"}
      </T>
    </g>
  );
};

/** 65: the panel; the mode switch is set to MANUAL. */
const Shot65: React.FC = () => {
  const f = useCurrentFrame();
  const m = at(65, "S71:manual");
  const a = ramp(f, m - 12, m + 2);
  const glow = ramp(f, m - 2, m + 8);
  const s = interpolate(f, [0, shotLen(65)], [1, 1.06]);
  return (
    <FadeIn n={10}>
      <Navy>
        <Svg>
          <BreakerPanel x={960} y={540} s={1.05 * s} a={a} glow={glow} />
        </Svg>
        <TopTag from={at(65, "S71:breakers") - 4}>BREAKERS: MANUAL</TopTag>
      </Navy>
    </FadeIn>
  );
};

/** 66: AUTO: the power comes back in about 10 seconds. */
const Shot66: React.FC = () => {
  const f = useCurrentFrame();
  const a0 = at(66, "S72:bring");
  const a1 = at(66, "S72:seconds");
  const t = ramp(f, a0, a1, 0, 1, (x) => x);
  const secs = Math.round(t * 10);
  const back = f >= a1;
  const timerP = ramp(f, a0 - 10, a0);
  return (
    <Navy>
      <Svg>
        <BreakerPanel x={560} y={520} s={0.82} a={0} handles={0} />
      </Svg>
      <Timer x={1380} y={420} label="AUTO · POWER BACK IN" text={back ? "~10 S" : `${secs} S`} color={back ? colors.ok : colors.gold} p={timerP} />
      <Mark kind="check" x={1380} y={610} s={1.2} p={ramp(f, a1, a1 + 12)} />
      <TopTag from={at(66, "S72:automatic") - 2}>AUTO: ~10 S</TopTag>
    </Navy>
  );
};

/** 67: MANUAL: '?', with a hand at the breaker handles. */
const Shot67: React.FC = () => {
  const f = useCurrentFrame();
  const handP = ramp(f, at(67, "S73:close") - 8, at(67, "S73:close") + 4);
  const pull = ramp(f, at(67, "S73:hand") - 4, at(67, "S73:hand") + 10);
  // hand: position in panel coords (panel at 560, 520, scale 0.82), on the first breaker handle
  const hx = 560 + -170 * 0.82;
  const hy = 520 + (-85 + pull * 60) * 0.82;
  return (
    <Navy>
      <Svg>
        <BreakerPanel x={560} y={520} s={0.82} a={1} handles={pull} />
        <Hand x={hx + 8} y={hy + 8} p={handP} rot={-25} s={0.8} />
      </Svg>
      <Timer x={1380} y={420} label="MANUAL · POWER BACK IN" text="?" color={colors.gold} p={ramp(f, 2, 12)} />
      <TopTag from={at(67, "S73:manual") - 2}>MANUAL: BY HAND</TopTag>
    </Navy>
  );
};

// ---------------------------------------------------------------------
// 68: kinetic card.
// ---------------------------------------------------------------------

const Line68: React.FC<{ q: string; a: string; color: string; y: number; from: number; ansFrom: number }> = ({ q, a, color, y, from, ansFrom }) => {
  const p = useEnter(from, 200, 16);
  const ap = useEnter(ansFrom, 14, 14);
  return (
    <div style={{ position: "absolute", left: 960, top: y, translate: `-50% ${-50 + (1 - p) * 20}%`, opacity: p, display: "flex", alignItems: "baseline", gap: 40, whiteSpace: "nowrap" }}>
      <div style={{ ...mono, fontSize: 70, letterSpacing: 5, color: INKC }}>{q}</div>
      <div style={{ ...mono, fontSize: 96, letterSpacing: 6, color, opacity: Math.min(1, ap * 1.5), scale: String(1.3 - 0.3 * Math.min(1, ap)), display: "inline-block", width: 220 }}>{a}</div>
    </div>
  );
};

const Shot68: React.FC = () => {
  const b = beatAt(68, 0);
  return (
    <FadeIn n={10}>
      <Navy>
        <Line68 q="CAUSES BLACKOUTS:" a="NO" color={colors.ok} y={360} from={2} ansFrom={at(68, "S74:lose") - 2} />
        <Line68 q="MAKES RECOVERY SLOW:" a="YES" color="#ff8a7a" y={560} from={b} ansFrom={at(68, "S75:slow") - 2} />
      </Navy>
    </FadeIn>
  );
};

// ---------------------------------------------------------------------
// 69: zoom from the one-line into TRANSFORMER 2's switchboard, then the terminal block macro.
// ---------------------------------------------------------------------

const Shot69: React.FC = () => {
  const f = useCurrentFrame();
  const ringP = ramp(f, at(69, "S76:switchboard") - 4, at(69, "S76:switchboard") + 10);
  const z0 = at(69, "S76:switchboard") + 8;
  const z1 = at(69, "S76:there") - 4;
  const zoom = ramp(f, z0, z1);
  const olS = interpolate(zoom, [0, 1], [1, 6]);
  const olOp = 1 - ramp(f, z1 - 18, z1);
  const tbIn = ramp(f, z1 - 16, z1 + 6);
  const hold = beatAt(69, 1);
  const pull = ramp(f, hold + 2, shotLen(69));
  const tbS = interpolate(tbIn, [0, 1], [1.5, 1]) * interpolate(pull, [0, 1], [1, 0.84]);
  const glow = ramp(f, at(69, "S76:wire") - 6, at(69, "S76:wire") + 14) * (0.55 + 0.2 * Math.sin(f * 0.18));
  const pin = ramp(f, hold - 2, hold + 8);
  // screen position of the pin (terminal block scaled about the frame center)
  const tip = TB.x0 + 120 - 34;
  const px = 960 + (tip - 20 - 960) * tbS;
  const py = 540 + (tbY(TB.bad) - 540) * tbS;
  return (
    <Navy>
      {olOp > 0 ? (
        <AbsoluteFill style={{ opacity: olOp, transform: `scale(${olS})`, transformOrigin: `${diaX(OL.t2x)}px ${diaY((OL.brA + OL.brB) / 2)}px` }}>
          <Dia>
            <OneLine {...ON_T2} t2Ring={ringP} />
          </Dia>
        </AbsoluteFill>
      ) : null}
      {tbIn > 0 ? (
        <AbsoluteFill style={{ opacity: tbIn, transform: `scale(${tbS})`, transformOrigin: "960px 540px" }}>
          <TerminalBlock glow={glow} dim={pull} />
          <Svg>
            <T x={TB.x0 + 130} y={TB.y0 - 80} size={24} opacity={0.75 * (1 - pull)}>
              SECOND TRANSFORMER · SWITCHBOARD
            </T>
          </Svg>
        </AbsoluteFill>
      ) : null}
      <PinLabel at={[px, py]} text="HOLD THAT THOUGHT" p={pin} dx={480} dy={-40} size={34} />
      <TopTag from={at(69, "S76:wire") - 4}>ONE WIRE, NOT PUSHED ALL THE WAY IN</TopTag>
    </Navy>
  );
};

/** Shots for this chapter group, by storyboard number. */
export const CHC: Record<number, React.FC> = {
  51: Shot51,
  52: Shot52,
  53: Shot53,
  54: Shot54,
  55: Shot55,
  56: Shot56,
  57: Shot57,
  58: Shot58,
  59: Shot59,
  60: Shot60,
  61: Shot61,
  62: Shot62,
  63: Shot63,
  64: Shot64,
  65: Shot65,
  66: Shot66,
  67: Shot67,
  68: Shot68,
  69: Shot69,
};

