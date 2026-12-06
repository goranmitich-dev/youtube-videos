import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { cueFrame, shotByNumber } from "../data";
import { colors, fonts } from "../theme";
import { GridBackground, ParchmentCard, useEnter } from "../ui";
import { ChapterCard } from "./Chapter1_3D";
import { Stamp } from "./Chapter2";
import { Crown } from "./Opening2D";

const local = (n: number, cue: string) => cueFrame(cue) - shotByNumber(n).from;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const GREEN = "#2e7d32";

const Centered: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", ...style }}>{children}</AbsoluteFill>
);

/** Shot 76: chapter card, then the inquiry record: the captain is arrested. */
export const Shot76: React.FC = () => {
  const beat = shotByNumber(76).beats[0].at;
  const card = useEnter(beat - 6, 200, 18);
  return (
    <AbsoluteFill>
      <GridBackground>
        <Centered style={{ paddingBottom: 80 }}>
          <div style={{ opacity: card, translate: `0px ${interpolate(card, [0, 1], [60, 0])}px`, rotate: "-1.5deg", position: "relative" }}>
            <ParchmentCard style={{ padding: "40px 80px 50px", minWidth: 1000, textAlign: "center" }}>
              <div style={{ fontFamily: fonts.mono, fontSize: 30, letterSpacing: 6, opacity: 0.7 }}>INQUIRY RECORD · STOCKHOLM · AUGUST 1628</div>
              <div style={{ height: 3, background: colors.ink, margin: "18px 0 26px" }} />
              <div style={{ fontSize: 40, letterSpacing: 6, opacity: 0.8 }}>CAPTAIN</div>
              <div style={{ fontSize: 96, fontWeight: 700, letterSpacing: 3 }}>SÖFRING HANSSON</div>
            </ParchmentCard>
            <div style={{ position: "absolute", right: -60, bottom: -50 }}>
              <Stamp text="ARRESTED" from={local(76, "S101:arrested")} size={76} rotate={-10} />
            </div>
          </div>
        </Centered>
      </GridBackground>
      <ChapterCard number={6} title="THE INQUIRY" outAt={beat - 10} />
    </AbsoluteFill>
  );
};

const QA: React.FC<{ q: string; qAt: number; a: string; aAt: number; ok: boolean }> = ({ q, qAt, a, aAt, ok }) => {
  const p = useEnter(qAt, 14, 14);
  const ans = useEnter(aAt, 12, 12);
  return (
    <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 60, opacity: p, translate: `${interpolate(p, [0, 1], [-40, 0])}px 0px` }}>
      <div style={{ fontFamily: fonts.mono, fontSize: 56, fontWeight: 600 }}>{q}</div>
      <div
        style={{
          fontFamily: fonts.mono,
          fontSize: 56,
          fontWeight: 600,
          color: ok ? GREEN : colors.redBright,
          border: `5px solid ${ok ? GREEN : colors.redBright}`,
          padding: "0 22px",
          minWidth: 150,
          textAlign: "center",
          opacity: ans,
          scale: String(interpolate(ans, [0, 1], [1.8, 1])),
          rotate: "-4deg",
        }}
      >
        {a}
      </div>
    </div>
  );
};

/** Shot 77: the captain's questioning, line by line. */
export const Shot77: React.FC = () => {
  const head = useEnter(0, 200, 16);
  return (
    <GridBackground>
      <Centered style={{ paddingBottom: 80 }}>
        <div style={{ opacity: head, rotate: "1deg" }}>
          <ParchmentCard style={{ padding: "40px 70px 50px", minWidth: 1100 }}>
            <div style={{ fontSize: 34, letterSpacing: 8, opacity: 0.7 }}>QUESTIONING THE CAPTAIN</div>
            <div style={{ height: 3, background: colors.ink, margin: "14px 0 34px" }} />
            <div style={{ display: "flex", flexDirection: "column", gap: 30 }}>
              <QA q="CREW DRUNK?" qAt={local(77, "S102:crew")} a="NO" aAt={local(77, "S103:no")} ok />
              <QA q="GUNS TIED DOWN?" qAt={local(77, "S104:guns")} a="YES" aAt={local(77, "S105:yes")} ok />
              <QA q="BALLAST LOADED?" qAt={local(77, "S106:ballast")} a="YES" aAt={local(77, "S107:yes")} ok />
            </div>
          </ParchmentCard>
        </div>
      </Centered>
    </GridBackground>
  );
};

/* ---------- The chain of command (shots 78–82 share one chart) ---------- */

