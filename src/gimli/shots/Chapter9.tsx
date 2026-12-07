import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { cueFrame, sentenceEndFrame, shotByNumber } from "../data";
import { colors, fonts } from "../theme";
import { GridBackground } from "../ui";
import { CruiseScene, useAbs } from "./Chapter1";
import { LikeSubscribe, Notebook } from "./Chapter4";
import { ArchivePhoto } from "./Chapter7";
import { clamp, mix3 } from "./common";

const ease = Easing.inOut(Easing.cubic);
const out3 = Easing.out(Easing.cubic);
const GREEN = "#3fae5a";

const ramp = (abs: number, a: number, d = 14, easing = out3) => interpolate(abs, [a, a + d], [0, 1], { ...clamp, easing });
const pop = (abs: number, a: number) => interpolate(abs, [a, a + 7, a + 11], [0, 1.08, 1], clamp);

const paper: React.CSSProperties = {
  background: colors.parchment,
  border: `3px solid ${colors.ink}`,
  boxShadow: "10px 12px 0 rgba(0,0,0,0.4)",
  color: colors.ink,
};

/* ------------------------------------------------------------------ shots 113–116: the diagnosis */

/** An empty seat with a dashed ghost of the flight engineer who used to sit in it. */
const EmptyChair: React.FC<{ ghost: number }> = ({ ghost }) => (
  <svg width={150} height={140} viewBox="0 0 150 140">
    <g opacity={ghost} stroke={colors.ink} strokeWidth={4} strokeDasharray="8 7" fill="none">
      <circle cx={75} cy={26} r={18} />
      <path d="M 40 92 C 40 60 52 50 75 50 C 98 50 110 60 110 92" />
    </g>
    <g fill="#5b5446">
      <rect x={38} y={72} width={74} height={14} rx={4} />
      <rect x={44} y={30} width={12} height={50} rx={4} />
      <rect x={40} y={86} width={8} height={40} />
      <rect x={102} y={86} width={8} height={40} />
    </g>
  </svg>
);

/** Two speech bubbles saying different things, and a crossed-out sheet of paper. */
const Bubbles: React.FC<{ paperX: number }> = ({ paperX }) => (
  <svg width={190} height={140} viewBox="0 0 190 140">
    <path d="M 8 10 H 92 V 62 H 36 L 20 80 V 62 H 8 Z" fill="#f4efe2" stroke={colors.ink} strokeWidth={4} strokeLinejoin="round" />
    <text x={50} y={48} textAnchor="middle" fontFamily={fonts.mono} fontWeight={700} fontSize={30} fill={colors.lb}>
      OK?
    </text>
    <path d="M 100 34 H 182 V 86 H 170 V 104 L 154 86 H 100 Z" fill="#f4efe2" stroke={colors.ink} strokeWidth={4} strokeLinejoin="round" />
    <text x={141} y={72} textAnchor="middle" fontFamily={fonts.mono} fontWeight={700} fontSize={30} fill={colors.kg}>
      OK!
    </text>
    <g transform="translate(70 92)">
      <rect x={0} y={0} width={36} height={44} fill="#fff" stroke={colors.ink} strokeWidth={3} />
      <path d="M 7 12 H 29 M 7 21 H 29 M 7 30 H 22" stroke="rgba(26,26,26,0.4)" strokeWidth={3} />
      <g stroke={colors.redBright} strokeWidth={5} strokeLinecap="round" opacity={paperX}>
        <line x1={-6} y1={-4} x2={42} y2={48} />
        <line x1={42} y1={-4} x2={-6} y2={48} />
      </g>
    </g>
  </svg>
);

/** "1.77" with no unit: checked green, then circled red. */
const BareNumber: React.FC<{ check: number; ring: number }> = ({ check, ring }) => (
  <div style={{ position: "relative", width: 190, height: 120, display: "flex", justifyContent: "center", alignItems: "center" }}>
    <span style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 58, color: colors.ink }}>1.77</span>
    <svg width={190} height={120} viewBox="0 0 190 120" style={{ position: "absolute", inset: 0, overflow: "visible" }}>
      <ellipse cx={95} cy={60} rx={88} ry={46} fill="none" stroke={colors.redBright} strokeWidth={7} strokeDasharray={460} strokeDashoffset={460 * (1 - ring)} />
      <path d="M 150 12 L 162 24 L 184 -4" fill="none" stroke={GREEN} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={60} strokeDashoffset={60 * (1 - check)} />
    </svg>
  </div>
);

