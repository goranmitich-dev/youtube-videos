import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { useEnter } from "../../grid/ui";
import { CheckRow, Stamp } from "../../aiteam/ui";
import { colors, fonts, LAB, LabKey, LABS } from "../theme";
import { cableEnd, TCAM, TrackShot } from "../three/Track";
import { toScreen } from "../three/Region";
import { at, beatAt, ramp, shotLen, Statement, TopTag } from "./common";
import { Bg, BigQuote, CarIcon, Doc, Icon, Line1, Pop, Quote, SourceTag } from "./parts";

const useF = () => useCurrentFrame();

/** 1: the risk report card; the risk line types under it. */
const Shot1: React.FC = () => {
  const f = useF();
  const b = beatAt(1, 0);
  const fadeIn = ramp(f, 0, 20);
  return (
    <AbsoluteFill style={{ opacity: fadeIn }}>
      <Bg>
        <Doc source="AI COMPANY · RISK REPORT" date="DEC 10, 2026" title="AI R&D Risk Update" from={4} y={360} w={1200}>
          <div style={{ display: "flex", alignItems: "center", gap: 30, marginTop: 24, opacity: ramp(f, b, b + 12) }}>
            <Icon kind="chip" size={110} color="#9fb6d8" />
            <div style={{ fontFamily: fonts.mono, fontSize: 40, color: colors.ink }}>→</div>
            <Icon kind="chip" size={110 + 60 * ramp(f, b + 10, b + 50)} color="#5fd4ff" />
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, letterSpacing: 2 }}>RISK: AI HELPING BUILD THE NEXT AI</div>
          </div>
        </Doc>
      </Bg>
    </AbsoluteFill>
  );
};

/** 2: the risk box: LOW in August, struck out; UNCERTAIN in December. */
const Shot2: React.FC = () => {
  const f = useF();
  const b = beatAt(2, 0);
  const strike = ramp(f, b + 2, b + 12);
  const u = useEnter(b + 10, 14, 16);
  const box = (label: string, word: string, color: string, op: number, x: number) => (
    <div style={{ position: "absolute", left: x, top: 420, translate: "-50% -50%", textAlign: "center", opacity: op }}>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, letterSpacing: 5, color: colors.frost, marginBottom: 18 }}>{label}</div>
      <div style={{ position: "relative", border: `6px solid ${color}`, padding: "20px 50px", fontFamily: fonts.serif, fontWeight: 700, fontSize: 110, color }}>
        "{word}"
        {word === "low" ? <div style={{ position: "absolute", left: -20, right: -20, top: "52%", height: 12, background: colors.redBright, scale: `${strike} 1`, transformOrigin: "left" }} /> : null}
      </div>
    </div>
  );
  return (
    <Bg>
      {box("AUGUST 2026", "low", colors.ok, useEnter(4), 600)}
      {box("DECEMBER 2026", "uncertain", colors.gold, u, 1330)}
      <div style={{ position: "absolute", top: 640, width: "100%", textAlign: "center" }}>
        <SourceTag kind="words" from={b + 18} />
      </div>
    </Bg>
  );
};

/** 3: the internal model's curve crosses the company's own line; the hedge; the quote. */
const Shot3: React.FC = () => {
  const f = useF();
  const [b6, b7] = [beatAt(3, 0), beatAt(3, 1)];
  const p = ramp(f, 6, 120);
  const W = 1300;
  const H = 440;
  const curve = (t: number) => 0.08 + 0.85 * Math.pow(t, 2.2);
  const pts = Array.from({ length: 61 }, (_, k) => k / 60)
    .filter((t) => t <= p)
    .map((t) => `${t * W},${H - curve(t) * H}`)
    .join(" ");
  const lineY = H - 0.6 * H;
  const crossed = curve(p) > 0.6;
  return (
    <Bg>
      <svg width={W} height={H} style={{ position: "absolute", left: 310, top: 150, overflow: "visible" }}>
        <line x1={0} y1={H} x2={W} y2={H} stroke={colors.frost} strokeWidth={4} />
        <line x1={0} y1={lineY} x2={W} y2={lineY} stroke={colors.redBright} strokeWidth={5} strokeDasharray="18 12" />
        <text x={10} y={lineY - 16} fill={colors.redBright} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} letterSpacing={2}>
          THE COMPANY'S OWN LINE: AUTOMATING AI R&D
        </text>
        <polyline points={pts} fill="none" stroke="#5fd4ff" strokeWidth={9} strokeLinecap="round" />
        {p > 0.02 ? <circle cx={p * W} cy={H - curve(p) * H} r={16} fill={crossed ? colors.gold : "#5fd4ff"} stroke="#000" strokeWidth={4} /> : null}
        <text x={W - 10} y={H + 44} fill={colors.frost} fontFamily="IBM Plex Mono" fontSize={28} textAnchor="end">
          NEWEST INTERNAL MODEL
        </text>
      </svg>
      <Line1 text="CROSSED" y={110} from={100} color={colors.gold} size={46} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 690, textAlign: "center", opacity: ramp(f, b6, b6 + 12) * (1 - ramp(f, b7 - 6, b7 + 4) * 0.6) }}>
        <span style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, letterSpacing: 3, color: colors.frost }}>"NOT FULL AUTOMATION" · NOT REPLACING THE RESEARCHERS</span>
      </div>
      {f >= b7 ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: 770, textAlign: "center", opacity: ramp(f, b7, b7 + 8) }}>
          <Quote text={"“accelerating progress significantly”"} a={b7 + 20} b={b7 + 70} hi={["significantly”"]} size={60} color={colors.white} />
        </div>
      ) : null}
    </Bg>
  );
};

