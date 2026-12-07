import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { cueFrame, shotByNumber } from "../data";
import { colors, fonts } from "../theme";
import { GridBackground } from "../ui";
import { useAbs } from "./Chapter1";
import { ChapterCard, clamp } from "./common";

const ease = Easing.inOut(Easing.cubic);
const out3 = Easing.out(Easing.cubic);
const GOLD_GLOW = "rgba(242,194,48,0.9)";

/** 0→1 from absolute frame `a` over `d` frames. */
const ramp = (abs: number, a: number, d = 14, easing = out3) => interpolate(abs, [a, a + d], [0, 1], { ...clamp, easing });
/** A stamp landing: big and faint → small and solid, with a little overshoot. */
const slam = (abs: number, a: number) => interpolate(abs, [a, a + 6, a + 9], [0, 1.06, 1], clamp);

const paper: React.CSSProperties = {
  background: colors.parchment,
  border: `3px solid ${colors.ink}`,
  boxShadow: "10px 12px 0 rgba(0,0,0,0.4)",
  color: colors.ink,
};

/** A simple head-and-shoulders silhouette. */
const Person: React.FC<{ size: number; color?: string; glow?: number }> = ({ size, color = colors.ink, glow = 0 }) => (
  <svg width={size} height={size * 1.1} viewBox="0 0 100 110" style={{ overflow: "visible", filter: glow > 0 ? `drop-shadow(0 0 ${18 * glow}px ${GOLD_GLOW})` : undefined }}>
    <circle cx={50} cy={32} r={22} fill={color} />
    <path d="M 8 108 C 8 72 26 60 50 60 C 74 60 92 72 92 108 Z" fill={color} />
  </svg>
);

const Stamp: React.FC<{ text: string; p: number; rotate?: number; size?: number }> = ({ text, p, rotate = -10, size = 40 }) =>
  p <= 0 ? null : (
    <div
      style={{
        position: "absolute",
        left: "50%",
        top: "30%",
        translate: "-50% -50%",
        rotate: `${rotate}deg`,
        scale: String(interpolate(p, [0, 1], [2.2, 1])),
        opacity: Math.min(1, p * 1.5) * 0.92,
        border: `6px solid ${colors.redBright}`,
        color: colors.redBright,
        fontFamily: fonts.mono,
        fontWeight: 700,
        fontSize: size,
        letterSpacing: 2,
        padding: "6px 18px",
        whiteSpace: "nowrap",
        background: "rgba(226,218,192,0.94)",
      }}
    >
      {text}
    </div>
  );

/* ------------------------------------------------------------------ shots 104–107: the airline's verdict */

const CARD_X = [440, 960, 1480];

