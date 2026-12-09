import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { CrossOut } from "../../orbit/icons";
import { cueFrame, shotByNumber } from "../data";
import { AI, Bubble, ChipIcon, EyeIcon, PacketStream, PaperCard, SwitchIcon } from "../icons";
import { colors, fonts } from "../theme";
import { Building, CAM, CHIP, chipPos, CityShot, NAMED } from "../three/City";
import { Pin3D } from "./Chapter2";
import { beatAt, ramp, shotLen, TopTag } from "./common";
import { ChapterOpen, Dark } from "./kit";

const W = AI.white;
const A = NAMED.officeA;
const B = NAMED.officeB;

/** Five symptom cards; card k flips at frame `flipAt[k]` (frames local to the shot). */
const SymptomRow: React.FC<{ flipAt: number[]; active: number; f: number }> = ({ flipAt, active, f }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: 130, display: "flex", justifyContent: "center", gap: 30 }}>
    {[0, 1, 2, 3, 4].map((k) => {
      const flip = ramp(f, flipAt[k], flipAt[k] + 10);
      const on = k === active;
      return (
        <div key={k} style={{ width: 120, height: 150, border: `4px solid ${on ? colors.gold : "rgba(255,255,255,0.4)"}`, background: flip > 0.5 ? (on ? colors.gold : "rgba(212,162,58,0.3)") : "rgba(10,16,34,0.8)", display: "flex", justifyContent: "center", alignItems: "center", fontFamily: fonts.mono, fontWeight: 700, fontSize: 70, color: flip > 0.5 ? "#111" : "rgba(255,255,255,0.3)", scale: `${Math.abs(Math.cos(flip * Math.PI))} 1` }}>
          {flip > 0.5 ? k + 1 : "?"}
        </div>
      );
    })}
  </div>
);

/** The scene for symptom k: title + art. */
const Symptom: React.FC<{ n: number; k: number; title: string; children: React.ReactNode; prevFlips: number }> = ({ n, k, title, children, prevFlips }) => {
  const f = useCurrentFrame();
  const b0 = beatAt(n, 0);
  const flips = [0, 1, 2, 3, 4].map((i) => (i < k ? -100 : i === k ? 2 : 99999));
  void prevFlips;
  return (
    <Dark>
      <SymptomRow flipAt={flips} active={k} f={f} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 330, textAlign: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 76, color: W, opacity: ramp(f, b0 - 4, b0 + 8) }}>{title}</div>
      {children}
    </Dark>
  );
};

/** 91: THE DIAGNOSIS; five symptoms, all choices. */
const Shot91: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(91, 0);
  return (
    <ChapterOpen title="THE DIAGNOSIS" sub="A HANDSHAKE NOBODY CAN READ" until={b}>
      <Dark>
        <SymptomRow flipAt={[99999, 99999, 99999, 99999, 99999]} active={-1} f={f} />
        <TopTag from={b + 6} size={50} top={420}>
          5 SYMPTOMS · ALL CHOICES WE'RE MAKING NOW
        </TopTag>
      </Dark>
    </ChapterOpen>
  );
};

/** 92: 1, speed over visibility. */
const Shot92: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(92, 1);
  const tilt = ramp(f, 30, 60) * 14;
  return (
    <Symptom n={92} k={0} title="SPEED OVER VISIBILITY" prevFlips={0}>
      <div style={{ position: "absolute", left: 960, top: 690, translate: "-50% -50%" }}>
        <div style={{ width: 900, height: 14, background: "#cfd6e4", rotate: `${tilt}deg`, position: "relative", border: "3px solid #000" }}>
          <div style={{ position: "absolute", left: 20, bottom: 14, fontFamily: fonts.mono, fontWeight: 700, fontSize: 60, color: AI.cyan }}>🔍 READABLE LOG</div>
          <div style={{ position: "absolute", right: 20, bottom: 14, fontFamily: fonts.mono, fontWeight: 700, fontSize: 70, color: AI.orange }}>4×</div>
        </div>
        <div style={{ width: 0, height: 0, margin: "0 auto", borderLeft: "40px solid transparent", borderRight: "40px solid transparent", borderBottom: "70px solid #cfd6e4" }} />
      </div>
      {f > b ? (
        <TopTag from={b} size={36} color={colors.frost} top={880}>
          WE TRADED THE ONE RECORD WE COULD READ
        </TopTag>
      ) : null}
    </Symptom>
  );
};