/** 4: a different company, a year earlier: the rival clause. */
const Shot4: React.FC = () => {
  const f = useF();
  const a = at(4, "S8:If");
  const b = at(4, "S8:requirements") + 12;
  return (
    <Bg>
      <Doc source="OPENAI · PREPAREDNESS FRAMEWORK" date="APR 15, 2025" tag="words" from={4} y={420} w={1500}>
        <Quote text={"“If another frontier AI developer releases a high-risk system without comparable safeguards, we may adjust our requirements.”"} a={a} b={b} hi={["adjust", "our", "requirements.”"]} size={56} />
      </Doc>
      <div style={{ position: "absolute", left: 0, right: 0, top: 120, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, letterSpacing: 5, color: colors.frost, opacity: ramp(f, 8, 20) }}>A DIFFERENT COMPANY · A YEAR EARLIER</div>
    </Bg>
  );
};

const parked = () => ({ A: { x: 0 }, B: { x: 0 }, C: { x: 0 } });

/** 5: low on Lab A's brake: real, but voluntary. */
const Shot5: React.FC = () => {
  const b = beatAt(5, 0);
  return (
    <TrackShot
      d={shotLen(5)}
      from={TCAM.brakeA}
      to={{ ...TCAM.brakeA, position: [-8.5, 2.8, -8.8] }}
      cars={(f) => ({ A: { x: 0, brake: f > 20 ? 1 : 0 }, B: { x: 0 }, C: { x: 0 } })}
      overlay={(cam, f) => {
        const [x, y] = toScreen(cam, [-2.21, 0.85, -4.2]);
        return (
          <>
            <TopTag from={10} size={46}>
              THE BRAKES ARE REAL
            </TopTag>
            {f >= b ? (
              <Pop x={Math.min(1500, x + 260)} y={Math.max(220, y - 170)} from={b}>
                <SourceTag kind="planned" text="VOLUNTARY" style={{ fontSize: 50 }} />
              </Pop>
            ) : null}
          </>
        );
      }}
    />
  );
};

/** 6: pull back: each brake is wired to the next car's. */
const Shot6: React.FC = () => (
  <TrackShot d={shotLen(6)} from={TCAM.brakeA} to={TCAM.rearHigh} cars={parked} cablesAt={(f) => ({ draw: ramp(f, 4, 40), lit: ramp(f, 20, 50) })} overlay={() => <TopTag from={20}>WIRED TOGETHER</TopTag>} />
);

/** 7: the cars rev at the start; the lights count down. */
const Shot7: React.FC = () => (
  <TrackShot
    d={shotLen(7)}
    from={TCAM.low}
    to={{ ...TCAM.low, position: [8, 1.3, -8.2] }}
    cars={parked}
    cables={{ draw: 1, lit: 1 }}
    gantryAt={(f) => ({ x: 16, red: Math.min(3, Math.floor(f / 18) + 1), go: 0 })}
  />
);

