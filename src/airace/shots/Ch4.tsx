import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { CountUp, EvidenceCard, Stamp } from "../../aiteam/ui";
import { DataCenterSat } from "../../orbit/three/Space";
import { CloseUp } from "../../orbit/three/scenes";
import { colors, fonts, LAB } from "../theme";
import { RCAM, RegionShot } from "../three/Region";
import { TCAM, TrackShot } from "../three/Track";
import { beatAt, ramp, shotLen, Statement, TopTag } from "./common";
import { ChapterOpen } from "./kit";
import { Bg, BigQuote, CarIcon, Doc, Icon, LabPlate, Line1, Pop, SourceTag } from "./parts";

const useF = () => useCurrentFrame();

/** A robot arm at a workbench, doing one task. */
const Bench: React.FC<{ task: "code" | "lab" | "short"; from?: number }> = ({ task, from = 0 }) => {
  const f = useF();
  const p = ramp(f, from, from + 12);
  return (
    <div style={{ position: "absolute", left: 960, top: 420, translate: "-50% -50%", opacity: p, display: "flex", alignItems: "center", gap: 60 }}>
      <Icon kind="robot" size={300} color={LAB.C} style={{ rotate: `${Math.sin(f / 7) * 3}deg` }} />
      {task === "code" ? (
        <div style={{ width: 620, height: 360, background: "#0b1020", border: "5px solid #0c0f18", boxShadow: "12px 14px 0 rgba(0,0,0,0.4)", padding: 24, fontFamily: fonts.mono, fontSize: 28, color: "#7fe3a0", lineHeight: 1.5 }}>
          {["def train(model):", "  for step in plan:", "    loss = run(step)", "    if loss < best:", "      keep(step)"].slice(0, 1 + Math.floor(ramp(f, from, from + 50) * 5)).map((l) => (
            <div key={l} style={{ whiteSpace: "pre" }}>{l}</div>
          ))}
        </div>
      ) : task === "lab" ? (
        <div style={{ display: "flex", gap: 24 }}>
          {[0, 1, 2].map((k) => (
            <div key={k} style={{ width: 150, height: 300, background: "#0b1020", border: "5px solid #0c0f18", position: "relative" }}>
              <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: `${30 + 60 * ramp(f, from + k * 10, from + 30 + k * 10)}%`, background: [LAB.C, colors.gold, "#5fd4ff"][k], opacity: 0.85 }} />
            </div>
          ))}
        </div>
      ) : (
        <svg width={620} height={360} viewBox="0 0 310 180">
          <path d="M20 150 C 80 150, 100 30, 160 30 S 260 150, 290 150" fill="none" stroke="#7c879a" strokeWidth={6} strokeDasharray="10 8" />
          <path d={`M20 150 L ${20 + 270 * ramp(f, from + 10, from + 40)} 150`} stroke={LAB.C} strokeWidth={9} strokeLinecap="round" />
          <circle cx={20} cy={150} r={10} fill="#fff" stroke="#000" strokeWidth={3} />
          <circle cx={290} cy={150} r={10} fill={colors.gold} stroke="#000" strokeWidth={3} />
        </svg>
      )}
    </div>
  );
};

/** 59: Q3 · 2027; Lab C's newest model did much of the work on its own successor. */
const Shot59: React.FC = () => {
  const b = beatAt(59, 0);
  const f = useF();
  return (
    <ChapterOpen title="Q3 · 2027" sub="THE MACHINE BUILDS THE MACHINE" until={b}>
      <Bg>
        <div style={{ position: "absolute", top: 120, left: 0, right: 0, textAlign: "center" }}>
          <LabPlate lab="C" from={b} size={44} />
        </div>
        <Pop x={700} y={460} from={b + 4}>
          <Icon kind="chip" size={260} color={LAB.C} />
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: colors.frost, textAlign: "center" }}>MODEL</div>
        </Pop>
        <div style={{ position: "absolute", left: 960, top: 440, translate: "-50% -50%", fontFamily: fonts.mono, fontSize: 90, color: colors.gold, opacity: ramp(f, b + 20, b + 30) }}>→</div>
        <Pop x={1220} y={460} from={b + 30}>
          <Icon kind="chip" size={340} color="#9df0b8" />
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: colors.frost, textAlign: "center" }}>ITS SUCCESSOR</div>
        </Pop>
      </Bg>
    </ChapterOpen>
  );
};

