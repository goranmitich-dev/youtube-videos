import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { rand } from "../../gimli/three/toon";
import { useEnter } from "../../grid/ui";
import { CrossOut } from "../../orbit/icons";
import { AI, Bar, Bubble, ChipIcon, CircuitBg, EyeIcon, NumberWall, PacketStream, PaperCard, Terminal } from "../icons";
import { colors, fonts } from "../theme";
import { Building, CAM, CameraSpec, CHIP, chipPos, CityShot, LinkMode, linkBetween, NAMED, toScreen } from "../three/City";
import { SectionCard, Stamp } from "../ui";
import { at, beatAt, ramp, shotLen, TopTag } from "./common";

const W = AI.white;

/** A label pinned above a 3D point. */
export const Pin3D: React.FC<{ cam: CameraSpec; p: [number, number, number]; text: string; from?: number; color?: string; f: number; dy?: number }> = ({ cam, p, text, from = 0, color = W, f, dy = -70 }) => {
  const [x, y] = toScreen(cam, p);
  const o = ramp(f, from, from + 10);
  return (
    <div style={{ position: "absolute", left: x, top: y + dy, translate: "-50% -100%", opacity: o }}>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, letterSpacing: 3, color, background: "rgba(0,0,0,0.75)", border: "1px solid rgba(255,255,255,0.3)", padding: "6px 18px", whiteSpace: "nowrap" }}>{text}</div>
      <div style={{ width: 3, height: Math.abs(dy) - 10, background: color, margin: "0 auto", opacity: 0.7 }} />
    </div>
  );
};

/** Only the given pairs are linked (in the given mode); everything else is quiet. */
export const only =
  (pairs: [Building, Building, LinkMode, number?][], rest: LinkMode = "off") =>
  (l: ReturnType<typeof linkBetween>) => {
    for (const [a, b, mode, p] of pairs) if (l === linkBetween(a, b)) return { mode, p: p ?? 1 };
    return { mode: rest };
  };

const chipOn = (set: Building[], color = CHIP.cyan) => (b: Building) => ({ color: set.includes(b) ? color : CHIP.cyan, glow: set.includes(b) ? 1 : 0.45 });

/** 10: section title. */
const Shot10: React.FC = () => (
  <CircuitBg>
    <SectionCard text="A WORLD FULL OF AGENTS" from={4} />
  </CircuitBg>
);

/** 11: chatbot answers / agent acts. */
const Shot11: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(11, 0);
  const a1 = useEnter(4, 200, 14);
  const a2 = ramp(f, b - 2, b + 10);
  return (
    <CircuitBg>
      <div style={{ position: "absolute", left: 960, top: 120, bottom: 260, width: 4, background: "rgba(255,255,255,0.2)" }} />
      <div style={{ position: "absolute", left: 480, top: 430, translate: "-50% -50%", opacity: a1, display: "flex", flexDirection: "column", alignItems: "center", gap: 40 }}>
        <Bubble size={44}>Your flight leaves at 9:40.</Bubble>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 56, color: W, letterSpacing: 4, marginTop: 40 }}>CHATBOT: ANSWERS</div>
      </div>
      <div style={{ position: "absolute", left: 1440, top: 430, translate: "-50% -50%", opacity: a2, display: "flex", flexDirection: "column", alignItems: "center", gap: 20 }}>
        <ChipIcon size={220} arms={ramp(f, b + 4, b + 20)} color={AI.cyan} />
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 56, color: AI.cyan, letterSpacing: 4 }}>AGENT: ACTS</div>
      </div>
    </CircuitBg>
  );
};

