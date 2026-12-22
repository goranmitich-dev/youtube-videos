import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { toScreen } from "../../gimli/three/World";
import { Stamp } from "../../orbit/ui";
import { camAt, fanAt, ON_GROUND, PlaneAt, World } from "../three/scenes";
import { colors } from "../theme";
import { at, beatAt, ramp, shotLen, Typewriter } from "./common";
import { TagAt } from "./ChA";
import { Arrow, Box, C, FadeIn, ForceBar, GRAY, HandOutline, INKC, Layer, mono, Navy, Paper, PFD, PilotCap, PlaneTop, PriceTag, Pulse, serif, Simulator, Stopwatch, Svg, TraceChart, VaneIcon, Wedge, Wrench } from "./kit";

/*
 * Chapter group H: shots 125–149: back in service (end of 2020), the four fixes, the diagnosis
 * (the single-sensor syndrome, five symptoms), the summary strip, the reminder, and the end card.
 */

const FIXES = ["READS BOTH VANES", "ONCE PER EVENT", "NEVER STRONGER THAN THE PILOT", "AOA DISAGREE: STANDARD", "SIMULATOR TRAINING"];

/** 125: daylight taxi; beat: the fix list. */
const Shot125: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(125, 0);
  const x = -20 + f * 0.12;
  const cam = camAt({ position: [x - 30, 5, 48], target: [x + 2, 2.4, 0], fov: 36 }, { position: [x - 26, 4.6, 46], target: [x + 3, 2.4, 0], fov: 36 }, shotLen(125), f);
  return (
    <FadeIn n={8}>
      <World mood="day" ground="runway" camera={cam} frame={f}>
        <PlaneAt position={[x, ON_GROUND, 0]} fan={fanAt(f) * 0.4} />
      </World>
      <Layer o={ramp(f, b - 6, b + 2)}>
        <Navy>
          <div style={{ position: "absolute", left: 960, top: 600, translate: "-50% -50%", width: 1200, background: "#0b1120", border: "3px solid #3a4560", padding: "24px 44px", boxShadow: "14px 16px 0 rgba(0,0,0,0.5)" }}>
            <div style={{ ...mono, fontSize: 30, letterSpacing: 5, color: "#8a93ad", marginBottom: 8 }}>THE FIX</div>
            {FIXES.map((t, i) => (
              <div key={t} style={{ ...mono, fontSize: 44, color: INKC, padding: "12px 0", borderTop: "1px solid #24304a", opacity: ramp(f, b + i * 3, b + i * 3 + 8) }}>
                <span style={{ color: colors.ok }}>✓</span> {t}
              </div>
            ))}
          </div>
        </Navy>
      </Layer>
      <TagAt a={8} text="BACK IN SERVICE · END OF 2020" />
      <TagAt a={b} text="WHAT CHANGED" y={180} color={colors.ok} />
    </FadeIn>
  );
};

/** 126: both vanes wire into MCAS through a comparator; beat: they disagree, MCAS stays off. */
const Shot126: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(126, 0);
  const dis = ramp(f, b - 10, b);
  const off = ramp(f, b, b + 8);
  return (
    <Navy>
      <Svg>
        <VaneIcon x={360} y={420} s={1.1} deg={8} color={colors.gold} />
        <VaneIcon x={360} y={760} s={1.1} deg={8 + 40 * dis} color={dis > 0.5 ? colors.redBright : colors.gold} />
        <text x={360} y={330} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={INKC}>LEFT</text>
        <text x={360} y={880} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={INKC}>RIGHT</text>
        <path d="M 470 420 L 760 420 L 760 560 L 820 560 M 470 760 L 760 760 L 760 620 L 820 620" fill="none" stroke={colors.gold} strokeWidth={7} />
        <Box x={960} y={590} w={280} h={150} text={dis > 0.5 ? "≠" : "="} sub="COMPARE" color={dis > 0.5 ? colors.redBright : colors.ok} size={70} />
        <Arrow a={[1100, 590]} b={[1360, 590]} color={off > 0.5 ? GRAY : colors.gold} w={7} />
        <Box x={1540} y={590} w={340} h={150} text="MCAS" sub={off > 0.5 ? "OFF" : ""} color={off > 0.5 ? GRAY : colors.gold} size={60} />
      </Svg>
      <TagAt a={4} text="1 · READS BOTH VANES" color={colors.ok} />
      <TagAt a={b} text="DISAGREE → DOES NOTHING" y={180} color={INKC} />
    </Navy>
  );
};