type Rung = "captain" | "builders" | "admiral" | "king";
const RUNGS: { id: Rung; label: string; y: number }[] = [
  { id: "king", label: "KING", y: 150 },
  { id: "admiral", label: "ADMIRAL", y: 330 },
  { id: "builders", label: "BUILDERS", y: 510 },
  { id: "captain", label: "CAPTAIN", y: 690 },
];
const BOX_X = 400;
const BOX_W = 470;
const BOX_H = 120;
const NOTE_X = BOX_X + BOX_W + 90;

const Note: React.FC<{ a: number; at: number; y: number; text: string; ok?: boolean; dim: boolean }> = ({ a, at, y, text, ok, dim }) => {
  const p = interpolate(a, [at, at + 12], [0, 1], clamp);
  if (p <= 0) return null;
  const color = ok === undefined ? colors.white : ok ? "#7fd18b" : "#ff7a68";
  return (
    <div
      style={{
        position: "absolute",
        left: NOTE_X,
        top: y + BOX_H / 2 - 36,
        height: 72,
        display: "flex",
        alignItems: "center",
        gap: 18,
        opacity: p * (dim ? 0.45 : 1),
        translate: `${interpolate(p, [0, 1], [-30, 0])}px 0px`,
        fontFamily: fonts.mono,
        fontSize: 46,
        fontWeight: 600,
        color,
        whiteSpace: "nowrap",
      }}
    >
      <svg width={60} height={20} style={{ marginLeft: -76 }}>
        <line x1={0} y1={10} x2={56} y2={10} stroke={color} strokeWidth={4} strokeDasharray="8 6" />
      </svg>
      {text}
    </div>
  );
};

/** The chain of command at absolute frame a; `focus` is the box the narration is on. */
const ChainChart: React.FC<{ a: number; focus?: Rung | null; enterAt: number }> = ({ a, focus = null, enterAt }) => {
  const f = useCurrentFrame();
  const enter = useEnter(enterAt, 200, 18);
  // The arrow climbs from the captain to the king on "moved up the chain"
  const climb = interpolate(a, [cueFrame("S108:moved") - 4, cueFrame("S108:chain") + 10], [0, 1], clamp);
  const top = RUNGS[0].y + BOX_H / 2;
  const bottom = RUNGS[3].y + BOX_H / 2;
  const arrowX = BOX_X - 80;
  const arrowY = bottom - (bottom - top) * climb;
  const jobDone = cueFrame("S114:everybody");
  const notes: { rung: Rung; at: number; text: string; ok?: boolean }[] = [
    { rung: "captain", at: cueFrame("S108:so"), text: "FOLLOWED ORDERS", ok: true },
    { rung: "builders", at: cueFrame("S110:builders") + 4, text: "BUILT TO APPROVED DIMENSIONS ✓", ok: true },
    { rung: "admiral", at: cueFrame("S111:test"), text: "TEST IGNORED", ok: false },
    { rung: "king", at: cueFrame("S112:trial") - 6, text: "PUT THE KING ON TRIAL? ✗", ok: false },
  ];
  return (
    <AbsoluteFill style={{ opacity: enter }}>
      {/* Spine and climbing arrow */}
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={arrowX} y1={bottom} x2={arrowX} y2={top} stroke="rgba(244,239,226,0.18)" strokeWidth={8} />
        {climb > 0 ? (
          <>
            <line x1={arrowX} y1={bottom} x2={arrowX} y2={arrowY + 24} stroke={colors.gold} strokeWidth={8} />
            <path d={`M ${arrowX - 22} ${arrowY + 30} L ${arrowX} ${arrowY} L ${arrowX + 22} ${arrowY + 30} Z`} fill={colors.gold} />
          </>
        ) : null}
        {RUNGS.slice(0, 3).map((r, i) => (
          <line key={r.id} x1={BOX_X + BOX_W / 2} y1={r.y + BOX_H} x2={BOX_X + BOX_W / 2} y2={RUNGS[i + 1].y} stroke={colors.white} strokeWidth={4} opacity={0.6} />
        ))}
      </svg>
      {RUNGS.map((r) => {
        const on = focus === r.id;
        const lit = focus === null || on;
        return (
          <div
            key={r.id}
            style={{
              position: "absolute",
              left: BOX_X,
              top: r.y,
              width: BOX_W,
              height: BOX_H,
              background: on ? colors.gold : colors.parchment,
              border: `4px solid ${colors.ink}`,
              boxShadow: on ? `0 0 0 6px rgba(212,162,58,0.35), 8px 10px 0 rgba(0,0,0,0.4)` : "8px 10px 0 rgba(0,0,0,0.4)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              gap: 24,
              fontFamily: fonts.serif,
              fontSize: 58,
              fontWeight: 700,
              letterSpacing: 5,
              color: colors.ink,
              opacity: lit ? 1 : 0.55,
              scale: on ? String(1 + 0.04 * Math.min(1, f / 8)) : "1",
            }}
          >
            {r.id === "king" ? <Crown size={64} /> : null}
            {r.label}
            {a >= jobDone ? (
              <span style={{ position: "absolute", right: 18, top: 6, fontFamily: fonts.sans, fontSize: 40, color: GREEN, opacity: interpolate(a, [jobDone, jobDone + 10], [0, 1], clamp) }}>
                ✓
              </span>
            ) : null}
          </div>
        );
      })}
      {notes.map((n) => (
        <Note key={n.rung} a={a} at={n.at} y={RUNGS.find((r) => r.id === n.rung)!.y} text={n.text} ok={n.ok} dim={focus !== null && focus !== n.rung} />
      ))}
    </AbsoluteFill>
  );
};