const TaskIcon: React.FC<{ kind: number }> = ({ kind }) => (
  <svg width={150} height={150} viewBox="0 0 100 100">
    {kind === 0 ? <path d="M10 55 L45 50 L65 18 L74 20 L64 50 L88 48 L94 56 L64 60 L74 88 L65 90 L45 62 L12 62 Z" fill={W} stroke="#000" strokeWidth={3} /> : null}
    {kind === 1 ? (
      <g>
        <rect x={18} y={8} width={64} height={84} fill={AI.paper} stroke="#000" strokeWidth={4} />
        <text x={50} y={60} textAnchor="middle" fontFamily={fonts.mono} fontWeight={700} fontSize={34} fill="#000">
          $
        </text>
      </g>
    ) : null}
    {kind === 2 ? (
      <g>
        <rect x={6} y={16} width={88} height={68} rx={6} fill="#0b1020" stroke={W} strokeWidth={4} />
        <text x={50} y={60} textAnchor="middle" fontFamily={fonts.mono} fontWeight={700} fontSize={30} fill={AI.green}>
          {"</>"}
        </text>
      </g>
    ) : null}
    {kind === 3 ? <path d="M50 6 Q72 26 70 62 L30 62 Q28 26 50 6 Z M30 62 L18 80 L34 72 M70 62 L82 80 L66 72 M42 66 L50 94 L58 66" fill={W} stroke="#000" strokeWidth={3} /> : null}
  </svg>
);

/** 12: books, pays, writes, ships. */
const Shot12: React.FC = () => {
  const f = useCurrentFrame();
  const n = 12;
  const cues = ["S23:flight", "S23:invoice", "S23:code", "S23:ships"];
  const labels = ["BOOKS", "PAYS", "WRITES", "SHIPS"];
  return (
    <CircuitBg>
      <div style={{ position: "absolute", left: 960, top: 180, translate: "-50% 0" }}>
        <ChipIcon size={170} arms={1} />
      </div>
      {cues.map((c, i) => {
        const a = at(n, c) - 4;
        const p = ramp(f, a, a + 10);
        const x = 960 + (i - 1.5) * 360;
        return (
          <div key={c} style={{ position: "absolute", left: x, top: 640, translate: "-50% -50%", opacity: p, scale: String(0.7 + 0.3 * p), display: "flex", flexDirection: "column", alignItems: "center" }}>
            <TaskIcon kind={i} />
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: W, letterSpacing: 4, marginTop: 12 }}>{labels[i]}</div>
            <div style={{ position: "absolute", top: -30, right: -10, fontSize: 60, color: AI.green, opacity: ramp(f, a + 8, a + 14) }}>✓</div>
          </div>
        );
      })}
    </CircuitBg>
  );
};

/** 13: street level; the agent sends a message to the building across the way. */
const Shot13: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(13, 0);
  const A = NAMED.officeA;
  const B = NAMED.officeB;
  const from: CameraSpec = { position: [A.x - 12, A.h + 6, A.z + 30], target: [A.x, A.h, A.z], fov: 40 };
  const to = CAM.between(A, B, 40, 12);
  return (
    <CityShot
      d={shotLen(13)}
      mood="dusk"
      t0={70}
      from={from}
      to={to}
      link={only([[A, B, "white", ramp(f, b - 10, b + 20)]])}
      chip={chipOn([A, B])}
      overlay={(cam, g) => (
        <>
          <Pin3D cam={cam} p={chipPos(A)} text="AGENT" f={g} from={10} />
          <Pin3D cam={cam} p={chipPos(B)} text="ANOTHER AGENT" f={g} from={b} color={AI.cyan} />
        </>
      )}
    />
  );
};

/** 14 / 15: two named buildings trading white messages. */
const Pair: React.FC<{ n: number; a: Building; b: Building; la: string; lb: string; t0: number }> = ({ n, a, b, la, lb, t0 }) => {
  const cam = CAM.between(a, b, 46, 16);
  const to: CameraSpec = { ...cam, position: [cam.position[0] * 0.92 + a.x * 0.08, cam.position[1] - 2, cam.position[2] * 0.92 + a.z * 0.08] };
  return (
    <CityShot
      d={shotLen(n)}
      mood="dusk"
      t0={t0}
      from={cam}
      to={to}
      link={only([[a, b, "white"]])}
      chip={chipOn([a, b])}
      overlay={(c, g) => (
        <>
          <Pin3D cam={c} p={chipPos(a)} text={la} f={g} from={4} />
          <Pin3D cam={c} p={chipPos(b)} text={lb} f={g} from={10} />
        </>
      )}
    />
  );
};
const Shot14: React.FC = () => <Pair n={14} a={NAMED.bank} b={NAMED.store} la="BANK" lb="STORE" t0={10} />;
const Shot15: React.FC = () => <Pair n={15} a={NAMED.factory} b={NAMED.shipping} la="FACTORY" lb="SHIPPING" t0={30} />;