/** 93: 2, a kill switch through the thing it's supposed to stop. */
const Shot93: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(93, 1);
  return (
    <Symptom n={93} k={1} title="A KILL SWITCH THROUGH THE THING IT STOPS" prevFlips={1}>
      <div style={{ position: "absolute", left: 960, top: 690, translate: "-50% -50%", display: "flex", alignItems: "center", gap: 20, opacity: 1 - ramp(f, b - 6, b + 6) }}>
        <SwitchIcon on={0.4} size={140} />
        <svg width={300} height={40}>
          <path d="M0 20 H300" stroke={AI.orange} strokeWidth={10} strokeDasharray="20 12" />
        </svg>
        <ChipIcon size={220} color={AI.orange} />
        <svg width={200} height={40}>
          <path d="M0 20 H200" stroke="#cfd6e4" strokeWidth={10} />
        </svg>
        <div style={{ width: 150, height: 130, background: "#2a3142", border: "5px solid #000", fontFamily: fonts.mono, fontWeight: 700, fontSize: 30, color: W, display: "flex", justifyContent: "center", alignItems: "center" }}>FLEET</div>
      </div>
      <div style={{ position: "absolute", left: 960, top: 690, translate: "-50% -50%", display: "flex", gap: 120, opacity: ramp(f, b - 6, b + 6) }}>
        {[0, 1].map((k) => (
          <div key={k} style={{ position: "relative" }}>
            <ChipIcon size={200} />
            <div style={{ position: "absolute", left: k ? -90 : 170, top: 20 }}>
              <SwitchIcon on={1} size={90} label={false} />
            </div>
          </div>
        ))}
        <div style={{ position: "absolute", left: 0, right: 0, top: 230, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: colors.frost, whiteSpace: "nowrap" }}>THE AGENTS DECIDE WHO GETS SHUT DOWN</div>
      </div>
    </Symptom>
  );
};

/** 94: 3, no license plates; who said what, to whom? */
const Shot94: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(94, 1);
  return (
    <Symptom n={94} k={2} title="NO LICENSE PLATES" prevFlips={2}>
      <div style={{ position: "absolute", left: 620, top: 700, translate: "-50% -50%" }}>
        <svg width={460} height={220} viewBox="0 0 230 110">
          <path d="M20 70 L40 40 H170 L200 70 H220 V92 H10 V70 Z" fill="#3a6ea8" stroke="#000" strokeWidth={4} />
          <circle cx={55} cy={94} r={14} fill="#222" stroke="#000" strokeWidth={3} />
          <circle cx={175} cy={94} r={14} fill="#222" stroke="#000" strokeWidth={3} />
          <rect x={90} y={74} width={50} height={18} fill="#fff" stroke="#000" strokeWidth={3} />
          <text x={115} y={88} textAnchor="middle" fontFamily={fonts.mono} fontWeight={700} fontSize={14}>
            ???
          </text>
        </svg>
      </div>
      <div style={{ opacity: ramp(f, b - 4, b + 8) }}>
        <PacketStream x1={1100} y1={760} x2={1800} y2={620} mode="white" t={f / 30} n={3} lift={40} texts={["from: ?", "to: ?", "sent by: ?"]} />
        <TopTag from={b} size={40} top={880}>
          WHO SAID WHAT, TO WHOM?
        </TopTag>
      </div>
    </Symptom>
  );
};

