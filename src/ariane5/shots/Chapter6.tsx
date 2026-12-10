import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Stamp } from "../../aiteam/ui";
import { rand } from "../../gimli/three/toon";
import { Scene3D } from "../../gimli/three/World";
import { Caption, Doc, HexDump, Mark, Navy, Person, SriBox, Term } from "../parts";
import { colors, fonts } from "../theme";
import { camAt, moodOf, Swamp } from "../three/Kourou";
import { at, beatAt, ramp, shotLen, TopTag } from "./common";

const OUT = "#0c0f18";

/** 85: map east of the pad; the debris zone fills in. */
const Shot85: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 14, 60);
  return (
    <Navy>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <path d="M 0 0 L 1300 0 Q 1240 200 1330 380 Q 1420 560 1350 760 Q 1290 920 1380 1080 L 0 1080 Z" fill="#2c5a3a" stroke="#cfd6e4" strokeWidth={5} />
        <path d="M 1300 0 Q 1240 200 1330 380 Q 1420 560 1350 760 Q 1290 920 1380 1080 L 1920 1080 L 1920 0 Z" fill="#1d4a63" />
        <ellipse cx={1000} cy={500} rx={260 * p} ry={150 * p} fill="rgba(255,75,62,0.28)" stroke={colors.alert} strokeWidth={5} strokeDasharray="14 10" />
        {Array.from({ length: 40 }, (_, i) => {
          const a = rand(i * 3) * Math.PI * 2;
          const r = Math.sqrt(rand(i * 3 + 1));
          return <circle key={i} cx={1000 + Math.cos(a) * r * 240 * p} cy={500 + Math.sin(a) * r * 135 * p} r={5} fill="#f3ecdc" opacity={p} />;
        })}
        <circle cx={620} cy={520} r={18} fill={colors.gold} stroke={OUT} strokeWidth={5} />
        <text x={620} y={580} fill={colors.gold} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} textAnchor="middle">
          LAUNCH PAD
        </text>
        <text x={1640} y={520} fill="#9cc4dc" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={32} textAnchor="middle">
          ATLANTIC
        </text>
        <path d="M 640 520 L 760 520" stroke={colors.gold} strokeWidth={5} />
        <path d="M 760 520 l -18 -10 l 0 20 Z" fill={colors.gold} />
        <text x={700} y={500} fill={colors.gold} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={26} textAnchor="middle">
          EAST
        </text>
      </svg>
      <TopTag from={at(85, "S110:twelve") - 4} size={44}>
        ~12 KM² / 4.6 SQ MI
      </TopTag>
    </Navy>
  );
};

/** 86: mangrove swamp with fragments. */
const Shot86: React.FC = () => {
  const f = useCurrentFrame();
  const M = moodOf("cloudy");
  const cam = camAt({ position: [60, 22, 80], target: [0, 0, -10], fov: 45 }, { position: [48, 18, 68], target: [0, 0, -10], fov: 45 }, shotLen(86), f);
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky={M.sky} fog={M.fog} fogRange={[80, 420]} sun={M.sun}>
        <Swamp />
      </Scene3D>
      <TopTag from={2} size={44}>
        MANGROVE SWAMP · SAVANNA
      </TopTag>
    </AbsoluteFill>
  );
};

/** A wading figure (toon capsule) and a small boat. */
const Wader: React.FC<{ p: [number, number, number]; c?: string }> = ({ p, c = "#e98a2a" }) => (
  <group position={p}>
    <mesh position={[0, 1.1, 0]}>
      <capsuleGeometry args={[0.45, 1.2, 4, 8]} />
      <meshToonMaterial color={c} />
    </mesh>
    <mesh position={[0, 2.3, 0]}>
      <sphereGeometry args={[0.38, 10, 8]} />
      <meshToonMaterial color="#c9a68a" />
    </mesh>
  </group>
);
const Boat: React.FC<{ p: [number, number, number] }> = ({ p }) => (
  <group position={p}>
    <mesh position={[0, 0.4, 0]}>
      <boxGeometry args={[6, 0.9, 2.2]} />
      <meshToonMaterial color="#7a8a96" />
    </mesh>
    <Wader p={[1.5, 0.6, 0]} c="#3f6aa8" />
  </group>
);

