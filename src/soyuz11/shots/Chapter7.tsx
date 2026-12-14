import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { colors, fonts } from "../theme";
import { at, beatAt, ramp, shotLen, TopTag } from "./common";
import { SuitOnHanger } from "./Chapter1";
import { StampBox } from "./Chapter2";
import { BeatTag } from "./Chapter3";
import { ParchmentCard } from "../../grid/ui";
import { BoltChart, CAP, CapsuleCut, Checklist, INK, Navy, OUT } from "./parts";

const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;

// ---------- The missing-margin syndrome ----------

const SYMPTOMS = ["MARGIN REMOVED FOR A DEADLINE", "ONE BARRIER", "A LOAD NOBODY DESIGNED FOR", "A FIX SLOWER THAN THE FAILURE", "KNOWLEDGE IN ONE HEAD"];
const TITLE = "DIAGNOSIS: MISSING-MARGIN SYNDROME";

/** The five-line chart; `n` lines filled (the n-th in red, checked at `markAt`). */
const Chart: React.FC<{ n: number; markAt: number; p?: number }> = ({ n, markAt, p = 1 }) => (
  <Checklist
    title={TITLE}
    y={470}
    w={1360}
    size={40}
    p={p}
    rows={SYMPTOMS.map((t, i) =>
      i < n - 1
        ? { text: `${i + 1}.  ${t}`, at: -20, mark: "check" as const }
        : i === n - 1
          ? { text: `${i + 1}.  ${t}`, at: markAt, mark: "check" as const, color: colors.redBright }
          : { text: `${i + 1}.  ______________________`, at: -20, mark: "none" as const, color: "#8a7f62" },
    )}
  />
);

/** Chart until `flashAt`, then the flash visual (children) takes over. */
const ChartThenFlash: React.FC<{ n: number; markAt: number; flashAt: number; children: React.ReactNode }> = ({ n, markAt, flashAt, children }) => {
  const f = useCurrentFrame();
  const o = ramp(f, flashAt - 6, flashAt + 6);
  return (
    <Navy>
      {o < 1 ? <AbsoluteFill style={{ opacity: 1 - o }}><Chart n={n} markAt={markAt} /></AbsoluteFill> : null}
      {o > 0 ? <AbsoluteFill style={{ opacity: o }}>{children}</AbsoluteFill> : null}
    </Navy>
  );
};

/** 103: a clipboard: DIAGNOSIS. */
const Shot103: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 10);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 520, width: 560, height: 680, translate: `-50% ${-50 + (1 - p) * 10}%`, opacity: p, background: "#7a5a36", borderRadius: 24, border: `4px solid ${OUT}`, boxShadow: "14px 16px 0 rgba(0,0,0,0.45)" }}>
        <div style={{ position: "absolute", left: 160, top: -26, width: 240, height: 64, background: "#b8bcc4", border: `4px solid ${OUT}`, borderRadius: 12 }} />
        <div style={{ position: "absolute", left: 40, top: 70, right: 40, bottom: 40, background: colors.parchment, padding: "36px 40px" }}>
          <div style={{ ...mono, fontSize: 46, letterSpacing: 6, color: colors.ink, borderBottom: `3px solid ${colors.ink}`, paddingBottom: 12 }}>DIAGNOSIS</div>
          {[0, 1, 2, 3, 4].map((i) => (
            <div key={i} style={{ height: 10, width: `${[86, 72, 90, 64, 80][i]}%`, background: "rgba(42,34,20,0.2)", marginTop: 34 }} />
          ))}
        </div>
      </div>
    </Navy>
  );
};

/** 104: chapter card. */
const Shot104: React.FC = () => (
  <Navy>
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
      <ParchmentCard from={2} style={{ padding: "34px 80px", textAlign: "center" }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 78, color: colors.ink, letterSpacing: 3, whiteSpace: "nowrap" }}>THE MISSING-MARGIN SYNDROME</div>
      </ParchmentCard>
    </AbsoluteFill>
  </Navy>
);

/** 105: the blank chart; 1 checks; flash: the 1964 suits left on the ground. */
const Shot105: React.FC = () => {
  const f = useCurrentFrame();
  const [b0, b1] = [beatAt(105, 0), beatAt(105, 1)];
  const by71 = at(105, "S145:1971");
  return (
    <ChartThenFlash n={f < b0 ? 0 : 1} markAt={b0 + 4} flashAt={b1}>
      {[0, 1, 2].map((i) => (
        <SuitOnHanger key={i} x={560 + i * 400} y={560} s={0.9} p={ramp(f, b1 + i * 5, b1 + 12 + i * 5)} />
      ))}
      <div style={{ position: "absolute", left: 960, top: 940, translate: "-50% 0", opacity: ramp(f, b1 + 10, b1 + 22), ...mono, fontSize: 32, letterSpacing: 4, color: "#9aa6ba" }}>
        SUITS LEFT ON THE GROUND · 1964
      </div>
      <StampBox text="1971: NOBODY ASKED" x={1400} y={300} size={44} p={ramp(f, by71 + 18, by71 + 28)} rot={-5} color={colors.gold} />
      <BeatTag items={[{ at: 0, text: "5 SYMPTOMS" }, { at: b0, text: "1. MARGIN REMOVED FOR A DEADLINE", color: colors.redBright }]} />
    </ChartThenFlash>
  );
};