/** 60: it wrote code; it ran experiments. */
const Shot60: React.FC = () => {
  const f = useF();
  const b = beatAt(60, 0);
  return (
    <Bg>
      {f < b ? <Bench task="code" from={0} /> : <Bench task="lab" from={b} />}
      <Line1 text={f < b ? "WROTE CODE" : "RAN EXPERIMENTS"} y={760 - 40} from={f < b ? 2 : b} color={LAB.C} size={50} />
    </Bg>
  );
};

/** 61: it found shortcuts the engineers hadn't thought of. */
const Shot61: React.FC = () => (
  <Bg>
    <Bench task="short" from={0} />
    <Line1 text="FOUND SHORTCUTS" y={720} from={4} color={LAB.C} size={50} />
  </Bg>
);

/** 62: that's real too: AlphaEvolve, May 2025: Gemini training cut by 1%. */
const Shot62: React.FC = () => {
  const f = useF();
  const b = beatAt(62, 0);
  return (
    <Bg>
      <div style={{ opacity: 1 - ramp(f, b - 4, b + 6) }}>
        <Statement text="That's real too." size={110} color={colors.gold} />
      </div>
      {f >= b - 4 ? (
        <AbsoluteFill style={{ opacity: ramp(f, b - 4, b + 6) }}>
          <EvidenceCard year="2025" title="Google DeepMind's AlphaEvolve" detail="FOUND A FASTER WAY TO RUN PART OF GEMINI'S MATH" from={b} y={290} w={1300} />
          <div style={{ position: "absolute", left: 960, top: 620, translate: "-50% -50%", display: "flex", alignItems: "center", gap: 40, opacity: ramp(f, b + 40, b + 52) }}>
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.frost, letterSpacing: 3 }}>WHOLE TRAINING RUN</div>
            <CountUp to={-1} a={b + 60} b={b + 110} suffix="%" style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 110, color: colors.ok }} />
          </div>
        </AbsoluteFill>
      ) : null}
    </Bg>
  );
};

/** 63: OpenAI said in September it had built an "AI research intern." */
const Shot63: React.FC = () => (
  <Bg>
    <Doc source="OPENAI · ANNOUNCEMENT" date="SEPT 2026" tag="words" from={2} y={400} w={1300}>
      <div style={{ display: "flex", alignItems: "center", gap: 40 }}>
        <Icon kind="robot" size={200} color="#cfd6e4" />
        <div>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 70 }}>"AI research intern"</div>
          <div style={{ fontFamily: fonts.mono, fontSize: 30, color: "#555", marginTop: 10 }}>MULTI-DAY RESEARCH TASKS · HUMAN SUPERVISION</div>
        </div>
      </div>
    </Doc>
  </Bg>
);

