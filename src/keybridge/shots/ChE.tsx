import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { colors, fonts } from "../theme";
import { at, beatAt, ramp, shotLen, TopTag } from "./common";
import { Tag } from "../../grid/shots/common";
import { project } from "../../grid/map";
import {
  BRIDGE_DOTS,
  DataTag,
  Doc,
  HBars,
  Mark,
  Navy,
  NoSign,
  OL,
  OneLine,
  PoliceIcon,
  PostMortem,
  ShipSide,
  Stamp,
  Svg,
  T,
  TB,
  TerminalBlock,
  Thermal,
  Timer,
  TopDown,
  TruckIcon,
  USBridges,
  Waves,
  laneY,
  tbY,
  tx,
} from "./kb";

/*
 * Chapter group E: "The investigation" (shots 101–131).
 * 101 photo · 102–103 one-line · 104–111 terminal-block macro · 112 thermal · 113 maintenance plan ·
 * 114–119 recovery bar · 120 photo · 121–123 truss/pier check · 124–127 planning, warning ·
 * 128 credit · 129–131 U.S. bridges.
 */

const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;
const OUTC = "#14161c";
const INKC = "#e9f1fb";

/** Frame of a cue local to shot n (falls back if the word is missing, so a render never throws). */
const cue = (n: number, c: string, fb = 0) => {
  try {
    return at(n, c);
  } catch {
    return fb;
  }
};

/** Content fades in over n frames (for shots that change look). */
const FadeIn: React.FC<{ n?: number; children: React.ReactNode }> = ({ n = 10, children }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ opacity: ramp(f, 0, n) }}>{children}</AbsoluteFill>;
};

// =====================================================================
// Archive photos
// =====================================================================

const Photo: React.FC<{ n: number; src: string; credit: string; tag: string; tagFrom: number; origin?: string; to?: number }> = ({ n, src, credit, tag, tagFrom, origin = "50% 50%", to = 1.08 }) => {
  const f = useCurrentFrame();
  const s = interpolate(f, [0, shotLen(n)], [1, to], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ opacity: ramp(f, 0, 12) }}>
        <AbsoluteFill style={{ transform: `scale(${s})`, transformOrigin: origin }}>
          <Img src={staticFile(src)} style={{ width: 1920, height: 1080, objectFit: "cover" }} />
        </AbsoluteFill>
        <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.5) 100%)" }} />
        <div style={{ position: "absolute", right: 40, bottom: 52, ...mono, fontSize: 18, letterSpacing: 1, color: "rgba(255,255,255,0.9)", background: "rgba(0,0,0,0.6)", padding: "4px 10px", whiteSpace: "nowrap" }}>{credit}</div>
      </AbsoluteFill>
      <DataTag text={tag} from={tagFrom} />
    </AbsoluteFill>
  );
};

/** 101: aerial of the wreckage, slow zoom. */
const Shot101: React.FC = () => <Photo n={101} src="keybridge/photos/wreck-aerial.jpg" credit="U.S. COAST GUARD PHOTO · PUBLIC DOMAIN" tag="NTSB · 20 MONTHS" tagFrom={cue(101, "S115:twenty", 40)} origin="35% 55%" />;

/** 120: the truss across Dali's bow. */
const Shot120: React.FC = () => <Photo n={120} src="keybridge/photos/truss-bow.jpg" credit="U.S. ARMY CORPS OF ENGINEERS PHOTO · PUBLIC DOMAIN" tag={"“IT WAS THE TRUSS”?"} tagFrom={cue(120, "S137:truss", 60)} origin="62% 45%" />;

// =====================================================================
// 102–103: the electrical one-line
// =====================================================================

/** 102: the one-line comes apart into its parts (clipped copies pushed apart). */
const Shot102: React.FC = () => {
  const f = useCurrentFrame();
  const e = ramp(f, cue(102, "S116:apart", 25) - 4, cue(102, "S116:piece", 55) + 10);
  const pieces: { clip: string; dx: number; dy: number; box: [number, number, number, number] }[] = [
    { clip: "inset(0px 0px 800px 0px)", dx: 0, dy: -70, box: [600, 166, 720, 110] },
    { clip: "inset(280px 960px 350px 0px)", dx: -150, dy: 0, box: [540, 300, 420, 420] },
    { clip: "inset(280px 0px 350px 960px)", dx: 150, dy: 0, box: [960, 300, 420, 420] },
    { clip: "inset(730px 0px 0px 0px)", dx: 0, dy: 70, box: [370, 770, 1180, 100] },
  ];
  return (
    <Navy>
      <FadeIn>
        <AbsoluteFill style={{ transform: "scale(0.8)", transformOrigin: "960px 520px" }}>
          {pieces.map((pc, i) => (
            <AbsoluteFill key={i} style={{ translate: `${pc.dx * e}px ${pc.dy * e}px` }}>
              <AbsoluteFill style={{ clipPath: pc.clip }}>
                <OneLine labels={1 - e} />
              </AbsoluteFill>
              <Svg>
                <rect x={pc.box[0]} y={pc.box[1]} width={pc.box[2]} height={pc.box[3]} fill="none" stroke={colors.gold} strokeWidth={3} strokeDasharray="12 10" opacity={e * 0.7} />
              </Svg>
            </AbsoluteFill>
          ))}
        </AbsoluteFill>
        <TopTag top={50} size={46} from={8}>
          PIECE BY PIECE
        </TopTag>
      </FadeIn>
    </Navy>
  );
};

/** 103: back to the switchboard drawing; a pin on transformer 1's breaker, where the wire was, glows. */
const Shot103: React.FC = () => {
  const f = useCurrentFrame();
  const w = cue(103, "S117:wire", 45);
  const pin = ramp(f, w - 10, w + 4);
  const glow = 0.6 + 0.4 * Math.sin(f * 0.25);
  const x = OL.t2x;
  const y = OL.brA;
  return (
    <Navy>
      <FadeIn n={8}>
        <OneLine labels={1} {...AFTER}>
          <circle cx={x} cy={y} r={70} fill={colors.thermalHot} opacity={0.3 * pin * glow} />
          <rect x={x - 90} y={y - 60} width={180} height={120} fill="none" stroke={colors.gold} strokeWidth={5} strokeDasharray="12 10" opacity={ramp(f, 6, 20)} />
          <g opacity={pin} transform={`translate(${x - 26} ${y})`}>
            <circle cx={0} cy={0} r={12} fill={colors.redBright} stroke={OUTC} strokeWidth={3} />
            <line x1={0} y1={0} x2={-90} y2={0} stroke={colors.redBright} strokeWidth={4} />
            <rect x={-290} y={-25} width={200} height={50} fill="rgba(0,0,0,0.8)" stroke={colors.redBright} strokeWidth={2} />
            <T x={-190} y={10} size={26} color={colors.white}>
              ONE WIRE
            </T>
          </g>
        </OneLine>
        <TopTag top={60} size={46} from={4}>
          BLACKOUT #1: ONE WIRE
        </TopTag>
      </FadeIn>
    </Navy>
  );
};