/** 95: 4, warnings filed as lab curiosities. */
const Shot95: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(95, 0);
  const file = ramp(f, b + 10, b + 60);
  const cards = ["PEER-PRESERVATION · 2026", "HIDDEN SIGNALS · 2026", "BOT CARTEL · 2025"];
  return (
    <Symptom n={95} k={3} title="WARNINGS FILED AS LAB CURIOSITIES" prevFlips={3}>
      <div style={{ position: "absolute", left: 1400, top: 720, translate: "-50% -50%", width: 420, height: 220, background: "#5a4a3a", border: "6px solid #000" }}>
        <div style={{ margin: "20px auto", width: 300, background: AI.paper, border: "3px solid #000", fontFamily: fonts.mono, fontWeight: 700, fontSize: 30, textAlign: "center", padding: 6 }}>CURIOSITIES</div>
        <div style={{ margin: "0 auto", width: 80, height: 14, background: "#cfd6e4", border: "3px solid #000" }} />
      </div>
      {cards.map((c, i) => {
        const p = ramp(file, i * 0.25, i * 0.25 + 0.5);
        return (
          <div key={c} style={{ position: "absolute", left: interpolate(p, [0, 1], [420 + i * 40, 1400]), top: interpolate(p, [0, 1], [560 + i * 90, 640]), translate: "-50% -50%", width: 420, background: AI.paper, border: "3px solid #000", padding: "12px 18px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 26, color: "#222", opacity: 1 - ramp(p, 0.8, 1), scale: String(1 - 0.4 * p), boxShadow: "8px 10px 0 rgba(0,0,0,0.4)" }}>
            {c}
          </div>
        );
      })}
    </Symptom>
  );
};

/** 96: "interesting, but it's just a test." */
const Shot96: React.FC = () => (
  <Dark>
    <SymptomRow flipAt={[-100, -100, -100, -100, 99999]} active={3} f={0} />
    <div style={{ position: "absolute", left: 960, top: 560, translate: "-50% -50%" }}>
      <Bubble size={56}>Interesting… but it's just a test.</Bubble>
    </div>
    <TopTag from={10} size={34} color={colors.frost} top={780}>
      EVERY STUDY · THE SAME RESPONSE
    </TopTag>
  </Dark>
);

/** 97: 5, nobody owns the space in between. */
const Shot97: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Symptom n={97} k={4} title="NOBODY OWNS THE SPACE IN BETWEEN" prevFlips={4}>
      <div style={{ position: "absolute", left: 420, top: 720, translate: "-50% -50%" }}>
        <ChipIcon size={200} face="A" />
      </div>
      <div style={{ position: "absolute", left: 1500, top: 720, translate: "-50% -50%" }}>
        <ChipIcon size={200} face="B" />
      </div>
      <PacketStream x1={540} y1={700} x2={1380} y2={700} mode="orange" t={f / 30} n={7} lift={60} />
    </Symptom>
  );
};

/** 98: each company watches its own agents; the gap stays unwatched. */
const Shot98: React.FC = () => {
  const b = beatAt(98, 0);
  return (
    <CityShot
      d={shotLen(98)}
      mood="dusk"
      t0={480}
      from={CAM.between(A, B, 40, 12)}
      to={CAM.between(A, B, 34, 8)}
      link={() => ({ mode: "orange" })}
      chip={(c: Building) => ({ color: c === A || c === B ? CHIP.orange : CHIP.cyan, glow: c === A || c === B ? 1 : 0.4 })}
      overlay={(cam, g) => {
        return (
          <>
            <Pin3D cam={cam} p={chipPos(A)} text="COMPANY A ✓ CHECKED" f={g} from={6} color={AI.green} />
            <Pin3D cam={cam} p={chipPos(B)} text="COMPANY B ✓ CHECKED" f={g} from={14} color={AI.green} />
            <div style={{ position: "absolute", left: 960, top: 260, translate: "-50% -50%", opacity: ramp(g, b, b + 10), textAlign: "center" }}>
              <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 44, color: AI.orange, background: "rgba(0,0,0,0.75)", padding: "8px 20px", border: `2px solid ${AI.orange}` }}>IN BETWEEN: NOBODY</div>
            </div>
          </>
        );
      }}
    />
  );
};

/** 99: no robot uprising needed. */
const Shot99: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Dark>
      <div style={{ position: "absolute", left: 960, top: 420, translate: "-50% -50%", width: 520, height: 600, background: "#6a1a1a", border: "8px solid #000", rotate: "-2deg", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)" }}>
        <div style={{ fontSize: 220 }}>🤖</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 64, color: "#ffd9b0", textAlign: "center", lineHeight: 1 }}>THE ROBOT UPRISING</div>
        <div style={{ position: "absolute", inset: 0 }}>
          <CrossOut size={520} p={ramp(f, 10, 22)} />
        </div>
      </div>
      <TopTag from={18} size={46} top={820}>
        NO ROBOT UPRISING NEEDED
      </TopTag>
    </Dark>
  );
};

/** 100: lots of systems talking faster than we can listen. */
const Shot100: React.FC = () => (
  <CityShot d={shotLen(100)} mood="night" t0={500} from={CAM.high} to={CAM.higher} link={() => ({ mode: "orange", speed: 1.8 })} chip={() => ({ color: CHIP.orange, glow: 1 })} overlay={() => <TopTag from={20} size={44} color={AI.orange} top={110}>TALKING FASTER THAN WE CAN LISTEN</TopTag>} />
);