/** 64: the December risk report: progress speed ×2.17 since late 2025. */
const Shot64: React.FC = () => {
  const f = useF();
  const p = ramp(f, 30, 160);
  const W = 1300;
  const H = 360;
  const brk = 0.45;
  const y = (t: number) => (t < brk ? 0.3 * t : 0.3 * brk + 0.3 * 2.17 * (t - brk));
  const pts = Array.from({ length: 61 }, (_, k) => k / 60)
    .filter((t) => t <= p)
    .map((t) => `${t * W},${H - (y(t) / y(1)) * H}`)
    .join(" ");
  return (
    <Bg>
      <Doc source="AI COMPANY · RISK REPORT" date="DEC 2026" tag="words" from={2} y={170} w={1100}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 44 }}>Progress speed since late 2025: ×2.17</div>
      </Doc>
      <svg width={W} height={H} style={{ position: "absolute", left: 310, top: 330, overflow: "visible" }}>
        <line x1={0} y1={H} x2={W} y2={H} stroke={colors.frost} strokeWidth={4} />
        <line x1={brk * W} y1={0} x2={brk * W} y2={H} stroke={colors.frost} strokeWidth={3} strokeDasharray="10 10" opacity={ramp(f, 60, 80)} />
        <text x={brk * W + 14} y={30} fill={colors.frost} fontFamily="IBM Plex Mono" fontSize={28} opacity={ramp(f, 60, 80)}>
          LATE 2025
        </text>
        <polyline points={pts} fill="none" stroke={colors.gold} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" />
      </svg>
      <Line1 text="MOST LIKELY IN SUBSTANTIAL PART BECAUSE OF AI" y={760} from={170} color={colors.gold} size={34} />
    </Bg>
  );
};

/** 65: so Lab C's testing gets shorter. Not because anyone cut corners. */
const Shot65: React.FC = () => {
  const f = useF();
  const b = beatAt(65, 0);
  const w = interpolate(ramp(f, 6, 60), [0, 1], [1100, 380]);
  return (
    <Bg>
      <TopTag from={2} size={42} color={LAB.C}>
        LAB C · TESTING TIME
      </TopTag>
      <div style={{ position: "absolute", left: 410, top: 380, width: w, height: 90, background: LAB.C, border: "5px solid #0c0f18" }} />
      <div style={{ position: "absolute", left: 410, top: 380, width: 1100, height: 90, border: "4px dashed rgba(255,255,255,0.35)" }} />
      {f >= b ? <Line1 text="NOT BECAUSE ANYONE CUT CORNERS" y={640} from={b} color={colors.frost} size={44} /> : null}
    </Bg>
  );
};

/** 66: the next model is already training; the last one is already out of date. */
const Shot66: React.FC = () => {
  const f = useF();
  const p = ramp(f, 10, 120);
  return (
    <Bg>
      {[0, 1, 2].map((k) => {
        const x = 420 + k * 540 - p * 540;
        const label = ["OUT OF DATE", "IN TESTING", "ALREADY TRAINING"][k];
        const col = [colors.frost, colors.gold, LAB.C][k];
        return (
          <div key={k} style={{ position: "absolute", left: x + 540 * p * 0.0, top: 420, translate: "-50% -50%", textAlign: "center", opacity: interpolate(x, [-200, 200], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }}>
            <Icon kind="chip" size={220} color={col} style={{ filter: k === 0 ? "grayscale(1)" : undefined }} />
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: col, marginTop: 10, letterSpacing: 2 }}>{label}</div>
          </div>
        );
      })}
      <div style={{ position: "absolute", left: 1500 + 540 - p * 540, top: 420, translate: "-50% -50%", textAlign: "center", opacity: ramp(f, 60, 90) }}>
        <Icon kind="chip" size={220} color="#9df0b8" />
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: "#9df0b8", marginTop: 10, letterSpacing: 2 }}>NEXT</div>
      </div>
    </Bg>
  );
};

/** 67: the grid notices: NERC's highest alert, about data centers. */
const Shot67: React.FC = () => {
  const f = useF();
  const b = beatAt(67, 0);
  return (
    <AbsoluteFill>
      <RegionShot
        d={shotLen(67)}
        from={RCAM.wide}
        to={RCAM.wider}
        lineFlow={1}
        at={(g) => ({ campus: { A: { grow: 1.5 }, B: { grow: 1.5 }, C: { grow: 1.5 } }, fault: g >= b ? 0.25 + 0.25 * Math.sin(g / 4) : 0 })}
      />
      {f >= b ? <EvidenceCard year="2026" title="NERC Level 3 alert: data centers" detail="THE GRID OVERSEER'S HIGHEST ALERT LEVEL · MAY 4, 2026" from={b} y={260} w={1300} /> : null}
    </AbsoluteFill>
  );
};