// =====================================================================
// 104–111: terminal-block macro
// =====================================================================

/** Bad-wire focus point (block coords) and where it lands on screen when zoomed. */
const FOC = { x: 1140, y: tbY(TB.bad), sx: 960, sy: 500, k: 0.8 };
/** Screen position of a block point at zoom z (0..1). */
const zs = (x: number, y: number, z: number): [number, number] => {
  const s = 1 + FOC.k * z;
  return [FOC.x + (FOC.sx - FOC.x) * z + (x - FOC.x) * s, FOC.y + (FOC.sy - FOC.y) * z + (y - FOC.y) * s];
};
const badTip = TB.x0 + 120 - 34;
const badSleeveX = badTip - 70;

type TBProps = React.ComponentProps<typeof TerminalBlock>;
const TBView: React.FC<{ zoom?: number; tb?: TBProps; children?: React.ReactNode }> = ({ zoom = 0, tb = {}, children }) => {
  const s = 1 + FOC.k * zoom;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ transform: `translate(${(FOC.sx - FOC.x) * zoom}px, ${(FOC.sy - FOC.y) * zoom}px) scale(${s})`, transformOrigin: `${FOC.x}px ${FOC.y}px` }}>
        <TerminalBlock {...tb} />
      </AbsoluteFill>
      {zoom > 0 ? (
        <AbsoluteFill style={{ opacity: zoom, background: "linear-gradient(180deg, rgba(7,11,24,0.82) 0px, rgba(7,11,24,0.82) 400px, rgba(7,11,24,0) 440px, rgba(7,11,24,0) 580px, rgba(7,11,24,0.82) 620px)" }} />
      ) : null}
      {children}
    </AbsoluteFill>
  );
};

/** Callout box with a leader line to a point (screen coords). */
const Callout: React.FC<{ to: [number, number]; at: [number, number]; text: string; p: number; color?: string; size?: number }> = ({ to, at: a, text, p, color = colors.gold, size = 28 }) => {
  const w = text.length * size * 0.62 + 36;
  return (
    <Svg opacity={p}>
      <line x1={a[0]} y1={a[1]} x2={to[0]} y2={to[1]} stroke={color} strokeWidth={3} />
      <circle cx={to[0]} cy={to[1]} r={7} fill={color} stroke={OUTC} strokeWidth={2} />
      <rect x={a[0] - w / 2} y={a[1] - size * 0.9 - 6} width={w} height={size * 1.5 + 6} fill="rgba(0,0,0,0.82)" stroke={color} strokeWidth={2} />
      <T x={a[0]} y={a[1] + size * 0.22} size={size} color={colors.white}>
        {text}
      </T>
    </Svg>
  );
};

/** 104: terminal block, spring clamps, control wires coming in. */
const Shot104: React.FC = () => {
  const f = useCurrentFrame();
  const wires = ramp(f, 14, 80);
  const wl = ramp(f, cue(104, "S118:wires", 150) - 4, cue(104, "S118:wires", 150) + 10);
  const blk = ramp(f, cue(104, "S118:plastic", 80) - 4, cue(104, "S118:plastic", 80) + 12);
  const clamp = ramp(f, cue(104, "S118:clamps", 120) - 4, cue(104, "S118:clamps", 120) + 12);
  return (
    <Navy>
      <FadeIn>
        <TBView tb={{ wires, sleeves: 0 }} />
        <Callout to={[TB.x0 + 280, TB.y0 + 20]} at={[1600, 220]} text="PLASTIC BLOCK" p={blk} />
        <Callout to={[TB.x0 + 150, tbY(5)]} at={[1620, 760]} text="SPRING CLAMP" p={clamp} />
        <Callout to={[640, tbY(6)]} at={[520, 830]} text="CONTROL WIRES" p={wl} />
        <TopTag top={90} size={48} from={cue(104, "S118:terminal", 50)}>
          TERMINAL BLOCK
        </TopTag>
      </FadeIn>
    </Navy>
  );
};

/** 105: every wire gets its printed label sleeve. */
const Shot105: React.FC = () => {
  const f = useCurrentFrame();
  const l = cue(105, "S119:label", 30);
  const sleeves = ramp(f, l - 6, l + 34);
  return (
    <Navy>
      <TBView tb={{ sleeves }} />
      <Callout to={[935, tbY(0) - 18]} at={[560, 200]} text="X380" p={ramp(f, l + 30, l + 44)} size={26} />
      <TopTag top={90} size={48} from={l - 4}>
        LABEL SLEEVES
      </TopTag>
    </Navy>
  );
};

/** 106: zoom into the bad wire: its label sits right at the end. */
const Shot106: React.FC = () => {
  const f = useCurrentFrame();
  const z = ramp(f, 0, 34);
  const c = cue(106, "S120:close", 60);
  const sleeve = zs(badSleeveX + 45, FOC.y - 17, 1);
  const clampPt = zs(TB.x0 + 150, FOC.y + 26, 1);
  return (
    <Navy>
      <TBView zoom={z} />
      <Callout to={sleeve} at={[sleeve[0] - 300, 380]} text="LABEL" p={ramp(f, cue(106, "S120:label", 30), cue(106, "S120:label", 30) + 12)} />
      <Callout to={clampPt} at={[clampPt[0] + 260, 640]} text="CLAMP" p={ramp(f, c, c + 12)} />
      <TopTag top={70} size={46} from={c - 6}>
        LABEL TOO CLOSE TO THE END
      </TopTag>
    </Navy>
  );
};

/** 107: the tip stops short of the clamp: gap highlighted. */
const Shot107: React.FC = () => {
  const f = useCurrentFrame();
  const t = cue(107, "S121:tip", 15);
  const gap = ramp(f, t, t + 14);
  const gp = zs(badTip + 17, FOC.y + 22, 1);
  return (
    <Navy>
      <TBView zoom={1} tb={{ gap, glow: 0 }} />
      <Callout to={gp} at={[gp[0] + 240, 640]} text="GAP" p={ramp(f, cue(107, "S121:clamp", 100) - 10, cue(107, "S121:clamp", 100) + 4)} color={colors.redBright} />
      <TopTag top={70} size={46} from={t}>
        NOT FULLY INSERTED
      </TopTag>
    </Navy>
  );
};

/** A tear-off calendar page that flips through years. */
const YearCard: React.FC<{ year: number; x: number; y: number; p: number }> = ({ year, x, y, p }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p, width: 360, background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", textAlign: "center" }}>
    <div style={{ background: colors.redBright, height: 46, display: "flex", justifyContent: "center", alignItems: "center", gap: 70 }}>
      <div style={{ width: 16, height: 16, borderRadius: 8, background: "#f4efe2" }} />
      <div style={{ width: 16, height: 16, borderRadius: 8, background: "#f4efe2" }} />
    </div>
    <div style={{ ...mono, fontSize: 120, color: colors.ink, padding: "10px 0 16px", letterSpacing: 4 }}>{year}</div>
  </div>
);