const LOG = [
  { who: "AGENT A", text: "Can you ship 400 units by Friday?" },
  { who: "AGENT B", text: "Yes. $12.40 each, delivered." },
  { who: "AGENT A", text: "Confirmed. Sending the order now." },
];

/** 16: a readable chat log; slow and expensive; every word costs. */
const Shot16: React.FC = () => {
  const f = useCurrentFrame();
  const [b1, b2] = [beatAt(16, 0), beatAt(16, 1)];
  const meters = ramp(f, b1, b1 + 12);
  const tags = ramp(f, b2, b2 + 30);
  return (
    <CircuitBg>
      <Terminal x={720} y={400} w={1140} size={38} title="agent-to-agent · plain English" lines={LOG.map((l, i) => ({ text: `${l.who}: ${l.text}`, at: 6 + i * 26, color: i % 2 ? AI.cyan : W }))} />
      {tags > 0
        ? Array.from({ length: 14 }, (_, k) => (
            <div key={k} style={{ position: "absolute", left: 210 + (k % 7) * 150, top: 528 + Math.floor(k / 7) * 40, fontFamily: fonts.mono, fontSize: 22, fontWeight: 700, color: "#000", background: colors.gold, padding: "1px 6px", border: "2px solid #000", opacity: ramp(f, b2 + k * 2, b2 + k * 2 + 6), rotate: `${(rand(k) - 0.5) * 16}deg` }}>
              $0.0{1 + (k % 8)}
            </div>
          ))
        : null}
      <div style={{ position: "absolute", left: 1400, top: 220, width: 400, opacity: meters }}>
        {["SLOW", "EXPENSIVE"].map((t, i) => (
          <div key={t} style={{ marginBottom: 46 }}>
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: AI.orange, letterSpacing: 4 }}>{t}</div>
            <div style={{ width: 380, height: 34, border: "3px solid #fff", marginTop: 10 }}>
              <div style={{ width: `${ramp(f, b1 + i * 8, b1 + 50 + i * 8) * (i ? 80 : 70)}%`, height: "100%", background: AI.orange }} />
            </div>
          </div>
        ))}
      </div>
      {tags > 0 ? (
        <TopTag from={b2 + 6} size={46} color={colors.gold} top={760}>
          EVERY WORD COSTS COMPUTE
        </TopTag>
      ) : null}
    </CircuitBg>
  );
};

/** 17: researchers ask: why use words at all? */
const Shot17: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(17, 0);
  const p = useEnter(4);
  return (
    <CircuitBg>
      <div style={{ position: "absolute", left: 960, top: 300, translate: "-50% -50%", opacity: p * (1 - 0.5 * ramp(f, b, b + 10)) }}>
        <svg width={260} height={300} viewBox="0 0 100 120">
          <circle cx={50} cy={45} r={32} fill={colors.gold} stroke="#000" strokeWidth={4} opacity={0.6 + 0.4 * Math.sin(f / 6) ** 2} />
          <rect x={36} y={76} width={28} height={22} fill="#9aa3b5" stroke="#000" strokeWidth={4} />
          {[0, 1, 2, 3, 4].map((k) => {
            const a = -Math.PI / 2 + (k - 2) * 0.55;
            return <line key={k} x1={50 + Math.cos(a) * 40} y1={45 + Math.sin(a) * 40} x2={50 + Math.cos(a) * 52} y2={45 + Math.sin(a) * 52} stroke={colors.gold} strokeWidth={5} strokeLinecap="round" />;
          })}
        </svg>
      </div>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 260 }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 110, color: W, opacity: ramp(f, b - 2, b + 10), scale: String(0.94 + 0.06 * ramp(f, b - 2, b + 10)) }}>WHY USE WORDS AT ALL?</div>
      </AbsoluteFill>
    </CircuitBg>
  );
};

