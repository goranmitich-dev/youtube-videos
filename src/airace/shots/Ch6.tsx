import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { CheckRow, EvidenceCard, Stamp } from "../../aiteam/ui";
import { DataCenterSat } from "../../orbit/three/Space";
import { CloseUp } from "../../orbit/three/scenes";
import { cueFrame, shotByNumber } from "../data";
import { colors, fonts, LAB, LABS } from "../theme";
import { CAMPUS, RCAM, RegionShot, toScreen } from "../three/Region";
import { TCAM, TrackShot } from "../three/Track";
import { beatAt, ramp, shotLen, Statement, TopTag } from "./common";
import { ChapterOpen } from "./kit";
import { Bg, BigQuote, CarIcon, Doc, Gauge, Icon, LabPlate, Line1, Pop, Quote, SourceTag } from "./parts";

const useF = () => useCurrentFrame();

/** Post-mortem point: a big numeral, then its finding. */
const Point: React.FC<{ n: number; title: string; at: number; children?: React.ReactNode }> = ({ n, title, at, children }) => {
  const f = useF();
  const t = ramp(f, at - 4, at + 10);
  return (
    <Bg>
      <div style={{ position: "absolute", left: interpolate(t, [0, 1], [960, 250]), top: interpolate(t, [0, 1], [440, 190]), translate: "-50% -50%", fontFamily: fonts.serif, fontWeight: 700, fontSize: interpolate(t, [0, 1], [300, 140]), color: colors.gold, opacity: ramp(f, 0, 8) }}>{n}</div>
      {f >= at - 4 ? (
        <div style={{ position: "absolute", left: 360, top: 190, translate: "0 -50%", fontFamily: fonts.mono, fontWeight: 600, fontSize: 56, letterSpacing: 3, color: colors.white, opacity: t }}>{title}</div>
      ) : null}
      {f >= at ? children : null}
    </Bg>
  );
};

/** 104: THE POST-MORTEM title card. */
const Shot104: React.FC = () => <ChapterOpen title="THE POST-MORTEM" sub="WHAT WENT WRONG" until={shotLen(104) + 30} />;

/** 105: one: every brake was voluntary; each lab wrote and could rewrite its own rules. */
const Shot105: React.FC = () => {
  const f = useF();
  const [b1, b2] = [beatAt(105, 0), beatAt(105, 1)];
  return (
    <Point n={1} title="EVERY BRAKE WAS VOLUNTARY" at={b1}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 480, display: "flex", justifyContent: "center", gap: 90 }}>
        {LABS.map((l, i) => (
          <div key={l} style={{ textAlign: "center", opacity: ramp(f, b2 + i * 8, b2 + i * 8 + 8) }}>
            <div style={{ position: "relative", width: 260, height: 300, background: "#f4f1e8", border: "5px solid #0c0f18", boxShadow: "10px 12px 0 rgba(0,0,0,0.4)", padding: 20 }}>
              <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 24, color: LAB[l] }}>LAB {l} RULES</div>
              {[0, 1, 2].map((k) => (
                <div key={k} style={{ height: 10, marginTop: 22, background: "#c6c0b0", width: `${85 - k * 15}%`, textDecoration: "line-through" }} />
              ))}
              <div style={{ position: "absolute", left: 20, bottom: 30, fontFamily: "'Caveat', cursive", fontWeight: 700, fontSize: 44, color: "#1f3a8a", rotate: "-6deg", opacity: ramp(f, b2 + 30 + i * 8, b2 + 40 + i * 8) }}>v2 → v3</div>
            </div>
          </div>
        ))}
      </div>
    </Point>
  );
};

/** 106: two: the rival clause. */
const Shot106: React.FC = () => {
  const b = beatAt(106, 0);
  return (
    <Point n={2} title="THE RIVAL CLAUSE" at={b}>
      <Doc source="ANY LAB · SAFETY POLICY" date="§ RIVALS" from={b} y={560} w={1200}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 44 }}>If a rival ships first, we may adjust our requirements.</div>
      </Doc>
    </Point>
  );
};

/** 107: once one lab's brakes depend on another's, the slowest brake sets everyone's speed. */
const Shot107: React.FC = () => (
  <TrackShot
    d={shotLen(107)}
    from={TCAM.rearHigh}
    to={{ ...TCAM.rearHigh, position: [-20, 10, -14] }}
    speed={30}
    cars={(f) => ({ A: { brake: 1, x: -0.6 * ramp(f, 20, 60) }, B: { brake: 0, x: 0.8 * ramp(f, 20, 60) }, C: { brake: 1, x: -0.4 * ramp(f, 20, 60) } })}
    cables={{ draw: 1, lit: 1 }}
    overlay={() => (
      <TopTag from={8} size={44} color={colors.gold}>
        THE SLOWEST BRAKE SETS EVERYONE'S SPEED
      </TopTag>
    )}
  />
);