/** 87: a recovery team wading, a boat. */
const Shot87: React.FC = () => {
  const f = useCurrentFrame();
  const M = moodOf("cloudy");
  const w = f / 30;
  return (
    <Scene3D camera={{ position: [12, 4, 22], target: [0, 1.2, 2], fov: 44 }} sky={M.sky} fog={M.fog} fogRange={[80, 420]} sun={M.sun}>
      <Swamp />
      <Wader p={[-4 + w, -0.6, 4]} />
      <Wader p={[-1 + w, -0.6, 7]} />
      <Wader p={[2 + w, -0.6, 3]} />
      <Boat p={[-14 + w * 1.5, 0, -6]} />
    </Scene3D>
  );
};

/** 88: a muddy SRI box lifted out of the swamp. */
const Shot88: React.FC = () => {
  const f = useCurrentFrame();
  const lift = ramp(f, 10, 70);
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #8fa69a 0%, #6c8a72 45%, #3f5a44 100%)" }}>
      <div style={{ position: "absolute", left: 960, top: 760 - 300 * lift, translate: "-50% -50%" }}>
        <SriBox x={0} y={0} s={1.3} led="off" dark={0.3} label="SRI" />
        <svg width={460} height={200} style={{ position: "absolute", left: -230, top: 40 }}>
          <path d="M 40 60 Q 120 120 200 70 Q 300 140 420 60" fill="none" stroke="#5b4a34" strokeWidth={26} strokeLinecap="round" opacity={0.85} />
        </svg>
        <svg width={1400} height={1200} style={{ position: "absolute", left: -700, top: -300, overflow: "visible" }}>
          {/* Two hands in blue work gloves, orange sleeves rising from the water: palm on the box edge, four fingers over the front, thumb over the top. */}
          {[-1, 1].map((d) => {
            const G = "#4f8fd8";
            return (
              <g key={d} transform={`translate(${700 + (d < 0 ? -186 : 212)} 300) scale(${d} 1)`}>
                <path d="M 420 900 Q 220 420 70 70" fill="none" stroke={OUT} strokeWidth={92} strokeLinecap="round" />
                <path d="M 420 900 Q 220 420 70 70" fill="none" stroke="#e9a23b" strokeWidth={78} strokeLinecap="round" />
                <rect x={30} y={40} width={84} height={44} rx={10} fill="#2f6fb5" stroke={OUT} strokeWidth={6} transform="rotate(-24 72 62)" />
                <rect x={2} y={-78} width={72} height={150} rx={32} fill={G} stroke={OUT} strokeWidth={6} />
                {[0, 1, 2, 3].map((i) => (
                  <rect key={i} x={-62 + i * 4} y={-62 + i * 34} width={92 - i * 4} height={30} rx={15} fill={G} stroke={OUT} strokeWidth={6} />
                ))}
                <rect x={-46} y={-112} width={96} height={30} rx={15} fill={G} stroke={OUT} strokeWidth={6} transform="rotate(8 2 -97)" />
              </g>
            );
          })}
        </svg>
      </div>
      <div style={{ position: "absolute", left: 0, top: 760, width: 1920, height: 320, background: "rgba(55,80,60,0.85)" }} />
      <TopTag from={at(88, "S113:inertial") - 4} size={44}>
        BOTH SRIs RECOVERED
      </TopTag>
    </AbsoluteFill>
  );
};

/** 89: both boxes on a bench; memory readout. */
const Shot89: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(89, 0);
  const out = ramp(f, b - 6, b + 6);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: 1 - out }}>
        <div style={{ position: "absolute", left: 360, top: 680, width: 1200, height: 40, background: "#8a6a48", border: `5px solid ${OUT}` }} />
        <SriBox x={700} y={560} label="SRI 1" tag="FOUND" led="off" />
        <SriBox x={1220} y={560} label="SRI 2" tag="FOUND" led="off" />
      </AbsoluteFill>
      {f >= b - 6 ? (
        <AbsoluteFill style={{ opacity: out }}>
          <div style={{ position: "absolute", left: 960, top: 520, translate: "-50% -50%", padding: "26px 36px", background: colors.term, border: "2px solid rgba(255,255,255,0.25)", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", overflow: "hidden", height: 560 }}>
            <div style={{ translate: `0 ${-((f - b) * 2.4) % 200}px` }}>
              <HexDump rows={20} seed={5} size={30} />
            </div>
          </div>
          <TopTag from={b} size={44}>
            MEMORY READOUT
          </TopTag>
        </AbsoluteFill>
      ) : null}
    </Navy>
  );
};