/** 18: inside a model: every thought is a long list of numbers. */
const Shot18: React.FC = () => {
  const f = useCurrentFrame();
  const z = ramp(f, 0, 34);
  return (
    <CircuitBg>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: 1 - z }}>
        <div style={{ scale: String(1 + z * 6) }}>
          <ChipIcon size={260} />
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: ramp(f, 12, 36), justifyContent: "center", alignItems: "center" }}>
        <NumberWall rows={16} cols={52} size={36} color={AI.cyan} p={ramp(f, 12, 60)} scroll={f / 8} seed={3} />
      </AbsoluteFill>
      <TopTag from={44} size={46} color={AI.cyan}>
        EVERY THOUGHT = A LIST OF NUMBERS
      </TopTag>
    </CircuitBg>
  );
};

/** A box in a pipeline diagram. */
const Box: React.FC<{ x: number; y: number; children: React.ReactNode; p: number; color?: string; w?: number }> = ({ x, y, children, p, color = W, w = 360 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, translate: "-50% -50%", opacity: p, border: `4px solid ${color}`, background: "rgba(8,12,24,0.9)", padding: "26px 10px", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, letterSpacing: 3, color }}>{children}</div>
);

/** 19: numbers -> translate -> words; then skip the translation. */
const Shot19: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(19, 0);
  const skip = ramp(f, b, b + 16);
  const t = f / 30;
  return (
    <CircuitBg>
      <AbsoluteFill style={{ opacity: 1 - ramp(f, b + 30, b + 44) }}>
        <Box x={330} y={430} p={ramp(f, 4, 14)} color={AI.cyan}>
          <NumberWall rows={3} cols={12} size={30} color={AI.cyan} seed={8} />
        </Box>
        <Box x={960} y={430} p={ramp(f, 20, 30)} color={colors.gold}>
          TRANSLATE
        </Box>
        <Box x={1590} y={430} p={ramp(f, 36, 46)}>
          WORDS
          <div style={{ fontSize: 26, color: colors.frost, marginTop: 6 }}>(for us)</div>
        </Box>
        {[0, 1].map((k) => (
          <div key={k} style={{ position: "absolute", left: 560 + k * 630, top: 410, fontSize: 70, color: W, opacity: ramp(f, 26 + k * 16, 34 + k * 16) }}>
            →
          </div>
        ))}
        <div style={{ position: "absolute", left: 960, top: 430, translate: "-50% -50%", opacity: skip }}>
          <CrossOut size={300} p={skip} />
        </div>
        <TopTag from={44} size={44} color={colors.gold} top={640}>
          WORDS = THE TRANSLATION FOR US
        </TopTag>
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: ramp(f, b + 34, b + 48) }}>
        <div style={{ position: "absolute", left: 360, top: 430, translate: "-50% -50%" }}>
          <ChipIcon size={240} color={AI.cyan} />
        </div>
        <div style={{ position: "absolute", left: 1560, top: 430, translate: "-50% -50%" }}>
          <ChipIcon size={240} color={AI.cyan} />
        </div>
        <PacketStream x1={480} y1={430} x2={1440} y2={430} mode="orange" t={t} n={7} lift={60} />
        <TopTag from={b + 40} size={50} color={AI.orange} top={680}>
          SKIP THE TRANSLATION
        </TopTag>
      </AbsoluteFill>
    </CircuitBg>
  );
};

/** 20: the paper; agents share internal states directly, no text. */
const Shot20: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(20, 0);
  const swap = ramp(f, b - 6, b + 10);
  return (
    <CircuitBg>
      <AbsoluteFill style={{ opacity: 1 - swap }}>
        <PaperCard p={useEnter(4, 200, 16)} top="RESEARCH PAPER · NOVEMBER 2025" title="Latent Collaboration in Multi-Agent Systems" sub="Agents share their internal states directly, no text" y={420} size={78} />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: swap }}>
        <div style={{ position: "absolute", left: 400, top: 440, translate: "-50% -50%" }}>
          <ChipIcon size={240} />
        </div>
        <div style={{ position: "absolute", left: 1520, top: 440, translate: "-50% -50%" }}>
          <ChipIcon size={240} />
        </div>
        <div style={{ position: "absolute", left: 540, top: 425, width: 840, height: 30, background: `linear-gradient(90deg, ${AI.orange}, #ffcf7a, ${AI.orange})`, backgroundSize: "200px 30px", backgroundPositionX: f * 8, border: "3px solid #000", boxShadow: `0 0 30px ${AI.orange}` }} />
        <div style={{ position: "absolute", left: 960, top: 300, translate: "-50% -50%" }}>
          <Bubble size={36}>Hi! Here's my plan…</Bubble>
          <div style={{ position: "absolute", inset: -20 }}>
            <CrossOut size={260} p={ramp(f, b + 10, b + 20)} />
          </div>
        </div>
        <TopTag from={b + 14} size={54} color={AI.orange} top={640}>
          NO TEXT
        </TopTag>
      </AbsoluteFill>
    </CircuitBg>
  );
};