/** 106: 2. one barrier; flash: the cutaway with a dashed, missing second layer. */
const Shot106: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(106, 0);
  const s2 = at(106, "S149:second");
  return (
    <ChartThenFlash n={2} markAt={6} flashAt={b}>
      <CapsuleCut />
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: ramp(f, s2, s2 + 12) }}>
        <path
          d={`M ${CAP.cx - CAP.w / 2 - 50} ${CAP.base + 30} L ${CAP.cx - 190} ${CAP.top - 10} Q ${CAP.cx} ${CAP.top - 90} ${CAP.cx + 190} ${CAP.top - 10} L ${CAP.cx + CAP.w / 2 + 50} ${CAP.base + 30} Z`}
          fill="none"
          stroke={colors.gold}
          strokeWidth={6}
          strokeDasharray="22 18"
        />
      </svg>
      <div style={{ position: "absolute", left: 1540, top: 420, opacity: ramp(f, b + 6, b + 16), ...mono, fontSize: 30, letterSpacing: 3, color: INK, lineHeight: 1.5 }}>
        BARRIER 1
        <br />
        <span style={{ color: colors.redBright }}>ONE VALVE</span>
      </div>
      <div style={{ position: "absolute", left: 1540, top: 600, opacity: ramp(f, s2, s2 + 12), ...mono, fontSize: 30, letterSpacing: 3, color: INK, lineHeight: 1.5 }}>
        BARRIER 2
        <br />
        <span style={{ color: colors.gold }}>SUIT · MISSING</span>
      </div>
      <BeatTag items={[{ at: 0, text: "2. ONE BARRIER", color: colors.redBright }]} />
    </ChartThenFlash>
  );
};

/** 107: 3. a load nobody designed for; flash: staggered vs. simultaneous bolts. */
const Shot107: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(107, 0);
  const t = at(107, "S154:nobody");
  return (
    <ChartThenFlash n={3} markAt={6} flashAt={b}>
      <BoltChart staggered={ramp(f, b, b + 30, 0, 1, (x) => x)} together={ramp(f, t, t + 14)} />
      <BeatTag items={[{ at: 0, text: "3. A LOAD NOBODY DESIGNED FOR", color: colors.redBright }]} />
    </ChartThenFlash>
  );
};

/** 108: 4. a fix slower than the failure; flash: 60 s vs. 20 s bars. */
const Shot108: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(108, 0);
  const g1 = ramp(f, b, b + 24);
  const t2 = at(108, "S158:twenty");
  const g2 = ramp(f, t2, t2 + 16);
  const W = 1100 / 60;
  const bar = (y: number, secs: number, g: number, color: string, label: string, val: string) => (
    <>
      <div style={{ position: "absolute", left: 420, top: y - 52, opacity: Math.min(1, g * 3), ...mono, fontSize: 28, letterSpacing: 4, color: INK }}>{label}</div>
      <div style={{ position: "absolute", left: 420, top: y, height: 70, width: secs * W * g, background: color, border: `3px solid ${OUT}` }} />
      <div style={{ position: "absolute", left: 440 + secs * W * g, top: y + 12, opacity: g, ...mono, fontSize: 40, color }}>{val}</div>
    </>
  );
  return (
    <ChartThenFlash n={4} markAt={6} flashAt={b}>
      {bar(400, 60, g1, colors.gold, "TO CLOSE THE VALVE", "~60 S")}
      {bar(600, 20, g2, colors.redBright, "TO DO IT IN", "<20 S")}
      <BeatTag items={[{ at: 0, text: "4. A FIX SLOWER THAN THE FAILURE", color: colors.redBright }]} />
    </ChartThenFlash>
  );
};