/** 90: zoom into the Operand Error line. */
const Shot90: React.FC = () => {
  const f = useCurrentFrame();
  const z = ramp(f, 0, 40, 1, 1.9);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 520, translate: "-50% -50%", scale: String(z), padding: "26px 36px", background: colors.term, border: "2px solid rgba(255,255,255,0.25)" }}>
        <HexDump rows={9} seed={5} size={30} hl={4} />
        <div style={{ position: "absolute", left: 520, top: 196, fontFamily: fonts.mono, fontWeight: 600, fontSize: 28, color: colors.termRed, background: "rgba(0,0,0,0.85)", padding: "2px 12px", opacity: ramp(f, 20, 30) }}>← OPERAND ERROR</div>
      </div>
      <TopTag from={8} size={46}>
        THE WHOLE STORY
      </TopTag>
    </Navy>
  );
};

/** The inquiry report cover (plain text). */
const Report: React.FC<{ p?: number; ribbon?: number; x?: number; y?: number; s?: number }> = ({ p = 1, ribbon = 0, x = 960, y = 500, s = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: `-50% ${-50 + (1 - p) * 6}%`, scale: String(s), opacity: p, width: 760, height: 900, background: "#f4f1e8", border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "80px 70px", rotate: "-1deg" }}>
    <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: "#555", letterSpacing: 4 }}>PARIS · JULY 19, 1996</div>
    <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 84, color: colors.ink, lineHeight: 1.05, marginTop: 80 }}>ARIANE 5</div>
    <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 60, color: colors.ink, lineHeight: 1.1, marginTop: 10 }}>Flight 501 Failure</div>
    <div style={{ height: 6, background: colors.ink, margin: "50px 0" }} />
    <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: "#444", letterSpacing: 2, lineHeight: 1.4 }}>REPORT BY THE INQUIRY BOARD</div>
    {ribbon > 0 ? (
      <div style={{ position: "absolute", right: -40, top: 700, rotate: "12deg", opacity: ribbon, scale: String(0.7 + 0.3 * ribbon), padding: "16px 30px", background: colors.gold, border: `5px solid ${OUT}`, fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: OUT, whiteSpace: "nowrap" }}>★ MODEL FAILURE REPORT</div>
    ) : null}
  </div>
);

/** 91: the report; the chair. */
const Shot91: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Report p={ramp(f, 0, 14)} x={700} s={0.85} />
      <Caption x={1420} y={540} from={at(91, "S117:jacqueslouis") - 4} size={36}>
        CHAIR: JACQUES-LOUIS LIONS
      </Caption>
    </Navy>
  );
};

/** 92: calendar flips from June 4 to July 19, 1996. */
const Shot92: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 6, 50);
  const d = new Date(Date.UTC(1996, 5, 4 + Math.round(p * 45)));
  const mon = d.getUTCMonth() === 5 ? "JUNE" : "JULY";
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 500, translate: "-50% -50%", width: 520, background: "#f4f1e8", border: `5px solid ${OUT}`, boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", textAlign: "center" }}>
        <div style={{ background: colors.alert, color: "#fff", fontFamily: fonts.mono, fontWeight: 600, fontSize: 52, padding: "16px 0", letterSpacing: 6 }}>{mon} 1996</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 240, color: colors.ink, lineHeight: 1.2 }}>{d.getUTCDate()}</div>
      </div>
      <TopTag from={at(92, "S118:six") - 4} size={50} color={colors.gold}>
        6 WEEKS
      </TopTag>
    </Navy>
  );
};

/** 93: still a model failure report. */
const Shot93: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Report ribbon={ramp(f, at(93, "S119:clearest") - 4, at(93, "S119:clearest") + 8)} s={0.85} />
    </Navy>
  );
};