/** 68: not a rule. An alert. */
const Shot68: React.FC = () => {
  const f = useF();
  const b = beatAt(68, 0);
  return (
    <Bg>
      <Pop x={620} y={420} from={2}>
        <div style={{ position: "relative" }}>
          <Icon kind="book" size={260} color="#8b2a2a" />
          <div style={{ position: "absolute", inset: -10, opacity: ramp(f, 10, 16) }}>
            <svg width={280} height={280} viewBox="0 0 100 100">
              <path d="M10 10 L90 90 M90 10 L10 90" stroke={colors.redBright} strokeWidth={9} strokeLinecap="round" />
            </svg>
          </div>
        </div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.frost, textAlign: "center" }}>NOT A RULE</div>
      </Pop>
      {f >= b ? (
        <Pop x={1300} y={420} from={b}>
          <div style={{ width: 260, height: 260, borderRadius: 130, background: f % 20 < 10 ? colors.gold : "#8a6a20", border: "8px solid #0c0f18", display: "grid", placeItems: "center", fontFamily: fonts.mono, fontWeight: 700, fontSize: 150, color: "#0c0f18" }}>!</div>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.gold, textAlign: "center", marginTop: 16 }}>AN ALERT</div>
        </Pop>
      ) : null}
    </Bg>
  );
};

/** 69: when the thing you're testing helped build the test bench, check the test bench. */
const Shot69: React.FC = () => {
  const f = useF();
  return (
    <Bg>
      <svg width={900} height={500} viewBox="0 0 300 166" style={{ position: "absolute", left: 510, top: 120 }}>
        <rect x={40} y={100} width={220} height={14} fill="#6b4a2c" stroke="#000" strokeWidth={3} />
        <rect x={60} y={114} width={12} height={46} fill="#6b4a2c" stroke="#000" strokeWidth={3} />
        <rect x={228} y={114} width={12} height={46} fill="#6b4a2c" stroke="#000" strokeWidth={3} />
        <text x={150} y={140} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={11} fill={colors.frost}>
          TEST BENCH
        </text>
        <g transform="translate(150 70)">
          <rect x={-26} y={-26} width={52} height={52} fill={LAB.C} stroke="#000" strokeWidth={3} />
          <rect x={-16} y={-16} width={32} height={32} fill="#0c0f18" />
        </g>
        <g transform={`translate(240 ${60 + Math.sin(f / 8) * 4}) rotate(-30)`} opacity={ramp(f, 30, 44)}>
          <rect x={-4} y={-30} width={8} height={40} fill="#9aa3ad" stroke="#000" strokeWidth={2} />
          <rect x={-12} y={-38} width={24} height={12} fill="#9aa3ad" stroke="#000" strokeWidth={2} />
        </g>
      </svg>
      <Line1 text="IT HELPED BUILD THE BENCH" y={700 - 60} from={30} color={colors.gold} size={46} />
      <Line1 text="CHECK THE BENCH." y={760 - 50} from={90} color={colors.white} size={46} />
    </Bg>
  );
};

/** 70: Q4 · 2027; the first AI cluster in orbit. */
const Shot70: React.FC = () => {
  const b = beatAt(70, 0);
  const f = useF();
  return (
    <ChapterOpen title="Q4 · 2027" sub="NO OFF SWITCH" until={b}>
      <AbsoluteFill>
        <CloseUp d={shotLen(70) - b + 10} from={[0.25, 0.32, 0.7]} to={[0.18, 0.28, 0.6]} look={[0, -0.06, -0.1]} fov={48}>
          {(A, ff) => <DataCenterSat position={A([0, 0, 0])} rotation={[0.1, 0.6 + ff * 0.003, 0.05]} scale={0.035} />}
        </CloseUp>
        <TopTag from={b + 6} size={44}>
          FIRST AI CLUSTER IN ORBIT
        </TopTag>
        <div style={{ position: "absolute", left: 0, right: 0, top: 230, textAlign: "center", opacity: ramp(f, b + 30, b + 40) }}>
          <SourceTag kind="planned" text="PROTOTYPES FLYING · FULL SCALE PLANNED" />
        </div>
      </AbsoluteFill>
    </ChapterOpen>
  );
};