/** One continuous board for shots 104–107: case file → memo → three personnel cards stamped in turn. */
const BlameBoard: React.FC<{ abs: number }> = ({ abs }) => {
  const s104 = shotByNumber(104);
  const t0 = s104.from;
  const memoAt = s104.from + s104.beats[0].at;
  const st = [cueFrame("S144:demoted"), cueFrame("S145:suspended"), cueFrame("S146:suspended")];
  const titleP = ramp(abs, t0 + 22, 14);
  const memo = ramp(abs, memoAt - 2, 16);
  const cards = [0, 1, 2].map((i) => ramp(abs, memoAt + 14 + i * 5, 16));
  // slow push toward the card being stamped
  const focus = interpolate(abs, [st[0] - 10, st[1] - 10, st[2] - 10, st[2] + 60], [CARD_X[0], CARD_X[1], CARD_X[2], CARD_X[2]], { ...clamp, easing: ease });
  const zoom = interpolate(abs, [memoAt, st[0], st[2] + 60], [1, 1.02, 1.035], clamp);
  const panX = (960 - focus) * 0.05 * interpolate(abs, [memoAt, st[0]], [0, 1], clamp);
  const shake = (i: number) => {
    const k = abs - st[i];
    return k >= 5 && k < 14 ? Math.sin(k * 2.6) * (14 - k) * 0.5 : 0;
  };
  const people: { name: string; role: string; n: number; stamp: string }[] = [
    { name: "ROBERT PEARSON", role: "CAPTAIN", n: 1, stamp: "DEMOTED · 6 MONTHS" },
    { name: "MAURICE QUINTAL", role: "FIRST OFFICER", n: 1, stamp: "SUSPENDED · 2 WEEKS" },
    { name: "GROUND CREW", role: "3 WORKERS", n: 3, stamp: "SUSPENDED" },
  ];
  return (
    <GridBackground>
      {/* the question stays on screen for the whole sequence */}
      <div style={{ position: "absolute", left: 960, top: 92, translate: `-50% ${interpolate(titleP, [0, 1], [20, 0])}px`, opacity: titleP, fontFamily: fonts.serif, fontWeight: 700, fontSize: 76, letterSpacing: 6, color: colors.parchment, whiteSpace: "nowrap", textShadow: "4px 5px 0 rgba(0,0,0,0.45)" }}>
        WHO WAS TO BLAME?
      </div>
      <AbsoluteFill style={{ scale: String(zoom), translate: `${panX}px 0px` }}>
        {/* the airline's memo */}
        <div
          style={{
            position: "absolute",
            left: 960,
            top: 318,
            translate: `-50% ${interpolate(memo, [0, 1], [-160, -50])}%`,
            opacity: memo,
            ...paper,
            padding: "18px 44px 20px",
            textAlign: "center",
            whiteSpace: "nowrap",
          }}
        >
          <div style={{ fontFamily: fonts.mono, fontSize: 28, letterSpacing: 5, opacity: 0.6 }}>AIR CANADA · THE AIRLINE&apos;S VERDICT</div>
          <div style={{ fontFamily: fonts.serif, fontSize: 60, fontWeight: 700, letterSpacing: 3, marginTop: 4 }}>THE CREW AND THE MECHANICS</div>
        </div>
        {/* personnel cards */}
        {people.map((p, i) => (
          <div
            key={p.name}
            style={{
              position: "absolute",
              left: CARD_X[i],
              top: 668,
              width: 480,
              height: 420,
              translate: `calc(-50% + ${shake(i)}px) ${interpolate(cards[i], [0, 1], [-30, -50])}%`,
              opacity: cards[i],
              ...paper,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              paddingTop: 30,
            }}
          >
            <div style={{ display: "flex", gap: 6, height: 190, alignItems: "flex-end", background: "#c9bd99", width: 300, justifyContent: "center", border: `2px solid ${colors.ink}` }}>
              {Array.from({ length: p.n }, (_, k) => (
                <Person key={k} size={p.n > 1 ? 82 : 150} color="#4a4538" />
              ))}
            </div>
            <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 40, letterSpacing: 2, marginTop: 22 }}>{p.name}</div>
            <div style={{ fontFamily: fonts.mono, fontSize: 28, letterSpacing: 4, opacity: 0.65, marginTop: 4 }}>{p.role}</div>
            <Stamp text={p.stamp} p={slam(abs, st[i])} rotate={[-9, 7, -6][i]} size={i === 2 ? 44 : 32} />
          </div>
        ))}
      </AbsoluteFill>
    </GridBackground>
  );
};

export const Shot104: React.FC = () => {
  const abs = useAbs(104);
  return (
    <AbsoluteFill>
      <BlameBoard abs={abs} />
      <ChapterCard number={7} title="THE BLAME" outAt={20} />
    </AbsoluteFill>
  );
};
export const Shot105: React.FC = () => <BlameBoard abs={useAbs(105)} />;
export const Shot106: React.FC = () => <BlameBoard abs={useAbs(106)} />;
export const Shot107: React.FC = () => <BlameBoard abs={useAbs(107)} />;

/* ------------------------------------------------------------------ shots 108–110: the board of inquiry */

type Box = { id: string; label: string; x: number; y: number };
const ORG: Box[] = [
  { id: "top", label: "AIR CANADA", x: 960, y: 250 },
  { id: "mgmt", label: "MANAGEMENT", x: 330, y: 540 },
  { id: "train", label: "TRAINING", x: 750, y: 540 },
  { id: "maint", label: "MAINTENANCE", x: 1170, y: 540 },
  { id: "fuel", label: "FUELING", x: 1590, y: 540 },
  { id: "pilots", label: "PILOTS", x: 960, y: 840 },
];
const FINDINGS: { text: string; box: string }[] = [
  { text: "WEAK PROCEDURES", box: "mgmt" },
  { text: "NOT ENOUGH TRAINING", box: "train" },
  { text: "NO OWNER FOR THE FUEL CALCULATION", box: "fuel" },
];