/** 108: or, as one lab put it, the weakest set the pace. */
const Shot108: React.FC = () => (
  <Bg>
    <BigQuote text={"“the developers with the weakest protections would set the pace.”"} a={40} b={130} hi={["weakest", "protections"]} source="ANTHROPIC · RSP v3.0 · 2026" tag="words" size={60} y={400} />
  </Bg>
);

/** 109: three: nobody owned the sum. */
const Shot109: React.FC = () => {
  const f = useF();
  const b = beatAt(109, 0);
  return (
    <Point n={3} title="NOBODY OWNED THE SUM" at={b}>
      <div style={{ position: "absolute", left: 960, top: 560, translate: "-50% -50%", display: "flex", alignItems: "center", gap: 30, fontFamily: fonts.mono, fontWeight: 600, fontSize: 80, color: colors.white }}>
        {LABS.map((l, i) => (
          <React.Fragment key={l}>
            <span style={{ color: LAB[l], opacity: ramp(f, b + i * 6, b + i * 6 + 6) }}>{l}</span>
            <span style={{ opacity: ramp(f, b + i * 6 + 3, b + i * 6 + 9) }}>{i < 2 ? "+" : "="}</span>
          </React.Fragment>
        ))}
        <span style={{ color: colors.redBright, opacity: ramp(f, b + 26, b + 34), border: `5px dashed ${colors.redBright}`, padding: "0 24px" }}>?</span>
      </div>
    </Point>
  );
};

/** 110: each lab managed its own risk; each data center protected itself. */
const Shot110: React.FC = () => {
  const f = useF();
  const b = beatAt(110, 0);
  return (
    <Bg>
      {LABS.map((l, i) => (
        <div key={l} style={{ position: "absolute", left: 480 + i * 480, top: 420, translate: "-50% -50%", textAlign: "center" }}>
          <Pop x={0} y={-60} from={4 + i * 6}>
            <Icon kind="shield" size={180} color={LAB[l]} />
          </Pop>
          <div style={{ position: "absolute", left: 0, top: 120, translate: "-50% 0", opacity: ramp(f, b + i * 8, b + i * 8 + 8) }}>
            <Icon kind="dc" size={170} />
          </div>
        </div>
      ))}
      <Line1 text="EACH ONE: ITS OWN RISK" y={150} from={4} color={colors.white} size={44} out={b} />
      {f >= b ? <Line1 text="EACH DATA CENTER: ITSELF" y={150} from={b} color={colors.white} size={44} /> : null}
    </Bg>
  );
};

/** 111: nobody was in charge of all of them at once. */
const Shot111: React.FC = () => {
  const f = useF();
  return (
    <Bg>
      <div style={{ position: "absolute", left: 960, top: 400, translate: "-50% -50%", width: 1300, height: 380, border: "6px dashed rgba(255,255,255,0.35)" }}>
        {LABS.map((l, i) => (
          <div key={l} style={{ position: "absolute", left: 220 + i * 430, top: 190, translate: "-50% -50%" }}>
            <CarIcon lab={l} size={240} />
          </div>
        ))}
        <div style={{ position: "absolute", left: "50%", top: -40, translate: "-50% 0", background: colors.navy, padding: "0 20px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.frost, opacity: ramp(f, 10, 20) }}>IN CHARGE OF ALL: (NOBODY)</div>
      </div>
    </Bg>
  );
};

/** 112: four: the rule-writers couldn't keep up. */
const Shot112: React.FC = () => {
  const f = useF();
  const b = beatAt(112, 0);
  return (
    <Point n={4} title="THE RULE-WRITERS COULDN'T KEEP UP" at={b}>
      <div style={{ position: "absolute", left: 260 + 300 * ramp(f, b, b + 80), top: 560, translate: "-50% -50%" }}>
        <Icon kind="book" size={180} color="#8b2a2a" />
      </div>
      <div style={{ position: "absolute", left: 600 + 1000 * ramp(f, b, b + 80), top: 560, translate: "-50% -50%" }}>
        <Icon kind="chip" size={180} color="#5fd4ff" />
      </div>
    </Point>
  );
};

/** 113: and they had closed the office that would have helped them. */
const Shot113: React.FC = () => {
  const f = useF();
  return (
    <Bg>
      <div style={{ position: "absolute", left: 960, top: 400, translate: "-50% -50%", textAlign: "center", filter: "grayscale(1)", opacity: 0.6 }}>
        <Icon kind="office" size={360} color="#cfc4a8" />
      </div>
      <Stamp text="CLOSED 1995" at={8} y={400} size={90} rot={-9} />
      <Line1 text="OFFICE OF TECHNOLOGY ASSESSMENT" y={700} from={14} color={colors.frost} size={36} />
      {f < 0 ? null : null}
    </Bg>
  );
};

/** 114: five: the machines were building the machines, faster than anyone could check. */
const Shot114: React.FC = () => {
  const f = useF();
  const b = beatAt(114, 0);
  return (
    <Point n={5} title="THE MACHINES BUILT THE MACHINES" at={b}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 560, display: "flex", justifyContent: "center", gap: 40 }}>
        {[0, 1, 2, 3, 4].map((k) => (
          <div key={k} style={{ opacity: ramp(f, b + k * 12, b + k * 12 + 8), scale: String(0.7 + k * 0.12) }}>
            <Icon kind="chip" size={150} color={k < 4 ? LAB.C : "#9df0b8"} />
          </div>
        ))}
      </div>
      <div style={{ position: "absolute", left: 1640, top: 760, translate: "-50% -50%", opacity: ramp(f, b + 70, b + 80) }}>
        <Icon kind="clipboard" size={110} color="#f4f1e8" />
        <div style={{ fontFamily: fonts.mono, fontSize: 24, color: colors.frost, textAlign: "center" }}>CHECKS: BEHIND</div>
      </div>
    </Point>
  );
};