/** 8 (title): the lights go green and the cars launch. */
const Shot8: React.FC = () => {
  const f = useF();
  const p = useEnter(6, 200, 20);
  return (
    <AbsoluteFill>
      <TrackShot
        d={shotLen(8)}
        from={TCAM.low}
        to={{ ...TCAM.low, position: [13, 2.6, -9] }}
        f0={0}
        cars={(g) => ({ A: { x: 0.02 * g * g * 0.1 }, B: { x: 0.016 * g * g * 0.1 }, C: { x: 0.018 * g * g * 0.1 } })}
        cables={{ draw: 1, lit: 1 }}
        gantryAt={() => ({ x: 16, red: 3, go: 1 })}
      />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(5,8,20,0.55) 0%, rgba(5,8,20,0) 55%)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 210, textAlign: "center", opacity: p, scale: String(0.94 + 0.06 * p) }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 118, color: colors.white, letterSpacing: 2, textShadow: "0 6px 0 rgba(0,0,0,0.5)" }}>What If the AI Race</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 118, color: colors.gold, letterSpacing: 2, textShadow: "0 6px 0 rgba(0,0,0,0.5)" }}>Had No Brakes?</div>
      </div>
      {f < 0 ? null : null}
    </AbsoluteFill>
  );
};

/** 9: the engineer's brake inspection sheet. */
const Shot9: React.FC = () => (
  <Bg>
    <Pop x={960} y={430} from={2}>
      <div style={{ display: "flex", alignItems: "center", gap: 40 }}>
        <Icon kind="clipboard" size={300} color="#f4f1e8" />
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 72, letterSpacing: 6, color: colors.white }}>BRAKE INSPECTION</div>
      </div>
    </Pop>
  </Bg>
);

const COVERS: { name: string; doc: string }[] = [
  { name: "ANTHROPIC", doc: "Responsible Scaling Policy" },
  { name: "OPENAI", doc: "Preparedness Framework" },
  { name: "GOOGLE DEEPMIND", doc: "Frontier Safety Framework" },
];

const Covers: React.FC<{ lift: number[]; y?: number; spread?: number; enter?: number }> = ({ lift, y = 470, spread = 1, enter = 2 }) => {
  const p = useEnter(enter, 200, 18);
  return (
    <>
      {COVERS.map((c, i) => {
        const x = 960 + (i - 1) * 560 * spread * p;
        const l = lift[i] ?? 0;
        return (
          <div key={c.name} style={{ position: "absolute", left: x, top: y - 60 * l, width: 470, height: 560, translate: "-50% -50%", rotate: `${(i - 1) * 4 * (1 - l) * p}deg`, background: "#f4f1e8", border: "4px solid #0c0f18", boxShadow: `12px 14px 0 rgba(0,0,0,${0.35 + 0.15 * l})`, padding: "40px 36px", opacity: p, scale: String(1 + 0.06 * l) }}>
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 3, color: "#555", borderBottom: "3px solid #1a1a1a", paddingBottom: 10 }}>{c.name}</div>
            <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 58, lineHeight: 1.08, color: colors.ink, marginTop: 40 }}>{c.doc}</div>
            <div style={{ position: "absolute", left: 36, right: 36, bottom: 40 }}>
              {[0, 1, 2, 3].map((k) => (
                <div key={k} style={{ height: 10, background: "#c6c0b0", marginTop: 16, width: `${90 - k * 12}%` }} />
              ))}
            </div>
            <div style={{ position: "absolute", top: -24, right: 20, opacity: l }}>
              <SourceTag kind="words" text="SAFETY POLICY" style={{ fontSize: 24 }} />
            </div>
          </div>
        );
      })}
    </>
  );
};

/** 10: every big lab has one; each lifts as it's named. */
const Shot10: React.FC = () => {
  const f = useF();
  const lift = [0, 1, 2].map((i) => ramp(f, beatAt(10, i), beatAt(10, i) + 10) * (i < 2 ? 1 - 0.6 * ramp(f, beatAt(10, i + 1), beatAt(10, i + 1) + 10) : 1));
  return (
    <Bg>
      <Covers lift={lift} y={500} />
      <TopTag from={6} size={46}>
        EVERY BIG AI LAB HAS A SAFETY POLICY
      </TopTag>
    </Bg>
  );
};