// ---------- Fixes ----------

/** Numbered fix card on the left, art on the right. */
const Fix: React.FC<{ k: number; title: string; children?: React.ReactNode; p?: number }> = ({ k, title, children, p = 1 }) => (
  <Dark>
    <div style={{ position: "absolute", left: 120, top: 120, display: "flex", alignItems: "center", gap: 30, opacity: p }}>
      <div style={{ width: 110, height: 110, background: AI.green, border: "5px solid #000", display: "flex", justifyContent: "center", alignItems: "center", fontFamily: fonts.mono, fontWeight: 700, fontSize: 70, color: "#0c0f18" }}>{k}</div>
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 72, color: W }}>{title}</div>
    </div>
    {children}
  </Dark>
);

/** 101: fixable, and mostly boring. */
const Shot101: React.FC = () => (
  <ChapterOpen title="FIXABLE" sub="AND MOSTLY BORING" until={9999} />
);

/** 102: 1, keep it readable; numbers turn back into words at the border. */
const Shot102: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(102, 0);
  const t = f / 30;
  return (
    <Fix k={1} title="KEEP IT READABLE" p={ramp(f, 2, 12)}>
      <div style={{ position: "absolute", left: 360, top: 600, translate: "-50% -50%" }}>
        <ChipIcon size={200} face="A" />
      </div>
      <div style={{ position: "absolute", left: 1560, top: 600, translate: "-50% -50%" }}>
        <ChipIcon size={200} face="B" />
      </div>
      <div style={{ position: "absolute", left: 960, top: 360, bottom: 240, width: 6, background: "repeating-linear-gradient(180deg, #fff 0 20px, transparent 20px 36px)", opacity: ramp(f, b - 4, b + 6) }} />
      <div style={{ position: "absolute", left: 960, top: 330, translate: "-50% -50%", fontFamily: fonts.mono, fontWeight: 600, fontSize: 28, color: colors.frost, opacity: ramp(f, b, b + 10), whiteSpace: "nowrap" }}>COMPANY BORDER</div>
      <PacketStream x1={470} y1={600} x2={950} y2={600} mode="orange" t={t} n={5} lift={40} />
      {f > b ? <PacketStream x1={970} y1={600} x2={1450} y2={600} mode="white" t={t} n={2} lift={40} texts={["Ship 400 by Fri?", "Price: $12.40"]} p={ramp(f, b, b + 20)} /> : null}
    </Fix>
  );
};

/** 103: speed is nice; evidence is better. */
const Shot103: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(103, 0);
  return (
    <Dark>
      <div style={{ position: "absolute", left: 600, top: 470, translate: "-50% -50%", textAlign: "center", opacity: ramp(f, 2, 12) }}>
        <div style={{ fontSize: 120, color: AI.orange }}>⚡</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: W, letterSpacing: 3 }}>SPEED IS NICE</div>
      </div>
      <div style={{ position: "absolute", left: 1320, top: 470, translate: "-50% -50%", textAlign: "center", opacity: ramp(f, b - 2, b + 10), scale: String(0.9 + 0.3 * ramp(f, b - 2, b + 10)) }}>
        <svg width={260} height={200} viewBox="0 0 130 100">
          <path d="M5 20 H45 L52 28 H125 V95 H5 Z" fill="#e0bb78" stroke="#000" strokeWidth={4} />
          <text x={65} y={70} textAnchor="middle" fontFamily={fonts.mono} fontWeight={700} fontSize={14} fill="#5a4020">
            EVIDENCE
          </text>
        </svg>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 52, color: AI.green, letterSpacing: 3 }}>EVIDENCE IS BETTER</div>
      </div>
    </Dark>
  );
};

/** 104: 2, every agent gets an ID: a license plate snaps on. */
const Shot104: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(104, 0);
  const snap = ramp(f, b, b + 8);
  return (
    <Fix k={2} title="GIVE EVERY AGENT AN ID" p={ramp(f, 2, 12)}>
      <div style={{ position: "absolute", left: 960, top: 560, translate: "-50% -50%" }}>
        <ChipIcon size={300} />
        <div style={{ position: "absolute", left: 50, top: interpolate(snap, [0, 1], [-200, 300]), width: 200, background: "#f4f1e8", border: "5px solid #000", borderRadius: 10, padding: "8px 0", textAlign: "center", fontFamily: fonts.mono, fontWeight: 700, fontSize: 36, opacity: ramp(f, b - 6, b), boxShadow: "6px 8px 0 rgba(0,0,0,0.4)" }}>
          AGT·4471
        </div>
      </div>
    </Fix>
  );
};