/** 71: sunlight is free up there; nobody complains about the noise. */
const Shot71: React.FC = () => (
  <AbsoluteFill>
    <CloseUp d={shotLen(71)} from={[-0.22, 0.3, 0.66]} to={[-0.12, 0.26, 0.56]} look={[0, -0.06, -0.1]} fov={48}>
      {(A, ff) => <DataCenterSat position={A([0, 0, 0])} rotation={[0.1, 0.9 + ff * 0.003, 0.05]} scale={0.035} />}
    </CloseUp>
    <TopTag from={6} size={42} color={colors.gold}>
      FREE SUNLIGHT · NO NEIGHBORS
    </TopTag>
  </AbsoluteFill>
);

/** 72: still under the laws of the country that launched it (Outer Space Treaty, Art. VIII). */
const Shot72: React.FC = () => (
  <Bg>
    <Doc source="OUTER SPACE TREATY · ARTICLE VIII" date="1967" tag="happened" from={2} y={400} w={1300}>
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 56, lineHeight: 1.2 }}>The country that launches an object keeps jurisdiction and control over it.</div>
    </Doc>
  </Bg>
);

/** 73: you can't drive out and inspect it; you can't pull its plug. */
const Shot73: React.FC = () => {
  const f = useF();
  const b = beatAt(73, 0);
  return (
    <AbsoluteFill>
      <CloseUp d={shotLen(73)} from={[0.2, 0.34, 0.75]} to={[0.3, 0.5, 1.2]} look={[0, -0.06, -0.1]} fov={48}>
        {(A, ff) => <DataCenterSat position={A([0, 0, 0])} rotation={[0.1, 1.1 + ff * 0.003, 0.05]} scale={0.035} />}
      </CloseUp>
      <Pop x={560} y={760 - 60} from={6}>
        <div style={{ display: "flex", alignItems: "center", gap: 18, background: "rgba(8,12,26,0.8)", padding: "12px 24px", border: "3px solid rgba(255,255,255,0.3)" }}>
          <Icon kind="clipboard" size={80} color="#f4f1e8" />
          <span style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, color: colors.white }}>NO INSPECTION VISIT</span>
        </div>
      </Pop>
      {f >= b ? (
        <Pop x={1360} y={760 - 60} from={b}>
          <div style={{ display: "flex", alignItems: "center", gap: 18, background: "rgba(8,12,26,0.8)", padding: "12px 24px", border: "3px solid rgba(255,255,255,0.3)" }}>
            <Icon kind="plug" size={80} color="#f4f1e8" />
            <span style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, color: colors.white }}>NO PLUG TO PULL</span>
          </div>
        </Pop>
      ) : null}
    </AbsoluteFill>
  );
};

/** 74: every lab has to match every other lab's compute: the cars accelerate together. */
const Shot74: React.FC = () => (
  <TrackShot
    d={shotLen(74)}
    from={TCAM.rearHigh}
    to={TCAM.rear}
    speed={30}
    cars={(f) => {
      const k = Math.sin(f / 12) * 0.4;
      return { A: { x: k }, B: { x: -k }, C: { x: k * 0.5 } };
    }}
    cables={{ draw: 1, lit: 1 }}
    overlay={() => (
      <TopTag from={6} size={46}>
        MATCH EVERY LAB'S COMPUTE
      </TopTag>
    )}
  />
);