/** 11: the idea: test the new model, then safeguards or hold it back. */
const Shot11: React.FC = () => {
  const f = useF();
  const [b1, b2] = [beatAt(11, 0), beatAt(11, 1)];
  const box = (text: string, x: number, from: number, color = colors.white, w = 360) => {
    const p = ramp(f, from, from + 12);
    return (
      <div style={{ position: "absolute", left: x, top: 430, translate: "-50% -50%", width: w, padding: "26px 0", textAlign: "center", border: `5px solid ${color}`, background: "rgba(10,16,34,0.85)", fontFamily: fonts.mono, fontWeight: 600, fontSize: 42, letterSpacing: 3, color, opacity: p, scale: String(0.9 + 0.1 * p) }}>
        {text}
      </div>
    );
  };
  const arrow = (x: number, from: number) => (
    <div style={{ position: "absolute", left: x, top: 430, translate: "-50% -50%", fontFamily: fonts.mono, fontSize: 70, color: colors.frost, opacity: ramp(f, from, from + 10) }}>→</div>
  );
  return (
    <Bg>
      {box("NEW MODEL", 330, 4)}
      {arrow(620, b1 - 6)}
      <div style={{ position: "absolute", left: 900, top: 430, translate: "-50% -50%", opacity: ramp(f, b1, b1 + 12), textAlign: "center" }}>
        <div style={{ border: `5px solid ${colors.gold}`, background: "rgba(10,16,34,0.85)", padding: "22px 30px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 42, letterSpacing: 3, color: colors.gold }}>TEST</div>
        <div style={{ fontFamily: fonts.mono, fontSize: 28, color: colors.frost, marginTop: 12, letterSpacing: 2 }}>DANGEROUS ABILITIES?</div>
      </div>
      {arrow(1150, b2 - 6)}
      <div style={{ position: "absolute", left: 1500, top: 340, translate: "-50% -50%", opacity: ramp(f, b2, b2 + 12) }}>
        <div style={{ border: `5px solid ${colors.ok}`, padding: "18px 30px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.ok, background: "rgba(10,16,34,0.85)" }}>ADD SAFEGUARDS</div>
      </div>
      <div style={{ position: "absolute", left: 1500, top: 520, translate: "-50% -50%", opacity: ramp(f, b2 + 20, b2 + 32) }}>
        <div style={{ border: `5px solid ${colors.redBright}`, padding: "18px 30px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.redBright, background: "rgba(10,16,34,0.85)" }}>OR HOLD IT BACK</div>
      </div>
    </Bg>
  );
};

/** 12: the catch: one pen writes, checks and rewrites the same rules. */
const Shot12: React.FC = () => {
  const f = useF();
  const b = beatAt(12, 0);
  const words = ["WRITES", "CHECKS", "REWRITES"];
  const ws = [at(12, "S22:writes"), at(12, "S22:checks"), at(12, "S22:rewrite")];
  return (
    <Bg>
      <div style={{ opacity: 1 - ramp(f, b - 4, b + 6) }}>
        <Statement text="Here's the catch." size={120} />
      </div>
      {f >= b - 4 ? (
        <AbsoluteFill style={{ opacity: ramp(f, b - 4, b + 6) }}>
          <Doc source="LAB SAFETY POLICY" date="v1 → v2 → v3" y={330} w={1100} from={b}>
            <div style={{ display: "flex", gap: 50, justifyContent: "center", marginTop: 10 }}>
              {words.map((w, i) => (
                <div key={w} style={{ fontFamily: "'Caveat', 'Comic Sans MS', cursive", fontWeight: 700, fontSize: 70, color: "#1f3a8a", opacity: ramp(f, ws[i], ws[i] + 8), rotate: `${-4 + i * 3}deg` }}>
                  {w}
                </div>
              ))}
            </div>
          </Doc>
          <Pop x={1500} y={600} from={b + 6}>
            <Icon kind="pen" size={220} color="#1f3a8a" style={{ rotate: `${Math.sin(f / 6) * 6}deg` }} />
          </Pop>
          <Line1 text="ALL BY THE SAME COMPANY" y={690} from={ws[2] + 10} color={colors.gold} size={44} />
        </AbsoluteFill>
      ) : null}
    </Bg>
  );
};

/** 13: a safety interlock with an OFF switch the operator can reach: a suggestion. */
const Shot13: React.FC = () => {
  const f = useF();
  const b = beatAt(13, 0);
  const flip = ramp(f, at(13, "S23:off"), at(13, "S23:off") + 8);
  return (
    <Bg>
      <div style={{ position: "absolute", left: 960, top: 420, translate: "-50% -50%", width: 900, height: 480, background: "#d6c54a", border: "6px solid #0c0f18", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)" }}>
        <div style={{ position: "absolute", inset: 16, border: "6px dashed #0c0f18", opacity: 0.35 }} />
        <div style={{ position: "absolute", left: 60, top: 50, fontFamily: fonts.mono, fontWeight: 600, fontSize: 48, letterSpacing: 4, color: "#0c0f18" }}>SAFETY INTERLOCK</div>
        <div style={{ position: "absolute", left: 80, top: 160, width: 120, height: 120, borderRadius: 60, background: flip > 0.5 ? "#4a1010" : colors.ok, border: "6px solid #0c0f18" }} />
        <div style={{ position: "absolute", left: 230, top: 190, fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: "#0c0f18" }}>{flip > 0.5 ? "BYPASSED" : "ACTIVE"}</div>
        <div style={{ position: "absolute", right: 120, top: 140, width: 130, height: 260, background: "#2a2f3a", border: "6px solid #0c0f18", borderRadius: 10 }}>
          <div style={{ position: "absolute", left: 25, width: 70, height: 110, top: interpolate(flip, [0, 1], [20, 120]), background: colors.redBright, border: "5px solid #0c0f18", borderRadius: 8 }} />
        </div>
        <div style={{ position: "absolute", right: 110, top: 410, fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: "#0c0f18" }}>ON / OFF</div>
        <div style={{ position: "absolute", right: 300, top: 300, fontFamily: fonts.mono, fontSize: 26, color: "#0c0f18", opacity: 0.8 }}>OPERATOR ACCESS ✓</div>
      </div>
      <Stamp text="A SUGGESTION" at={b} y={430} size={96} rot={-10} />
    </Bg>
  );
};

/** 14: the stack of their own documents; a magnifier. */
const Shot14: React.FC = () => {
  const f = useF();
  const b = beatAt(14, 0);
  return (
    <Bg>
      <Covers lift={[0, 0, 0]} spread={0.25} y={460} />
      <Pop x={960 + Math.sin(f / 10) * 60} y={430} from={b}>
        <svg width={360} height={360} viewBox="0 0 200 200">
          <circle cx={85} cy={85} r={60} fill="rgba(220,235,255,0.25)" stroke="#0c0f18" strokeWidth={10} />
          <circle cx={85} cy={85} r={60} fill="none" stroke={colors.gold} strokeWidth={5} />
          <rect x={128} y={128} width={26} height={70} rx={8} transform="rotate(-45 141 163)" fill="#6b4a2c" stroke="#0c0f18" strokeWidth={5} />
        </svg>
      </Pop>
      <Line1 text="READ THEIR OWN WORDS" y={830 - 40} from={b + 4} color={colors.gold} size={48} />
    </Bg>
  );
};

/** 15: OpenAI's framework, section 4.3: if a rival ships first, it could lower its own. */
const Shot15: React.FC = () => {
  const f = useF();
  const pass = ramp(f, at(15, "S27:ships"), at(15, "S27:ships") + 40);
  const lower = ramp(f, at(15, "S27:lower"), at(15, "S27:lower") + 16);
  return (
    <Bg>
      <Doc source="OPENAI · PREPAREDNESS FRAMEWORK v2 · §4.3" date="2025" tag="words" from={2} y={260} w={1400}>
        <div style={{ fontFamily: fonts.serif, fontSize: 46, lineHeight: 1.25 }}>If a rival ships a high-risk model without similar safeguards, OpenAI could lower its own.</div>
      </Doc>
      <div style={{ position: "absolute", left: 200 + pass * 900, top: 640, translate: "-50% -50%" }}>
        <CarIcon color="#9aa3ad" size={240} />
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: colors.frost, textAlign: "center", letterSpacing: 3 }}>A RIVAL</div>
      </div>
      <div style={{ position: "absolute", left: 1500, top: 560, width: 300, height: 30 + 170 * (1 - lower), translate: "-50% 0", background: colors.ok, border: "4px solid #0c0f18", opacity: ramp(f, 10, 20) }} />
      <div style={{ position: "absolute", left: 1500, top: 520, translate: "-50% -50%", fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 3, color: colors.ok, opacity: ramp(f, 10, 20) }}>OPENAI'S SAFEGUARDS</div>
    </Bg>
  );
};

/** 16: the four conditions tick on the words; then the reason, in their words. */
const Shot16: React.FC = () => {
  const f = useF();
  const b = beatAt(16, 0);
  const rows = [
    ["CONFIRMS THE RISK REALLY CHANGED", "S28:confirms"],
    ["SAYS SO PUBLICLY", "S28:publicly"],
    ["OVERALL RISK NOT MEANINGFULLY HIGHER", "S28:meaningfully"],
    ["STAYS MORE CAREFUL THAN THE RIVAL", "S28:careful"],
  ];
  const up = ramp(f, b - 4, b + 10);
  return (
    <Bg>
      <div style={{ opacity: 1 - up }}>
        <TopTag from={2} size={44} color={colors.gold}>
          BUT ONLY IF IT…
        </TopTag>
      </div>
      <div style={{ position: "absolute", inset: 0, translate: `0 ${-80 * up}px`, opacity: 1 - 0.35 * up }}>
        {rows.map(([t, cue], i) => (
          <CheckRow key={t} text={t} from={Math.max(0, at(16, cue) - 14)} tick={at(16, cue)} y={250 + i * 105} x={340} size={46} />
        ))}
      </div>
      {f >= b - 4 ? (
        <div style={{ position: "absolute", left: 220, right: 220, top: 760 - 40, translate: "0 -50%", textAlign: "center", opacity: up }}>
          <Quote text={"“to avoid a race to the bottom on safety”"} a={at(16, "S29:to")} b={at(16, "S29:safety") + 6} hi={["race", "bottom"]} size={58} color={colors.white} hiColor={colors.gold} />
        </div>
      ) : null}
    </Bg>
  );
};

/** 17: honest, even reasonable. */
const Shot17: React.FC = () => {
  const b = beatAt(17, 0);
  return (
    <Bg>
      <Pop x={660} y={420} from={2}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 80, color: colors.ok, letterSpacing: 4 }}>✓ HONEST</div>
      </Pop>
      <Pop x={1260} y={420} from={b}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 80, color: colors.ok, letterSpacing: 4 }}>✓ REASONABLE</div>
      </Pop>
    </Bg>
  );
};

/** 18: one lab's brakes are connected to another lab's foot: A speeds up, B's brake lets go. */
const Shot18: React.FC = () => (
  <TrackShot
    d={shotLen(18)}
    from={TCAM.rear}
    to={{ ...TCAM.rear, position: [-18, 6, -10] }}
    speed={18}
    cars={(f) => {
      const go = ramp(f, at(18, "S32:foot") - 20, at(18, "S32:foot") + 20);
      return { A: { x: 3 * go }, B: { x: 1.5 * go, brake: 1 - go }, C: { x: 0, brake: 0.6 } };
    }}
    cablesAt={(f) => ({ draw: 1, ab: 0.5 + 0.5 * ramp(f, 30, 60), bc: 0.4 })}
    overlay={(cam, f) => {
      const [x, y] = toScreen(cam, cableEnd("A", 3));
      return (
        <Pop x={x} y={Math.max(200, y - 170)} from={at(18, "S32:foot")}>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: LAB.A, background: "rgba(0,0,0,0.6)", padding: "6px 16px", letterSpacing: 3 }}>{f > 0 ? "A RIVAL'S FOOT" : ""}</div>
        </Pop>
      );
    }}
  />
);