/** 115: that's the no-brakes syndrome. No villain. */
const Shot115: React.FC = () => {
  const f = useF();
  const b = beatAt(115, 0);
  return (
    <Bg tint="#0a0f22">
      <div style={{ position: "absolute", left: 0, right: 0, top: 330, translate: "0 -50%", textAlign: "center" }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 104, color: colors.white, opacity: ramp(f, 2, 14) }}>The no-brakes syndrome</div>
      </div>
      {f >= b ? (
        <Pop x={960} y={560} from={b}>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 60, color: colors.gold, letterSpacing: 6 }}>NO VILLAIN</div>
        </Pop>
      ) : null}
    </Bg>
  );
};

/** 116: just a lot of reasonable decisions, made one at a time. */
const Shot116: React.FC = () => {
  const f = useF();
  const items = ["SHIP WITH MONITORING", "USE THE RIVAL CLAUSE", "SHORTER TESTS", "BACKUP ON A DIP", "PLANTS PROTECT THEMSELVES"];
  return (
    <Bg>
      {items.map((t, i) => (
        <CheckRow key={t} text={t} from={4 + i * 12} tick={10 + i * 12} y={200 + i * 100} x={520} size={44} />
      ))}
      <div style={{ position: "absolute", left: 1500, top: 420, translate: "-50% -50%", opacity: ramp(f, 80, 92), fontFamily: fonts.mono, fontWeight: 600, fontSize: 46, color: colors.redBright, textAlign: "center", lineHeight: 1.3 }}>
        = BLACKOUT
      </div>
    </Bg>
  );
};

/** 117: here's the good news: every fix already exists somewhere; just not everywhere. */
const Shot117: React.FC = () => {
  const f = useF();
  const [b1, b2] = [beatAt(117, 0), beatAt(117, 1)];
  const dots: [number, number, boolean][] = [
    [520, 380, true],
    [760, 520, false],
    [980, 330, true],
    [1180, 600, false],
    [1400, 420, true],
    [640, 660, false],
    [1300, 260, false],
  ];
  return (
    <ChapterOpen title="THE FIXES" sub="HERE'S THE GOOD NEWS" until={b1}>
      <Bg>
        {dots.map(([x, y, on], i) => (
          <div key={i} style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", width: 90, height: 90, borderRadius: 45, border: `6px solid ${on || f < b2 ? colors.ok : "rgba(255,255,255,0.3)"}`, background: on || f < b2 ? "rgba(60,207,110,0.35)" : "transparent", opacity: ramp(f, b1 + i * 4, b1 + i * 4 + 8) }}>
            {on || f < b2 ? <div style={{ textAlign: "center", fontSize: 50, lineHeight: "78px", color: colors.ok }}>✓</div> : null}
          </div>
        ))}
        <Line1 text="EVERY FIX EXISTS SOMEWHERE" y={150} from={b1} color={colors.ok} size={46} out={b2} />
        {f >= b2 ? <Line1 text="JUST NOT EVERYWHERE" y={150} from={b2} color={colors.gold} size={46} /> : null}
      </Bg>
    </ChapterOpen>
  );
};