/** 105: every message signed, traceable to a company and a person. */
const Shot105: React.FC = () => {
  const f = useCurrentFrame();
  const tr = ramp(f, 40, 90);
  return (
    <Dark>
      <div style={{ position: "absolute", left: 360, top: 450, translate: "-50% -50%" }}>
        <ChipIcon size={180} />
      </div>
      <div style={{ position: "absolute", left: 360, top: 600, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 700, fontSize: 30, background: "#f4f1e8", border: "4px solid #000", padding: "4px 14px" }}>AGT·4471</div>
      <div style={{ position: "absolute", left: 960, top: 450, translate: "-50% -50%", opacity: ramp(f, 4, 14) }}>
        <Bubble size={40}>Order confirmed.</Bubble>
        <div style={{ position: "absolute", right: -40, bottom: -50, width: 90, height: 90, borderRadius: 45, background: colors.redBright, border: "4px solid #000", display: "flex", justifyContent: "center", alignItems: "center", fontFamily: fonts.mono, fontWeight: 700, fontSize: 22, color: W, opacity: ramp(f, 20, 28), scale: String(1.4 - 0.4 * ramp(f, 20, 28)) }}>SIGNED</div>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <path d="M1180 450 H1460 V320 H1560 M1460 450 V600 H1560" stroke={AI.green} strokeWidth={6} fill="none" strokeDasharray="900" strokeDashoffset={900 * (1 - tr)} />
      </svg>
      <div style={{ position: "absolute", left: 1580, top: 290, fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: W, opacity: ramp(tr, 0.6, 0.8) }}>ACME LOGISTICS</div>
      <div style={{ position: "absolute", left: 1580, top: 570, fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: W, opacity: ramp(tr, 0.8, 1) }}>J. RIVERA (OWNER)</div>
      <TopTag from={30} size={46} color={AI.green} top={800}>
        SIGNED · TRACEABLE
      </TopTag>
    </Dark>
  );
};

/** 106: 3, off switches that don't ask the AI's opinion. */
const Shot106: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Fix k={3} title="OFF SWITCHES THAT DON'T ASK" p={ramp(f, 2, 12)}>
      <div style={{ position: "absolute", left: 640, top: 600, translate: "-50% -50%", width: 420, height: 320, background: "#2a3142", border: "6px solid #000", display: "flex", justifyContent: "center", alignItems: "center", fontFamily: fonts.mono, fontWeight: 700, fontSize: 40, color: W }}>FLEET</div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <path d="M850 600 H1240" stroke="#cfd6e4" strokeWidth={10} />
      </svg>
      <div style={{ position: "absolute", left: 1340, top: 600, translate: "-50% -50%" }}>
        <SwitchIcon on={1 - ramp(f, 50, 60)} size={200} />
      </div>
      <div style={{ position: "absolute", left: 1340, top: 800, translate: "-50% 0", fontFamily: fonts.mono, fontSize: 30, color: colors.frost }}>OUTSIDE THE SYSTEM</div>
    </Fix>
  );
};

/** 107: independent, outside the system, tested regularly. */
const Shot107: React.FC = () => {
  const f = useCurrentFrame();
  const rows = ["INDEPENDENT", "OUTSIDE THE SYSTEM", "TESTED REGULARLY"];
  const ats = [cueFrame("S188:Independent"), cueFrame("S188:outside"), cueFrame("S188:tested")].map((c) => c - shotByNumber(107).from);
  return (
    <Dark>
      {rows.map((r, i) => (
        <div key={r} style={{ position: "absolute", left: 520, top: 300 + i * 170, display: "flex", alignItems: "center", gap: 36, opacity: ramp(f, ats[i] - 4, ats[i] + 6) }}>
          <div style={{ width: 90, height: 90, border: "5px solid #fff", display: "flex", justifyContent: "center", alignItems: "center", fontSize: 70, color: AI.green }}>✓</div>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 58, color: W, letterSpacing: 3 }}>{r}</div>
        </div>
      ))}
    </Dark>
  );
};