/** 127: one push, then flat. */
const ONE: Pulse[] = [{ t: 0.2, kind: "mcas", len: 0.03, amt: 1 }];
const Shot127: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <TraceChart pulses={ONE} u={ramp(f, 0, shotLen(127) - 10, 0.1, 0.95)} k={1.2} y={640} h={490} counter title="MCAS · AFTER THE FIX" />
      </Svg>
      <TagAt a={4} text="2 · ONCE PER EVENT" color={colors.ok} />
    </Navy>
  );
};

/** 128: the MCAS push is capped below what the pilot can pull. */
const Shot128: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <ForceBar x={700} y={840} h={520} lb={100 * ramp(f, 2, 26)} max={110} label="PILOT CAN PULL" color={colors.pilot} />
        <ForceBar x={1220} y={840} h={520} lb={55 * ramp(f, 8, 30)} max={110} label="MCAS CAN PUSH" color={colors.mcas} />
        <line x1={1100} y1={840 - (55 / 110) * 520} x2={1340} y2={840 - (55 / 110) * 520} stroke={INKC} strokeWidth={6} strokeDasharray="14 10" opacity={ramp(f, 30, 40)} />
        <text x={1360} y={840 - (55 / 110) * 520 - 60} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={32} fill={INKC} opacity={ramp(f, 30, 40)}>CAPPED</text>
      </Svg>
      <TagAt a={4} text="3 · NEVER STRONGER THAN THE PILOT" color={colors.ok} />
    </Navy>
  );
};

/** 129: AOA DISAGREE lights; the price tag is crossed out. */
const Shot129: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <PFD x={760} y={620} s={0.92} spd="250" alt="8000" msgState={ramp(f, 6, 12)} />
        <PriceTag x={1480} y={560} text="EXTRA $" s={1.6} rot={-8} cross={ramp(f, 40, 50)} />
        <text x={1480} y={720} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={60} fill={colors.ok} opacity={ramp(f, 50, 60)}>FREE</text>
      </Svg>
      <TagAt a={4} text="4 · AOA DISAGREE: STANDARD, FREE" color={colors.ok} />
    </Navy>
  );
};

/** 130: the simulator, now with a check. */
const Shot130: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <Simulator x={960} y={560} s={1.5} p={ramp(f, 0, 8)} check={ramp(f, 14, 22)} />
      </Svg>
      <TagAt a={4} text="SIMULATOR TRAINING: REQUIRED" color={colors.ok} />
    </Navy>
  );
};

/** 131: the fixes with small $ tags. */
const Shot131: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        {FIXES.map((t, i) => (
          <g key={t} opacity={ramp(f, i * 4, i * 4 + 8)}>
            <rect x={300} y={300 + i * 110} width={1000} height={84} rx={10} fill="#121a33" stroke={INKC} strokeWidth={3} />
            <text x={330} y={356 + i * 110} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={38} fill={INKC}>{t}</text>
            <PriceTag x={1440} y={342 + i * 110} text="$" s={0.7} rot={-6} />
          </g>
        ))}
      </Svg>
      <TagAt a={4} text="EVERY FIX WAS CHEAP" color={colors.ok} />
    </Navy>
  );
};