/** 19: Anthropic rewrote its policy: a collective action problem. */
const Shot19: React.FC = () => (
  <Bg>
    <Doc source="ANTHROPIC · RESPONSIBLE SCALING POLICY v3.0" date="FEB 24, 2026" tag="words" from={2} y={420} w={1400}>
      <div style={{ fontFamily: fonts.serif, fontSize: 48, lineHeight: 1.25 }}>
        The reason for the rewrite:
        <Quote text={"“a collective action problem.”"} a={at(19, "S33:a") + 2} b={at(19, "S33:problem") + 8} hi={["collective", "action", "problem.”"]} size={64} />
      </div>
    </Doc>
  </Bg>
);

/** 20: one lab pauses, two keep going; the weakest sets the pace. Then the hedge. */
const Shot20: React.FC = () => {
  const f = useF();
  const b = beatAt(20, 0);
  const go = ramp(f, at(20, "S34:keep"), at(20, "S34:keep") + 60);
  return (
    <Bg>
      {LABS.map((l, i) => (
        <div key={l} style={{ position: "absolute", left: 420 + (i === 0 ? 0 : go * 700), top: 180 + i * 120, translate: "-50% -50%" }}>
          <CarIcon lab={l} size={230} brake={i === 0 ? ramp(f, at(20, "S34:pauses"), at(20, "S34:pauses") + 6) : 0} />
        </div>
      ))}
      <div style={{ position: "absolute", left: 160, right: 160, top: 620, translate: "0 -50%", textAlign: "center", opacity: 1 - 0.5 * ramp(f, b, b + 10) }}>
        <Quote text={"“the developers with the weakest protections would set the pace.”"} a={at(20, "S34:the#2")} b={at(20, "S34:pace") + 6} hi={["weakest", "protections"]} size={54} color={colors.white} hiColor={colors.gold} />
      </div>
      {f >= b ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: 760 - 20, textAlign: "center", opacity: ramp(f, b, b + 10) }}>
          <span style={{ fontFamily: fonts.serif, fontStyle: "italic", fontSize: 44, color: colors.frost }}>"Although this situation has not yet arisen…"</span>
        </div>
      ) : null}
    </Bg>
  );
};