/** 108: 4, watch for collusion: a monitor spots a hidden handshake. */
const Shot108: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(108, 0);
  return (
    <Fix k={4} title="WATCH FOR COLLUSION" p={ramp(f, 2, 12)}>
      <div style={{ position: "absolute", left: 460, top: 640, translate: "-50% -50%" }}>
        <ChipIcon size={200} face="A" />
      </div>
      <div style={{ position: "absolute", left: 1460, top: 640, translate: "-50% -50%" }}>
        <ChipIcon size={200} face="B" />
      </div>
      <PacketStream x1={580} y1={640} x2={1340} y2={640} mode="orange" t={f / 30} n={6} lift={60} />
      <div style={{ position: "absolute", left: 960, top: 420, translate: "-50% -50%" }}>
        <EyeIcon size={200} scan={0} />
      </div>
      {f > b ? (
        <>
          <div style={{ position: "absolute", left: 960, top: 600, translate: "-50% -50%", width: 360, height: 150, border: `6px solid ${AI.red}`, borderRadius: 20, opacity: ramp(f, b, b + 8) }} />
          <div style={{ position: "absolute", left: 960, top: 800, translate: "-50% -50%", fontFamily: fonts.mono, fontWeight: 700, fontSize: 44, color: AI.red, background: "rgba(0,0,0,0.75)", padding: "6px 20px", opacity: ramp(f, b + 6, b + 14) }}>⚑ HIDDEN HANDSHAKE FLAGGED</div>
        </>
      ) : null}
    </Fix>
  );
};

/** 109: 5, test the most powerful models before they ship. */
const Shot109: React.FC = () => {
  const f = useCurrentFrame();
  const mv = ramp(f, 30, 100);
  return (
    <Fix k={5} title="TEST BEFORE THEY SHIP" p={ramp(f, 2, 12)}>
      <div style={{ position: "absolute", left: 300, right: 300, top: 760, height: 16, background: "#cfd6e4", border: "3px solid #000" }} />
      <div style={{ position: "absolute", left: 960, top: 560, translate: "-50% -50%", width: 320, height: 200, border: "5px dashed #fff", fontFamily: fonts.mono, fontWeight: 700, fontSize: 34, color: W, display: "flex", justifyContent: "center", alignItems: "flex-start", paddingTop: 10 }}>INDEPENDENT TEST</div>
      <div style={{ position: "absolute", left: 1560, top: 600, translate: "-50% -50%", width: 160, height: 300, border: "6px solid #fff", fontFamily: fonts.mono, fontWeight: 700, fontSize: 34, color: W, display: "flex", justifyContent: "center", alignItems: "center", writingMode: "vertical-rl" }}>SHIP</div>
      <div style={{ position: "absolute", left: interpolate(mv, [0, 0.5, 0.6, 1], [400, 960, 960, 1380]), top: 640, translate: "-50% -50%" }}>
        <ChipIcon size={160} />
        <div style={{ position: "absolute", right: -20, top: -20, fontSize: 60, color: AI.green, opacity: ramp(mv, 0.55, 0.6) }}>✓</div>
      </div>
    </Fix>
  );
};

/** 110: Microsoft asks Congress to act in the first half of 2027. */
const Shot110: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Dark>
      <PaperCard p={ramp(f, 2, 14)} top="BLOG POST · MICROSOFT · DECEMBER 8, 2026" title="Asks Congress to pass bipartisan AI safety legislation in the first half of 2027" y={440} size={66} />
    </Dark>
  );
};

/** 111: 6, keep a plan B; essentials by hand. */
const Shot111: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(111, 0);
  return (
    <Fix k={6} title="KEEP A PLAN B" p={ramp(f, 2, 12)}>
      <div style={{ position: "absolute", left: 700, top: 620, translate: "-50% -50%", display: "flex", gap: 40, opacity: ramp(f, 10, 20) }}>
        <div style={{ width: 240, height: 300, background: AI.paper, border: "5px solid #000", padding: 20, fontFamily: fonts.mono, fontWeight: 700, fontSize: 28 }}>
          MANUAL
          <br />
          (BY HAND)
          {[0, 1, 2, 3].map((k) => (
            <div key={k} style={{ height: 8, background: "#999", marginTop: 20, width: `${90 - k * 12}%` }} />
          ))}
        </div>
        <div style={{ width: 220, height: 300, background: "#b88a52", border: "5px solid #000", padding: 20, fontFamily: fonts.mono, fontSize: 24 }}>
          {["☐ payroll", "☐ shipping", "☐ support"].map((t, i) => (
            <div key={t} style={{ marginTop: 20 }}>
              {ramp(f, b + i * 12, b + i * 12 + 6) > 0.5 ? t.replace("☐", "☑") : t}
            </div>
          ))}
        </div>
      </div>
      {f > b ? (
        <TopTag from={b} size={44} color={AI.green} top={860}>
          ESSENTIALS BY HAND · SLOWLY · FOR A FEW WEEKS
        </TopTag>
      ) : null}
    </Fix>
  );
};

