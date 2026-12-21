import React from "react";
import { useCurrentFrame } from "remotion";
import { Stamp } from "../../orbit/ui";
import { colors } from "../theme";
import { at, beatAt, ramp, shotLen } from "./common";
import { DateType, TagAt } from "./ChA";
import { Arrow, Box, Checklist, GRAY, INKC, Line, mono, Navy, OUTC, Paper, PFD, PilotCap, PriceTag, Robot, serif, Stopwatch, Svg, VaneIcon, Wedge, Zoom } from "./kit";

/*
 * Chapter group C: shots 37–55 ("The fix that grew"): MCAS v1 → v2, the analysis that stayed v1,
 * the 3-second assumption, the manual, and the AOA DISAGREE alert tied to a paid option.
 * Numbers follow research.md: 0.6° (v1, high speed), 2.5° (v2, low speed), "Major", ~3 s, 2017.
 */

const PIV: [number, number] = [1420, 760];

/** The stabilizer-authority wedge with its readout. */
const Authority: React.FC<{ deg: number; p?: number; x?: number; y?: number; r?: number; label?: boolean }> = ({ deg, p = 1, x = PIV[0], y = PIV[1], r = 820, label = true }) => (
  <g opacity={p}>
    <Wedge x={x} y={y} deg={deg} r={r} />
    {label ? (
      <text x={x - r - 30} y={y + 16} textAnchor="end" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={64} fill={colors.mcas} stroke={OUTC} strokeWidth={8} paintOrder="stroke">
        {deg.toFixed(1)}°
      </text>
    ) : null}
    <text x={x} y={y + 80} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} fill={GRAY} letterSpacing={3}>
      TAIL PIVOT
    </text>
  </g>
);

/** Version tag in the top-right corner, flipping from v1 to v2 at frame a. */
const Version: React.FC<{ a?: number; f: number }> = ({ a = 1e9, f }) => {
  const t = ramp(f, a, a + 10);
  const v2 = t > 0.5;
  return (
    <div style={{ position: "absolute", right: 90, top: 90, ...mono, fontSize: 80, padding: "6px 30px", border: `5px solid ${v2 ? colors.mcas : INKC}`, color: v2 ? colors.mcas : INKC, background: "rgba(0,0,0,0.6)", scale: `1 ${Math.abs(1 - 2 * t) * 0.9 + 0.1}` }}>
      MCAS {v2 ? "v2" : "v1"}
    </div>
  );
};

/** 37: the small v1 wedge; beat: labeled, high speed only. */
const Shot37: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(37, 0);
  return (
    <Navy>
      <Svg>
        <Authority deg={0.6 * ramp(f, 8, 40)} label={f > b - 4} />
      </Svg>
      <Version f={f} />
      <TagAt a={4} text="MCAS v1: A SMALL THING" />
      <TagAt a={b} text="HIGH SPEED ONLY · ~0.6° PER ACTIVATION" y={180} color={INKC} />
    </Navy>
  );
};

/** 38: March 2016; a flight-test sheet with a low-speed problem. */
const Shot38: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Paper x={1180} y={600} w={900} h={640} title="FLIGHT TEST NOTES" sub="MARCH 2016" lines={8} rot={-2} p={ramp(f, 4, 14)} hi={[{ row: 3, text: "HIGH SPEED: OK (MCAS)" }, { row: 5, text: "LOW SPEED: PROBLEM", color: colors.redBright, p: ramp(f, 40, 52) }]} />
      <DateType text="MARCH 2016" from={4} />
      <TagAt a={40} text="LOW-SPEED PROBLEM" y={180} red />
    </Navy>
  );
};