/** A chain card. */
const Card: React.FC<{ x: number; y: number; text: string; lit: number; color?: string; w?: number }> = ({ x, y, text, lit, color = colors.alert, w = 460 }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", width: w, padding: "34px 20px", background: lit > 0.5 ? "#2a1418" : "#1b2236", border: `7px solid ${lit > 0.5 ? color : "#56607a"}`, boxShadow: `12px 14px 0 rgba(0,0,0,0.45)${lit > 0.5 ? `, 0 0 30px ${color}` : ""}`, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, color: lit > 0.5 ? colors.white : "#7a8397", whiteSpace: "pre-line" }}>{text}</div>
);

/** 94: the cause chain; then deeper. */
const Shot94: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(94, 0);
  const z = ramp(f, b, b + 30, 1, 2.6);
  const cues = ["S120:unprotected", "S120:operand", "S120:two"].map((c) => at(94, c));
  return (
    <Navy>
      <AbsoluteFill style={{ scale: String(z), opacity: 1 - ramp(f, b + 10, b + 30) }}>
        {cues.map((c, i) => (
          <Card key={i} x={380 + i * 580} y={540} lit={f >= c ? 1 : 0} text={["UNPROTECTED\nCONVERSION", "OPERAND\nERROR", "2 SRIs\nDOWN"][i]} />
        ))}
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          {[0, 1].map((i) => (
            <g key={i} opacity={f >= cues[i + 1] ? 1 : 0.3}>
              <line x1={620 + i * 580} y1={540} x2={720 + i * 580} y2={540} stroke="#cfd6e4" strokeWidth={8} />
              <path d={`M ${730 + i * 580} 540 l -24 -16 l 0 32 Z`} fill="#cfd6e4" />
            </g>
          ))}
        </svg>
      </AbsoluteFill>
      {f >= b ? (
        <TopTag from={b + 14} size={48} color={colors.gold}>
          THE BOARD WENT DEEPER
        </TopTag>
      ) : null}
    </Navy>
  );
};

/** 95: the design rule. */
const Shot95: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <TopTag from={4} size={44}>
        DESIGN RULE
      </TopTag>
      <Doc y={540} w={1300} p={ramp(f, 0, 12)} title="SRI SPECIFICATION" rows={[{ text: "ANY ERROR = HARDWARE FAULT", at: 12, mark: "hl" }, { text: "→ SHUT THE BOX DOWN", at: 30 }, { text: "→ SWITCH TO THE BACKUP", at: 44 }]} size={46} />
    </Navy>
  );
};

/** Chip icon; cracked when `broken`. */
const Chip: React.FC<{ x: number; y: number; broken?: number; dim?: number; label?: string }> = ({ x, y, broken = 0, dim = 0, label }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: 1 - dim * 0.6 }}>
    <svg width={260} height={260} viewBox="0 0 260 260">
      {Array.from({ length: 5 }, (_, i) => (
        <g key={i} stroke="#cfd6e4" strokeWidth={8}>
          <line x1={60 + i * 35} y1={20} x2={60 + i * 35} y2={50} />
          <line x1={60 + i * 35} y1={210} x2={60 + i * 35} y2={240} />
          <line x1={20} y1={60 + i * 35} x2={50} y2={60 + i * 35} />
          <line x1={210} y1={60 + i * 35} x2={240} y2={60 + i * 35} />
        </g>
      ))}
      <rect x={50} y={50} width={160} height={160} rx={12} fill="#2b3344" stroke={OUT} strokeWidth={7} />
      {broken > 0 ? <path d="M 80 60 L 120 120 L 100 150 L 150 200" fill="none" stroke={colors.alert} strokeWidth={9} strokeDasharray={240} strokeDashoffset={240 * (1 - broken)} /> : null}
    </svg>
    {label ? <div style={{ position: "absolute", left: 130, top: 290, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: colors.white, whiteSpace: "nowrap" }}>{label}</div> : null}
  </div>
);

/** Dice icon. */
const Dice: React.FC<{ x: number; y: number; p: number; f: number; crossed?: number }> = ({ x, y, p, f, crossed = 0 }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p, rotate: `${Math.sin(f / 8) * 10}deg` }}>
    <svg width={180} height={180} viewBox="0 0 180 180">
      <rect x={20} y={20} width={140} height={140} rx={24} fill="#f4f1e8" stroke={OUT} strokeWidth={8} />
      {[
        [55, 55],
        [125, 55],
        [90, 90],
        [55, 125],
        [125, 125],
      ].map(([cx, cy], i) => (
        <circle key={i} cx={cx} cy={cy} r={12} fill={OUT} />
      ))}
      {crossed > 0 ? <path d="M 10 10 L 170 170 M 170 10 L 10 170" stroke={colors.alert} strokeWidth={14} strokeLinecap="round" opacity={crossed} /> : null}
    </svg>
  </div>
);