/** 108: calendar 2015 → 2024; the wire sat like that since the ship was built. */
const Shot108: React.FC = () => {
  const f = useCurrentFrame();
  const run = ramp(f, 10, shotLen(108) - 16);
  const year = 2015 + Math.round(run * 9);
  return (
    <Navy>
      <TBView zoom={1} tb={{ ruler: 0, gap: 1, dim: ramp(f, 0, 10) * 0.6 }} />
      <YearCard year={year} x={470} y={480} p={ramp(f, 0, 10)} />
      <TopTag top={70} size={46} from={cue(108, "S122:since", 10)}>
        SINCE THE SHIP WAS BUILT
      </TopTag>
    </Navy>
  );
};

/** Contact icon: two contacts pulling apart, spark between. */
const ContactIcon: React.FC<{ x: number; y: number; open: number; spark: number; frame: number }> = ({ x, y, open, spark, frame }) => (
  <Svg>
    <g transform={`translate(${x} ${y})`}>
      <rect x={-190} y={-150} width={380} height={300} fill="rgba(0,0,0,0.78)" stroke="rgba(255,255,255,0.3)" strokeWidth={2} />
      <rect x={-120 - open * 40} y={-30} width={100} height={60} fill="#c9a227" stroke={OUTC} strokeWidth={3} />
      <rect x={20 + open * 40} y={-30} width={100} height={60} fill="#b9c3cf" stroke={OUTC} strokeWidth={3} />
      <g opacity={spark}>
        {[0, 1, 2, 3, 4, 5, 6].map((k) => {
          const a = k * 0.9 + frame * 0.4;
          return <line key={k} x1={0} y1={0} x2={Math.cos(a) * 46} y2={Math.sin(a * 1.3) * 46} stroke="#ffe08a" strokeWidth={5} strokeLinecap="round" />;
        })}
        <circle r={16} fill="#fff7d0" />
      </g>
      <T x={0} y={110} size={28} color={open > 0.5 ? "#ff8a7a" : colors.white}>
        {open > 0.5 ? "NO CONTACT" : "CONTACT"}
      </T>
    </g>
  </Svg>
);

/** 109: a spark, and the connection opens. */
const Shot109: React.FC = () => {
  const f = useCurrentFrame();
  const l = cue(109, "S123:lost", 40);
  const spark = ramp(f, l - 14, l - 4) * (1 - ramp(f, l + 6, l + 20)) * (0.7 + 0.3 * Math.sin(f * 1.7));
  const open = ramp(f, l - 2, l + 12);
  return (
    <Navy>
      <TBView zoom={1} tb={{ ruler: 0, gap: 1, dim: 0.6, spark, glow: spark }} />
      <ContactIcon x={470} y={480} open={open} spark={spark} frame={f} />
      <TopTag top={70} size={46} from={l - 4}>
        CONTACT LOST
      </TopTag>
    </Navy>
  );
};

/** 110: control-signal trace drops to zero; the breaker opens. */
const Shot110: React.FC = () => {
  const f = useCurrentFrame();
  const len = shotLen(110);
  const drop = cue(110, "S124:dropped", 40);
  const opened = cue(110, "S124:opened", 95);
  const P = { x0: 160, x1: 900, hi: 360, lo: 600 };
  const tEnd = len - 6;
  const xAt = (t: number) => P.x0 + ((P.x1 - P.x0) * t) / tEnd;
  const now = Math.min(f, tEnd);
  const pts: string[] = [];
  for (let t = 0; t <= now; t += 1) {
    const y = t < drop ? P.hi + Math.sin(t * 0.9) * 4 : P.lo;
    pts.push(`${xAt(t).toFixed(1)},${y.toFixed(1)}`);
  }
  const op = ramp(f, opened - 4, opened + 10);
  const bx = 1420;
  const by = 480;
  const bc = op > 0.5 ? colors.redBright : colors.gold;
  return (
    <Navy>
      <FadeIn n={8}>
        <Svg>
          <rect x={P.x0 - 40} y={P.hi - 110} width={P.x1 - P.x0 + 80} height={P.lo - P.hi + 190} fill="#050a16" stroke="rgba(255,255,255,0.3)" strokeWidth={2} />
          {[0, 1, 2, 3, 4].map((k) => (
            <line key={k} x1={P.x0} y1={P.hi - 60 + k * 75} x2={P.x1} y2={P.hi - 60 + k * 75} stroke="rgba(60,207,110,0.12)" strokeWidth={2} />
          ))}
          <T x={P.x0} y={P.hi - 70} size={26} anchor="start" color={colors.white} opacity={0.85}>
            CONTROL SIGNAL
          </T>
          <T x={P.x0 - 14} y={P.lo + 10} size={24} anchor="end" color={colors.white} opacity={0.7}>
            0
          </T>
          <line x1={P.x0} y1={P.lo} x2={P.x1} y2={P.lo} stroke="rgba(255,255,255,0.25)" strokeWidth={2} strokeDasharray="8 8" />
          <polyline points={pts.join(" ")} fill="none" stroke={f >= drop ? "#ff8a7a" : colors.ok} strokeWidth={6} strokeLinejoin="round" />
          {/* link to the breaker */}
          <path d={`M ${P.x1 + 40} ${by} L ${bx - 120} ${by}`} stroke="rgba(233,241,251,0.4)" strokeWidth={4} strokeDasharray="14 10" />
          {/* big breaker symbol */}
          <rect x={bx - 110} y={by - 150} width={220} height={300} fill="#0b1329" stroke={bc} strokeWidth={6} />
          <line x1={bx} y1={by - 230} x2={bx} y2={by - 90} stroke={bc} strokeWidth={8} />
          <line x1={bx} y1={by + 90} x2={bx} y2={by + 230} stroke={bc} strokeWidth={8} />
          <circle cx={bx} cy={by - 90} r={12} fill={bc} />
          <circle cx={bx} cy={by + 90} r={12} fill={bc} />
          <line x1={bx} y1={by + 90} x2={bx + 120 * Math.sin(op * 0.75)} y2={by + 90 - 180 * Math.cos(op * 0.75)} stroke={bc} strokeWidth={10} strokeLinecap="round" />
          <T x={bx + 150} y={by - 20} size={30} anchor="start" color={colors.white}>
            BREAKER
          </T>
          <T x={bx + 150} y={by + 26} size={34} anchor="start" color={op > 0.5 ? "#ff8a7a" : colors.ok}>
            {op > 0.5 ? "OPEN" : "CLOSED"}
          </T>
        </Svg>
        <TopTag top={70} size={46} from={drop - 4}>
          {"SIGNAL DROPS → BREAKER OPENS"}
        </TopTag>
      </FadeIn>
    </Navy>
  );
};