/** 39: v1 → v2; beat: the wedge grows to 2.5°; beat: side by side, ×4. */
const Shot39: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(39, 0);
  const b2 = beatAt(39, 1);
  const g = ramp(f, b1, b1 + 40);
  const s = ramp(f, b2 - 10, b2 + 8);
  return (
    <Navy>
      <Svg>
        <g opacity={1 - s}>
          <Authority deg={0.6 + 1.9 * g} />
        </g>
        <g opacity={s}>
          <Wedge x={820} y={760} deg={0.6} r={560} color={INKC} />
          <text x={540} y={840} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={52} fill={INKC}>v1 · 0.6°</text>
          <Wedge x={1700} y={760} deg={2.5} r={560} />
          <text x={1420} y={840} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={52} fill={colors.mcas}>v2 · 2.5°</text>
        </g>
      </Svg>
      <Version f={f} a={6} />
      <TagAt a={4} text="MCAS CHANGED" />
      <TagAt a={b1} text="LOW SPEED TOO · 2.5° PER ACTIVATION" y={180} color={colors.mcas} />
      <TagAt a={b2} text="~4× AS MUCH" y={280} red />
    </Navy>
  );
};

/** 40: a repeat arrow loops around the wedge; a counter ticks. */
const Shot40: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(40, 0);
  const n = f < b ? 1 : 2;
  const spin = (f * 5) % 360;
  const [cx, cy] = [1060, 560];
  return (
    <Navy>
      <Svg>
        <Authority deg={2.5} />
        <g transform={`translate(${cx} ${cy}) rotate(${-spin})`} opacity={ramp(f, 6, 16)}>
          <path d="M 0 -130 A 130 130 0 1 1 -120 50" fill="none" stroke={colors.mcas} strokeWidth={12} strokeLinecap="round" />
          <path d="M -150 30 L -96 76 L -150 96 Z" fill={colors.mcas} />
        </g>
        <text x={cx} y={cy + 26} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={80} fill={INKC} opacity={ramp(f, 10, 18)} style={{ scale: String(f >= b && f < b + 8 ? 1.15 : 1) }}>
          ×{n}
        </text>
      </Svg>
      <Version f={f} a={-20} />
      <TagAt a={4} text="AND IT COULD REPEAT" />
      <TagAt a={b} text="AND AGAIN" y={180} red />
    </Navy>
  );
};

/** A small wedge drawing for inside a paper. */
const PaperWedge: React.FC<{ deg: number; color: string }> = ({ deg, color }) => (
  <svg width={520} height={200} viewBox="0 0 520 200" style={{ display: "block", marginTop: 6 }}>
    <Wedge x={440} y={170} deg={deg} r={380} color={color} />
    <text x={40} y={150} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={40} fill={color}>
      {deg}°
    </text>
  </svg>
);

/** Design (v2) and safety analysis (still v1) side by side. */
const TwoDocs: React.FC<{ f: number; stampAt: number; mismatch: number; enter?: number }> = ({ f, stampAt, mismatch, enter = 4 }) => (
  <>
    <Paper x={560} y={660} w={640} h={640} title="DESIGN" sub="MCAS v2 · 2016" lines={4} p={ramp(f, enter, enter + 10)} rot={-1.5}>
      <PaperWedge deg={2.5} color={colors.redBright} />
    </Paper>
    <Paper x={1360} y={660} w={640} h={640} title="SAFETY ANALYSIS" sub="MCAS" lines={4} p={ramp(f, enter + 8, enter + 18)} rot={1.5} stamp={{ text: "v1", p: ramp(f, stampAt, stampAt + 6) }}>
      <PaperWedge deg={0.6} color="#1a1a1a" />
    </Paper>
    <Svg>
      <g opacity={mismatch}>
        <line x1={760} y1={700} x2={1160} y2={700} stroke={colors.redBright} strokeWidth={10} strokeDasharray="22 14" />
        <circle cx={960} cy={700} r={58} fill={colors.redBright} stroke={OUTC} strokeWidth={6} />
        <text x={960} y={726} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={76} fill={OUTC}>≠</text>
      </g>
    </Svg>
  </>
);

/** 41: two documents; beat: the analysis stays stamped v1. */
const Shot41: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(41, 0);
  return (
    <Navy>
      <TwoDocs f={f} stampAt={b + 6} mismatch={0} />
      <TagAt a={4} text="THE PART ENGINEERS WINCE AT" />
      <TagAt a={b} text="THE ANALYSIS WAS NEVER REDONE" y={180} red />
    </Navy>
  );
};