/** 21: results bars. */
const Shot21: React.FC = () => {
  const f = useCurrentFrame();
  const [b1, b2] = [beatAt(21, 0), beatAt(21, 1)];
  return (
    <CircuitBg>
      <TopTag from={2} size={44} color={colors.frost}>
        LATENT VS. TEXT (RESEARCH RESULTS)
      </TopTag>
      <Bar label="SPEED" value="~4× FASTER" p={ramp(f, 6, 30)} frac={1} y={260} color={AI.orange} />
      <Bar label="WORDS (TOKENS) USED" value="UP TO 80% FEWER" p={ramp(f, b1, b1 + 24)} frac={0.2} y={450} color={AI.cyan} />
      <Bar label="ACCURACY" value="SLIGHTLY HIGHER" p={ramp(f, b2, b2 + 24)} frac={0.78} y={640} color={AI.green} />
    </CircuitBg>
  );
};

/** 22: the chat log dissolves into numbers: NEURALESE; not a secret code. */
const Shot22: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(22, 0);
  const d = ramp(f, 0, 30);
  return (
    <CircuitBg>
      <AbsoluteFill style={{ opacity: 1 - d }}>
        <Terminal x={960} y={420} w={1140} size={38} title="agent-to-agent" lines={LOG.map((l) => ({ text: `${l.who}: ${l.text}`, at: -200 }))} />
      </AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 140, opacity: d }}>
        <NumberWall rows={10} cols={46} size={36} p={d} scroll={f / 6} seed={11} />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 0, right: 0, top: 120, textAlign: "center", fontFamily: fonts.mono, fontWeight: 700, fontSize: 110, color: AI.orange, letterSpacing: 14, textShadow: `0 0 26px ${AI.orange}`, opacity: ramp(f, 14, 26) }}>NEURALESE</div>
      <div style={{ position: "absolute", left: 960, top: 800, translate: "-50% -50%", opacity: ramp(f, b - 2, b + 10), display: "flex", alignItems: "center", gap: 30 }}>
        <div style={{ position: "relative" }}>
          <svg width={110} height={110} viewBox="0 0 100 100">
            <circle cx={50} cy={50} r={40} fill="none" stroke={W} strokeWidth={6} />
            <circle cx={50} cy={50} r={22} fill="none" stroke={W} strokeWidth={4} />
            <text x={50} y={58} textAnchor="middle" fontFamily={fonts.mono} fontSize={22} fill={W} fontWeight={700}>
              A=7
            </text>
          </svg>
          <div style={{ position: "absolute", inset: 0 }}>
            <CrossOut size={110} p={ramp(f, b + 4, b + 12)} />
          </div>
        </div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 50, color: W, letterSpacing: 4, background: "rgba(0,0,0,0.7)", padding: "8px 22px" }}>NOT A SECRET CODE</div>
      </div>
    </CircuitBg>
  );
};

/** 23: footnote: the term is older. */
const Shot23: React.FC = () => (
  <CircuitBg>
    <PaperCard p={useEnter(4, 200, 16)} top="FOOTNOTE · RESEARCH PAPER · 2017" title={'"Translating Neuralese"'} sub="UC Berkeley: the name for how AI agents talk in numbers" y={420} size={92} w={1100} rot={1} />
    <TopTag from={20} size={40} color={colors.frost} top={720}>
      JUST THE MACHINES' OWN WORKING LANGUAGE
    </TopTag>
  </CircuitBg>
);