const chainShot = (n: number, focus: Rung | null, enterAt: number, extra?: (a: number, f: number) => React.ReactNode): React.FC => {
  const C: React.FC = () => {
    const f = useCurrentFrame();
    const a = f + shotByNumber(n).from;
    return (
      <GridBackground>
        <ChainChart a={a} focus={focus} enterAt={enterAt} />
        {extra ? extra(a, f) : null}
      </GridBackground>
    );
  };
  return C;
};

/** Shot 78: the questions climb the chain of command. */
export const Shot78 = chainShot(78, null, -4);
/** Shot 79: the builders built what the king approved. */
export const Shot79 = chainShot(79, "builders", -1000);
/** Shot 80: the admiral's test was ignored. */
export const Shot80 = chainShot(80, "admiral", -1000);
/** Shot 81: and the king can't be put on trial. */
export const Shot81 = chainShot(81, "king", -1000);
/** Shot 82: a red stamp across the whole chart: nobody punished. */
export const Shot82 = chainShot(82, null, -1000, () => (
  <Centered style={{ paddingBottom: 70 }}>
    <Stamp text="NOBODY PUNISHED" from={local(82, "S113:nobody")} size={110} rotate={-12} style={{ boxShadow: "10px 14px 0 rgba(0,0,0,0.35)" }} />
  </Centered>
));

/* ---------- Shot 83: a modern post-mortem template ---------- */

const Field: React.FC<{ label: string; value: string; at: number; highlight?: string }> = ({ label, value, at, highlight }) => {
  const f = useCurrentFrame();
  const chars = Math.round(interpolate(f, [at, at + value.length * 1.6], [0, value.length], clamp));
  return (
    <div style={{ display: "flex", alignItems: "baseline", gap: 30, padding: "14px 0", borderBottom: "2px solid #e3e6ea" }}>
      <div style={{ width: 330, fontFamily: fonts.sans, fontWeight: 700, fontSize: 30, letterSpacing: 2, color: "#5b6573" }}>{label}</div>
      <div style={{ fontFamily: fonts.sans, fontWeight: 700, fontSize: 46, color: highlight ?? "#1c2430", background: chars > 0 && highlight ? "rgba(192,57,43,0.08)" : "none", padding: "0 8px" }}>
        {value.slice(0, chars)}
        {chars > 0 && chars < value.length ? <span style={{ opacity: 0.6 }}>|</span> : null}
      </div>
    </div>
  );
};

/** Shot 83: the familiar ending, filled in on a modern post-mortem form. */
export const Shot83: React.FC = () => {
  const p = useEnter(0, 200, 18);
  return (
    <GridBackground>
      <Centered style={{ paddingBottom: 90 }}>
        <div
          style={{
            width: 1240,
            background: "#ffffff",
            borderRadius: 14,
            boxShadow: "12px 16px 0 rgba(0,0,0,0.35)",
            overflow: "hidden",
            opacity: p,
            translate: `0px ${interpolate(p, [0, 1], [70, 0])}px`,
          }}
        >
          <div style={{ background: "#24303f", color: "#ffffff", padding: "20px 40px", display: "flex", justifyContent: "space-between", fontFamily: fonts.sans, fontWeight: 700, fontSize: 34 }}>
            <span>Post-mortem · Incident #1628</span>
            <span style={{ background: GREEN, borderRadius: 8, padding: "2px 16px", fontSize: 26 }}>CLOSED</span>
          </div>
          <div style={{ padding: "16px 40px 30px" }}>
            <Field label="WHAT HAPPENED" value="Ship sank on maiden voyage" at={6} />
            <Field label="ROOT CAUSE" value="Everyone" at={local(83, "S115:common") - 4} highlight={colors.redBright} />
            <Field label="BLAMED" value="Nobody" at={local(83, "S115:failed") - 2} highlight={colors.redBright} />
            <Field label="ACTION ITEMS" value="—" at={local(83, "S115:there")} />
          </div>
        </div>
      </Centered>
    </GridBackground>
  );
};