/** 111: "A LABEL." over the label drawing; the subline on the beat. */
const Shot111: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(111, 0);
  const p = ramp(f, 2, 16);
  return (
    <Navy>
      <TBView zoom={1} tb={{ ruler: 0, gap: 1, dim: 1 }} />
      <AbsoluteFill style={{ background: "rgba(5,10,22,0.45)", opacity: p }} />
      <div style={{ position: "absolute", left: 960, top: 400, translate: "-50% -50%", opacity: p, scale: String(0.92 + 0.08 * p), fontFamily: fonts.serif, fontWeight: 700, fontSize: 230, color: colors.white, letterSpacing: 4, whiteSpace: "nowrap", textShadow: "0 8px 30px rgba(0,0,0,0.7)" }}>A LABEL.</div>
      <div style={{ position: "absolute", top: 600, width: "100%", display: "flex", justifyContent: "center" }}>
        <Tag from={b} size={44} color={colors.gold}>
          THE THING THAT PREVENTS MISTAKES
        </Tag>
      </div>
    </Navy>
  );
};

// =====================================================================
// 112: magnifier → thermal view
// =====================================================================

const HOT: [number, number] = [OL.t2x, OL.brA];
/** After the in-port switch: the second transformer carries the load (its breaker holds the loose wire). */
const AFTER = { t1: "off" as const, t2: "on" as const, t1Open: 1 };

const CamFrame: React.FC<{ p: number }> = ({ p }) => {
  const c = (x: number, y: number, sx: number, sy: number) => <path d={`M ${x} ${y + sy * 70} L ${x} ${y} L ${x + sx * 70} ${y}`} fill="none" stroke="#fff" strokeWidth={6} />;
  return (
    <Svg opacity={p}>
      {c(140, 200, 1, 1)}
      {c(1720, 200, -1, 1)}
      {c(140, 840, 1, -1)}
      {c(1720, 840, -1, -1)}
      <circle cx={HOT[0]} cy={HOT[1]} r={44} fill="none" stroke="#fff" strokeWidth={3} strokeDasharray="10 8" />
      <line x1={HOT[0] - 70} y1={HOT[1]} x2={HOT[0] - 50} y2={HOT[1]} stroke="#fff" strokeWidth={3} />
      <line x1={HOT[0] + 50} y1={HOT[1]} x2={HOT[0] + 70} y2={HOT[1]} stroke="#fff" strokeWidth={3} />
      <T x={170} y={250} size={24} anchor="start" color="#fff">
        IR · THERMAL CAMERA
      </T>
    </Svg>
  );
};

const Shot112: React.FC = () => {
  const f = useCurrentFrame();
  const b0 = beatAt(112, 0);
  const b1 = beatAt(112, 1);
  // lens path: sweep the drawing, settle on transformer 1's breaker
  const u = ramp(f, 4, b0 - 4);
  const path: [number, number][] = [
    [520, 250],
    [1180, 300],
    [1300, 640],
    [HOT[0], HOT[1]],
  ];
  const seg = Math.min(2, Math.floor(u * 3));
  const lu = u * 3 - seg;
  const e = lu < 0.5 ? 4 * lu ** 3 : 1 - (-2 * lu + 2) ** 3 / 2;
  const cx = path[seg][0] + (path[seg + 1][0] - path[seg][0]) * e;
  const cy = path[seg][1] + (path[seg + 1][1] - path[seg][1]) * e;
  const grow = ramp(f, b0, b0 + 22);
  const r = 160 + grow * 1900;
  const th = ramp(f, b0 + 2, b0 + 20);
  const pulse = 0.85 + 0.15 * Math.sin(f * 0.2);
  return (
    <Navy>
      <FadeIn n={8}>
        <OneLine {...AFTER} />
        {/* lens */}
        <AbsoluteFill style={{ clipPath: `circle(${r}px at ${cx}px ${cy}px)` }}>
          <AbsoluteFill style={{ background: "#0b1329" }} />
          <AbsoluteFill style={{ transform: `scale(${1.7 - 0.7 * grow})`, transformOrigin: `${cx}px ${cy}px` }}>
            <AbsoluteFill style={{ opacity: 1 - th }}>
              <OneLine {...AFTER} />
            </AbsoluteFill>
            <AbsoluteFill style={{ opacity: th }}>
              <Thermal p={pulse} x={HOT[0]} y={HOT[1]} />
              <AbsoluteFill style={{ opacity: 0.45, filter: "grayscale(1) brightness(1.4) sepia(1) hue-rotate(230deg)" }}>
                <OneLine labels={0} {...AFTER} />
              </AbsoluteFill>
            </AbsoluteFill>
          </AbsoluteFill>
        </AbsoluteFill>
        <Svg opacity={1 - grow}>
          <circle cx={cx} cy={cy} r={r} fill="none" stroke="#c9d2e0" strokeWidth={14} />
          <line x1={cx + r * 0.72} y1={cy + r * 0.72} x2={cx + r * 0.72 + 120} y2={cy + r * 0.72 + 120} stroke="#c9d2e0" strokeWidth={26} strokeLinecap="round" />
        </Svg>
        <CamFrame p={th} />
        {f < b0 ? (
          <TopTag top={70} size={46} from={4}>
            IT COULD HAVE BEEN FOUND
          </TopTag>
        ) : (
          <TopTag top={70} size={46} from={b0 + 10} color={colors.thermalHot}>
            THERMAL SCAN: HOT SPOT
          </TopTag>
        )}
        <div style={{ position: "absolute", left: 110, top: 560 }}>
          <Tag from={b1} size={30} color={colors.white}>
            STANDARD INSPECTION TOOL
          </Tag>
        </div>
      </FadeIn>
    </Navy>
  );
};

// =====================================================================
// 113: the maintenance plan
// =====================================================================

const Shot113: React.FC = () => {
  const f = useCurrentFrame();
  const m = cue(113, "S130:maintenance", 80);
  return (
    <Navy>
      <FadeIn>
        <Doc
          x={960}
          y={470}
          w={1100}
          p={ramp(f, 0, 14)}
          title="MAINTENANCE PLAN"
          sub="HIGH-VOLTAGE SWITCHBOARD"
          rows={[
            { text: "☐ VISUAL INSPECTION" },
            { text: "☐ CLEANING" },
            { text: "☐ BREAKER TESTS" },
            { text: "   . . . . . . . . . . . .", mark: "blank" },
          ]}
        />
        <Stamp text="NOT IN THE MAINTENANCE PLAN" at={m} x={1000} y={665} size={54} rot={-5} />
      </FadeIn>
    </Navy>
  );
};

// =====================================================================
// 114–118: recovery timeline bar
// =====================================================================

const RB = { x0: 260, x1: 1660, y: 420 };
const ITEMS = [
  { t: 0.2, a: "FLUSHING PUMP", b: "NO RESTART" },
  { t: 0.5, a: "MANUAL BREAKERS", b: "58 S, NOT 10" },
  { t: 0.8, a: "ENGINE TRIPPED", b: "ON LOST COOLING" },
];