/** 132: the timeline slides back; the fix cards sit before the first flight. */
const Shot132: React.FC = () => {
  const f = useCurrentFrame();
  const slide = ramp(f, 4, 50);
  const ff = 1240 - 260 * slide;
  return (
    <Navy>
      <Svg>
        <line x1={160} y1={720} x2={1760} y2={720} stroke={GRAY} strokeWidth={6} />
        <g transform={`translate(${-260 * slide} 0)`}>
          {[
            { x: 600, t: "2011", s: "LAUNCH" },
            { x: 1240, t: "", s: "FIRST FLIGHT" },
            { x: 1560, t: "2017", s: "IN SERVICE" },
            { x: 1960, t: "2018–19", s: "TWO CRASHES" },
          ].map((k) => (
            <g key={k.s}>
              <circle cx={k.x} cy={720} r={14} fill={k.s === "FIRST FLIGHT" ? colors.gold : INKC} />
              <text x={k.x} y={690} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={INKC}>{k.t}</text>
              <text x={k.x} y={780} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={k.s === "FIRST FLIGHT" ? colors.gold : INKC} letterSpacing={2}>{k.s}</text>
            </g>
          ))}
        </g>
        <rect x={180} y={300} width={ff - 220} height={320} rx={14} fill="rgba(57,160,100,0.12)" stroke={colors.ok} strokeWidth={3} strokeDasharray="12 10" opacity={ramp(f, 40, 56)} />
        {FIXES.map((t, i) => (
          <text key={t} x={210} y={350 + i * 58} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={32} fill={colors.ok} opacity={ramp(f, 50 + i * 4, 58 + i * 4)}>
            ✓ {t}
          </text>
        ))}
      </Svg>
      <TagAt a={50} text="ON THE TABLE BEFORE THE FIRST FLIGHT" color={colors.ok} />
    </Navy>
  );
};

/** 133: the diagnosis form; beat: title; beat: five lines. */
const Shot133: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(133, 0);
  const b2 = beatAt(133, 1);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 610, translate: "-50% -50%", width: 1300, background: colors.parchment, color: colors.ink, padding: "34px 60px 40px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", opacity: ramp(f, 2, 12) }}>
        <div style={{ ...mono, fontSize: 28, letterSpacing: 5, opacity: 0.7 }}>POST-MORTEM · 737 MAX · DIAGNOSIS</div>
        <div style={{ ...serif, fontSize: 80, borderBottom: "3px solid #1a1a1a", minHeight: 100, marginTop: 8 }}>
          <Typewriter text="The Single-Sensor Syndrome" from={b1} perChar={1.2} style={{ fontFamily: "EB Garamond", fontWeight: 700, fontSize: 80, color: colors.redBright }} />
        </div>
        {[1, 2, 3, 4, 5].map((i) => (
          <div key={i} style={{ ...mono, fontSize: 34, padding: "8px 0", borderBottom: "2px dashed rgba(26,26,26,0.3)", opacity: ramp(f, b2 + i * 3, b2 + i * 3 + 6) }}>
            {i}.
          </div>
        ))}
      </div>
      <TagAt a={4} text="DIAGNOSIS" />
      <TagAt a={b2} text="5 SYMPTOMS" y={180} red />
    </Navy>
  );
};

/** Symptom number card: a big numeral that moves to the corner at the beat, then content fades in. */
const Symptom: React.FC<{ n: number; b: number; tag: string; children?: React.ReactNode }> = ({ n, b, tag, children }) => {
  const f = useCurrentFrame();
  const m = ramp(f, b - 6, b + 6);
  return (
    <Navy>
      <div style={{ position: "absolute", left: interpolate(m, [0, 1], [960, 1760]), top: interpolate(m, [0, 1], [500, 150]), translate: "-50% -50%", ...serif, fontSize: interpolate(m, [0, 1], [380, 150]), color: colors.redBright, opacity: ramp(f, 0, 8), lineHeight: 1 }}>{n}</div>
      <Layer o={ramp(f, b, b + 8)}>{children}</Layer>
      <TagAt a={b} text={tag} />
    </Navy>
  );
};

/** 134: 1; beat: the promise card writes into a blueprint. */
const Shot134: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(134, 0);
  return (
    <Symptom n={1} b={b} tag="THE REQUIREMENT WROTE THE DESIGN">
      <div style={{ position: "absolute", left: 960, top: 620, translate: "-50% -50%", width: 1200, height: 520, background: "#1f4f8a", border: "4px solid #9cc3f0", backgroundImage: "linear-gradient(rgba(255,255,255,0.08) 2px, transparent 2px), linear-gradient(90deg, rgba(255,255,255,0.08) 2px, transparent 2px)", backgroundSize: "40px 40px" }}>
        <div style={{ position: "absolute", left: 60, top: 40, ...mono, fontSize: 30, color: "#cfe3ff", letterSpacing: 4 }}>DESIGN · 737 MAX</div>
        <div style={{ position: "absolute", left: 600, top: 260, translate: "-50% -50%", rotate: "-4deg", background: colors.parchment, color: colors.ink, padding: "20px 40px", ...mono, fontSize: 40, scale: String(1.3 - 0.3 * ramp(f, b, b + 16)), boxShadow: "10px 12px 0 rgba(0,0,0,0.4)" }}>
          SAME PLANE · SAME PILOTS · NO SIMULATOR
        </div>
      </div>
    </Symptom>
  );
};