/** 96: a chip fails, the backup takes over; random hardware failure: OK. */
const Shot96: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(96, 0);
  const sw = at(96, "S123:switch");
  return (
    <Navy>
      <Chip x={600} y={480} broken={ramp(f, 10, 30)} dim={ramp(f, 30, 40)} label="CHIP A" />
      <Chip x={1180} y={480} label="CHIP B" />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <path d="M 720 300 Q 890 200 1060 300" fill="none" stroke={colors.ok} strokeWidth={8} strokeDasharray="16 12" opacity={ramp(f, sw - 6, sw + 6)} />
        <path d="M 1060 300 l -30 -4 l 14 -26 Z" fill={colors.ok} opacity={ramp(f, sw - 6, sw + 6)} />
      </svg>
      <Mark x={1360} y={340} kind="check" p={ramp(f, sw + 6, sw + 16)} size={120} />
      <Dice x={1580} y={680} p={ramp(f, b, b + 10)} f={f} />
      {f >= b ? (
        <Caption x={960} y={850} from={b + 4} size={40} color={colors.ok}>
          RANDOM HARDWARE FAILURE: ✓
        </Caption>
      ) : null}
    </Navy>
  );
};

/** Two SRI boxes with the same code card. */
const SameCode: React.FC<{ fail?: [number, number]; f: number }> = ({ fail, f }) => {
  const k = (i: number) => (fail ? f >= fail[i] : false);
  return (
    <>
      <SriBox x={620} y={500} label="SRI 1" led={k(0) ? "red" : "amber"} dark={k(0) ? 0.8 : 0} code="same_code.ada" />
      <SriBox x={1300} y={500} label="SRI 2" led={k(1) ? "red" : "green"} dark={k(1) ? 0.8 : 0} code="same_code.ada" />
    </>
  );
};

/** 97: software error: not random. */
const Shot97: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <SameCode f={f} />
      <Dice x={960} y={260} p={1} f={0} crossed={ramp(f, 14, 24)} />
      <Caption x={960} y={850} from={at(97, "S125:random") - 4} size={40} color={colors.alert}>
        SOFTWARE ERROR: NOT RANDOM
      </Caption>
    </Navy>
  );
};

/** 98: same code, same failure. */
const Shot98: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(98, 0);
  return (
    <Navy>
      <SameCode f={f} fail={[b + 6, b + 9]} />
      {f >= b ? (
        <TopTag from={b + 8} size={46} color={colors.alert}>
          SAME CODE · SAME FAILURE
        </TopTag>
      ) : null}
    </Navy>
  );
};