/** 24: the office tower at dusk; approved by lunch. */
const Shot24: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(24, 0);
  const T = NAMED.tower;
  const ov = ramp(f, b - 4, b + 10);
  return (
    <AbsoluteFill>
      <CityShot d={shotLen(24)} mood="dusk" t0={90} from={{ position: [T.x + 46, T.h + 18, T.z + 58], target: [T.x, T.h * 0.6, T.z], fov: 40 }} to={{ position: [T.x + 38, T.h + 12, T.z + 46], target: [T.x, T.h * 0.6, T.z], fov: 40 }} link={() => ({ mode: "white" })} chip={() => ({ color: CHIP.cyan, glow: 0.7 })} />
      <AbsoluteFill style={{ background: `rgba(6,10,22,${0.6 * ov})` }} />
      <div style={{ position: "absolute", left: 960, top: 420, translate: "-50% -50%", opacity: ov, scale: String(0.9 + 0.1 * ov) }}>
        <div style={{ width: 640, height: 420, background: "#d9b56b", border: "5px solid #000", borderRadius: "0 18px 18px 18px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center" }}>
          <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 48, color: "#2a2010" }}>PROJECT: LATENT MODE</div>
          <div style={{ fontFamily: fonts.mono, fontSize: 34, color: "#2a2010", marginTop: 14 }}>~4× faster</div>
        </div>
        <div style={{ position: "absolute", right: -160, top: -60, fontFamily: fonts.mono, fontWeight: 700, fontSize: 60, color: W, background: "rgba(0,0,0,0.8)", padding: "8px 20px", border: "2px solid #fff" }}>11:58</div>
      </div>
      {ov > 0 ? <Stamp text="APPROVED" at={b + 16} x={1010} y={460} size={90} color={AI.green} /> : null}
    </AbsoluteFill>
  );
};

/** 25: THE CATCH. */
const Shot25: React.FC = () => (
  <CircuitBg>
    <SectionCard text="THE CATCH" from={2} />
  </CircuitBg>
);

/** A window frame (2D) we look through at the messages. */
const WindowFrame: React.FC<{ p: number; fog?: number }> = ({ p, fog = 0 }) => (
  <div style={{ position: "absolute", left: 960, top: 420, width: 900, height: 540, translate: "-50% -50%", opacity: p }}>
    <div style={{ position: "absolute", inset: 0, border: "26px solid #6b4a2c", boxShadow: "inset 0 0 0 6px #000, 0 0 0 6px #000, 14px 16px 0 rgba(0,0,0,0.4)" }} />
    <div style={{ position: "absolute", left: "50%", top: 0, bottom: 0, width: 18, translate: "-50% 0", background: "#6b4a2c", border: "4px solid #000" }} />
    <div style={{ position: "absolute", top: "50%", left: 0, right: 0, height: 18, translate: "0 -50%", background: "#6b4a2c", border: "4px solid #000" }} />
    <div style={{ position: "absolute", inset: 26, background: `rgba(190,200,215,${0.92 * fog})`, backdropFilter: fog > 0 ? `blur(${fog * 8}px)` : undefined }} />
  </div>
);

const winCam = (): CameraSpec => CAM.between(NAMED.officeA, NAMED.officeB, 30, 6);

/** 26: through the only window: we can read the text. */
const Shot26: React.FC = () => {
  const f = useCurrentFrame();
  const A = NAMED.officeA;
  const B = NAMED.officeB;
  return (
    <AbsoluteFill>
      <CityShot d={shotLen(26) + shotLen(27) + shotLen(28)} mood="dusk" t0={120} from={winCam()} link={only([[A, B, "white"]], "white")} chip={chipOn([A, B])} />
      <WindowFrame p={ramp(f, 4, 16)} />
      <div style={{ position: "absolute", left: 960, top: 420, translate: "-50% -50%", opacity: ramp(f, 20, 30) }}>
        <Bubble size={36}>Ship 400 units by Friday?</Bubble>
      </div>
      <TopTag from={30} size={46} top={760}>
        THE ONLY WINDOW: THE TEXT
      </TopTag>
    </AbsoluteFill>
  );
};