/** 135: the sales line; beat: it becomes a spec. */
const Shot135: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(135, 0);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 600, translate: "-50% -50%", width: 1200, background: "#f6f1e3", color: colors.ink, boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", opacity: ramp(f, 2, 10) }}>
        <div style={{ background: "#1f3b66", color: "#fff", ...serif, fontSize: 56, padding: "18px 40px" }}>{f < b ? "The New 737 MAX" : "Requirements · 737 MAX"}</div>
        <div style={{ padding: "40px", ...mono, fontSize: 64, textAlign: "center", letterSpacing: 3 }}>NO SIMULATOR TRAINING</div>
      </div>
      <Stamp text="SPEC" at={b + 4} x={1400} y={420} size={90} rot={-10} color={colors.redBright} />
      <TagAt a={4} text="'NO SIMULATOR' — A SALES LINE" />
      <TagAt a={b} text="→ AN ENGINEERING CONSTRAINT" y={180} red />
    </Navy>
  );
};

/** 136: arrows from the promise to the choices that protected it. */
const Shot136: React.FC = () => {
  const f = useCurrentFrame();
  const h = at(136, "S189:hiding");
  const s = at(136, "S189:skipping");
  return (
    <Navy>
      <Svg>
        <Box x={420} y={600} w={460} h={160} text="NO SIMULATOR" sub="THE PROMISE" color={colors.gold} size={46} p={ramp(f, 2, 10)} />
        <Arrow a={[660, 560]} b={[1120, 430]} p={ramp(f, h - 10, h + 6)} color={colors.gold} w={7} />
        <Arrow a={[660, 640]} b={[1120, 770]} p={ramp(f, s - 10, s + 6)} color={colors.gold} w={7} />
        <Box x={1420} y={420} w={560} h={130} text="MCAS HIDDEN" sub="LEFT OUT OF THE MANUAL" color={INKC} size={44} p={ramp(f, h, h + 8)} />
        <Box x={1420} y={780} w={560} h={130} text="ALERT SKIPPED" sub="LEFT FOR A LATER UPDATE" color={INKC} size={44} p={ramp(f, s, s + 8)} />
      </Svg>
      <TagAt a={4} text="EVERY CHOICE PROTECTED THE PROMISE" />
    </Navy>
  );
};

/** 137: 2; beat: the wedge grows; the analysis page stays small. */
const Shot137: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(137, 0);
  return (
    <Symptom n={2} b={b} tag="THE FIX GREW, THE PAPERWORK DIDN'T">
      <Svg>
        <Wedge x={1160} y={800} deg={0.6 + 1.9 * ramp(f, b + 6, b + 40)} r={700} />
      </Svg>
      <Paper x={1560} y={600} w={340} h={420} title="ANALYSIS" sub="v1" lines={5} rot={3} stamp={{ text: "v1", p: 1 }} />
    </Symptom>
  );
};

/** 138: a repeat loop around the big wedge. */
const Shot138: React.FC = () => {
  const f = useCurrentFrame();
  const spin = (f * 5) % 360;
  return (
    <Navy>
      <Svg>
        <Wedge x={1160} y={800} deg={2.5} r={700} />
        <g transform={`translate(760 600) rotate(${-spin})`} opacity={ramp(f, 4, 12)}>
          <path d="M 0 -130 A 130 130 0 1 1 -120 50" fill="none" stroke={colors.mcas} strokeWidth={12} strokeLinecap="round" />
          <path d="M -150 30 L -96 76 L -150 96 Z" fill={colors.mcas} />
        </g>
      </Svg>
      <TagAt a={4} text="SMALL PATCH → POWERFUL, REPEATING" red />
    </Navy>
  );
};