const ROW_Y = [420, 600, 780];

/** One continuous clipboard for shots 113–116. */
const Diagnosis: React.FC<{ abs: number }> = ({ abs }) => {
  const s113 = shotByNumber(113);
  const inP = ramp(abs, s113.from, 20);
  const head = ramp(abs, s113.from + 10, 14);
  const sub = ramp(abs, s113.from + s113.beats[0].at - 2, 14);
  const slotsIn = ramp(abs, s113.from + s113.beats[0].at + 10, 16);
  const num = [cueFrame("S156"), cueFrame("S159"), cueFrame("S162")];
  const txt = [cueFrame("S157"), cueFrame("S160"), cueFrame("S163")];
  const texts = ["A CHANGE WITH NO OWNER", "A HANDOVER WITH NO PAPER TRAIL", "NUMBERS WITHOUT UNITS"];
  const ghost = 1 - ramp(abs, cueFrame("S158:disappeared"), 20, ease);
  const paperX = ramp(abs, cueFrame("S160:paper"), 10);
  const check = ramp(abs, cueFrame("S164:checked"), 10);
  const ring = ramp(abs, cueFrame("S164:wrong") - 2, 14);
  // slow push toward the slot being filled
  const focusY = interpolate(abs, [num[0] - 10, num[1] - 10, num[2] - 10], [ROW_Y[0], ROW_Y[1], ROW_Y[2]], { ...clamp, easing: ease });
  const k = interpolate(abs, [num[0] - 20, num[0] + 10], [0, 1], { ...clamp, easing: ease });
  const zoom = 1 + 0.05 * k + interpolate(abs, [s113.from, num[0]], [0, 0.02], clamp);
  const ty = (540 - focusY) * 0.25 * k;
  return (
    <GridBackground>
      <AbsoluteFill style={{ scale: String(zoom), translate: `0px ${ty}px` }}>
        <div style={{ position: "absolute", left: 960, top: 515, width: 1360, height: 830, translate: `-50% ${interpolate(inP, [0, 1], [-30, -50])}%`, opacity: inP }}>
          {/* clipboard */}
          <div style={{ position: "absolute", inset: 0, background: "#9b7a4a", border: `3px solid ${colors.ink}`, borderRadius: 18, boxShadow: "12px 14px 0 rgba(0,0,0,0.4)" }} />
          <div style={{ position: "absolute", left: 40, right: 40, top: 44, bottom: 30, ...paper, boxShadow: "none" }} />
          <div style={{ position: "absolute", left: "50%", top: -26, translate: "-50% 0", width: 300, height: 70, background: "#7d858c", border: `3px solid ${colors.ink}`, borderRadius: 12 }} />
          <div style={{ position: "absolute", left: 0, right: 0, top: 84, textAlign: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 84, letterSpacing: 10, color: colors.ink, opacity: head }}>
            DIAGNOSIS
          </div>
          <div style={{ position: "absolute", left: 0, right: 0, top: 190, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, letterSpacing: 4, color: colors.redBright, opacity: sub, translate: `0px ${interpolate(sub, [0, 1], [14, 0])}px` }}>
            3 FAILURES · 0 STUPID PEOPLE
          </div>
          {ROW_Y.map((y, i) => {
            const n = pop(abs, num[i]);
            const t = ramp(abs, txt[i] - 2, 14);
            const top = y - 515 + 415 - 80;
            return (
              <div key={i} style={{ position: "absolute", left: 90, right: 90, top, height: 160, opacity: slotsIn, display: "flex", alignItems: "center", gap: 34, borderBottom: i < 2 ? "2px solid rgba(26,26,26,0.25)" : undefined }}>
                <div style={{ width: 96, height: 96, flex: "none", border: `4px solid ${colors.ink}`, borderRadius: "50%", display: "flex", justifyContent: "center", alignItems: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 60, background: n > 0 ? colors.ink : "transparent", color: colors.parchment }}>
                  <span style={{ scale: String(n), opacity: Math.min(1, n) }}>{i + 1}</span>
                </div>
                <div style={{ width: 200, flex: "none", display: "flex", justifyContent: "center", opacity: t, scale: String(interpolate(t, [0, 1], [0.85, 1])) }}>
                  {i === 0 ? <EmptyChair ghost={ghost} /> : i === 1 ? <Bubbles paperX={paperX} /> : <BareNumber check={check} ring={ring} />}
                </div>
                <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 54, letterSpacing: 2, lineHeight: 1.05, opacity: t, translate: `${interpolate(t, [0, 1], [24, 0])}px 0px` }}>{texts[i]}</div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

export const Shot113: React.FC = () => <Diagnosis abs={useAbs(113)} />;
export const Shot114: React.FC = () => <Diagnosis abs={useAbs(114)} />;
export const Shot115: React.FC = () => <Diagnosis abs={useAbs(115)} />;
export const Shot116: React.FC = () => <Diagnosis abs={useAbs(116)} />;

/* ------------------------------------------------------------------ shot 117: the aircraft after */

export const Shot117: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(117);
  const at = shot.beats[0].at;
  const x = interpolate(f, [at - 6, at + 8], [0, 1], { ...clamp, easing: ease });
  return (
    <AbsoluteFill>
      <ArchivePhoto src="gimli/photos/c-gaun-1984-toronto.jpg" f={f} dur={at + 14} zoom={[1.0, 1.06]} pan={[[0, 0], [-1, 0]]} tag="TORONTO · 1984" credit="PHOTO: ANDREW THOMAS · CC BY-SA 2.0" />
      {x > 0 ? (
        <AbsoluteFill style={{ opacity: x }}>
          <ArchivePhoto src="gimli/photos/c-gaun-2008-mojave.jpg" f={f - at + 8} dur={shot.durationInFrames - at + 8} zoom={[1.02, 1.1]} pan={[[0, 0], [1, 0]]} tag="MOJAVE · 2008" credit="PHOTO: AKRADECKI · CC BY-SA 3.0" />
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ shot 118: the Gimli Glider */

const GliderTitle: React.FC<{ p: number; size?: number }> = ({ p, size = 130 }) => (
  <div
    style={{
      fontFamily: fonts.serif,
      fontWeight: 700,
      fontSize: size,
      letterSpacing: interpolate(p, [0, 1], [30, 14]),
      color: colors.parchment,
      opacity: p,
      textShadow: "0 6px 30px rgba(0,0,0,0.55), 4px 5px 0 rgba(0,0,0,0.35)",
      whiteSpace: "nowrap",
    }}
  >
    THE GIMLI GLIDER
  </div>
);

export const Shot118: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(118);
  const { durationInFrames: d } = shotByNumber(118);
  const p = interpolate(f, [0, d], [0, 1], clamp);
  const title = ramp(abs, cueFrame("S167:gimli") - 4, 18);
  return (
    <AbsoluteFill>
      <CruiseScene
        camera={{ position: mix3(p, [6, 4, 46], [-4, 3, 44]), target: [0, 0, 0], fov: 38 }}
        abs={abs}
        leftStop={-1}
        rightStop={-1}
        contrails={false}
        jetPos={[0, -p * 2, 0]}
        jetRot={[0, 0, -0.03]}
      />
      <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 120 }}>
        <GliderTitle p={title} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ shot 119: write the units */

export const Shot119: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(119);
  const abs = useAbs(119);
  const zoom = interpolate(f, [0, shot.durationInFrames], [0.86, 0.92], clamp);
  const a = ramp(abs, cueFrame("S168:write") - 4, 14);
  const b = ramp(abs, shot.from + shot.beats[0].at - 2, 14);
  const inP = ramp(abs, shot.from, 16);
  const card = (text: string, p: number, color?: string): React.CSSProperties => ({
    ...paper,
    padding: "14px 40px",
    fontFamily: fonts.serif,
    fontWeight: 700,
    fontSize: 54,
    letterSpacing: 4,
    whiteSpace: "nowrap",
    opacity: p,
    translate: `0px ${interpolate(p, [0, 1], [20, 0])}px`,
    color,
  });
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 20 }}>
        <div style={{ scale: String(zoom), opacity: inP }}>
          <Notebook ticks={1} />
        </div>
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 960, top: 60, translate: "-50% 0" }}>
        <div style={card("WRITE THE UNITS ON EVERY LINE", a)}>WRITE THE UNITS ON EVERY LINE</div>
      </div>
      <div style={{ position: "absolute", left: 960, top: 820, translate: "-50% 0" }}>
        <div style={card("ESPECIALLY WHEN YOU'RE SURE", b, colors.redBright)}>ESPECIALLY WHEN YOU&apos;RE SURE</div>
      </div>
    </GridBackground>
  );
};