/** 109: 5. knowledge in one head; flash: advice in a speech bubble, not a page in a manual. */
const Shot109: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(109, 0);
  const proc = at(109, "S162:procedure");
  const des = at(109, "S162:design");
  return (
    <ChartThenFlash n={5} markAt={6} flashAt={b}>
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: ramp(f, b, b + 10) }}>
        <path d="M 260 300 Q 260 220 340 220 L 900 220 Q 980 220 980 300 L 980 460 Q 980 540 900 540 L 460 540 L 380 630 L 400 540 L 340 540 Q 260 540 260 460 Z" fill="rgba(233,241,251,0.08)" stroke={INK} strokeWidth={6} />
      </svg>
      <div style={{ position: "absolute", left: 620, top: 380, translate: "-50% -50%", opacity: ramp(f, b + 4, b + 14), ...mono, fontSize: 40, letterSpacing: 3, color: INK, textAlign: "center", lineHeight: 1.4 }}>
        "CLOSE THE VALVES
        <br />
        BY HAND"
        <div style={{ fontSize: 24, color: "#9aa6ba", marginTop: 10 }}>ADVICE (PARAPHRASED)</div>
      </div>
      {[
        { t: "PROCEDURE", y: 400, a: proc },
        { t: "DESIGN CHANGE", y: 620, a: des },
      ].map((r) => (
        <div key={r.t} style={{ position: "absolute", left: 1420, top: r.y, translate: "-50% -50%", opacity: ramp(f, r.a - 4, r.a + 8) }}>
          <div style={{ width: 520, height: 150, border: `4px dashed #6e7891`, borderRadius: 12, display: "flex", alignItems: "center", justifyContent: "center", ...mono, fontSize: 36, letterSpacing: 4, color: "#9aa6ba" }}>{r.t}</div>
          <div style={{ position: "absolute", right: -20, top: -30, ...mono, fontSize: 34, color: colors.redBright, background: "rgba(7,11,24,0.8)", padding: "2px 12px", border: `3px solid ${colors.redBright}`, rotate: "6deg", opacity: ramp(f, r.a + 6, r.a + 14) }}>NONE</div>
        </div>
      ))}
      <BeatTag items={[{ at: 0, text: "5. KNOWLEDGE IN ONE HEAD", color: colors.redBright }]} />
    </ChartThenFlash>
  );
};

/** Valve seen end-on: ring with its bore bar. */
const ValveIcon: React.FC<{ size: number }> = ({ size }) => (
  <svg width={size} height={size} viewBox="-100 -100 200 200">
    <circle r={80} fill="rgba(233,241,251,0.08)" stroke={INK} strokeWidth={8} />
    <rect x={-62} y={-16} width={124} height={32} fill={colors.navy} stroke={colors.redBright} strokeWidth={6} transform="rotate(90)" />
  </svg>
);

/** 110: callback: three seats, a crossed-out suit, one valve, each on its word. */
const Shot110: React.FC = () => {
  const f = useCurrentFrame();
  const a = [at(110, "S163:seats"), at(110, "S164:suits"), at(110, "S165:valve")];
  const L = shotLen(110);
  const item = (i: number, x: number, node: React.ReactNode, label: string) => {
    const p = ramp(f, a[i] - 3, a[i] + 8);
    return (
      <>
        <div style={{ position: "absolute", left: x, top: 470, translate: `-50% ${-50 + (1 - p) * 20}%`, opacity: p }}>{node}</div>
        <div style={{ position: "absolute", left: x, top: 690, translate: "-50% 0", opacity: p, ...mono, fontSize: 40, letterSpacing: 5, color: i === 1 ? colors.redBright : INK }}>{label}</div>
      </>
    );
  };
  const seat = (
    <svg width={330} height={200} viewBox="0 0 330 200">
      {[0, 1, 2].map((k) => (
        <path key={k} transform={`translate(${10 + k * 105} 20)`} d="M 60 0 L 80 6 L 66 130 L 10 160 L 6 130 L 50 110 Z" fill="rgba(233,241,251,0.1)" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
      ))}
    </svg>
  );
  const suit = (
    <svg width={220} height={260} viewBox="-110 -130 220 260">
      <path d="M -60 -100 L -20 -112 Q 0 -102 20 -112 L 60 -100 L 95 10 L 70 18 L 46 -35 L 48 45 L 55 120 L 15 120 L 0 60 L -15 120 L -55 120 L -48 45 L -46 -35 L -70 18 L -95 10 Z" fill="rgba(233,241,251,0.1)" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
      <path d="M -90 -110 L 90 110 M 90 -110 L -90 110" stroke={colors.redBright} strokeWidth={14} strokeLinecap="round" opacity={ramp(f, a[1] + 4, a[1] + 10)} />
    </svg>
  );
  return (
    <Navy>
      {item(0, 480, seat, "3 SEATS")}
      {item(1, 960, suit, "NO SUITS")}
      {item(2, 1440, <ValveIcon size={200} />, "ONE VALVE")}
      <TopTag from={Math.min(L - 10, a[2])}>3 SEATS · NO SUITS · ONE VALVE</TopTag>
    </Navy>
  );
};

export const CH7: Record<number, React.FC> = {
  103: Shot103,
  104: Shot104,
  105: Shot105,
  106: Shot106,
  107: Shot107,
  108: Shot108,
  109: Shot109,
  110: Shot110,
};