const RecoveryBar: React.FC<{ draw?: number; items: number[]; dim?: number }> = ({ draw = 1, items, dim = 0 }) => (
  <AbsoluteFill>
    <Svg>
      <line x1={RB.x0} y1={RB.y} x2={RB.x0 + (RB.x1 - RB.x0) * draw} y2={RB.y} stroke={colors.white} strokeWidth={8} strokeLinecap="round" />
      <g opacity={draw}>
        <circle cx={RB.x0} cy={RB.y} r={16} fill={colors.redBright} />
        <T x={RB.x0} y={RB.y - 36} size={26} color={colors.white} opacity={0.9}>
          01:25:00 BLACKOUT
        </T>
      </g>
      <g opacity={ramp(draw, 0.8, 1)}>
        <circle cx={RB.x1} cy={RB.y} r={16} fill={colors.gold} />
        <T x={RB.x1} y={RB.y - 36} size={26} color={colors.white} opacity={0.9}>
          01:29:09 BRIDGE
        </T>
      </g>
      {ITEMS.map((it, i) => {
        const p = items[i] ?? 0;
        const x = RB.x0 + (RB.x1 - RB.x0) * it.t;
        return (
          <g key={i} opacity={p * (1 - dim * 0.55)} transform={`translate(0 ${(1 - p) * 20})`}>
            <line x1={x} y1={RB.y} x2={x} y2={RB.y + 70} stroke={colors.redBright} strokeWidth={4} />
            <circle cx={x} cy={RB.y} r={13} fill={colors.redBright} stroke={OUTC} strokeWidth={3} />
            <rect x={x - 190} y={RB.y + 70} width={380} height={130} fill="#0b1120" stroke={colors.redBright} strokeWidth={3} />
            <circle cx={x - 155} cy={RB.y + 135} r={22} fill={colors.redBright} />
            <T x={x - 155} y={RB.y + 145} size={28} color={colors.white}>
              {String(i + 1)}
            </T>
            <T x={x + 20} y={RB.y + 125} size={27} color={colors.white}>
              {it.a}
            </T>
            <T x={x + 20} y={RB.y + 170} size={27} color="#ff8a7a">
              {it.b}
            </T>
          </g>
        );
      })}
    </Svg>
  </AbsoluteFill>
);

const Shot114: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <FadeIn>
        <RecoveryBar draw={ramp(f, 4, 40)} items={[0, 0, 0]} />
        <TopTag top={90} size={48} from={6}>
          WHY RECOVERY WAS SLOW
        </TopTag>
      </FadeIn>
    </Navy>
  );
};

const Shot115: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <RecoveryBar items={[ramp(f, 2, 14), 0, 0]} />
      <TopTag top={90} size={48} from={-30}>
        WHY RECOVERY WAS SLOW
      </TopTag>
    </Navy>
  );
};

const Shot116: React.FC = () => {
  const f = useCurrentFrame();
  const m = cue(116, "S133:manual", 20);
  const ft = cue(116, "S133:fiftyeight", 45);
  const ten = cue(116, "S133:ten", 95);
  const sec = (a: number, n: number, max: number) => Math.min(max, Math.max(0, Math.round(interpolate(f, [a, a + n], [0, max], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }))));
  return (
    <Navy>
      <RecoveryBar items={[1, ramp(f, m - 6, m + 6), 0]} />
      <Timer x={760} y={258} label="MANUAL" text={`${sec(ft - 4, 30, 58)} S`} color={colors.redBright} p={ramp(f, ft - 6, ft + 4)} size={64} />
      <Timer x={1160} y={258} label="AUTOMATIC" text={`${sec(ten - 4, 12, 10)} S`} color={colors.ok} p={ramp(f, ten - 6, ten + 4)} size={64} />
      <TopTag top={60} size={40} from={-30}>
        WHY RECOVERY WAS SLOW
      </TopTag>
    </Navy>
  );
};

const Shot117: React.FC = () => {
  const f = useCurrentFrame();
  const e = cue(117, "S134:engine", 6);
  return (
    <Navy>
      <RecoveryBar items={[1, 1, ramp(f, e - 4, e + 8)]} />
      <TopTag top={90} size={48} from={-30}>
        WHY RECOVERY WAS SLOW
      </TopTag>
    </Navy>
  );
};

const Shot118: React.FC = () => {
  const f = useCurrentFrame();
  const c = cue(118, "S135:crew", 30);
  const q = cue(118, "S135:quickly", 70);
  const p = ramp(f, c - 4, c + 10);
  return (
    <Navy>
      <RecoveryBar items={[1, 1, 1]} dim={ramp(f, c - 6, c + 6)} />
      <div style={{ position: "absolute", left: 960, top: 740, translate: "-50% -50%", opacity: p, width: 940, height: 110, background: "#0b1120", border: `3px solid ${colors.ok}`, boxShadow: `0 0 30px rgba(60,207,110,0.25)`, display: "flex", alignItems: "center", paddingLeft: 140, gap: 30 }}>
        <div style={{ ...mono, fontSize: 40, color: colors.white, letterSpacing: 3 }}>CREW &amp; PILOTS</div>
        <div style={{ ...mono, fontSize: 34, color: colors.ok, letterSpacing: 3, opacity: ramp(f, q - 6, q + 6) }}>REACTED QUICKLY</div>
      </div>
      <Mark kind="check" x={570} y={740} s={0.9} p={ramp(f, c, c + 14)} />
      <TopTag top={90} size={48} from={q - 6} color={colors.ok}>
        THE CREW REACTED QUICKLY
      </TopTag>
    </Navy>
  );
};

/** 119: the distance bar from the bow to the bridge runs out. */
const Shot119: React.FC = () => {
  const f = useCurrentFrame();
  const d = cue(119, "S136:distance", 30);
  const u = ramp(f, 4, shotLen(119) - 10, 0, 1);
  const len = 520;
  const pierX = 1560;
  const stop = pierX - 70;
  const bowX = interpolate(u, [0, 1], [820, stop]);
  const shipX = bowX - len / 2;
  const wy = 640;
  const left = Math.max(0, stop - bowX);
  return (
    <Navy>
      <FadeIn>
        <Svg>
          <line x1={0} y1={wy} x2={1920} y2={wy} stroke={INKC} strokeWidth={3} opacity={0.4} strokeDasharray="30 18" />
          {/* bridge: pier + deck + truss outline */}
          <rect x={pierX - 22} y={430} width={44} height={wy - 430 + 40} fill="rgba(233,241,251,0.08)" stroke={INKC} strokeWidth={4} />
          <line x1={pierX - 400} y1={430} x2={1920} y2={430} stroke={INKC} strokeWidth={5} />
          <path d={`M ${pierX - 400} 430 L ${pierX - 300} 330 L ${pierX + 200} 330 L ${pierX + 300} 430`} fill="none" stroke={INKC} strokeWidth={4} />
          {[0, 1, 2, 3, 4, 5].map((k) => (
            <line key={k} x1={pierX - 300 + k * 100} y1={330} x2={pierX - 350 + k * 100} y2={430} stroke={INKC} strokeWidth={3} opacity={0.7} />
          ))}
          <ShipSide x={shipX} y={wy + 20} len={len} kind="dali" />
          {/* distance bar */}
          <rect x={bowX} y={250} width={left} height={34} fill={left < 120 ? colors.redBright : colors.gold} />
          <line x1={bowX} y1={236} x2={bowX} y2={298} stroke={colors.white} strokeWidth={3} />
          <line x1={stop} y1={236} x2={stop} y2={298} stroke={colors.white} strokeWidth={3} />
          <T x={Math.min(bowX + 150, stop - 100)} y={226} size={26} color={colors.white}>
            DISTANCE LEFT
          </T>
        </Svg>
        <TopTag top={70} size={46} from={d - 6} color="#ff8a7a">
          NOT ENOUGH DISTANCE
        </TopTag>
      </FadeIn>
    </Navy>
  );
};