/** 42: the mismatch line. */
const Shot42: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <TwoDocs f={f} stampAt={-20} mismatch={ramp(f, 6, 16)} enter={-40} />
      <TagAt a={-20} text="THE ANALYSIS WAS NEVER REDONE" y={80} red />
      <TagAt a={8} text="IT STILL DESCRIBED THE SMALL MCAS" y={180} color={INKC} />
    </Navy>
  );
};

/** 43: severity ladder; the marker lands on MAJOR; the fault-tree box grays out. */
const Shot43: React.FC = () => {
  const f = useCurrentFrame();
  const m = at(43, "S64:major");
  const h = at(43, "S64:hazardous");
  const nb = at(43, "S64:nobody");
  const gray = ramp(f, nb, nb + 12);
  const rungs = ["MINOR", "MAJOR", "HAZARDOUS", "CATASTROPHIC"];
  const cols = ["#5c8f6a", "#c9a23a", colors.orange, colors.redBright];
  return (
    <Navy>
      <Svg>
        <g transform="translate(960 470)">
          {rungs.map((r, i) => {
            const xx = -680 + i * 345;
            const on = i === 1 && f >= m;
            const show = i < 2 ? ramp(f, 2 + i * 6, 12 + i * 6) : ramp(f, h + (i - 2) * 8, h + (i - 2) * 8 + 10);
            return (
              <g key={r} opacity={0.25 + 0.75 * show}>
                <rect x={xx} y={-60} width={320} height={120} rx={10} fill={on ? cols[i] : "#121a33"} stroke={cols[i]} strokeWidth={5} />
                <text x={xx + 160} y={14} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={i === 3 ? 32 : 38} fill={on ? OUTC : cols[i]} letterSpacing={2}>
                  {r}
                </text>
              </g>
            );
          })}
          <g transform={`translate(${-680 + 345 + 160} ${-80 - 30 * (1 - ramp(f, m, m + 8))})`} opacity={ramp(f, m, m + 6)}>
            <path d="M -28 -42 L 28 -42 L 0 0 Z" fill={INKC} />
          </g>
          <text x={-680} y={-110} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} fill={GRAY} letterSpacing={3}>FAILURE RATING</text>
        </g>
        <Arrow a={[960, 560]} b={[960, 680]} p={ramp(f, nb - 20, nb - 6)} color={GRAY} />
        <g opacity={ramp(f, nb - 20, nb - 6)}>
          <Box x={960} y={780} w={640} h={140} text="FAULT TREE · FMEA" sub="REQUIRED ONLY ABOVE 'MAJOR'" color={gray > 0.5 ? GRAY : INKC} size={46} />
          <line x1={650} y1={720} x2={1270} y2={840} stroke={colors.redBright} strokeWidth={10} strokeLinecap="round" opacity={gray} />
        </g>
      </Svg>
      <TagAt a={m} text="RATED 'MAJOR' → NO DEEP ANALYSIS REQUIRED" />
    </Navy>
  );
};

/** 44: simulator test list. */
const Shot44: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Checklist
        title="SIMULATOR TESTS: MCAS FAILURE"
        y={560}
        w={1240}
        size={50}
        p={ramp(f, 2, 12)}
        rows={[
          { text: "0.6° PUSH (HIGH SPEED)", at: 12, mark: "check" },
          { text: "FULL 2.5° PUSH", at: at(44, "S65:full"), mark: "cross", color: colors.redBright },
          { text: "REPEATED PUSHES", at: at(44, "S65:repeating"), mark: "cross", color: colors.redBright },
        ]}
      />
      <TagAt a={at(44, "S65:repeating") + 4} text="NEVER TESTED: FULL 2.5° · REPEATING" y={80} red />
    </Navy>
  );
};