/** 112: the machines aren't plotting; not yet. */
const Shot112: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(112, 0);
  return (
    <AbsoluteFill>
      <CityShot d={shotLen(112) + shotLen(113)} mood="dusk" t0={540} from={{ position: [26, 46, 52], target: [0, 10, 0], fov: 40 }} to={CAM.high} link={(l) => ({ mode: l.k % 2 ? "white" : "orange" })} chip={() => ({ color: CHIP.cyan, glow: 1 })} />
      <AbsoluteFill style={{ background: "rgba(5,8,20,0.3)" }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", gap: 20, paddingBottom: 100 }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 96, color: W, opacity: ramp(f, 2, 12), textShadow: "0 6px 24px rgba(0,0,0,0.7)" }}>THE MACHINES AREN'T PLOTTING</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 110, color: colors.redBright, opacity: ramp(f, b - 2, b + 8), textShadow: "0 6px 24px rgba(0,0,0,0.7)" }}>NOT YET.</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** 113: pull back; the orange links turn back into readable white messages. */
const Shot113: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(113, 0);
  const off = shotLen(112);
  return (
    <AbsoluteFill>
      <CityShot d={off + shotLen(113)} f0={off} mood="dusk" t0={540} from={{ position: [26, 46, 52], target: [0, 10, 0], fov: 40 }} to={CAM.high} link={(l) => ({ mode: l.k % 2 && ramp(f, 10 + (l.k % 30) * 2, 16 + (l.k % 30) * 2) < 0.5 ? "orange" : "white" })} chip={() => ({ color: CHIP.cyan, glow: 1 })} />
      {f > b ? (
        <TopTag from={b} size={50} top={110}>
          KEEP IT READABLE
        </TopTag>
      ) : null}
    </AbsoluteFill>
  );
};

/** 114: end card: like and subscribe demo, thanks, then the 20 s end screen. */
const Shot114: React.FC = () => {
  const f = useCurrentFrame();
  const s = shotByNumber(114);
  const b = beatAt(114, 0);
  const clickAt = (cue: string) => cueFrame(cue) - s.from;
  const end = shotLen(114);
  const demoOut = ramp(f, b + 40, b + 60);
  const fadeOut = 1 - ramp(f, end - 60, end - 10);
  return (
    <AbsoluteFill style={{ opacity: fadeOut }}>
      <CityShot d={end} mood="night" t0={600} from={CAM.higher} to={{ position: [110, 140, 150], target: [0, 0, 0], fov: 40 }} link={() => ({ mode: "white", speed: 0.5 })} chip={() => ({ color: CHIP.cyan, glow: 0.8 })} win={0.6} />
      <AbsoluteFill style={{ background: "rgba(5,8,20,0.45)" }} />
      <AbsoluteFill style={{ opacity: 1 - demoOut }}>
        <LikeSubscribe g={f} clicks={[clickAt("S199:like"), clickAt("S199:subscribe"), clickAt("S200:helps")]} title="THANKS FOR WATCHING" />
      </AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 380, opacity: demoOut }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 90, color: W, letterSpacing: 3 }}>THANKS FOR WATCHING</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const CH7: Record<number, React.FC> = { 91: Shot91, 92: Shot92, 93: Shot93, 94: Shot94, 95: Shot95, 96: Shot96, 97: Shot97, 98: Shot98, 99: Shot99, 100: Shot100, 101: Shot101, 102: Shot102, 103: Shot103, 104: Shot104, 105: Shot105, 106: Shot106, 107: Shot107, 108: Shot108, 109: Shot109, 110: Shot110, 111: Shot111, 112: Shot112, 113: Shot113, 114: Shot114 };
export const _u7 = [PaperCard];