/** 118: one safety bar for every lab above a certain size. */
const Shot118: React.FC = () => {
  const f = useF();
  const bar = ramp(f, 10, 30);
  return (
    <Bg>
      <div style={{ position: "absolute", left: 260, right: 260, top: 330, height: 14, background: colors.ok, scale: `${bar} 1`, transformOrigin: "left" }} />
      <div style={{ position: "absolute", left: 260, top: 280, fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: colors.ok, opacity: bar }}>THE SAME BAR FOR ALL</div>
      {LABS.map((l, i) => (
        <div key={l} style={{ position: "absolute", left: 620 + i * 340, top: 470, translate: "-50% -50%", opacity: ramp(f, 30 + i * 8, 38 + i * 8) }}>
          <CarIcon lab={l} size={240} />
        </div>
      ))}
      <Line1 text="EVERY LAB ABOVE A CERTAIN SIZE" y={700} from={50} color={colors.white} size={40} />
    </Bg>
  );
};

/** 119: Europe draws the line by training compute; California too. */
const Shot119: React.FC = () => {
  const b = beatAt(119, 0);
  return (
    <Bg>
      <EvidenceCard year="EU" title={<>AI Act: models above 10<sup style={{ fontSize: "0.55em", verticalAlign: "0.75em", lineHeight: 0 }}>25</sup> FLOP</>} detail="EXTRA DUTIES: TESTING, INCIDENT REPORTS" from={4} y={300} w={1300} />
      <EvidenceCard year="CA" title={<>SB 53 (2025): above 10<sup style={{ fontSize: "0.55em", verticalAlign: "0.75em", lineHeight: 0 }}>26</sup> operations</>} detail="SAFETY FRAMEWORKS, INCIDENT REPORTS, WHISTLEBLOWERS" from={b} y={580} w={1300} />
    </Bg>
  );
};

/** 120: same bar for everyone: the cables come off; no rival clause to invoke. */
const Shot120: React.FC = () => (
  <TrackShot
    d={shotLen(120)}
    from={TCAM.rearHigh}
    to={{ ...TCAM.rearHigh, position: [-22, 10, -12] }}
    speed={14}
    cars={() => ({ A: { brake: 0.4 }, B: { brake: 0.4 }, C: { brake: 0.4 } })}
    cablesAt={(f) => ({ draw: 1, lit: 1 - ramp(f, 30, 50), cut: ramp(f, 30, 60) })}
    overlay={() => (
      <TopTag from={40} size={44} color={colors.ok}>
        NO RIVAL CLAUSE TO INVOKE
      </TopTag>
    )}
  />
);

/** 121: independent testing before release; not grading its own homework. */
const Shot121: React.FC = () => {
  const f = useF();
  const b = beatAt(121, 0);
  return (
    <Bg>
      <Line1 text="INDEPENDENT TESTING · BEFORE RELEASE" y={160} from={2} color={colors.ok} size={44} />
      <Pop x={620} y={470} from={6}>
        <Icon kind="chip" size={240} color={LAB.C} />
      </Pop>
      <Pop x={1250} y={470} from={14}>
        <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
          <Icon kind="clipboard" size={240} color="#f4f1e8" />
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: colors.frost, lineHeight: 1.4 }}>
            OUTSIDE
            <br />
            TESTERS
          </div>
        </div>
      </Pop>
      {f >= b ? (
        <Doc source="HOMEWORK" date="SELF-GRADED" from={b} x={960} y={760 - 40} w={560} rot={-3}>
          <div style={{ position: "relative", fontFamily: "'Caveat', cursive", fontWeight: 700, fontSize: 60, color: colors.redBright }}>
            A+
            <div style={{ position: "absolute", left: -20, right: 260, top: "50%", height: 8, background: colors.ink, scale: `${ramp(f, b + 10, b + 20)} 1`, transformOrigin: "left" }} />
          </div>
        </Doc>
      ) : null}
    </Bg>
  );
};

/** 122: mandatory incident reporting; protection for employees who speak up. */
const Shot122: React.FC = () => (
  <Bg>
    <Pop x={600} y={420} from={4}>
      <div style={{ textAlign: "center" }}>
        <Icon kind="news" size={240} color="#f4f1e8" />
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: colors.white, marginTop: 10 }}>INCIDENT REPORTS: REQUIRED</div>
      </div>
    </Pop>
    <Pop x={1320} y={420} from={60}>
      <div style={{ textAlign: "center" }}>
        <Icon kind="whistle" size={240} color={colors.gold} />
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: colors.white, marginTop: 10 }}>WHISTLEBLOWERS: PROTECTED</div>
      </div>
    </Pop>
  </Bg>
);