// =====================================================================
// 121–123: truss and pier checks
// =====================================================================

const Shot121: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(121, 0);
  const x = ramp(f, b, b + 14);
  const row = (y: number, label: string, result: string, rp: number, color: string) => (
    <div style={{ position: "absolute", left: 120, top: y, display: "flex", gap: 40, alignItems: "baseline" }}>
      <div style={{ ...mono, fontSize: 46, letterSpacing: 3, width: 620 }}>{label}</div>
      <div style={{ fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 700, fontSize: 50, color, opacity: rp }}>{result}</div>
    </div>
  );
  return (
    <Navy>
      <FadeIn>
        <div style={{ position: "absolute", left: 960, top: 470, translate: "-50% -50%", rotate: "-0.8deg", width: 1280, height: 520, background: colors.parchment, color: colors.ink, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", opacity: ramp(f, 0, 12) }}>
          <div style={{ position: "absolute", left: 60, top: 36, right: 60, fontFamily: fonts.serif, fontWeight: 700, fontSize: 60, borderBottom: "3px solid #1a1a1a", paddingBottom: 10 }}>NTSB STRUCTURAL CHECK</div>
          <div style={{ position: "absolute", left: 60, top: 150, ...mono, fontSize: 30, color: "#5a4a30", letterSpacing: 3 }}>WHAT GAVE WAY?</div>
          {row(230, "1  TRUSS", "not a factor", x, colors.redBright)}
          {row(340, "2  PIER (SOUTHWEST)", "?", ramp(f, 30, 40), "#1d3a8a")}
          <svg width={1280} height={520} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
            <g opacity={ramp(f, 8, 20)} stroke="#5a4a30" strokeWidth={2} fill="none">
              <path d="M 1000 160 L 1180 160 M 1000 190 L 1140 190" />
            </g>
          </svg>
        </div>
        <Mark kind="cross" x={590} y={486} s={1.1} p={x} />
        {f < b ? (
          <TopTag top={70} size={46} from={4}>
            THE NTSB CHECKED
          </TopTag>
        ) : (
          <TopTag top={70} size={46} from={b} color="#ff8a7a">
            NOT THE TRUSS
          </TopTag>
        )}
      </FadeIn>
    </Navy>
  );
};

const Shot122: React.FC = () => {
  const f = useCurrentFrame();
  const fo = cue(122, "S140:four", 30);
  return (
    <Navy>
      <FadeIn n={8}>
        <HBars
          max={5}
          y={400}
          rows={[
            { label: "PIER CAPACITY", value: 1, text: "1× (5,509 KIPS)", color: colors.gold, p: ramp(f, 4, 20) },
            { label: "IMPACT FORCE", value: 4.4, text: "> 4×", color: colors.redBright, p: ramp(f, fo - 14, fo + 12) },
          ]}
        />
        <TopTag top={90} size={48} from={fo - 4}>
          {"PIER: > 4× ITS CAPACITY"}
        </TopTag>
      </FadeIn>
    </Navy>
  );
};

const PierIcon: React.FC<{ x: number; p: number; hit: number; fail: number }> = ({ x, p, hit, fail }) => (
  <g opacity={p}>
    <rect x={x - 60} y={380} width={120} height={22} fill="rgba(233,241,251,0.1)" stroke={INKC} strokeWidth={4} />
    <rect x={x - 26} y={402} width={52} height={220} fill="rgba(233,241,251,0.08)" stroke={INKC} strokeWidth={4} />
    <rect x={x - 70} y={622} width={140} height={30} fill="rgba(233,241,251,0.1)" stroke={INKC} strokeWidth={4} />
    <g opacity={hit}>
      <line x1={x - 150} y1={560} x2={x - 60} y2={560} stroke={colors.redBright} strokeWidth={12} strokeLinecap="round" />
      <path d={`M ${x - 30} 560 L ${x - 64} 542 L ${x - 64} 578 Z`} fill={colors.redBright} />
    </g>
    <T x={x} y={720} size={30} color="#ff8a7a" opacity={fail}>
      FAILS
    </T>
  </g>
);

const Shot123: React.FC = () => {
  const f = useCurrentFrame();
  const xs = [420, 690, 960, 1230, 1500];
  return (
    <Navy>
      <FadeIn n={8}>
        <Svg>
          {xs.map((x, i) => (
            <PierIcon key={x} x={x} p={ramp(f, i * 3, i * 3 + 10)} hit={ramp(f, 14 + i * 4, 22 + i * 4)} fail={ramp(f, 26 + i * 4, 34 + i * 4)} />
          ))}
        </Svg>
        {xs.map((x, i) => (
          <Mark key={x} kind="cross" x={x} y={500} s={0.9} p={ramp(f, 24 + i * 4, 36 + i * 4)} />
        ))}
        <TopTag top={90} size={48} from={4}>
          ANY PIER LIKE IT WOULD FAIL
        </TopTag>
      </FadeIn>
    </Navy>
  );
};

// =====================================================================
// 124–127: the planning; no way to warn the crew
// =====================================================================

const Shot124: React.FC = () => {
  const f = useCurrentFrame();
  const pl = cue(124, "S142:planning", 60);
  const p = ramp(f, 2, 16);
  const q = ramp(f, pl - 6, pl + 10);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 450, translate: `-50% ${-50 + (1 - p) * 6}%`, rotate: "-1deg", opacity: p, width: 1100, background: colors.parchment, color: colors.ink, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "40px 60px 56px", textAlign: "center" }}>
        <div style={{ ...mono, fontSize: 34, letterSpacing: 6, color: "#5a4a30", borderBottom: "3px solid #1a1a1a", paddingBottom: 14 }}>NTSB · WHAT IT BLAMED</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 116, marginTop: 30, whiteSpace: "nowrap", opacity: q, scale: String(0.94 + 0.06 * q), color: colors.red }}>THE PLANNING</div>
      </div>
    </Navy>
  );
};

const Shot125: React.FC = () => {
  const f = useCurrentFrame();
  const v = cue(125, "S143:vulnerability", 20);
  return (
    <Navy>
      <PostMortem
        title="VULNERABILITY ASSESSMENT"
        y={520}
        w={1300}
        p={ramp(f, 0, 12)}
        fields={[
          { label: "BRIDGE", value: "FRANCIS SCOTT KEY BRIDGE", p: 1 },
          { label: "RISK FROM SHIPS", value: "", p: 0 },
          { label: "STATUS", value: "NOT PERFORMED", p: ramp(f, v + 6, v + 30, 0, 1, (t) => t), color: colors.redBright },
        ]}
      />
      <TopTag top={90} size={46} from={v - 4}>
        NO VULNERABILITY ASSESSMENT
      </TopTag>
    </Navy>
  );
};