const ReportCover: React.FC<{ scale?: number }> = ({ scale = 1 }) => (
  <div style={{ width: 600 * scale, height: 780 * scale, background: "#1d2c4f", border: `${3 * scale}px solid ${colors.ink}`, boxShadow: `${10 * scale}px ${12 * scale}px 0 rgba(0,0,0,0.45)`, position: "relative", overflow: "hidden" }}>
    <div style={{ position: "absolute", inset: 18 * scale, border: `${2 * scale}px solid ${colors.gold}` }} />
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", paddingTop: 90 * scale, color: colors.parchment, textAlign: "center" }}>
      <svg width={120 * scale} height={120 * scale} viewBox="0 0 100 100">
        <circle cx={50} cy={50} r={44} fill="none" stroke={colors.gold} strokeWidth={4} />
        <path d="M 50 18 L 58 40 L 80 40 L 62 54 L 69 76 L 50 62 L 31 76 L 38 54 L 20 40 L 42 40 Z" fill={colors.gold} />
      </svg>
      <div style={{ fontFamily: fonts.mono, fontSize: 30 * scale, letterSpacing: 6 * scale, marginTop: 40 * scale, opacity: 0.8 }}>BOARD OF INQUIRY</div>
      <div style={{ fontFamily: fonts.serif, fontSize: 72 * scale, fontWeight: 700, letterSpacing: 4 * scale, marginTop: 30 * scale, lineHeight: 1.05 }}>
        FINAL
        <br />
        REPORT
      </div>
      <div style={{ width: 300 * scale, height: 3 * scale, background: colors.gold, margin: `${34 * scale}px 0` }} />
      <div style={{ fontFamily: fonts.mono, fontSize: 28 * scale, letterSpacing: 3 * scale, opacity: 0.8 }}>AIR CANADA BOEING 767</div>
      <div style={{ fontFamily: fonts.mono, fontSize: 28 * scale, letterSpacing: 3 * scale, opacity: 0.8, marginTop: 8 * scale }}>C-GAUN · GIMLI</div>
      <div style={{ fontFamily: fonts.serif, fontSize: 64 * scale, fontWeight: 700, marginTop: 40 * scale, color: colors.gold }}>1985</div>
    </div>
  </div>
);