/** 123: data centers that ride through a fault; Texas now requires it. */
const Shot123: React.FC = () => {
  const f = useF();
  const b = beatAt(123, 0);
  const W = 1300;
  const H = 220;
  const p = ramp(f, 4, 70);
  const v = (t: number) => (t > 0.4 && t < 0.46 ? 0.5 : 0.85);
  const pts = Array.from({ length: 201 }, (_, k) => k / 200)
    .filter((t) => t <= p)
    .map((t) => `${t * W},${H - v(t) * H}`)
    .join(" ");
  return (
    <Bg>
      <Line1 text="RIDE THROUGH A FAULT · STAY ON THE GRID" y={140} from={2} color={colors.ok} size={42} />
      <svg width={W} height={H} style={{ position: "absolute", left: 310, top: 220, overflow: "visible" }}>
        <polyline points={pts} fill="none" stroke="#5fd4ff" strokeWidth={8} />
        <line x1={0} y1={H + 60} x2={W * p} y2={H + 60} stroke={colors.ok} strokeWidth={12} />
        <text x={0} y={H + 110} fill={colors.ok} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30}>
          DATA CENTER: STILL CONNECTED
        </text>
      </svg>
      {f >= b ? <EvidenceCard year="2026" title="Texas: ride-through rule for big computing loads" detail="ERCOT NPRR 1308 · APPROVED JULY 9, 2026" from={b} y={720} w={1300} /> : null}
    </Bg>
  );
};

/** 124: bring your own power; pay for your own water. */
const Shot124: React.FC = () => (
  <Bg>
    <Pop x={620} y={420} from={4}>
      <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
        <Icon kind="dc" size={200} />
        <Icon kind="plant" size={200} />
      </div>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, color: colors.white, textAlign: "center", marginTop: 10 }}>BRING YOUR OWN POWER</div>
    </Pop>
    <Pop x={1340} y={420} from={50}>
      <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
        <Icon kind="tap" size={200} color="#c9ced8" />
        <Icon kind="meter" size={180} color="#cfe2ff" />
      </div>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, color: colors.white, textAlign: "center", marginTop: 10 }}>PAY FOR YOUR WATER</div>
    </Pop>
  </Bg>
);

/** 125: clear rules for who inspects computers in orbit. */
const Shot125: React.FC = () => (
  <AbsoluteFill>
    <CloseUp d={shotLen(125)} from={[0.3, 0.3, 0.7]} to={[-0.1, 0.32, 0.66]} look={[0, -0.06, -0.1]} fov={48}>
      {(A, ff) => <DataCenterSat position={A([0, 0, 0])} rotation={[0.1, 0.6 + ff * 0.003, 0.05]} scale={0.035} />}
    </CloseUp>
    <TopTag from={6} size={44} color={colors.ok}>
      WHO INSPECTS COMPUTERS IN ORBIT: CLEAR RULES
    </TopTag>
  </AbsoluteFill>
);

/** 126: lawmakers with their own experts again; full time. (Text cards only.) */
const Shot126: React.FC = () => {
  const f = useF();
  const b = beatAt(126, 0);
  return (
    <Bg>
      <Pop x={960} y={400} from={4}>
        <Icon kind="office" size={340} color="#cfc4a8" />
      </Pop>
      <div style={{ position: "absolute", left: 0, right: 0, top: 590, display: "flex", justifyContent: "center", gap: 22 }}>
        {[0, 1, 2, 3, 4, 5].map((k) => (
          <svg key={k} width={70} height={100} viewBox="0 0 40 60" style={{ opacity: ramp(f, 20 + k * 6, 28 + k * 6) }}>
            <circle cx={20} cy={12} r={9} fill="#c9a27a" stroke="#000" strokeWidth={2} />
            <rect x={8} y={22} width={24} height={34} rx={5} fill="#f4f4f4" stroke="#000" strokeWidth={2} />
          </svg>
        ))}
      </div>
      <Line1 text="LAWMAKERS' OWN EXPERTS, AGAIN" y={150} from={6} color={colors.ok} size={46} />
      {f >= b ? <Line1 text="FULL TIME" y={760} from={b} color={colors.gold} size={50} /> : null}
    </Bg>
  );
};