const TRUCKS: [number, number][] = [
  [-40, 2],
  [0, 1],
  [40, 2],
];
const DISPATCH: [number, number] = [960, 250];

/** Top-down: dispatch radio linked to the police cars, not to the work trucks. */
const WarnScene: React.FC<{ frame: number; links: number; noLink: number; warn?: number; drive?: number; fell?: number; children?: React.ReactNode }> = ({ frame, links, noLink, warn = 0, drive = 0, fell = 0, children }) => {
  const pl: [number, number] = [tx(-440), laneY(0)];
  const pr: [number, number] = [tx(448), laneY(0)];
  return (
    <TopDown>
      {/* the spans that fell (hypothetical outline only) */}
      <g opacity={fell}>
        <rect x={tx(-403)} y={laneY(0) - 30} width={tx(403) - tx(-403)} height={laneY(3) - laneY(0) + 60} fill="rgba(192,57,43,0.08)" stroke={colors.redBright} strokeWidth={3} strokeDasharray="12 10" />
        <T x={tx(-403) + 12} y={laneY(3) + 58} size={22} anchor="start" color="#ff8a7a">
          SPANS THAT FELL
        </T>
      </g>
      {/* dispatch */}
      <rect x={DISPATCH[0] - 150} y={DISPATCH[1] - 40} width={300} height={80} fill="#0b1120" stroke={colors.gold} strokeWidth={3} />
      <T x={DISPATCH[0]} y={DISPATCH[1] + 10} size={28} color={colors.gold}>
        RADIO CALL
      </T>
      <g opacity={links}>
        {[pl, pr].map(([x, y], i) => (
          <path key={i} d={`M ${DISPATCH[0] + (i ? 150 : -150)} ${DISPATCH[1]} L ${x} ${DISPATCH[1]} L ${x} ${y - 34}`} fill="none" stroke={colors.gold} strokeWidth={4} />
        ))}
        <Waves x={pl[0]} y={pl[1]} frame={frame} color={colors.police} r={50} />
        <Waves x={pr[0]} y={pr[1]} frame={frame} color={colors.police} r={50} />
        <T x={pl[0] + 40} y={DISPATCH[1] - 14} size={22} anchor="start" color={colors.white} opacity={0.8}>
          POLICE: LINKED
        </T>
        <T x={pr[0] - 40} y={DISPATCH[1] - 14} size={22} anchor="end" color={colors.white} opacity={0.8}>
          POLICE: LINKED
        </T>
      </g>
      <g opacity={noLink * (1 - warn)}>
        <line x1={DISPATCH[0]} y1={DISPATCH[1] + 40} x2={DISPATCH[0]} y2={laneY(0) - 50} stroke="#8a93ad" strokeWidth={4} strokeDasharray="8 10" />
        <NoSign x={DISPATCH[0]} y={340} r={30} />
        <T x={DISPATCH[0] + 50} y={350} size={24} anchor="start" color="#ff8a7a">
          ROAD CREW: NO LINK
        </T>
      </g>
      <g opacity={warn}>
        <path d={`M ${DISPATCH[0]} ${DISPATCH[1] + 40} L ${DISPATCH[0]} ${laneY(0) - 40}`} fill="none" stroke={colors.amber} strokeWidth={5} strokeDasharray="14 10" strokeDashoffset={-frame * 2} />
        <path d={`M ${DISPATCH[0] - 14} ${laneY(0) - 54} L ${DISPATCH[0]} ${laneY(0) - 34} L ${DISPATCH[0] + 14} ${laneY(0) - 54}`} fill="none" stroke={colors.amber} strokeWidth={5} />
        <T x={DISPATCH[0] + 30} y={350} size={26} anchor="start" color={colors.amber}>
          IF WARNED
        </T>
      </g>
      <PoliceIcon x={pl[0]} y={pl[1]} frame={frame} />
      <PoliceIcon x={pr[0]} y={pr[1]} frame={frame} />
      {TRUCKS.map(([x, l], i) => {
        const d = Math.max(0, Math.min(1, drive * 1.25 - i * 0.12));
        const e = d < 0.5 ? 2 * d * d : 1 - (-2 * d + 2) ** 2 / 2;
        const xx = x + ([450, 426, 412][i] - x) * e;
        return <TruckIcon key={i} x={tx(xx)} y={laneY(l)} frame={frame} mark={noLink * (1 - warn) * 0.8} />;
      })}
      {children}
    </TopDown>
  );
};

const Shot126: React.FC = () => {
  const f = useCurrentFrame();
  const w = cue(126, "S144:warn", 30);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <FadeIn>
        <WarnScene frame={f} links={ramp(f, 4, 16)} noLink={ramp(f, w - 4, w + 8)} />
        <TopTag top={60} size={44} from={w - 4}>
          NO WAY TO WARN THE ROAD CREW
        </TopTag>
      </FadeIn>
    </AbsoluteFill>
  );
};

const Shot127: React.FC = () => {
  const f = useCurrentFrame();
  const told = cue(127, "S145:told", 15);
  const pol = cue(127, "S145:police", 30);
  const drv = cue(127, "S145:drive", 140);
  const warn = ramp(f, pol - 4, pol + 12);
  const drive = ramp(f, drv - 20, Math.min(shotLen(127) - 4, drv + 34), 0, 1, (t) => t);
  const tl = ramp(f, told - 6, told + 8);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <WarnScene frame={f} links={1} noLink={1} warn={warn} drive={drive} fell={ramp(f, drv - 30, drv - 10)} />
      <Svg opacity={tl}>
        <line x1={420} y1={740} x2={1500} y2={740} stroke={colors.white} strokeWidth={5} />
        <circle cx={420} cy={740} r={12} fill={colors.police} />
        <T x={420} y={796} size={24} color={colors.white}>
          01:27:53 POLICE TOLD
        </T>
        <circle cx={1500} cy={740} r={12} fill={colors.redBright} />
        <T x={1500} y={796} size={24} color={colors.white}>
          01:29:09
        </T>
        <circle cx={420 + 1080 * Math.min(1, ramp(f, pol, shotLen(127) - 6, 0, 1, (t) => t))} cy={740} r={9} fill={colors.amber} />
      </Svg>
      <TopTag top={60} size={44} from={drv - 30} color={colors.amber}>
        {"“MIGHT HAVE HAD TIME”"}
      </TopTag>
    </AbsoluteFill>
  );
};

// =====================================================================
// 128: credit
// =====================================================================