/** 21: it can't commit to the strictest steps on its own. */
const Shot21: React.FC = () => (
  <Bg>
    <BigQuote text={"“…we cannot commit to following them unilaterally.”"} a={6} b={40} hi={["unilaterally.”"]} source="ANTHROPIC · RSP v3.0 · 2026" tag="words" size={68} y={380} />
  </Bg>
);

/** 22: the calendar tears off faster; months to days; the company's reply. */
const Shot22: React.FC = () => {
  const f = useF();
  const [b1, b2] = [beatAt(22, 0), beatAt(22, 1)];
  const speed = interpolate(f, [0, b1], [0.08, 0.6], { extrapolateRight: "clamp" });
  const pages = Math.floor((f * speed) % 12);
  const fade = ramp(f, b1 - 6, b1 + 6);
  return (
    <Bg>
      <div style={{ opacity: 1 - fade }}>
        <Pop x={960} y={420} from={2}>
          <div style={{ position: "relative" }}>
            <Icon kind="calendar" size={380} color="#f4f1e8" />
            <div style={{ position: "absolute", left: 0, right: 0, top: 160, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 90, color: colors.ink }}>{30 - pages * 2}</div>
          </div>
        </Pop>
      </div>
      {f >= b1 - 6 ? (
        <AbsoluteFill style={{ opacity: fade }}>
          <Doc source="FINANCIAL TIMES (VIA SEMAFOR)" date="2025" tag="happened" from={b1} y={330} w={1300}>
            <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 66 }}>Safety testing at one lab: months → days</div>
          </Doc>
          <Line1 text={"COMPANY: ITS TESTING IS “STILL THOROUGH”"} y={650} from={b2} color={colors.frost} size={40} />
        </AbsoluteFill>
      ) : null}
    </Bg>
  );
};