/** 45: a stopwatch at 3 seconds, with a pilot cap. */
const Shot45: React.FC = () => {
  const f = useCurrentFrame();
  const r = at(45, "S66:react");
  return (
    <Navy>
      <Svg>
        <Stopwatch x={1180} y={560} r={220} sec={3 * ramp(f, r - 6, r + 40)} p={ramp(f, 4, 14)} label="~3 SECONDS" />
        <PilotCap x={620} y={600} s={2.2} p={ramp(f, 10, 20)} />
      </Svg>
      <TagAt a={at(45, "S66:assumed")} text="ASSUMED: PILOTS REACT IN ~3 S" />
    </Navy>
  );
};

/** 46: card; beat: the pilot cap flips into a robot. */
const Shot46: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(46, 0);
  const t = ramp(f, b - 6, b + 6);
  const sx = Math.abs(1 - 2 * t);
  return (
    <Navy>
      <Line text={<>An assumption about <span style={{ color: t > 0.5 ? colors.mcas : colors.gold }}>{t > 0.5 ? "robots." : "pilots?"}</span></>} p={ramp(f, 2, 12)} y={820} size={88} />
      <Svg>
        <g transform={`translate(960 520) scale(${sx} 1)`}>{t < 0.5 ? <PilotCap x={0} y={30} s={2.6} /> : <Robot x={0} y={40} s={2.4} />}</g>
      </Svg>
      <TagAt a={4} text="NOT AN ASSUMPTION ABOUT PILOTS" />
      <TagAt a={b} text="AN ASSUMPTION ABOUT ROBOTS" y={180} red />
    </Navy>
  );
};

/** A thick binder seen from the front, with a page that can slide out. */
const Binder: React.FC<{ out: number; p?: number }> = ({ out, p = 1 }) => (
  <Svg>
    <g opacity={p} transform="translate(0 70) scale(0.92)" style={{ transformOrigin: "960px 570px" }}>
      {/* pages edge */}
      <rect x={720} y={250} width={520} height={640} rx={8} fill={colors.parchment} stroke="#b8ab84" strokeWidth={3} />
      {Array.from({ length: 14 }, (_, i) => (
        <line key={i} x1={1240} y1={262 + i * 44} x2={1268} y2={270 + i * 44} stroke="#b8ab84" strokeWidth={3} />
      ))}
      {/* the MCAS page slides out to the right and fades */}
      <g transform={`translate(${out * 700} ${-out * 40}) rotate(${out * 14} 980 570)`} opacity={1 - ramp(out, 0.6, 1)}>
        <rect x={760} y={300} width={460} height={560} fill="#fffaf0" stroke="#b8ab84" strokeWidth={3} />
        <text x={990} y={380} textAnchor="middle" fontFamily="EB Garamond" fontWeight={700} fontSize={56} fill={colors.ink}>MCAS</text>
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <rect key={i} x={800} y={430 + i * 56} width={360 - (i % 3) * 50} height={14} fill="rgba(26,26,26,0.22)" />
        ))}
      </g>
      {/* cover */}
      <rect x={640} y={230} width={110} height={680} rx={14} fill="#1f3b66" stroke={INKC} strokeWidth={4} />
      <text x={695} y={570} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={INKC} letterSpacing={3} transform="rotate(-90 695 570)">
        FLIGHT CREW MANUAL · 737 MAX
      </text>
    </g>
  </Svg>
);

/** 47: the manual; the MCAS page slides out; beat: approval stamp. */
const Shot47: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(47, 0);
  const o = at(47, "S69:leave");
  return (
    <Navy>
      <Binder out={ramp(f, o, o + 36)} p={ramp(f, 2, 12)} />
      <TagAt a={o} text="MCAS: LEFT OUT OF THE PILOT MANUAL" />
      <Stamp text="APPROVED" at={b + 4} x={1480} y={330} size={84} rot={-10} color={colors.redBright} />
      <TagAt a={b} text="THE REGULATOR AGREED" y={180} color={INKC} />
    </Navy>
  );
};