/** 27: who reads the text: safety teams, monitors, lawyers. */
const Shot27: React.FC = () => {
  const f = useCurrentFrame();
  const ats = [4, beatAt(27, 0), beatAt(27, 1)];
  const items = [
    { label: "SAFETY TEAMS READ LOGS", icon: <svg width={160} height={160} viewBox="0 0 100 100"><rect x={14} y={8} width={60} height={80} fill={AI.paper} stroke="#000" strokeWidth={4} />{[24, 36, 48, 60].map((y) => <rect key={y} x={22} y={y} width={44} height={5} fill="#777" />)}<circle cx={66} cy={64} r={16} fill="none" stroke={colors.gold} strokeWidth={6} /><line x1={77} y1={75} x2={92} y2={90} stroke={colors.gold} strokeWidth={8} /></svg> },
    { label: "MONITORS SCAN MESSAGES", icon: <EyeIcon size={180} scan={f / 50} /> },
    { label: "LAWYERS SUBPOENA CHATS", icon: <svg width={160} height={160} viewBox="0 0 100 100"><rect x={10} y={20} width={56} height={70} fill={AI.paper} stroke="#000" strokeWidth={4} /><g transform="rotate(-30 70 40)"><rect x={52} y={22} width={40} height={18} fill="#8a5a3a" stroke="#000" strokeWidth={4} /><rect x={69} y={40} width={6} height={40} fill="#8a5a3a" stroke="#000" strokeWidth={3} /></g></svg> },
  ];
  return (
    <CircuitBg>
      {items.map((it, i) => {
        const p = ramp(f, ats[i], ats[i] + 12);
        return (
          <div key={i} style={{ position: "absolute", left: 960 + (i - 1) * 560, top: 440, translate: "-50% -50%", opacity: p, scale: String(0.8 + 0.2 * p), display: "flex", flexDirection: "column", alignItems: "center", gap: 20 }}>
            <div style={{ height: 180, display: "flex", alignItems: "center" }}>{it.icon}</div>
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: W, letterSpacing: 2, textAlign: "center", width: 480 }}>{it.label}</div>
          </div>
        );
      })}
    </CircuitBg>
  );
};

/** 28: the messages turn to numbers; the window fogs over. */
const Shot28: React.FC = () => {
  const f = useCurrentFrame();
  const A = NAMED.officeA;
  const B = NAMED.officeB;
  const sw = ramp(f, 4, 30);
  const off = shotLen(26) + shotLen(27);
  return (
    <AbsoluteFill>
      <CityShot d={off + shotLen(28)} f0={off} mood="dusk" t0={120} from={winCam()} link={(l) => (l === linkBetween(A, B) ? { mode: sw > 0.5 ? "orange" : "white" } : { mode: rand(l.k) < sw ? "orange" : "white" })} chip={(b) => ({ color: interpolate(sw, [0, 1], [0, 1]) > 0.5 ? CHIP.orange : CHIP.cyan, glow: b === A || b === B ? 1 : 0.5 })} />
      <WindowFrame p={1} fog={ramp(f, 24, 60)} />
      <div style={{ position: "absolute", left: 960, top: 420, translate: "-50% -50%", opacity: 1 - ramp(f, 6, 18) }}>
        <Bubble size={36}>Ship 400 units by Friday?</Bubble>
      </div>
      <div style={{ position: "absolute", left: 960, top: 420, translate: "-50% -50%", opacity: ramp(f, 8, 20) * (1 - ramp(f, 40, 60)) }}>
        <NumberWall rows={2} cols={18} size={36} seed={5} />
      </div>
      <TopTag from={20} size={46} color={AI.orange} top={760}>
        NEURALESE CLOSES THE WINDOW
      </TopTag>
    </AbsoluteFill>
  );
};

export const CH2: Record<number, React.FC> = { 10: Shot10, 11: Shot11, 12: Shot12, 13: Shot13, 14: Shot14, 15: Shot15, 16: Shot16, 17: Shot17, 18: Shot18, 19: Shot19, 20: Shot20, 21: Shot21, 22: Shot22, 23: Shot23, 24: Shot24, 25: Shot25, 26: Shot26, 27: Shot27, 28: Shot28 };