/** 127: none of it is exotic; most of it is paperwork. */
const Shot127: React.FC = () => {
  const f = useF();
  const b = beatAt(127, 0);
  return (
    <Bg>
      <Line1 text="NOT EXOTIC" y={200} from={2} color={colors.white} size={60} />
      {f >= b ? (
        <div style={{ position: "absolute", left: 960, top: 520, translate: "-50% -50%" }}>
          {[0, 1, 2, 3, 4].map((k) => (
            <div key={k} style={{ position: "absolute", left: -260 + k * 6, top: -k * 24, width: 520, height: 70, background: "#f4f1e8", border: "4px solid #0c0f18", opacity: ramp(f, b + k * 4, b + k * 4 + 6) }} />
          ))}
          <div style={{ position: "absolute", left: 0, top: 120, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 50, color: colors.gold, whiteSpace: "nowrap", opacity: ramp(f, b + 20, b + 28) }}>MOSTLY PAPERWORK</div>
        </div>
      ) : null}
    </Bg>
  );
};

/** 128: that's how you know it's the right kind of fix. */
const Shot128: React.FC = () => (
  <Bg>
    <Statement text="The right kind of fix." size={110} color={colors.ok} from={2} />
  </Bg>
);

/** 129: REPLAY: same labs, same race, same heat wave. */
const Shot129: React.FC = () => {
  const f = useF();
  const bs = [0, 1, 2].map((i) => beatAt(129, i));
  return (
    <ChapterOpen title="THE REPLAY" sub="SAME LABS · SAME RACE · SAME HEAT" until={bs[0]}>
      <AbsoluteFill>
        <TrackShot d={shotLen(129) - bs[0] + 10} from={TCAM.rear} to={TCAM.rearHigh} speed={20} cars={() => ({ A: {}, B: {}, C: {} })} cables={{ draw: 0 }} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 170, display: "flex", justifyContent: "center", gap: 40 }}>
          {["SAME LABS", "SAME RACE", "SAME HEAT WAVE"].map((t, i) => (
            <span key={t} style={{ opacity: ramp(f, bs[i], bs[i] + 6), fontFamily: fonts.mono, fontWeight: 600, fontSize: 42, color: colors.white, background: "rgba(5,8,18,0.75)", padding: "6px 18px" }}>
              {t}
            </span>
          ))}
        </div>
      </AbsoluteFill>
    </ChapterOpen>
  );
};

/** 130: Lab B opens its policy: no rival clause; the same bar for all. */
const Shot130: React.FC = () => {
  const f = useF();
  const b = beatAt(130, 0);
  return (
    <Bg>
      <div style={{ position: "absolute", top: 120, left: 0, right: 0, textAlign: "center" }}>
        <LabPlate lab="B" from={2} size={44} />
      </div>
      <Doc source="LAB B · SAFETY POLICY" date="§ 4" from={4} y={460} w={1300}>
        {[0, 1].map((k) => (
          <div key={k} style={{ height: 14, background: "#c6c0b0", marginTop: 18, width: `${88 - k * 10}%` }} />
        ))}
        <div style={{ marginTop: 22, padding: "10px 14px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: "#888", border: "3px dashed #aaa", textAlign: "center" }}>(NO RIVAL CLAUSE)</div>
        <div style={{ marginTop: 18, fontFamily: fonts.serif, fontWeight: 700, fontSize: 42, opacity: ramp(f, b, b + 10) }}>Every lab meets the same bar.</div>
      </Doc>
    </Bg>
  );
};

/** 131: Lab C's model waits ten more weeks in independent testing. */
const Shot131: React.FC = () => {
  const f = useF();
  const p = ramp(f, 10, 90);
  return (
    <Bg>
      <div style={{ position: "absolute", top: 200, left: 0, right: 0, textAlign: "center" }}>
        <LabPlate lab="C" from={2} size={44} text="LAB C · INDEPENDENT TESTING" />
      </div>
      <div style={{ position: "absolute", left: 260, right: 260, top: 400, display: "flex", gap: 10 }}>
        {Array.from({ length: 10 }, (_, k) => (
          <div key={k} style={{ flex: 1, height: 120, background: k / 10 < p ? LAB.C : "#1d2740", border: "4px solid #0c0f18", display: "grid", placeItems: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: "#0c0f18" }}>
            W{k + 1}
          </div>
        ))}
      </div>
      <Line1 text="+10 WEEKS" y={650} from={20} color={colors.gold} size={64} />
    </Bg>
  );
};

/** The replay region state: everyone stays connected. */
const CALM = { A: { grow: 1.5 }, B: { grow: 1.5 }, C: { grow: 1.5 } };

/** 132: August, 4:42: the line faults. */
const Shot132: React.FC = () => {
  const b = beatAt(132, 0);
  return (
    <AbsoluteFill>
      <RegionShot d={shotLen(132)} from={RCAM.fault} to={{ ...RCAM.fault, position: [-46, 22, 54] }} lineFlow={1} units={1} at={(g) => ({ campus: CALM, fault: g >= b ? Math.max(0, 1 - (g - b) / 14) : 0 })} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 110, textAlign: "center" }}>
        <span style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 54, letterSpacing: 4, color: colors.white, background: "rgba(5,8,18,0.8)", padding: "6px 22px", border: "3px solid rgba(255,255,255,0.4)" }}>4:42 P.M.</span>
      </div>
    </AbsoluteFill>
  );
};