/** One continuous graphic for shots 108–110: the report arrives, the blame spreads over the org chart, findings tick in. */
const Inquiry: React.FC<{ abs: number }> = ({ abs }) => {
  const s108 = shotByNumber(108);
  const s109 = shotByNumber(109);
  const s110 = shotByNumber(110);
  const coverIn = ramp(abs, s108.from, 20);
  const coverAway = ramp(abs, s109.from - 8, 10, ease);
  const coverZoom = interpolate(abs, [s108.from, s109.from], [1, 1.06], clamp);
  // the org chart: pilots first, then the arrows fan out to everyone else
  const chartIn = ramp(abs, s109.from + 1, 12);
  const spreadAt = cueFrame("S148:spread");
  const others = ORG.filter((b) => b.id !== "pilots");
  const arrowP = (i: number) => ramp(abs, spreadAt - 4 + i * 6, 14);
  // in 110 the chart slides left for the findings list
  const side = interpolate(abs, [s110.from - 4, s110.from + 18], [0, 1], { ...clamp, easing: ease });
  const chartScale = interpolate(side, [0, 1], [1, 0.62]);
  const chartX = interpolate(side, [0, 1], [0, -360]);
  const chartY = interpolate(side, [0, 1], [0, 70]);
  const findAt = [s110.from + 4, s110.from + s110.beats[0].at, s110.from + s110.beats[1].at];
  const pilots = ORG.find((b) => b.id === "pilots")!;
  const highlighted = (id: string) => {
    const i = FINDINGS.findIndex((x) => x.box === id);
    return i >= 0 ? ramp(abs, findAt[i], 10) : 0;
  };
  const drift = interpolate(abs, [s109.from, s110.from + s110.durationInFrames], [1, 1.04], clamp);
  return (
    <GridBackground>
      {chartIn > 0 ? (
        <AbsoluteFill style={{ scale: String(drift) }}>
          <AbsoluteFill style={{ opacity: chartIn, transformOrigin: "960px 540px", transform: `translate(${chartX}px, ${chartY}px) scale(${chartScale})` }}>
            <svg width={1920} height={1080} style={{ position: "absolute", overflow: "visible" }}>
              <defs>
                <marker id="ah" viewBox="0 0 10 10" refX={8} refY={5} markerWidth={5} markerHeight={5} orient="auto-start-reverse">
                  <path d="M 0 0 L 10 5 L 0 10 z" fill={colors.redBright} />
                </marker>
              </defs>
              {/* reporting lines */}
              {others
                .filter((b) => b.id !== "top")
                .map((b) => (
                  <g key={b.id} stroke="rgba(220,211,184,0.35)" strokeWidth={3} fill="none">
                    <path d={`M 960 290 L 960 420 L ${b.x} 420 L ${b.x} 500`} />
                    <path d={`M ${b.x} 580 L ${b.x} 700 L 960 700 L 960 800`} />
                  </g>
                ))}
              {/* blame arrows from the pilots to everyone */}
              {others.map((b, i) => {
                const p = arrowP(i);
                if (p <= 0) return null;
                const x0 = pilots.x + (b.x - pilots.x) * 0.08;
                const y0 = pilots.y - 44;
                const x1 = b.x;
                const y1 = b.y + (b.id === "top" ? 44 : 44);
                const len = Math.hypot(x1 - x0, y1 - y0);
                return (
                  <line
                    key={b.id}
                    x1={x0}
                    y1={y0}
                    x2={x0 + (x1 - x0) * p}
                    y2={y0 + (y1 - y0) * p}
                    stroke={colors.redBright}
                    strokeWidth={7}
                    strokeDasharray={`${len} ${len}`}
                    markerEnd={p > 0.9 ? "url(#ah)" : undefined}
                    opacity={0.9}
                  />
                );
              })}
            </svg>
            {ORG.map((b) => {
              const i = others.indexOf(b);
              const red = b.id === "pilots" ? 1 : ramp(arrowP(i) * 100, 85, 15);
              const hl = highlighted(b.id);
              return (
                <div
                  key={b.id}
                  style={{
                    position: "absolute",
                    left: b.x,
                    top: b.y,
                    translate: "-50% -50%",
                    width: b.id === "top" ? 420 : 340,
                    padding: "18px 0",
                    textAlign: "center",
                    ...paper,
                    background: red > 0 ? `color-mix(in srgb, ${colors.parchment} ${100 - 45 * red}%, #e0574a)` : colors.parchment,
                    fontFamily: fonts.serif,
                    fontWeight: 700,
                    fontSize: 40,
                    letterSpacing: 3,
                    outline: hl > 0 ? `${8 * hl}px solid ${colors.gold}` : undefined,
                    outlineOffset: 6,
                    scale: String(1 + 0.06 * hl * (1 - ramp(abs, findAt[Math.max(0, FINDINGS.findIndex((x) => x.box === b.id))] + 10, 12))),
                  }}
                >
                  {b.label}
                </div>
              );
            })}
          </AbsoluteFill>
        </AbsoluteFill>
      ) : null}
      {/* findings list */}
      {side > 0 ? (
        <div style={{ position: "absolute", left: 1120, top: 250, width: 740, opacity: side, translate: `${interpolate(side, [0, 1], [60, 0])}px 0px`, ...paper, padding: "28px 40px 34px" }}>
          <div style={{ fontFamily: fonts.mono, fontSize: 30, letterSpacing: 6, opacity: 0.6 }}>BOARD OF INQUIRY · FINDINGS</div>
          <div style={{ height: 3, background: colors.ink, margin: "12px 0 18px" }} />
          {FINDINGS.map((x, i) => {
            const p = ramp(abs, findAt[i], 12);
            return (
              <div key={x.text} style={{ display: "flex", alignItems: "center", gap: 22, minHeight: 100, opacity: p, translate: `${interpolate(p, [0, 1], [24, 0])}px 0px` }}>
                <div style={{ width: 54, height: 54, flex: "none", border: `4px solid ${colors.ink}`, display: "flex", justifyContent: "center", alignItems: "center", fontSize: 44, fontWeight: 700, color: colors.redBright }}>
                  {p > 0.5 ? "✓" : ""}
                </div>
                <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 40, letterSpacing: 1.5, lineHeight: 1.1 }}>{x.text}</div>
              </div>
            );
          })}
        </div>
      ) : null}
      {/* the report cover: arrives, then shrinks into the corner */}
      {coverAway < 1 ? (
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
          <div
            style={{
              opacity: 1 - coverAway,
              translate: `${interpolate(coverIn, [0, 1], [0, 0])}px ${interpolate(coverIn, [0, 1], [1000, 0]) + interpolate(coverAway, [0, 1], [0, -200])}px`,
              rotate: `${interpolate(coverIn, [0, 1], [8, -2])}deg`,
              scale: String(coverZoom * interpolate(coverAway, [0, 1], [1, 0.5])),
            }}
          >
            <ReportCover />
          </div>
        </AbsoluteFill>
      ) : null}
    </GridBackground>
  );
};