/** 48: the glossary page; one line highlighted. */
const Shot48: React.FC = () => {
  const f = useCurrentFrame();
  const g = at(48, "S71:glossary");
  return (
    <Navy>
      <Paper
        x={1060}
        y={600}
        w={1080}
        h={700}
        title="GLOSSARY"
        sub="ABBREVIATIONS"
        lines={10}
        p={ramp(f, 2, 12)}
        hi={[
          { row: 1, text: "LNAV  LATERAL NAVIGATION", color: colors.ink, p: 0 },
          { row: 4, text: "MCAS  MANEUVERING CHARACTERISTICS AUGMENTATION SYSTEM", p: ramp(f, g - 10, g) },
          { row: 7, text: "MCP   MODE CONTROL PANEL", color: colors.ink, p: 0 },
        ]}
      />
      <TagAt a={at(48, "S71:mentioned")} text="ONE MENTION · IN THE GLOSSARY" />
    </Navy>
  );
};

/** 49: the primary flight display; beat: AOA DISAGREE appears. */
const Shot49: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(49, 0);
  return (
    <Navy>
      <Svg>
        <PFD x={1180} y={620} s={0.92} p={ramp(f, 2, 12)} spd="250" alt="8000" msgState={ramp(f, b, b + 6)} />
      </Svg>
      <TagAt a={4} text="ONE MORE SAFETY NET" />
      <TagAt a={b} text="VANES DISAGREE → AOA DISAGREE" y={180} color={colors.amber} />
    </Navy>
  );
};

/** 50: arrow from the message to the left vane: LYING. */
const Shot50: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <PFD x={640} y={560} s={0.8} spd="250" alt="8000" msgState={1} />
        <Arrow a={[900, 770]} b={[1380, 620]} p={ramp(f, 8, 26)} color={colors.amber} w={8} />
        <VaneIcon x={1520} y={560} s={1.4} deg={24} color={colors.redBright} />
        <g opacity={ramp(f, 26, 34)}>
          <rect x={1420} y={700} width={210} height={70} rx={8} fill={colors.redBright} stroke={OUTC} strokeWidth={4} />
          <text x={1525} y={748} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={44} fill={OUTC}>LYING</text>
        </g>
      </Svg>
      <TagAt a={4} text="TELLS PILOTS AND MECHANICS" />
    </Navy>
  );
};

/** 51: the message flickers off; a gray X. */
const Shot51: React.FC = () => {
  const f = useCurrentFrame();
  const flick = f < 10 ? 1 : f < 14 ? 0 : f < 18 ? 1 : f < 22 ? 0.4 : 0;
  return (
    <Navy>
      <Svg>
        <PFD x={1180} y={620} s={0.92} spd="250" alt="8000" msgState={flick} ghost={ramp(f, 24, 32)} cross={ramp(f, 30, 38)} />
      </Svg>
      <TagAt a={20} text="ON MOST MAXes: IT DIDN'T WORK" red />
    </Navy>
  );
};

/** 52: a wire from the alert into the optional indicator box; beat: the option checklist, unticked. */
const Shot52: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(52, 0);
  const w = ramp(f, 10, 40);
  return (
    <Navy>
      <Svg>
        <g opacity={1 - ramp(f, b - 8, b)}>
          <Box x={460} y={480} w={520} h={130} text="AOA DISAGREE" color={colors.amber} size={50} p={ramp(f, 2, 10)} />
          <path d="M 720 480 L 960 480 L 960 480 L 1140 480" fill="none" stroke={colors.amber} strokeWidth={8} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - w} />
          <Box x={1440} y={480} w={600} h={150} text="AOA INDICATOR" sub="OPTIONAL DISPLAY" color={INKC} size={50} p={ramp(f, 30, 40)} />
          <PriceTag x={1600} y={640} text="EXTRA $" p={ramp(f, 44, 54)} rot={8} />
        </g>
      </Svg>
      {f >= b - 8 ? (
        <Checklist
          title="CUSTOMER OPTIONS"
          y={620}
          w={1000}
          size={46}
          p={ramp(f, b - 8, b + 2)}
          rows={[
            { text: "AOA INDICATOR (DISPLAY)", at: b, mark: "none", color: colors.redBright },
            { text: "…", at: b, mark: "none" },
          ]}
        />
      ) : null}
      <TagAt a={4} text="TIED TO A PAID OPTION" />
      <TagAt a={b + 4} text="MOST DIDN'T BUY IT" y={180} red />
    </Navy>
  );
};