/** 99: no single culprit: the spotlight swings away from a lone programmer. */
const Shot99: React.FC = () => {
  const f = useCurrentFrame();
  const sw = ramp(f, 16, 50, 0, 1);
  return (
    <AbsoluteFill style={{ background: "#05070e" }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 360px 520px at ${960 + sw * 700}px 600px, rgba(255,240,200,0.32) 0%, rgba(0,0,0,0) 70%)` }} />
      <Person x={960} y={860} s={2} color="#5a6a88" opacity={1 - sw * 0.5} />
      <TopTag from={20} size={46}>
        NO SINGLE CULPRIT
      </TopTag>
    </AbsoluteFill>
  );
};

/** 100: paraphrased finding. */
const Shot100: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 14);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 480, translate: `-50% ${-50 + (1 - p) * 6}%`, rotate: "-1deg", width: 1360, opacity: p, background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "50px 70px" }}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 28, color: "#5a4a30", letterSpacing: 3 }}>INQUIRY BOARD FINDING · PARAPHRASED</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 66, color: colors.ink, lineHeight: 1.2, marginTop: 20 }}>The program's reviews and tests did not adequately analyze and test the inertial reference system.</div>
      </div>
    </Navy>
  );
};

/** 101: not a typo; a decision nobody revisited. */
const Shot101: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(101, 0);
  const out = ramp(f, b - 6, b + 6);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: 1 - out }}>
        <div style={{ position: "absolute", left: 960, top: 500, translate: "-50% -50%", fontFamily: fonts.mono, fontWeight: 600, fontSize: 160, color: colors.white }}>
          teh <span style={{ color: colors.alert }}>✗</span>
        </div>
        <TopTag from={4} size={48}>
          NOT A TYPO
        </TopTag>
      </AbsoluteFill>
      {f >= b - 6 ? (
        <AbsoluteFill style={{ opacity: out }}>
          <Doc x={860} y={520} w={1000} title="DESIGN DECISION" sub="ARIANE 4 PROGRAM" rows={[{ text: "3 VALUES: NO PROTECTION" }, { text: "REASON: CAN'T GET THAT BIG" }]} />
          <div style={{ position: "absolute", left: 1460, top: 700, translate: "-50% -50%", rotate: "6deg", width: 300, height: 260, background: "#f6d84a", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 20, opacity: ramp(f, b + 8, b + 16) }}>
            <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 56, color: colors.ink }}>REVISIT?</div>
            <div style={{ width: 70, height: 70, border: `6px solid ${OUT}` }} />
          </div>
          <TopTag from={b + 6} size={44}>
            A DECISION NOBODY REVISITED
          </TopTag>
        </AbsoluteFill>
      ) : null}
    </Navy>
  );
};

/** The recommendations sheet: 14 lines; R1 can be highlighted. */
const Recs: React.FC<{ n: number; hl?: number; f: number }> = ({ n, hl = 0 }) => (
  <div style={{ position: "absolute", left: 960, top: 540, translate: "-50% -50%", width: 1100, background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "40px 60px", rotate: "-1deg" }}>
    <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 52, color: colors.ink, borderBottom: "3px solid #1a1a1a", paddingBottom: 10, marginBottom: 14 }}>RECOMMENDATIONS</div>
    {Array.from({ length: 14 }, (_, i) => (
      <div key={i} style={{ display: "flex", alignItems: "center", gap: 20, height: 40, opacity: i < n ? 1 : 0, background: i === 0 && hl > 0 ? `rgba(240,200,60,${0.6 * hl})` : undefined }}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 28, color: colors.ink, width: 70 }}>R{i + 1}</div>
        <div style={{ height: 10, width: 300 + ((i * 137) % 500), background: "#9a8f72", borderRadius: 5 }} />
      </div>
    ))}
  </div>
);

/** 102: fourteen recommendations roll on. */
const Shot102: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Recs n={Math.floor(ramp(f, 4, 50, 0, 14))} f={f} />
      <TopTag from={at(102, "S132:fourteen") - 4} size={40} color={colors.gold} top={36}>
        14 RECOMMENDATIONS
      </TopTag>
    </Navy>
  );
};

/** 103: R1: switch off the alignment function after liftoff; no software in flight unless needed. */
const Shot103: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(103, 0);
  const zoom = ramp(f, 0, 30);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: 1 - zoom * 0.75 }}>
        <Recs n={14} hl={1} f={f} />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 960, top: 460, translate: "-50% -50%", opacity: zoom, scale: String(0.9 + 0.1 * zoom), width: 1400, padding: "40px 60px", background: "#f4f1e8", border: `6px solid ${colors.gold}`, boxShadow: "16px 18px 0 rgba(0,0,0,0.45)" }}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: "#5a4a30", letterSpacing: 3 }}>R1</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 62, color: colors.ink, lineHeight: 1.2, marginTop: 10 }}>Switch off the alignment function right after liftoff.</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 52, color: colors.redBright, lineHeight: 1.2, marginTop: 24, opacity: ramp(f, b, b + 10) }}>No software running in flight unless it's needed.</div>
      </div>
    </Navy>
  );
};

export const CH6: Record<number, React.FC> = {
  85: Shot85,
  86: Shot86,
  87: Shot87,
  88: Shot88,
  89: Shot89,
  90: Shot90,
  91: Shot91,
  92: Shot92,
  93: Shot93,
  94: Shot94,
  95: Shot95,
  96: Shot96,
  97: Shot97,
  98: Shot98,
  99: Shot99,
  100: Shot100,
  101: Shot101,
  102: Shot102,
  103: Shot103,
};

export const _u6 = [Stamp, Term, interpolate];