/** 133: the data centers ride through; the voltage wobbles and settles. */
const Shot133: React.FC = () => {
  const f = useF();
  const b = beatAt(133, 0);
  const v = f < b ? 0.62 - 0.12 * Math.max(0, Math.sin(f / 3)) * (1 - ramp(f, 0, 30)) : 0.62 + 0.06 * Math.sin((f - b) / 3) * Math.exp(-(f - b) / 20);
  return (
    <AbsoluteFill>
      <RegionShot
        d={shotLen(133)}
        from={RCAM.campuses}
        to={{ ...RCAM.campuses, position: [0, 80, 60] }}
        lineFlow={1}
        units={1}
        at={() => ({ campus: CALM })}
        overlay={(cam) => (
          <>
            {(["A", "B", "C"] as const).map((l, i) => {
              const [x, y] = toScreen(cam, [CAMPUS[l][0], 16, CAMPUS[l][2]]);
              return (
                <Pop key={l} x={Math.min(1480, Math.max(440, x))} y={Math.max(240, y - 120)} from={6 + i * 6}>
                  <LabPlate lab={l} text={`LAB ${l} · RIDES THROUGH`} size={30} />
                </Pop>
              );
            })}
          </>
        )}
      />
      <div style={{ position: "absolute", inset: 0, background: "linear-gradient(0deg, rgba(5,8,18,0.6), rgba(5,8,18,0) 35%)" }} />
      <Gauge v={v} label="VOLTAGE" red={0.85} x={1640} y={800} size={300} />
    </AbsoluteFill>
  );
};

/** 134: the air conditioners keep running; nobody writes a news story. */
const Shot134: React.FC = () => {
  const f = useF();
  const b = beatAt(134, 0);
  return (
    <AbsoluteFill>
      <RegionShot d={shotLen(134)} from={RCAM.rooftops} to={{ ...RCAM.rooftops, position: [28, 40, 46] }} lineFlow={1} units={1} at={() => ({ campus: CALM })} />
      <TopTag from={6} size={44}>
        THE AIR CONDITIONERS KEEP RUNNING
      </TopTag>
      {f >= b ? (
        <Pop x={1460} y={700} from={b}>
          <div style={{ background: "#f4f1e8", border: "5px solid #0c0f18", padding: "18px 30px", rotate: "3deg", boxShadow: "10px 12px 0 rgba(0,0,0,0.4)" }}>
            <div style={{ fontFamily: fonts.mono, fontSize: 24, color: "#555" }}>TOMORROW'S NEWS</div>
            <div style={{ fontFamily: fonts.serif, fontStyle: "italic", fontSize: 44, color: "#888" }}>(nothing to report)</div>
          </div>
        </Pop>
      ) : null}
    </AbsoluteFill>
  );
};

/** 135: boring is the goal. */
const Shot135: React.FC = () => {
  const f = useF();
  return (
    <Bg tint="#0a0f22">
      <div style={{ position: "absolute", left: 0, right: 0, top: 400, translate: "0 -50%", textAlign: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 130, color: colors.white }}>
        <span style={{ opacity: ramp(f, 2, 10) }}>Boring </span>
        <span style={{ opacity: ramp(f, 10, 18) }}>is the </span>
        <span style={{ opacity: ramp(f, 18, 26), color: colors.ok }}>goal.</span>
      </div>
    </Bg>
  );
};

/** 136: the companies building AI have already written down how this could go wrong. */
const Shot136: React.FC = () => {
  const f = useF();
  const docs = ["RISK REPORT", "SAFETY FRAMEWORK", "SCALING POLICY", "SYSTEM CARD"];
  return (
    <Bg>
      {docs.map((d, i) => (
        <div key={d} style={{ position: "absolute", left: 500 + i * 300, top: 430 + (i % 2) * 40, translate: "-50% -50%", rotate: `${(i - 1.5) * 4}deg`, width: 300, height: 380, background: "#f4f1e8", border: "4px solid #0c0f18", boxShadow: "10px 12px 0 rgba(0,0,0,0.4)", padding: 20, opacity: ramp(f, 4 + i * 8, 12 + i * 8) }}>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 24, color: "#555", borderBottom: "3px solid #1a1a1a", paddingBottom: 8 }}>{d}</div>
          {[0, 1, 2, 3, 4].map((k) => (
            <div key={k} style={{ height: 10, marginTop: 20, background: "#c6c0b0", width: `${90 - k * 10}%` }} />
          ))}
        </div>
      ))}
      <div style={{ position: "absolute", left: 0, right: 0, top: 150, textAlign: "center" }}>
        <SourceTag kind="words" text="THEY WROTE DOWN HOW IT COULD GO WRONG" from={20} style={{ fontSize: 36 }} />
      </div>
    </Bg>
  );
};