export const Shot108: React.FC = () => <Inquiry abs={useAbs(108)} />;
export const Shot109: React.FC = () => <Inquiry abs={useAbs(109)} />;
export const Shot110: React.FC = () => <Inquiry abs={useAbs(110)} />;

/* ------------------------------------------------------------------ shot 111: the system set them up */

const CHAIN = ["NEW METRIC JET", "NO FLIGHT ENGINEER", "BROKEN GAUGE", "NUMBERS WITHOUT UNITS"];

export const Shot111: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(111);
  const { from, durationInFrames: d } = shotByNumber(111);
  const savedAt = cueFrame("S152:saved");
  const title = ramp(abs, cueFrame("S152:system") - 4, 14);
  const glow = ramp(abs, savedAt - 2, 14);
  const zoom = interpolate(f, [0, d], [1, 1.035], clamp);
  const xs = [230, 590, 950, 1310];
  const y = 560;
  return (
    <GridBackground>
      <AbsoluteFill style={{ scale: String(zoom) }}>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          <defs>
            <marker id="ah2" viewBox="0 0 10 10" refX={8} refY={5} markerWidth={4} markerHeight={4} orient="auto">
              <path d="M 0 0 L 10 5 L 0 10 z" fill={colors.redBright} />
            </marker>
          </defs>
          {[...xs.slice(1), 1640].map((x2, i) => {
            const p = ramp(abs, from + 10 + i * 9 + 6, 10);
            const x1 = xs[i] + 150;
            const xe = x2 - (i === 3 ? 90 : 150);
            return p > 0 ? <line key={i} x1={x1} y1={y} x2={x1 + (xe - x1) * p} y2={y} stroke={colors.redBright} strokeWidth={8} markerEnd={p > 0.9 ? "url(#ah2)" : undefined} /> : null;
          })}
        </svg>
        {CHAIN.map((t, i) => {
          const p = ramp(abs, from + 4 + i * 9, 12);
          return (
            <div
              key={t}
              style={{
                position: "absolute",
                left: xs[i],
                top: y,
                translate: "-50% -50%",
                width: 270,
                height: 170,
                ...paper,
                display: "flex",
                justifyContent: "center",
                alignItems: "center",
                textAlign: "center",
                fontFamily: fonts.serif,
                fontWeight: 700,
                fontSize: 36,
                letterSpacing: 2,
                lineHeight: 1.1,
                padding: "0 14px",
                opacity: p,
                scale: String(interpolate(p, [0, 1], [0.85, 1])),
              }}
            >
              {t}
            </div>
          );
        })}
        {/* the two pilots at the end of the chain */}
        <div style={{ position: "absolute", left: 1710, top: y + 10, translate: "-50% -50%", display: "flex", gap: 10, opacity: ramp(abs, from + 46, 12) }}>
          <Person size={100} color={glow > 0.5 ? "#f2c230" : colors.parchment} glow={glow} />
          <Person size={100} color={glow > 0.5 ? "#f2c230" : colors.parchment} glow={glow} />
        </div>
        <div style={{ position: "absolute", left: 1710, top: y + 120, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 3, color: colors.parchment, opacity: ramp(abs, from + 46, 12), whiteSpace: "nowrap" }}>
          THE PILOTS
        </div>
        <div style={{ position: "absolute", left: 1710, top: y - 140, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 700, fontSize: 34, letterSpacing: 3, color: "#f2c230", opacity: glow, whiteSpace: "nowrap" }}>
          SAVED EVERYONE
        </div>
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 960, top: 180, translate: `-50% ${interpolate(title, [0, 1], [20, 0])}px`, opacity: title, ...paper, padding: "16px 44px", fontFamily: fonts.serif, fontWeight: 700, fontSize: 60, letterSpacing: 4, whiteSpace: "nowrap" }}>
        THE SYSTEM SET THEM UP
      </div>
    </GridBackground>
  );
};