/** The 2017 software ticket. */
const Ticket: React.FC<{ f: number; enter: number; stamp: number }> = ({ f, enter, stamp }) => (
  <Paper
    x={1080}
    y={640}
    w={1060}
    h={620}
    title="SOFTWARE ISSUE"
    sub="FOUND 2017 · AIRCRAFT ALREADY IN SERVICE"
    lines={6}
    rot={-1}
    p={ramp(f, enter, enter + 10)}
    hi={[
      { row: 1, text: "AOA DISAGREE ALERT WORKS ONLY WITH", color: colors.ink },
      { row: 2, text: "THE OPTIONAL AOA INDICATOR", color: colors.ink },
      { row: 4, text: "FIX IN A LATER SOFTWARE UPDATE", p: ramp(f, stamp - 12, stamp) },
    ]}
    stamp={{ text: "CAN WAIT", p: ramp(f, stamp, stamp + 6), color: colors.redBright }}
  />
);

/** 53: 2017; the ticket. */
const Shot53: React.FC = () => {
  const f = useCurrentFrame();
  const d = at(53, "S78:decided");
  return (
    <Navy>
      <Ticket f={f} enter={4} stamp={d + 6} />
      <DateType text="2017" from={4} />
      <TagAt a={d} text="FOUND IN 2017 · 'IT CAN WAIT'" y={180} red />
    </Navy>
  );
};

/** 54: slow push-in on the ticket. */
const Shot54: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Zoom s={1 + 0.12 * ramp(f, 0, shotLen(54))} ox={1080} oy={760}>
        <Ticket f={f} enter={-40} stamp={-30} />
      </Zoom>
    </Navy>
  );
};

/** 55: an option brochure with the alarm as a priced line item. */
const Shot55: React.FC = () => {
  const f = useCurrentFrame();
  const o = at(55, "S80:option");
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 600, translate: "-50% -50%", width: 1100, opacity: ramp(f, 2, 12), background: "#f6f1e3", color: colors.ink, boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84" }}>
        <div style={{ background: "#1f3b66", color: "#fff", ...serif, fontSize: 56, padding: "18px 40px" }}>Cockpit Options</div>
        <div style={{ padding: "20px 40px 34px" }}>
          {[
            { t: "AOA INDICATOR (DISPLAY)", hi: false },
            { t: "AOA DISAGREE ALERT", hi: true },
          ].map((r) => (
            <div key={r.t} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", ...mono, fontSize: 44, padding: "12px 14px", margin: "8px -14px", background: r.hi ? `rgba(242,194,48,${0.8 * ramp(f, o - 12, o)})` : "transparent" }}>
              <span>{r.t}</span>
              <span style={{ letterSpacing: 4 }}>$ · · ·</span>
            </div>
          ))}
          <div style={{ ...mono, fontSize: 24, opacity: 0.6, marginTop: 12, letterSpacing: 2 }}>SOLD TOGETHER AS AN OPTION PACKAGE</div>
        </div>
      </div>
      <TagAt a={o - 6} text="THE ONE ALARM, SOLD AS AN OPTION" />
    </Navy>
  );
};

export const CHC: Record<number, React.FC> = {
  37: Shot37,
  38: Shot38,
  39: Shot39,
  40: Shot40,
  41: Shot41,
  42: Shot42,
  43: Shot43,
  44: Shot44,
  45: Shot45,
  46: Shot46,
  47: Shot47,
  48: Shot48,
  49: Shot49,
  50: Shot50,
  51: Shot51,
  52: Shot52,
  53: Shot53,
  54: Shot54,
  55: Shot55,
};