/* ------------------------------------------------------------------ shot 120: end card, reminder, end-screen space */

/** Where the end reminder starts (shot-120 local frame) and when its voice starts, relative to that. */
export const endReminderStart = () => sentenceEndFrame(173) - shotByNumber(120).from + 20;
export const END_VO_DELAY = 10;
/** Word timings (s) of public/gimli/remind-end.mp3, for its caption. */
export const END_WORDS: [string, number, number][] = [
  ["If", 0, 0.16], ["you", 0.2, 0.24], ["enjoyed", 0.32, 0.64], ["this", 0.72, 0.8], ["story,", 1, 1.44],
  ["hit", 1.52, 1.6], ["like", 1.68, 1.92], ["and", 2, 2.08], ["subscribe.", 2.36, 2.96],
  ["It", 3.08, 3.2], ["really", 3.28, 3.6], ["helps", 3.68, 3.84], ["the", 3.88, 3.92], ["channel.", 4, 4.56],
];
const END_LEN = 170; // frames the reminder graphic stays up

export const Shot120: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(120);
  const R = endReminderStart();
  const p = interpolate(f, [0, R + 20], [0, 1], clamp);
  const card = ramp(abs, shotByNumber(120).from + 4, 18);
  const thanks = ramp(abs, cueFrame("S173:thanks") - 3, 14);
  const toRemind = interpolate(f, [R - 8, R + 4], [0, 1], { ...clamp, easing: ease });
  const remindOut = interpolate(f, [R + END_LEN - 12, R + END_LEN], [1, 0], clamp);
  const g = f - R;
  const v = (t: number) => END_VO_DELAY + Math.round(t * 30);
  return (
    <AbsoluteFill>
      {f < R + 6 ? (
        <AbsoluteFill>
          <CruiseScene
            camera={{ position: mix3(p, [-30, 6, 70], [-46, 8, 96]), target: [6, 0, 0], fov: 36 }}
            abs={abs}
            leftStop={-1}
            rightStop={-1}
            contrails={false}
            jetPos={[0, -p * 3, 0]}
            jetRot={[0, 0, -0.03]}
          />
          <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 260, opacity: 1 - toRemind }}>
            <div style={{ ...paper, padding: "26px 70px", textAlign: "center", opacity: card, scale: String(interpolate(card, [0, 1], [0.94, 1])) }}>
              <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 82, letterSpacing: 6 }}>AIR CANADA FLIGHT 143</div>
              <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, letterSpacing: 6, opacity: 0.7, marginTop: 6 }}>23 JULY 1983</div>
              <div style={{ height: 3, background: colors.ink, margin: "18px 60px 16px", opacity: thanks }} />
              <div style={{ fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 600, fontSize: 52, opacity: thanks }}>Thanks for watching</div>
            </div>
          </AbsoluteFill>
        </AbsoluteFill>
      ) : null}
      {/* the end reminder, then a quiet background for YouTube's end-screen elements */}
      {toRemind > 0 ? (
        <AbsoluteFill style={{ opacity: toRemind }}>
          <GridBackground>
            {g < END_LEN ? (
              <AbsoluteFill style={{ opacity: remindOut }}>
                <LikeSubscribe g={g} clicks={[v(1.68), v(2.36), v(3.68)]} title="ENJOYED THE STORY?" />
              </AbsoluteFill>
            ) : null}
          </GridBackground>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};