const CapIcon: React.FC = () => (
  <g fill="none" stroke={colors.gold} strokeWidth={6} strokeLinejoin="round">
    <path d="M -60 6 Q -66 -46 0 -54 Q 66 -46 60 6 Z" fill="rgba(212,162,58,0.25)" />
    <rect x={-60} y={6} width={120} height={16} fill={colors.gold} />
    <path d="M -62 22 Q 0 52 62 22" />
    <circle cx={0} cy={-22} r={11} fill={colors.gold} />
  </g>
);
const HeadsetIcon: React.FC = () => (
  <g fill="none" stroke={colors.gold} strokeWidth={8} strokeLinecap="round">
    <path d="M -50 6 A 50 50 0 0 1 50 6" />
    <rect x={-66} y={0} width={26} height={44} rx={8} fill={colors.gold} strokeWidth={4} />
    <rect x={40} y={0} width={26} height={44} rx={8} fill={colors.gold} strokeWidth={4} />
    <path d="M -52 44 Q -44 70 -6 66" strokeWidth={5} />
    <circle cx={0} cy={66} r={9} fill={colors.gold} strokeWidth={2} />
  </g>
);
const BadgeIcon: React.FC = () => {
  const star = Array.from({ length: 10 }, (_, k) => {
    const r = k % 2 ? 11 : 26;
    const a = (k * Math.PI) / 5 - Math.PI / 2;
    return `${k ? "L" : "M"} ${(Math.cos(a) * r).toFixed(1)} ${(Math.sin(a) * r + 2).toFixed(1)}`;
  }).join(" ");
  return (
    <g stroke={colors.gold} strokeWidth={6} strokeLinejoin="round">
      <path d="M 0 -62 L 50 -42 L 46 14 Q 36 48 0 64 Q -36 48 -46 14 L -50 -42 Z" fill="rgba(212,162,58,0.25)" />
      <path d={`${star} Z`} fill={colors.gold} strokeWidth={2} />
    </g>
  );
};

const Shot128: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(128, 0);
  const cards: { x: number; label: string; cueW: string; icon: React.ReactNode }[] = [
    { x: 560, label: "PILOTS", cueW: "S147:pilots", icon: <CapIcon /> },
    { x: 960, label: "DISPATCHER", cueW: "S147:dispatcher", icon: <HeadsetIcon /> },
    { x: 1360, label: "POLICE", cueW: "S147:police", icon: <BadgeIcon /> },
  ];
  const p = ramp(f, 2, 16);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 250, translate: "-50% -50%", opacity: p, scale: String(0.94 + 0.06 * p), background: "#0b1120", border: `4px solid ${colors.ok}`, boxShadow: "0 0 40px rgba(60,207,110,0.25), 14px 16px 0 rgba(0,0,0,0.45)", padding: "22px 70px 28px", textAlign: "center" }}>
        <div style={{ ...mono, fontSize: 28, letterSpacing: 6, color: colors.ok }}>✓ NTSB</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 92, color: colors.white, letterSpacing: 2, whiteSpace: "nowrap" }}>IT ALSO GAVE CREDIT</div>
      </div>
      <Svg>
        {cards.map((c, i) => {
          const at0 = Math.max(b + i * 6, cue(128, c.cueW, b + i * 12) - 4);
          const q = ramp(f, at0, at0 + 14);
          return (
            <g key={c.label} opacity={q} transform={`translate(${c.x} ${590 + (1 - q) * 24})`}>
              <circle r={100} fill="#0b1120" stroke={colors.gold} strokeWidth={5} />
              {c.icon}
              <T x={0} y={160} size={36} color={colors.gold}>
                {c.label}
              </T>
            </g>
          );
        })}
      </Svg>
    </Navy>
  );
};

// =====================================================================
// 129–131: the U.S. map
// =====================================================================

const MapWrap: React.FC<{ children: React.ReactNode }> = ({ children }) => <AbsoluteFill style={{ transform: "translate(0px, 40px) scale(0.86)", transformOrigin: "960px 500px" }}>{children}</AbsoluteFill>;

const Shot129: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <FadeIn>
        <MapWrap>
          <USBridges p={ramp(f, 0, 14)} dots={0} />
        </MapWrap>
        <TopTag top={50} size={46} from={8}>
          OTHER BRIDGES LIKE THIS?
        </TopTag>
      </FadeIn>
    </Navy>
  );
};

const Shot130: React.FC = () => {
  const f = useCurrentFrame();
  const s = cue(130, "S149:sixtyeight", 20);
  const n = cue(130, "S149:nineteen", 50);
  const y = cue(130, "S149:1991", 90);
  const dots = ramp(f, s - 6, n + 20, 0, 1, (t) => t);
  const shown = Math.round(dots * BRIDGE_DOTS.length);
  return (
    <Navy>
      <MapWrap>
        <USBridges dots={dots} />
      </MapWrap>
      <div style={{ position: "absolute", top: 50, width: "100%", display: "flex", justifyContent: "center" }}>
        <div style={{ ...mono, fontSize: 44, letterSpacing: 4, color: colors.white, background: "rgba(0,0,0,0.75)", border: "1px solid rgba(255,255,255,0.22)", padding: "8px 24px", whiteSpace: "nowrap", opacity: ramp(f, s - 6, s + 6) }}>
          <span style={{ color: colors.gold }}>{shown}</span> BRIDGES<span style={{ opacity: ramp(f, n - 4, n + 6) }}> · 19 STATES</span>
          <span style={{ opacity: ramp(f, y - 4, y + 6) }}> · NEVER ASSESSED</span>
        </div>
      </div>
    </Navy>
  );
};

const Shot131: React.FC = () => {
  const f = useCurrentFrame();
  const env = ramp(f, 4, shotLen(131) - 8, 0, 1, (t) => t);
  // wrapper transform for the arrived-letter marks (same as MapWrap)
  return (
    <Navy>
      <MapWrap>
        <USBridges dots={1} envelopes={env} />
        <Svg>
          {BRIDGE_DOTS.map(([x, y], i) => {
            const arrive = (1 + 0.6 * (i / BRIDGE_DOTS.length)) / 1.6;
            const q = ramp(env, arrive - 0.01, arrive + 0.05, 0, 1, (t) => t);
            return <rect key={i} x={x - 7} y={y - 5} width={14} height={10} fill={colors.white} stroke={OUTC} strokeWidth={1.5} opacity={q} />;
          })}
          <circle cx={project(-77.0, 38.9)[0]} cy={project(-77.0, 38.9)[1]} r={14} fill={colors.white} stroke={OUTC} strokeWidth={3} opacity={ramp(f, 0, 8)} />
        </Svg>
      </MapWrap>
      <TopTag top={50} size={46} from={4}>
        LETTERS TO EVERY OWNER
      </TopTag>
    </Navy>
  );
};

/** Shots for this chapter group, by storyboard number. */
export const CHE: Record<number, React.FC> = {
  101: Shot101,
  102: Shot102,
  103: Shot103,
  104: Shot104,
  105: Shot105,
  106: Shot106,
  107: Shot107,
  108: Shot108,
  109: Shot109,
  110: Shot110,
  111: Shot111,
  112: Shot112,
  113: Shot113,
  114: Shot114,
  115: Shot115,
  116: Shot116,
  117: Shot117,
  118: Shot118,
  119: Shot119,
  120: Shot120,
  121: Shot121,
  122: Shot122,
  123: Shot123,
  124: Shot124,
  125: Shot125,
  126: Shot126,
  127: Shot127,
  128: Shot128,
  129: Shot129,
  130: Shot130,
  131: Shot131,
};