/* ------------------------------------------------------------------ shot 112: the diploma */

export const Shot112: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(112);
  const { from, durationInFrames: d } = shotByNumber(112);
  const inP = ramp(abs, from, 22);
  const seal = slam(abs, cueFrame("S153:award"));
  const names = ramp(abs, from + 12, 16);
  const title = ramp(abs, from + 8, 16);
  const zoom = interpolate(f, [0, d], [0.97, 1.06], { ...clamp, easing: Easing.inOut(Easing.sin) });
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", scale: String(zoom) }}>
        <div
          style={{
            position: "relative",
            width: 1380,
            height: 860,
            background: "#efe6cc",
            border: `3px solid ${colors.ink}`,
            boxShadow: "14px 16px 0 rgba(0,0,0,0.45)",
            opacity: inP,
            translate: `0px ${interpolate(inP, [0, 1], [80, 0])}px`,
            rotate: `${interpolate(inP, [0, 1], [3, -1])}deg`,
            color: colors.ink,
            textAlign: "center",
          }}
        >
          <div style={{ position: "absolute", inset: 22, border: `6px double ${colors.goldDark}` }} />
          <div style={{ position: "absolute", inset: 40, border: `2px solid ${colors.goldDark}` }} />
          <div style={{ paddingTop: 90, fontFamily: fonts.mono, fontSize: 30, letterSpacing: 8, opacity: 0.7 }}>FÉDÉRATION AÉRONAUTIQUE INTERNATIONALE</div>
          <div style={{ fontFamily: fonts.serif, fontSize: 64, fontWeight: 700, letterSpacing: 3, marginTop: 34, opacity: title, scale: String(interpolate(title, [0, 1], [0.95, 1])), lineHeight: 1.1 }}>
            DIPLOMA FOR
            <br />
            OUTSTANDING AIRMANSHIP
          </div>
          <div style={{ width: 520, height: 3, background: colors.goldDark, margin: "40px auto 34px" }} />
          <div style={{ opacity: names, fontFamily: fonts.serif, fontStyle: "italic", fontSize: 52, fontWeight: 600, lineHeight: 1.35 }}>
            Captain Robert Pearson
            <br />
            First Officer Maurice Quintal
          </div>
          {/* gold seal with ribbons */}
          <div style={{ position: "absolute", right: 90, bottom: 70, scale: String(interpolate(seal, [0, 1], [1.8, 1])), opacity: Math.min(1, seal * 1.5) }}>
            <svg width={190} height={240} viewBox="0 0 190 240">
              <path d="M 60 120 L 40 236 L 72 212 L 92 236 L 95 130 Z" fill={colors.redBright} />
              <path d="M 130 120 L 150 236 L 118 212 L 98 236 L 95 130 Z" fill={colors.red} />
              {Array.from({ length: 24 }, (_, i) => {
                const a = (i / 24) * Math.PI * 2;
                return <circle key={i} cx={95 + Math.cos(a) * 78} cy={95 + Math.sin(a) * 78} r={14} fill={colors.gold} />;
              })}
              <circle cx={95} cy={95} r={78} fill={colors.gold} stroke={colors.goldDark} strokeWidth={4} />
              <circle cx={95} cy={95} r={58} fill="none" stroke={colors.goldDark} strokeWidth={3} />
              <text x={95} y={108} textAnchor="middle" fontFamily={fonts.serif} fontWeight={700} fontSize={40} fill={colors.goldDark}>
                FAI
              </text>
            </svg>
          </div>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};