/** The safety analysis page (still v1). */
const AnalysisPage: React.FC<{ x?: number; y?: number; s?: number; p?: number }> = ({ x = 960, y = 600, s = 1, p = 1 }) => (
  <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, scale: String(s), transformOrigin: `${x}px ${y}px` }}>
    <Paper x={x} y={y} w={560} h={680} title="SAFETY ANALYSIS" sub="MCAS · HIGH SPEED · 0.6°" lines={9} p={p} stamp={{ text: "v1", p: 1 }} />
  </div>
);

/** 139: the analysis page, still v1. */
const Shot139: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <AnalysisPage p={ramp(f, 0, 8)} />
      <TagAt a={4} text="ANALYSIS: STILL THE SMALL ONE" />
    </Navy>
  );
};

/** 140: the page slides into a frame; beat: a souvenir-shop price tag. */
const Shot140: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(140, 0);
  const fr = ramp(f, 20, 60);
  return (
    <Navy>
      <AnalysisPage s={1 - 0.22 * fr} />
      <div style={{ position: "absolute", left: 960, top: 600, translate: "-50% -50%", width: 560 * 0.78 + 90 * fr, height: 680 * 0.78 + 90 * fr, border: `${30 * fr}px solid #6b4a2a`, boxShadow: `inset 0 0 0 ${6 * fr}px #c9a46a, 14px 16px 0 rgba(0,0,0,${0.45 * fr})`, opacity: fr }} />
      <Svg>
        <PriceTag x={1340} y={760} text="SOUVENIR" s={1.2} rot={-14} p={ramp(f, b, b + 8)} />
      </Svg>
      <TagAt a={4} text="DESIGN CHANGES, RISK ASSESSMENT DOESN'T" />
      <TagAt a={b} text="A SOUVENIR" y={180} color={colors.gold} />
    </Navy>
  );
};

/** 141: 3; beat: the 3-second stopwatch and a pilot cap. */
const Shot141: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(141, 0);
  return (
    <Symptom n={3} b={b} tag="THE HUMAN AS BACKUP · 3-SECOND TIMER">
      <Svg>
        <Stopwatch x={1100} y={600} r={200} sec={3 * ramp(f, b + 6, b + 60)} label="3 S" />
        <PilotCap x={600} y={640} s={2} />
      </Svg>
    </Symptom>
  );
};

/** 142: the pilot cap with a blank manual. */
const Shot142: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <PilotCap x={560} y={640} s={2.2} p={ramp(f, 0, 8)} />
      </Svg>
      <Paper x={1200} y={620} w={560} h={600} title="FLIGHT CREW MANUAL" sub="MCAS FAILURE" lines={0} p={ramp(f, 6, 14)} rot={2}>
        <div style={{ ...mono, fontSize: 40, color: "rgba(26,26,26,0.35)", marginTop: 120, textAlign: "center" }}>( NOTHING HERE )</div>
      </Paper>
      <TagAt a={6} text="A FAILURE THEY'D NEVER BEEN TOLD ABOUT" />
    </Navy>
  );
};

/** A troubleshooting flowchart with a missing box. */
const Flow: React.FC<{ p?: number; who?: number }> = ({ p = 1, who = 0 }) => (
  <Svg>
    <g opacity={p}>
      <Box x={560} y={420} w={420} h={110} text="IAS DISAGREE?" color={INKC} size={36} />
      <Box x={560} y={760} w={420} h={110} text="ALT DISAGREE?" color={INKC} size={36} />
      <Arrow a={[560, 480]} b={[560, 700]} color={GRAY} />
      <Arrow a={[780, 420]} b={[1120, 560]} color={GRAY} dash="10 10" />
      <rect x={1130} y={500} width={460} height={140} rx={12} fill="none" stroke={colors.redBright} strokeWidth={5} strokeDasharray="16 12" />
      <text x={1360} y={590} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={64} fill={colors.redBright}>?</text>
      <text x={1360} y={690} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} fill="#ff8a7a" letterSpacing={2}>MCAS · NOT IN ANY BOOK</text>
      <g opacity={who}>
        <PilotCap x={1240} y={860} s={0.9} />
        <Wrench x={1480} y={860} s={0.6} rot={-30} color={colors.gold} />
      </g>
    </g>
  </Svg>
);