/** 137: some of them have asked for the rules that would stop it. */
const Shot137: React.FC = () => (
  <Bg>
    <Pop x={960} y={420} from={2}>
      <div style={{ position: "relative" }}>
        <Icon kind="book" size={460} color="#8b2a2a" />
        <div style={{ position: "absolute", left: 140, width: 220, top: 170, textAlign: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 40, color: "#f4e9c8", lineHeight: 1.15, borderTop: "3px solid #f4e9c8", borderBottom: "3px solid #f4e9c8", padding: "14px 0" }}>RULES<br />FOR ALL</div>
      </div>
    </Pop>
    <Line1 text="SOME OF THEM ASKED FOR THIS" y={720} from={10} color={colors.gold} size={44} />
  </Bg>
);

/** 138: will the brakes arrive before the next model does? Brake lights come on together. */
const Shot138: React.FC = () => (
  <TrackShot
    d={shotLen(138)}
    from={TCAM.rear}
    to={{ ...TCAM.rear, position: [-14, 4, -11] }}
    speed={20}
    mood="dusk"
    cars={(f) => {
      const on = ramp(f, 80, 90);
      return { A: { brake: on }, B: { brake: on }, C: { brake: on } };
    }}
    cables={{ draw: 0 }}
    overlay={() => (
      <TopTag from={20} size={44} color={colors.gold}>
        BRAKES BEFORE THE NEXT MODEL?
      </TopTag>
    )}
  />
);

/** 139: if this made you think, hit like and subscribe; it really helps. */
const Shot139: React.FC = () => {
  const f = useF();
  const s = shotByNumber(139);
  const clickAt = (cue: string) => cueFrame(cue) - s.from;
  return (
    <Bg tint="#070b18">
      <LikeSubscribe g={f} clicks={[clickAt("S218:like"), clickAt("S218:subscribe"), clickAt("S219:helps")]} title="IF THIS MADE YOU THINK" />
    </Bg>
  );
};

/** 140: thanks for watching; the scenario note; then the 20 s end screen (plain background for YouTube's elements). */
const Shot140: React.FC = () => {
  const f = useF();
  const end = shotLen(140);
  const note = ramp(f, 40, 56) * (1 - ramp(f, 150, 170));
  const screen = ramp(f, 160, 180);
  const fadeOut = 1 - ramp(f, end - 40, end - 6);
  return (
    <AbsoluteFill style={{ opacity: fadeOut }}>
      <TrackShot d={end} from={TCAM.top} to={{ ...TCAM.top, position: [-40, 46, -20] }} speed={10} mood="dusk" cars={() => ({ A: { brake: 1 }, B: { brake: 1 }, C: { brake: 1 } })} cables={{ draw: 0 }} />
      <AbsoluteFill style={{ background: `rgba(5,8,20,${0.45 + 0.25 * screen})` }} />
      <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: interpolate(screen, [0, 1], [330, 90]) }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: interpolate(screen, [0, 1], [100, 72]), color: colors.white, letterSpacing: 3, opacity: ramp(f, 2, 14) }}>Thanks for watching</div>
        <div style={{ marginTop: 30, opacity: note, textAlign: "center" }}>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, letterSpacing: 4, color: colors.gold }}>2027–2028 WAS A SCENARIO.</div>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, letterSpacing: 4, color: colors.frost, marginTop: 10 }}>EVERY LINK IN IT IS REAL. SOURCES BELOW.</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const CH6: Record<number, React.FC> = {
  104: Shot104, 105: Shot105, 106: Shot106, 107: Shot107, 108: Shot108, 109: Shot109, 110: Shot110, 111: Shot111, 112: Shot112, 113: Shot113, 114: Shot114, 115: Shot115,
  116: Shot116, 117: Shot117, 118: Shot118, 119: Shot119, 120: Shot120, 121: Shot121, 122: Shot122, 123: Shot123, 124: Shot124, 125: Shot125, 126: Shot126, 127: Shot127,
  128: Shot128, 129: Shot129, 130: Shot130, 131: Shot131, 132: Shot132, 133: Shot133, 134: Shot134, 135: Shot135, 136: Shot136, 137: Shot137, 138: Shot138, 139: Shot139, 140: Shot140,
};
export const _q = Quote;