/** 75: not matching it means falling behind: one car drops back, then surges. */
const Shot75: React.FC = () => (
  <TrackShot
    d={shotLen(75)}
    from={TCAM.rearHigh}
    to={{ ...TCAM.rearHigh, position: [-22, 9, -12] }}
    speed={34}
    cars={(f) => ({ A: { x: 0 }, B: { x: -3 * ramp(f, 0, 30) + 3 * ramp(f, 40, 70) }, C: { x: 0 } })}
    cables={{ draw: 1, lit: 1 }}
  />
);

/** 76: falling behind means handing the future to someone less careful. */
const Shot76: React.FC = () => {
  const f = useF();
  const p = ramp(f, 20, 120);
  return (
    <Bg>
      <div style={{ position: "absolute", left: 640 - 120 * p, top: 360, translate: "-50% -50%" }}>
        <CarIcon lab="B" size={260} />
      </div>
      <div style={{ position: "absolute", left: 900 + 600 * p, top: 360, translate: "-50% -50%" }}>
        <CarIcon color="#9aa3ad" size={260} />
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: colors.frost, textAlign: "center" }}>SOMEONE LESS CAREFUL</div>
      </div>
      <Line1 text="EVERY LAB BELIEVES THIS" y={650} from={60} color={colors.gold} size={46} />
    </Bg>
  );
};

/** 77: the fear isn't new: OpenAI's 2018 charter. */
const Shot77: React.FC = () => {
  const f = useF();
  const b = beatAt(77, 0);
  return (
    <Bg>
      <div style={{ opacity: 1 - ramp(f, b - 4, b + 6) }}>
        <Statement text="That fear isn't new." size={110} color={colors.frost} />
      </div>
      {f >= b - 4 ? (
        <AbsoluteFill style={{ opacity: ramp(f, b - 4, b + 6) }}>
          <BigQuote
            text={"“We are concerned about late-stage AGI development becoming a competitive race without time for adequate safety precautions.”"}
            a={b + 40}
            b={b + 260}
            hi={["competitive", "race"]}
            source="OPENAI CHARTER · 2018"
            tag="words"
            size={60}
            y={380}
          />
        </AbsoluteFill>
      ) : null}
    </Bg>
  );
};

/** 78: another lab built its whole strategy on a "race to the top." */
const Shot78: React.FC = () => (
  <Bg>
    <BigQuote text={"“race to the top”"} a={30} b={60} source="ANTHROPIC · STATED STRATEGY" tag="words" size={110} y={380} />
  </Bg>
);

/** 79: everyone in this race is running to keep the race safe. */
const Shot79: React.FC = () => (
  <TrackShot
    d={shotLen(79)}
    from={TCAM.front}
    to={{ ...TCAM.front, fov: 52 }}
    speed={44}
    cars={(f) => ({ A: { x: Math.sin(f / 9) * 0.3 }, B: { x: Math.sin(f / 11) * 0.3 }, C: { x: Math.sin(f / 7) * 0.3 } })}
    cables={{ draw: 1, lit: 1 }}
    overlay={() => (
      <TopTag from={10} size={44} color={colors.gold}>
        RUNNING TO KEEP THE RACE SAFE
      </TopTag>
    )}
  />
);

/** 80 (music only): the cars race into dusk. */
const Shot80: React.FC = () => (
  <TrackShot d={shotLen(80)} from={TCAM.top} to={{ ...TCAM.top, position: [-30, 30, -14] }} speed={50} cars={() => ({ A: {}, B: {}, C: {} })} cables={{ draw: 1, lit: 1 }} mood="dusk" />
);

export const CH4: Record<number, React.FC> = {
  59: Shot59, 60: Shot60, 61: Shot61, 62: Shot62, 63: Shot63, 64: Shot64, 65: Shot65, 66: Shot66, 67: Shot67, 68: Shot68, 69: Shot69,
  70: Shot70, 71: Shot71, 72: Shot72, 73: Shot73, 74: Shot74, 75: Shot75, 76: Shot76, 77: Shot77, 78: Shot78, 79: Shot79, 80: Shot80,
};
export const _stamp = Stamp;