/** 143: 4; beat: the flowchart with a missing box. */
const Shot143: React.FC = () => {
  const b = beatAt(143, 0);
  return (
    <Symptom n={4} b={b} tag="YOU CAN'T TROUBLESHOOT WHAT YOU DON'T KNOW EXISTS">
      <Flow />
    </Symptom>
  );
};

/** 144: the pilot cap and wrench beside the blank box. */
const Shot144: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Flow who={ramp(f, 4, 14)} />
      <TagAt a={at(144, "S201:pilots")} text="NOT THE PILOTS" />
      <TagAt a={at(144, "S201:mechanics")} text="NOT THE MECHANICS" y={180} />
    </Navy>
  );
};

/** 145: 5; beat: a checklist signed by the same hand twice. */
const Shot145: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(145, 0);
  return (
    <Symptom n={5} b={b} tag="THE CHECKER TRUSTED THE CHECKED">
      <div style={{ position: "absolute", left: 900, top: 620, translate: "-50% -50%", width: 1100, background: colors.parchment, color: colors.ink, padding: "34px 56px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)" }}>
        {["DESIGNED BY", "CHECKED BY"].map((t, i) => (
          <div key={t} style={{ display: "flex", alignItems: "baseline", gap: 30, padding: "18px 0", borderBottom: "2px solid rgba(26,26,26,0.3)" }}>
            <span style={{ ...mono, fontSize: 36, width: 320 }}>{t}:</span>
            <span style={{ fontFamily: "Caveat, 'Comic Sans MS', cursive", fontSize: 64, color: "#1f3b8a", opacity: ramp(f, b + 6 + i * 14, b + 14 + i * 14) }}>the manufacturer</span>
          </div>
        ))}
      </div>
    </Symptom>
  );
};

/** 146: the manufacturer reviews the manufacturer; the vane question goes unasked. */
const Shot146: React.FC = () => {
  const f = useCurrentFrame();
  const q = at(146, "S204:what");
  return (
    <Navy>
      <Svg>
        <Box x={560} y={480} w={420} h={140} text="BOEING" color={INKC} size={54} p={ramp(f, 2, 10)} />
        <Arrow a={[790, 480]} b={[1110, 480]} p={ramp(f, 10, 24)} color={GRAY} w={7} />
        <text x={950} y={450} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} fill={GRAY} opacity={ramp(f, 16, 24)}>REVIEWS</text>
        <Box x={1340} y={480} w={420} h={140} text="BOEING" color={INKC} size={54} p={ramp(f, 14, 22)} />
        <g opacity={ramp(f, q - 6, q + 6) * 0.8}>
          <VaneIcon x={860} y={770} s={1} deg={30} color={GRAY} />
          <text x={1000} y={800} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={56} fill={GRAY} stroke={GRAY} strokeWidth={0} strokeDasharray="8 8">?</text>
        </g>
      </Svg>
      <TagAt a={4} text="THE REGULATOR RELIED ON BOEING" />
      <TagAt a={q} text="WHAT IF ONE VANE LIES?" y={180} color={GRAY} />
    </Navy>
  );
};

/** 147: summary strip: two planes; beat: 346; beat: the small vane with the hand outline. */
const Shot147: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(147, 0);
  const b2 = beatAt(147, 1);
  const panel = (x: number, o: number, children: React.ReactNode) => (
    <g opacity={o}>
      <rect x={x - 270} y={330} width={540} height={480} rx={18} fill="rgba(5,10,22,0.85)" stroke={INKC} strokeWidth={3} />
      {children}
    </g>
  );
  return (
    <Navy>
      <Svg>
        {panel(
          380,
          ramp(f, 2, 12),
          <>
            <PlaneTop x={290} y={560} s={1.4} rot={-90} color={INKC} />
            <PlaneTop x={470} y={560} s={1.4} rot={-90} color={INKC} />
            <text x={380} y={770} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34} fill={INKC} letterSpacing={2}>TWO NEW AIRPLANES</text>
          </>,
        )}
        {panel(
          960,
          ramp(f, b1, b1 + 10),
          <>
            <text x={960} y={610} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={150} fill={INKC}>346</text>
            <text x={960} y={770} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34} fill={INKC} letterSpacing={2}>PEOPLE</text>
          </>,
        )}
        {panel(
          1540,
          ramp(f, b2, b2 + 10),
          <>
            <HandOutline x={1540} y={560} s={1.1} />
            <VaneIcon x={1530} y={560} s={0.8} deg={20} color={colors.gold} glow={0.5 + 0.5 * Math.sin(f / 8)} />
            <text x={1540} y={770} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={colors.gold} letterSpacing={1}>ONE SENSOR</text>
          </>,
        )}
      </Svg>
      <TagAt a={b2} text="ONE SENSOR, NEVER DOUBLE-CHECKED" color={colors.gold} />
    </Navy>
  );
};