/** 23: the companies themselves, side by side. */
const Shot23: React.FC = () => (
  <Bg>
    <Covers lift={[0.5, 0.5, 0.5]} y={470} />
  </Bg>
);

/** 24: one car brakes alone; the cables drag it along. */
const Shot24: React.FC = () => (
  <TrackShot
    d={shotLen(24)}
    from={TCAM.rearHigh}
    to={{ ...TCAM.rearHigh, position: [-24, 12, -16] }}
    speed={22}
    cars={(f) => {
      const p = ramp(f, 0, 60);
      return { A: { x: -2 * p, brake: 1 }, B: { x: 2 * p }, C: { x: 2.2 * p } };
    }}
    cables={{ draw: 1, lit: 1 }}
    overlay={() => (
      <TopTag from={10} size={46}>
        ONE LAB CAN'T BRAKE ALONE
      </TopTag>
    )}
  />
);

/** 25: who can? */
const Shot25: React.FC = () => (
  <Bg>
    <Statement text="Who can?" size={150} color={colors.gold} from={4} />
  </Bg>
);

export const CH1: Record<number, React.FC> = {
  1: Shot1, 2: Shot2, 3: Shot3, 4: Shot4, 5: Shot5, 6: Shot6, 7: Shot7, 8: Shot8, 9: Shot9, 10: Shot10, 11: Shot11, 12: Shot12, 13: Shot13,
  14: Shot14, 15: Shot15, 16: Shot16, 17: Shot17, 18: Shot18, 19: Shot19, 20: Shot20, 21: Shot21, 22: Shot22, 23: Shot23, 24: Shot24, 25: Shot25,
};
export const _labs: LabKey[] = LABS;