/** 148: like and subscribe, with clicks on the narration's words. */
const Shot148: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(148);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: interpolate(f, [d - 10, d], [1, 0], C) }}>
        <LikeSubscribe g={f} clicks={[at(148, "S208:like"), at(148, "S208:subscribe"), at(148, "S209:helps")]} title="WORTH YOUR TIME?" />
      </AbsoluteFill>
    </Navy>
  );
};

/** 149: end card: dawn over still water, an empty horizon; the names; then quiet end-screen space. */
const Shot149: React.FC = () => {
  const f = useCurrentFrame();
  const end = shotLen(149);
  const names = at(149, "S210");
  const memory = at(149, "S211");
  const thanks = at(149, "S212");
  const out = ramp(f, thanks + 90, thanks + 130);
  const cam = camAt({ position: [0, 14, 230], target: [0, 30, 0], fov: 36 }, { position: [0, 13, 222], target: [0, 30, 0], fov: 36 }, end, f);
  const horizon = toScreen(cam, [0, 0, -8000])[1];
  return (
    <AbsoluteFill style={{ opacity: interpolate(f, [0, 14, end - 70, end - 10], [0, 1, 1, 0], C) }}>
      <World mood="dawn" ground="sea" camera={cam} frame={f} />
      <div style={{ position: "absolute", left: 0, right: 0, top: horizon, bottom: 0, background: "linear-gradient(180deg, rgba(240,170,120,0.32) 0%, rgba(60,90,130,0.6) 28%, rgba(24,40,70,0.7) 100%)" }} />
      <div style={{ position: "absolute", left: 740, width: 440, top: horizon, height: 420, background: "radial-gradient(ellipse 50% 100% at 50% 0%, rgba(255,200,140,0.4) 0%, rgba(255,190,130,0.12) 45%, rgba(255,190,130,0) 100%)" }} />
      <AbsoluteFill style={{ background: "rgba(5,8,20,0.25)", opacity: out }} />
      <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 150, opacity: 1 - out }}>
        <div style={{ background: colors.parchment, padding: "26px 70px", textAlign: "center", boxShadow: "14px 16px 0 rgba(0,0,0,0.35)", opacity: ramp(f, names - 4, names + 10) }}>
          <div style={{ ...serif, fontSize: 64, color: colors.ink, letterSpacing: 2, whiteSpace: "nowrap" }}>LION AIR 610 · ETHIOPIAN 302</div>
        </div>
        <div style={{ ...serif, fontSize: 50, color: colors.white, letterSpacing: 3, marginTop: 50, textShadow: "0 4px 18px rgba(0,0,0,0.6)", opacity: ramp(f, memory - 2, memory + 14), whiteSpace: "nowrap" }}>IN MEMORY OF THE 346 PEOPLE ON BOARD</div>
        <div style={{ ...serif, fontSize: 48, color: colors.white, marginTop: 50, textShadow: "0 4px 18px rgba(0,0,0,0.6)", opacity: ramp(f, thanks, thanks + 12) }}>THANKS FOR WATCHING</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const CHH: Record<number, React.FC> = {
  125: Shot125,
  126: Shot126,
  127: Shot127,
  128: Shot128,
  129: Shot129,
  130: Shot130,
  131: Shot131,
  132: Shot132,
  133: Shot133,
  134: Shot134,
  135: Shot135,
  136: Shot136,
  137: Shot137,
  138: Shot138,
  139: Shot139,
  140: Shot140,
  141: Shot141,
  142: Shot142,
  143: Shot143,
  144: Shot144,
  145: Shot145,
  146: Shot146,
  147: Shot147,
  148: Shot148,
  149: Shot149,
};

