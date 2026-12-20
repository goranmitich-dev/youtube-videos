import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { colors, fonts } from "../theme";
import { CAM, MidRise, MillenniumScene, NeighborTower, Tower, camAt, orbit, toScreen, towerFrame, type CameraSpec, type V3 } from "../three/Tower";
import { Foundation, GroundCutaway, Sensors, TransitDig, rulerPoint } from "../three/Ground";
import { at, beatAt, PhotoPrint, ramp, shotLen, Statement, TopTag } from "./common";
import {
  ArrowLine,
  BoxTag,
  Checklist,
  ClayParticles,
  DepthGauge,
  Doc,
  HeadlineCards,
  INK,
  LawsuitWeb,
  LeverDiagram,
  Mark,
  Navy,
  RoofPlanArrows,
  SettlementChart,
  SpeechCard,
  Stamp,
  TiltTag,
  ToleranceGauge,
  TwoStories,
  Tx,
} from "./mt";

/*
 * Chapters "Sinking and leaning" and "Is it safe in an earthquake?" (shots 54–83, S66–S104):
 * the story breaks, the uneven slab and the lean, the two stories and the lawsuits,
 * the seismic review, the sensors, and the real cause (the old clay).
 */

const OUT = "#14161c";
const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;
const BLUE = "#9cc9e6";
const AMBER = "#f0b27a";
const cl = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

// ---------------------------------------------------------------------
// Local helpers
// ---------------------------------------------------------------------

/** Full-frame SVG layer. */
const L: React.FC<{ children: React.ReactNode; opacity?: number }> = ({ children, opacity = 1 }) => (
  <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", left: 0, top: 0, overflow: "visible", opacity }}>
    {children}
  </svg>
);

/** A heading box in HTML (mono, colored border), centered at x. */
const Head: React.FC<{ text: string; x?: number; y?: number; color?: string; p?: number; size?: number }> = ({ text, x = 960, y = 70, color = colors.gold, p = 1, size = 36 }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: `-50% ${(1 - cl(p)) * 20}px`, opacity: cl(p), ...mono, fontSize: size, letterSpacing: 4, color, background: "rgba(0,0,0,0.72)", padding: "10px 24px", border: `2px solid ${color}`, whiteSpace: "nowrap" }}>{text}</div>
);

/** Words of a label that appear one by one at their frames (joined with " · "). */
const Build: React.FC<{ f: number; parts: [string, number][]; y?: number; size?: number; color?: string }> = ({ f, parts, y = 70, size = 40, color = INK }) => {
  const shown = parts.filter(([, a]) => f >= a);
  if (!shown.length) return null;
  return (
    <div style={{ position: "absolute", top: y, width: "100%", display: "flex", justifyContent: "center" }}>
      <div style={{ ...mono, fontSize: size, letterSpacing: 4, color, background: "rgba(0,0,0,0.72)", border: "2px solid rgba(255,255,255,0.3)", padding: "10px 26px", whiteSpace: "nowrap" }}>
        {shown.map(([t, a], i) => (
          <span key={t} style={{ opacity: ramp(f, a, a + 8) }}>
            {i ? <span style={{ color: colors.gold }}> · </span> : null}
            {t}
          </span>
        ))}
      </div>
    </div>
  );
};

/** Ground-motion wiggle (sum of sines, about -1..1). */
const quake = (t: number) => 0.5 * Math.sin(t * 1.7) + 0.3 * Math.sin(t * 3.9 + 1.3) + 0.2 * Math.sin(t * 7.3 + 0.4) + 0.12 * Math.sin(t * 11.1 + 2.2);

/** Seismograph strip: the trace scrolls left, the pen at the right end; env(frame) sets the amplitude. */
const Seismo: React.FC<{ f: number; env: (fr: number) => number; x?: number; y?: number; w?: number; h?: number; label?: string; color?: string; p?: number }> = ({ f, env, x = 160, y = 740, w = 1600, h = 120, label, color = colors.redBright, p = 1 }) => {
  const N = 220;
  const pts: string[] = [];
  for (let i = 0; i < N; i++) {
    const fr = f - (N - 1 - i) * 0.6;
    const a = env(fr);
    const v = quake(fr * 0.85) * a + 0.05 * Math.sin(fr * 2.7 + i);
    pts.push(`${i ? "L" : "M"} ${(x + (i / (N - 1)) * w).toFixed(1)} ${(y + h / 2 - v * (h / 2 - 8)).toFixed(1)}`);
  }
  const last = env(f);
  const py = y + h / 2 - (quake(f * 0.85) * last + 0.05 * Math.sin(f * 2.7 + N - 1)) * (h / 2 - 8);
  return (
    <L opacity={p}>
      <rect x={x - 20} y={y - 10} width={w + 40} height={h + 20} fill="rgba(244,241,232,0.92)" stroke={OUT} strokeWidth={3} />
      {Array.from({ length: 17 }, (_, i) => (
        <line key={i} x1={x + (i * w) / 16} x2={x + (i * w) / 16} y1={y - 10} y2={y + h + 10} stroke="rgba(0,0,0,0.08)" strokeWidth={2} />
      ))}
      <line x1={x} x2={x + w} y1={y + h / 2} y2={y + h / 2} stroke="rgba(0,0,0,0.25)" strokeWidth={2} />
      <path d={pts.join(" ")} fill="none" stroke={color} strokeWidth={3.5} strokeLinejoin="round" />
      <circle cx={x + w} cy={py} r={8} fill={OUT} />
      {label ? (
        <g>
          <rect x={x - 20} y={y - 52} width={label.length * 17 + 30} height={42} fill="rgba(0,0,0,0.8)" />
          <Tx x={x - 5} y={y - 22} size={24} anchor="start" color={colors.gold}>
            {label}
          </Tx>
        </g>
      ) : null}
    </L>
  );
};

/** Crossfade wrapper: content appears from frame a over n frames. */
const FadeIn: React.FC<{ f: number; a: number; n?: number; children: React.ReactNode }> = ({ f, a, n = 10, children }) => (f < a ? null : <AbsoluteFill style={{ opacity: ramp(f, a, a + n) }}>{children}</AbsoluteFill>);

const p2 = (cam: CameraSpec, p: V3) => toScreen(cam, p);

/** A pointing hand (fingertip at 0,0, pointing up before rotation). */
const Hand: React.FC<{ x: number; y: number; rot?: number; s?: number; p?: number }> = ({ x, y, rot = 0, s = 1, p = 1 }) => (
  <g opacity={p} transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <path
      d="M -9 4 Q -9 -6 0 -6 Q 9 -6 9 4 L 9 58 Q 14 50 24 52 Q 33 54 32 64 Q 40 58 48 62 Q 55 66 54 76 Q 62 74 66 80 Q 70 88 68 100 L 64 132 Q 60 150 40 152 L 4 152 Q -16 150 -22 130 L -40 92 Q -46 80 -38 74 Q -30 70 -22 78 L -9 92 Z"
      fill={colors.parchment}
      stroke={OUT}
      strokeWidth={5}
      strokeLinejoin="round"
    />
    <path d="M 32 64 L 32 84 M 54 76 L 54 92" stroke={OUT} strokeWidth={4} strokeLinecap="round" />
  </g>
);

/** Faceless expert silhouette on a card. */
const ExpertCard: React.FC<{ x: number; y: number; p: number; n: number }> = ({ x, y, p, n }) => (
  <g opacity={cl(p * 2)} transform={`translate(${x} ${y + (1 - cl(p)) * 40}) rotate(${(n - 2) * 2})`}>
    <rect x={-150} y={-180} width={300} height={360} fill={colors.parchment} stroke={OUT} strokeWidth={4} />
    <rect x={-120} y={-150} width={240} height={220} fill="#2a3d63" />
    <circle cx={0} cy={-70} r={46} fill="#0c1426" />
    <path d="M -95 70 Q -95 -10 0 -10 Q 95 -10 95 70 Z" fill="#0c1426" />
    <Tx x={0} y={118} size={26} color={colors.ink}>
      OUTSIDE EXPERT
    </Tx>
    <Tx x={0} y={156} size={24} color="#5a4a30">
      {`No. ${n}`}
    </Tx>
  </g>
);

/** Parchment lawsuit card. */
const SuitCard: React.FC<{ x: number; y: number; p: number; who: string; rot?: number }> = ({ x, y, p, who, rot = 0 }) =>
  p <= 0 ? null : (
    <div style={{ position: "absolute", left: x, top: y, width: 420, translate: "-50% -50%", rotate: `${rot}deg`, opacity: cl(p * 2), scale: String(lerp(1.25, 1, cl(p))), background: "#f4f1e8", border: "2px solid #1a1a1a", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", padding: "22px 28px" }}>
      <div style={{ ...mono, fontSize: 24, letterSpacing: 4, color: colors.redBright, borderBottom: "2px solid #1a1a1a", paddingBottom: 8 }}>LAWSUIT</div>
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 52, color: colors.ink, lineHeight: 1.05, marginTop: 12 }}>{who}</div>
      <div style={{ display: "flex", flexDirection: "column", gap: 8, marginTop: 14 }}>
        {[1, 0.9, 0.55].map((wd, j) => (
          <div key={j} style={{ height: 9, width: `${wd * 100}%`, background: "#c9c2b0" }} />
        ))}
      </div>
    </div>
  );

// ---------------------------------------------------------------------
// Sinking and leaning
// ---------------------------------------------------------------------

/** 54: headline cards stack up (2016); beat: depth gauge snaps to 16 in. */
const Shot54: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(54, 0);
  const k = ramp(f, b - 6, b + 10);
  return (
    <Navy>
      <AbsoluteFill style={{ transform: `translateX(${lerp(0, -170, k)}px) scale(${lerp(1, 0.8, k)})`, transformOrigin: "960px 520px", opacity: lerp(1, 0.75, k) }}>
        <HeadlineCards
          x={1000}
          y={480}
          cards={[
            { kicker: "LOCAL NEWS · 2016", head: "Luxury tower is sinking, and tilting", p: ramp(f, 0, 12) },
            { kicker: "METRO · 2016", head: "Downtown high-rise has sunk 16 inches", p: ramp(f, at(54, "S66:story"), at(54, "S66:story") + 12) },
            { kicker: "BUSINESS · 2016", head: "Owners learn the tower is tilting", p: ramp(f, at(54, "S66:broke"), at(54, "S66:broke") + 12) },
          ]}
        />
      </AbsoluteFill>
      <TopTag from={at(54, "S66:2016")} size={44} top={60}>
        2016 · THE STORY BREAKS
      </TopTag>
      {f >= b - 4 ? <DepthGauge x={1640} y={190} h={440} value={16 * ramp(f, b, b + 14)} label="DOWN" p={ramp(f, b - 4, b + 4)} /> : null}
    </Navy>
  );
};

/** 55: top-down slab with the settlement heat map; arrow points northwest; beat: ABOUT A LEAN card. */
const Shot55: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [0, 620, 0.1], target: [0, 0, 0], fov: 40 }, { position: [0, 420, 0.1], target: [0, 0, 0], fov: 40 }, 175, f);
  const foot: V3[] = [[-34, 2, -60], [34, 2, -60], [48, 2, -46], [48, 2, 46], [34, 2, 60], [-34, 2, 60], [-48, 2, 46], [-48, 2, -46]];
  const footD = foot.map((q, i) => { const [x, y] = p2(cam, q); return `${i ? "L" : "M"} ${x.toFixed(1)} ${y.toFixed(1)}`; }).join(" ") + " Z";
  const [mx, my] = p2(cam, [-10, 2, -120]);
  const [fx, fy] = p2(cam, [-110, 2, 30]);
  const [sx, sy] = p2(cam, [0, 2, 0]);
  const heat = ramp(f, at(55, "S68:evenly") - 10, at(55, "S68:evenly") + 25);
  const aP = ramp(f, at(55, "S68:tipping"), at(55, "S68:northwest") + 10);
  const [ax, ay] = p2(cam, [0, 2, 0]);
  const [bx, by] = p2(cam, [-110, 2, -80]);
  const [nx, ny] = p2(cam, [140, 2, 80]);
  const b = beatAt(55, 0);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="day" camera={cam} streetProps={{ context: false }}>
        <Foundation heat={heat} />
      </MillenniumScene>
      <L>
        <path d={footD} fill={`rgba(184,178,164,${0.85 * (1 - heat)})`} stroke={OUT} strokeWidth={4} opacity={ramp(f, 0, 10)} />
        <BoxTag x={sx} y={sy} text="THE SLAB" sub="SEEN FROM ABOVE" size={30} p={ramp(f, 4, 14) * (1 - ramp(f, at(55, "S68:evenly") - 10, at(55, "S68:evenly")))} />
        <Tx x={mx} y={my + 10} size={30} opacity={0.85}>MISSION ST</Tx>
        <g transform={`translate(${fx} ${fy}) rotate(-90)`}><Tx x={0} y={10} size={30} opacity={0.85}>FREMONT ST</Tx></g>
        <ArrowLine x1={ax} y1={ay} x2={bx} y2={by} p={aP} color={colors.redBright} w={14} head={44} />
        <g transform={`translate(${nx} ${ny})`} opacity={ramp(f, 10, 25)}>
          <circle r={50} fill="rgba(0,0,0,0.6)" />
          <path d="M 0 -36 L 14 10 L 0 2 L -14 10 Z" fill={INK} />
          <Tx x={0} y={34} size={24}>
            N
          </Tx>
        </g>
        <BoxTag x={Math.max(260, bx - 60)} y={by - 60} text="DEEPEST: NORTHWEST" size={28} color="#ff8a7a" border={colors.redBright} p={ramp(f, at(55, "S68:northwest"), at(55, "S68:northwest") + 10)} />
        <g opacity={heat}>
          <rect x={1540} y={300} width={300} height={200} fill="rgba(0,0,0,0.72)" stroke="rgba(255,255,255,0.3)" strokeWidth={2} />
          <Tx x={1690} y={345} size={24}>
            SETTLEMENT
          </Tx>
          <defs>
            <linearGradient id="heatkey" x1="0" x2="1">
              <stop offset="0" stopColor="#f6e27a" />
              <stop offset="0.5" stopColor="#f08a3a" />
              <stop offset="1" stopColor="#c0392b" />
            </linearGradient>
          </defs>
          <rect x={1570} y={375} width={240} height={30} fill="url(#heatkey)" />
          <Tx x={1570} y={450} size={22} anchor="start">
            LESS
          </Tx>
          <Tx x={1810} y={450} size={22} anchor="end">
            MORE
          </Tx>
        </g>
      </L>
      <Build f={f} parts={[["UNEVEN", at(55, "S68:evenly")], ["TIPPING NORTHWEST", at(55, "S68:tipping")]]} />
      <FadeIn f={f} a={b - 8} n={8}>
        <Navy>
          <Statement text="ABOUT A LEAN" from={b - 6} size={120} />
        </Navy>
      </FadeIn>
    </AbsoluteFill>
  );
};

/** Shared scene for 56–57: the slab tilts (exaggerated), then the camera pulls back to the whole tower as a lever. g = frames since shot 56 began. */
const TILT = 4;
const SINK = 4.5;
const LeanScene: React.FC<{ g: number; tilt: number; cam: CameraSpec; children?: React.ReactNode }> = ({ g, tilt, cam, children }) => (
  <AbsoluteFill>
    <MillenniumScene mood="day" camera={cam} cut={{ face: "south", at: 0 }} streetProps={{ clearRadius: 260 }}>
      <GroundCutaway />
      <Tower tilt={tilt} sink={(SINK * tilt) / TILT}>
        <Foundation />
      </Tower>
      <MidRise />
    </MillenniumScene>
    {g < 0 ? null : children}
  </AbsoluteFill>
);
const CAM56A: CameraSpec = { position: [-10, -2, 215], target: [-10, -5, 0], fov: 40 };
const CAM56B: CameraSpec = { position: [-14, 0, 195], target: [-14, -4, 0], fov: 40 };
const CAM57: CameraSpec = { position: [140, 160, 1650], target: [-10, 250, 0], fov: 38 };

/** 56: close on the slab edge; one side drops; a level bubble slides off-center. */
const Shot56: React.FC = () => {
  const f = useCurrentFrame();
  const tilt = TILT * ramp(f, at(56, "S70:tilted") - 4, at(56, "S70:inches"));
  const cam = camAt(CAM56A, CAM56B, shotLen(56), f);
  const fr = towerFrame(tilt, (SINK * tilt) / TILT);
  const W = p2(cam, fr.at([-55, -1.5, 66]));
  const E = p2(cam, fr.at([55, -1.5, 66]));
  const E0 = p2(cam, [55, -1.5, 66]);
  const W0 = p2(cam, [-55, -1.5, 66]);
  const lvl = ramp(f, at(56, "S70:two") - 6, at(56, "S70:two") + 10);
  const bubble = tilt / TILT;
  return (
    <LeanScene g={f} tilt={tilt} cam={cam}>
      <L>
        {/* level reference line from the high (east) corner */}
        <line x1={E[0]} y1={E[1]} x2={lerp(E[0], W0[0] - 40, lvl)} y2={E[1]} stroke={INK} strokeWidth={4} strokeDasharray="14 10" opacity={lvl} />
        {lvl > 0.9 ? (
          <g opacity={ramp(f, at(56, "S70:two"), at(56, "S70:two") + 8)}>
            <path d={`M ${W[0] - 30} ${E[1]} L ${W[0] - 50} ${E[1]} L ${W[0] - 50} ${W[1]} L ${W[0] - 30} ${W[1]}`} fill="none" stroke={colors.orange} strokeWidth={6} />
            <BoxTag x={W[0] - 50 + 40} y={(E[1] + W[1]) / 2 - 120} text="~2 IN" sub="ACROSS THE SLAB" size={40} color={colors.orange} border={colors.orange} />
          </g>
        ) : null}
        {/* spirit level */}
        <g transform="translate(960 250)" opacity={ramp(f, 4, 16)}>
          <g transform={`rotate(${-3 * bubble})`}>
            <rect x={-300} y={-40} width={600} height={80} rx={10} fill="#f2c94c" stroke={OUT} strokeWidth={5} />
            <rect x={-110} y={-24} width={220} height={48} rx={24} fill="#cfe9b0" stroke={OUT} strokeWidth={4} />
            <line x1={-26} x2={-26} y1={-24} y2={24} stroke={OUT} strokeWidth={3} />
            <line x1={26} x2={26} y1={-24} y2={24} stroke={OUT} strokeWidth={3} />
            <ellipse cx={lerp(0, 66, bubble)} cy={0} rx={22} ry={14} fill="#f7fbef" stroke={OUT} strokeWidth={3} />
          </g>
        </g>
        <line x1={E0[0]} y1={E0[1]} x2={E0[0]} y2={E0[1]} />
      </L>
      <TopTag from={at(56, "S70:two")} size={44} top={60}>
        BASE TILT ~2 IN
      </TopTag>
      <TiltTag y={150} p={ramp(f, at(56, "S70:tilted"), at(56, "S70:tilted") + 10)} />
    </LeanScene>
  );
};

/** 57: pull back to the whole tower: a very long lever, pivot at the base. */
const Shot57: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt(CAM56B, CAM57, 46, f);
  const fr = towerFrame(TILT, SINK);
  const base = fr.at([0, 0, 60]);
  const top = fr.at([0, 605, 60]);
  const B = p2(cam, base);
  const T = p2(cam, top);
  const P = p2(cam, [base[0], base[1] + 605, base[2]]);
  const k = ramp(f, 30, 60);
  return (
    <LeanScene g={f} tilt={TILT} cam={cam}>
      <L opacity={k}>
        <line x1={B[0]} y1={B[1]} x2={P[0]} y2={P[1]} stroke={INK} strokeWidth={4} strokeDasharray="12 10" />
        <line x1={B[0]} y1={B[1]} x2={T[0]} y2={T[1]} stroke={colors.gold} strokeWidth={7} />
        <circle cx={B[0]} cy={B[1]} r={14} fill={colors.orange} stroke={OUT} strokeWidth={4} />
        <BoxTag x={B[0] + 150} y={B[1] + 50} text="PIVOT" size={28} color={colors.orange} border={colors.orange} />
        <BoxTag x={P[0] + 110} y={P[1] + 40} text="PLUMB" size={24} />
        <BoxTag x={T[0] - 150} y={T[1] + 60} text="ROOF MOVES MOST" size={24} color={colors.gold} border={colors.gold} p={ramp(f, at(57, "S71:lever"), at(57, "S71:lever") + 10)} />
      </L>
      <TopTag from={at(57, "S71:lever") - 6} size={46} top={60}>
        A VERY LONG LEVER
      </TopTag>
      <TiltTag y={150} />
    </LeanScene>
  );
};

/** 58: lever diagram: 2 in at the base grows to more than a foot at the roof. */
const Shot58: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, at(58, "S72:two") + 4, at(58, "S72:foot"));
  return (
    <Navy>
      <LeverDiagram x={880} y={760} h={560} tilt={7} p={p} enter={ramp(f, 0, 8)} />
      <TopTag from={at(58, "S72:foot") - 4} size={44} top={50}>
        2 IN → 1 FT+ AT THE ROOF
      </TopTag>
      <TiltTag y={150} />
    </Navy>
  );
};

/** 59: roof plan: 14 in west, 6 in north (2017). */
const Shot59: React.FC = () => {
  const f = useCurrentFrame();
  const s = lerp(1, 1.06, ramp(f, 0, shotLen(59), 0, 1));
  return (
    <Navy>
      <AbsoluteFill style={{ transform: `scale(${s})`, transformOrigin: "1060px 520px" }}>
        <RoofPlanArrows x={1100} y={540} pW={ramp(f, at(59, "S73:fourteen"), at(59, "S73:west") + 6)} pN={ramp(f, at(59, "S73:six"), at(59, "S73:north") + 6)} pT={ramp(f, at(59, "S73:north") + 6, at(59, "S73:north") + 24)} p={ramp(f, 0, 10)} />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 90, top: 70, opacity: ramp(f, at(59, "S73:2017"), at(59, "S73:2017") + 10), background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "10px 12px 0 rgba(0,0,0,0.45)", padding: "12px 30px", fontFamily: fonts.serif, fontWeight: 700, fontSize: 64, color: colors.ink }}>2017</div>
      <div style={{ position: "absolute", left: 90, top: 190, opacity: ramp(f, at(59, "S73:roof"), at(59, "S73:roof") + 10), ...mono, fontSize: 30, letterSpacing: 4, color: INK, background: "rgba(0,0,0,0.7)", padding: "8px 18px" }}>THE ROOF MOVED</div>
    </Navy>
  );
};

/** 60: tolerance gauge: green band to 6 in; the tower's needle past it, still creeping. */
const Shot60: React.FC = () => {
  const f = useCurrentFrame();
  const six = at(60, "S74:six");
  const past = at(60, "S75:past");
  const b = beatAt(60, 0);
  const v = f < past - 20 ? 6 * ramp(f, six - 10, six + 18) : lerp(6, 15, ramp(f, past - 20, past + 10)) + 2.2 * ramp(f, past + 10, shotLen(60), 0, 1);
  const readout = f >= b ? "PAST IT · STILL GOING" : f >= six ? "ALLOWED: ~6 IN" : undefined;
  return (
    <Navy>
      <ToleranceGauge value={v} y={700} r={350} p={ramp(f, 0, 12)} readout={readout} title="LEAN AT THE ROOF (INCHES)" />
      <TopTag from={six - 4} size={44} top={50}>
        TOLERANCE: ~6 IN
      </TopTag>
      <L opacity={ramp(f, 4, 16)}>
        <g transform={`translate(260 220) rotate(${6 * Math.sin(f * 0.12)})`}>
          <line x1={0} y1={0} x2={0} y2={300} stroke={INK} strokeWidth={3} />
          <path d="M -22 300 L 22 300 L 0 350 Z" fill={colors.gold} stroke={OUT} strokeWidth={3} />
        </g>
        <rect x={200} y={208} width={120} height={14} fill={INK} />
        <Tx x={260} y={630} size={24} color={colors.gold}>PLUMB</Tx>
        <Tx x={260} y={662} size={20} opacity={0.85}>= TRULY VERTICAL</Tx>
      </L>
      <L opacity={ramp(f, 20, 35) * (1 - ramp(f, six - 10, six))}>
        <Tx x={960} y={880} size={28} opacity={0.85}>
          RULE FOR A PLUMB CONCRETE TOWER
        </Tx>
      </L>
    </Navy>
  );
};

/** 61: WHOSE FAULT? with a pointing finger; beat: split screen, two stories. */
const Shot61: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(61, 0);
  const bob = Math.sin(f * 0.25) * 10;
  return (
    <Navy>
      <Statement text="WHOSE FAULT?" from={2} size={140} />
      <L opacity={ramp(f, at(61, "S76:fault") - 6, at(61, "S76:fault") + 6)}>
        <Hand x={1520 + bob} y={470} rot={-90} s={1.6} />
      </L>
      <FadeIn f={f} a={b - 6} n={8}>
        <Navy>
          <TwoStories left={{ title: "STORY 1", quote: "", p: ramp(f, b - 6, b + 6) }} right={{ title: "STORY 2", quote: "", p: ramp(f, b + 4, b + 14) }} />
          <div style={{ position: "absolute", left: 960, top: 430, translate: "-50% -50%", opacity: ramp(f, at(61, "S77:two"), at(61, "S77:two") + 10), ...mono, fontSize: 76, letterSpacing: 8, color: colors.gold, background: "rgba(0,0,0,0.8)", border: `3px solid ${colors.gold}`, padding: "16px 40px", whiteSpace: "nowrap" }}>TWO STORIES</div>
        </Navy>
      </FadeIn>
    </Navy>
  );
};

/** 62: archive photo of the transit center dig next door (2017); the developer's story. */
const Shot62: React.FC = () => {
  const f = useCurrentFrame();
  const t = ramp(f, 0, shotLen(62), 0, 1);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, transform: `scale(${lerp(1, 1.04, t)})`, transformOrigin: "640px 450px" }}>
        <PhotoPrint src="millennium/photos/transit-dig-2017.jpg" x={640} y={440} w={480} h={700} credit="Victorgrigas, CC BY-SA 4.0, via Wikimedia Commons" position={`50% ${lerp(25, 70, t)}%`} rot={-1.2} />
      </div>
      <Head text="THE DEVELOPER'S STORY" x={1370} y={150} color={BLUE} p={ramp(f, at(62, "S78:developers"), at(62, "S78:developers") + 10)} size={40} />
      <div style={{ position: "absolute", left: 1370, top: 330, translate: "-50% 0", opacity: ramp(f, at(62, "S78:next"), at(62, "S78:next") + 10), ...mono, fontSize: 34, letterSpacing: 4, color: INK, background: "rgba(0,0,0,0.7)", padding: "10px 22px", whiteSpace: "nowrap" }}>RIGHT NEXT DOOR:</div>
      <div style={{ position: "absolute", left: 1370, top: 420, translate: "-50% 0", opacity: ramp(f, at(62, "S78:transit"), at(62, "S78:transit") + 10), ...mono, fontSize: 34, letterSpacing: 4, color: AMBER, background: "rgba(0,0,0,0.7)", padding: "10px 22px", whiteSpace: "nowrap" }}>THE TRANSIT AGENCY'S DIG</div>
      <div style={{ position: "absolute", left: 1370, top: 510, translate: "-50% 0", opacity: ramp(f, at(62, "S78:hole"), at(62, "S78:hole") + 10), ...mono, fontSize: 30, letterSpacing: 4, color: colors.gold, background: "rgba(0,0,0,0.7)", padding: "8px 20px", whiteSpace: "nowrap" }}>AN ENORMOUS HOLE · 2017 PHOTO</div>
    </Navy>
  );
};

/** 63: toon excavation next door: pumps, digging down, old timber piles pulled out. */
const Shot63: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [420, 260, 360], target: [250, -45, 170], fov: 42 }, { position: [330, 210, 330], target: [230, -50, 165], fov: 42 }, shotLen(63), f);
  const dig = lerp(0.35, 1, ramp(f, at(63, "S79:digging") - 6, at(63, "S79:digging") + 30));
  const pull = ramp(f, at(63, "S79:pulling"), at(63, "S79:piles") + 20);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="day" pit camera={cam}>
        <TransitDig wall={1} dig={dig} pumps={ramp(f, 0, 10)} timber={1} pull={pull} frame={f} />
        <Tower />
        <MidRise />
      </MillenniumScene>
      {(() => {
        const d = 60 * dig;
        const [px, py] = p2(cam, [220, -d + 8, 206]);
        const [tx, ty] = p2(cam, [300, -d + 12 + pull * 30, 140]);
        return (
          <L>
            <BoxTag x={px} y={py - 60} text="PUMPS" size={26} color={BLUE} border={BLUE} p={ramp(f, 4, 14)} />
            <BoxTag x={tx} y={ty - 70} text="OLD TIMBER PILES" size={26} color={colors.gold} border={colors.gold} p={ramp(f, at(63, "S79:pulling") - 4, at(63, "S79:pulling") + 8) * (1 - ramp(f, at(63, "S79:piles") + 16, at(63, "S79:piles") + 24))} />
          </L>
        );
      })()}
      <Build f={f} parts={[["PUMPING", at(63, "S79:pumping")], ["DIGGING", at(63, "S79:digging")], ["PULLING PILES", at(63, "S79:pulling")]]} />
    </AbsoluteFill>
  );
};

/** Simple 2D site drawing: tower on the left, the dig on the right, arrow from the dig to the tower. */
const SiteSketch: React.FC<{ f: number; arrow: number; dig?: number }> = ({ f, arrow, dig = 1 }) => {
  const g = 640;
  return (
    <L>
      <rect x={140} y={g} width={1640} height={200} fill="#6d5c45" opacity={0.75} />
      <line x1={140} x2={1780} y1={g} y2={g} stroke={INK} strokeWidth={4} />
      {/* tower */}
      <path d={`M 360 ${g} L 360 190 L 380 160 L 500 160 L 520 190 L 520 ${g} Z`} fill={colors.glass} stroke={OUT} strokeWidth={4} />
      {Array.from({ length: 10 }, (_, i) => (
        <line key={i} x1={360} x2={520} y1={210 + i * 42} y2={210 + i * 42} stroke={colors.glassDark} strokeWidth={2} />
      ))}
      <rect x={350} y={g} width={180} height={20} fill={colors.concrete} stroke={OUT} strokeWidth={3} />
      {Array.from({ length: 6 }, (_, i) => (
        <rect key={i} x={362 + i * 30} y={g + 20} width={8} height={90} fill={colors.pile} stroke={OUT} strokeWidth={2} />
      ))}
      <Tx x={440} y={130} size={26}>
        THE TOWER
      </Tx>
      {/* the dig */}
      <path d={`M 640 ${g} L 660 ${g + 150 * dig} L 1240 ${g + 150 * dig} L 1260 ${g}`} fill="#2a2f3a" stroke={INK} strokeWidth={4} />
      <rect x={760} y={g + 150 * dig - 50} width={44} height={50} fill="#2f6fa5" stroke={OUT} strokeWidth={3} />
      <path d={`M 782 ${g + 150 * dig - 50} L 782 ${g - 40} L 900 ${g - 40}`} fill="none" stroke="#1f4f7a" strokeWidth={10} />
      {[0, 1, 2].map((i) => {
        const t = ((f * 0.05 + i / 3) % 1) * 1;
        return <circle key={i} cx={900 + t * 80} cy={g - 40 + t * t * 60} r={7} fill={colors.water} opacity={1 - t} />;
      })}
      <Tx x={950} y={g - 90} size={26} color={AMBER}>
        THE DIG NEXT DOOR
      </Tx>
      <ArrowLine x1={1000} y1={g + 110} x2={560} y2={g + 50} p={arrow} color={colors.redBright} w={10} head={34} />
    </L>
  );
};

/** 64: speech card "construction by others"; arrow from the dig to the tower. */
const Shot64: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <SiteSketch f={f} arrow={ramp(f, at(64, "S80:settled"), at(64, "S80:because") + 8)} />
      <Head text="THE DEVELOPER'S STORY" x={1380} y={120} color={BLUE} size={34} />
      <SpeechCard text="Construction by others" x={1380} y={330} w={680} size={60} tail="left" p={ramp(f, at(64, "S80:construction") - 4, at(64, "S80:construction") + 10)} />
    </Navy>
  );
};

/** 65: the transit agency's story: the line already at ~10 in before the 2010 dig. */
const Shot65: React.FC = () => {
  const f = useCurrentFrame();
  const until = lerp(2006.6, 2010.9, ramp(f, 0, at(65, "S81:ten") + 6));
  const ten = at(65, "S81:ten");
  const dig = at(65, "S81:shovel");
  return (
    <Navy>
      <Head text="THE TRANSIT AGENCY'S STORY" x={960} y={34} color={AMBER} size={32} />
      <SettlementChart
        y={500}
        h={640}
        until={until}
        x0={2006}
        x1={2014}
        markers={[{ year: 2010.5, label: "DIG STARTS 2010", p: ramp(f, dig - 25, dig + 5) }]}
        tags={[{ year: 2010.3, text: "~10 IN BEFORE THE DIG", p: ramp(f, ten, ten + 12), dx: -60, dy: 120 }]}
      />
    </Navy>
  );
};

/** 66: the dig's wall of 181 concrete piles, 7 ft across, drills down to bedrock. */
const CAM66A: CameraSpec = { position: [200, -40, 1500], target: [140, -90, 0], fov: 40 };
const CAM66B: CameraSpec = { position: [60, -60, 1250], target: [90, -100, 0], fov: 40 };
const Shot66: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt(CAM66A, CAM66B, shotLen(66), f);
  const wall = ramp(f, at(66, "S82:wall") - 6, at(66, "S82:bedrock") + 6, 0, 1);
  const cut = { face: "south" as const, at: 95 };
  const [rx, ry] = p2(cam, rulerPoint(cut, 220, -200));
  const [wx, wy] = p2(cam, [300, -60, 95]);
  const [tx, ty] = p2(cam, [0, 300, 0]);
  const [nx, ny] = p2(cam, [250, -30, 95]);
  const nb = at(66, "S82:neighbors");
  return (
    <AbsoluteFill>
      <MillenniumScene mood="day" pit camera={cam} cut={cut}>
        <GroundCutaway ruler={ramp(f, 10, 40)} rulerX={-200} />
        <TransitDig wall={wall} dig={1} pumps={0} />
        <Foundation />
        <Tower />
        <MidRise />
      </MillenniumScene>
      <L>
        <BoxTag x={wx} y={Math.min(wy, 520)} text="181 PILES" sub={f >= at(66, "S82:seven") ? "EACH 7 FT ACROSS" : undefined} size={36} color={colors.gold} border={colors.gold} p={ramp(f, at(66, "S82:hundred"), at(66, "S82:hundred") + 10)} />
        <BoxTag x={rx + 170} y={ry} text="TO BEDROCK" size={32} color={INK} p={ramp(f, at(66, "S82:bedrock"), at(66, "S82:bedrock") + 10)} />
        <ArrowLine x1={nx} y1={ny - 80} x2={tx + 60} y2={Math.max(ty, 200)} p={ramp(f, nb - 6, nb + 14)} color={colors.ok} w={8} head={28} />
        <BoxTag x={(nx + tx) / 2 + 120} y={Math.max(ty, 200) - 10} text="PROTECTS THE NEIGHBORS" size={26} color={colors.ok} border={colors.ok} p={ramp(f, nb, nb + 12)} />
      </L>
    </AbsoluteFill>
  );
};

/** 67: neighboring towers with piles to rock; the Millennium Tower's piles stop short. */
const CAM67A: CameraSpec = { position: [0, -40, 2000], target: [0, -60, 0], fov: 44 };
const CAM67B: CameraSpec = { position: [0, -60, 1850], target: [0, -70, 0], fov: 44 };
const Shot67: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt(CAM67A, CAM67B, shotLen(67), f);
  const g = ramp(f, at(67, "S83:towers"), at(67, "S83:bedrock"));
  const cut = { face: "south" as const, at: 0 };
  const [lx, ly] = p2(cam, [-360, -235, 0]);
  const [mx, my] = p2(cam, [0, -95, 0]);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="dusk" streets={false} camera={cam} cut={cut}>
        <GroundCutaway bottom={1200} />
        <Foundation />
        <Tower />
        <NeighborTower x={-360} z={-30} w={90} d={80} h={520} opacity={0.55} pileTo={235} piles={g} />
        <NeighborTower x={360} z={-30} w={90} d={80} h={480} opacity={0.55} pileTo={235} piles={g} />
      </MillenniumScene>
      <L>
        <BoxTag x={lx} y={ly + 60} text="TO BEDROCK" size={30} color={colors.ok} border={colors.ok} p={ramp(f, at(67, "S83:bedrock") - 6, at(67, "S83:bedrock") + 6)} />
        <BoxTag x={mx} y={my + 60} text="STOPS IN THE SAND" size={30} color="#ff8a7a" border={colors.redBright} p={ramp(f, at(67, "S83:bedrock") + 4, at(67, "S83:bedrock") + 16)} />
      </L>
      <TopTag from={at(67, "S83:towers")} size={42} top={50}>
        NEIGHBORS: PILES TO BEDROCK
      </TopTag>
    </AbsoluteFill>
  );
};

/** 68: the transit agency's story: a very heavy building on piles that don't reach rock. */
const Shot68: React.FC = () => {
  const f = useCurrentFrame();
  const heavy = ramp(f, at(68, "S84:heavy") - 4, at(68, "S84:heavy") + 10);
  const arr = ramp(f, at(68, "S84:foundation"), at(68, "S84:foundation") + 16);
  const rock = ramp(f, at(68, "S84:rock") - 4, at(68, "S84:rock") + 8);
  const g = 470;
  const bands: [string, number, number, string][] = [
    ["FILL + MUD", g, g + 60, colors.bayMud],
    ["SAND", g + 60, g + 150, colors.sand],
    ["OLD CLAY", g + 150, g + 330, colors.clay],
    ["ROCK", g + 330, g + 400, colors.rock],
  ];
  return (
    <Navy>
      <L>
        {bands.map(([n, a, b, c]) => (
          <g key={n}>
            <rect x={160} y={a} width={1000} height={b - a} fill={c} opacity={0.9} />
            <Tx x={1140} y={(a + b) / 2 + 9} size={24} anchor="end" color={n === "SAND" ? "#3a2f1e" : INK}>
              {n}
            </Tx>
          </g>
        ))}
        <path d={`M 420 ${g} L 420 120 L 440 95 L 600 95 L 620 120 L 620 ${g} Z`} fill={colors.glass} stroke={OUT} strokeWidth={4} />
        {Array.from({ length: 8 }, (_, i) => (
          <line key={i} x1={420} x2={620} y1={140 + i * 42} y2={140 + i * 42} stroke={colors.glassDark} strokeWidth={2} />
        ))}
        <rect x={410} y={g} width={220} height={18} fill={colors.concrete} stroke={OUT} strokeWidth={3} />
        {Array.from({ length: 7 }, (_, i) => (
          <rect key={i} x={420 + i * 31} y={g + 18} width={9} height={118} fill={colors.pile} stroke={OUT} strokeWidth={2} />
        ))}
        {/* weight arrows */}
        <g opacity={heavy}>
          {[460, 520, 580].map((x) => (
            <ArrowLine key={x} x1={x} y1={150} x2={x} y2={150 + 120 * heavy} color={colors.gold} w={12} head={34} />
          ))}
          <BoxTag x={520} y={340} text="VERY HEAVY" size={30} color={colors.gold} border={colors.gold} />
        </g>
        {/* gap between pile tips and rock */}
        <g opacity={rock}>
          <path d={`M 680 ${g + 136} L 700 ${g + 136} L 700 ${g + 330} L 680 ${g + 330}`} fill="none" stroke="#ff8a7a" strokeWidth={5} />
          <BoxTag x={830} y={g + 240} text="NO ROCK" size={32} color="#ff8a7a" border={colors.redBright} />
        </g>
        <ArrowLine x1={660} y1={260} x2={650} y2={g + 120} p={arr} color={colors.redBright} w={9} head={30} />
      </L>
      <Head text="THE TRANSIT AGENCY'S STORY" x={960} y={34} color={AMBER} size={32} />
      <SpeechCard text="Heavy building, no rock" x={1500} y={330} w={620} size={58} tail="left" p={ramp(f, at(68, "S84:heavy") - 4, at(68, "S84:heavy") + 10)} rot={1.2} />
    </Navy>
  );
};

/** 69: both cards slide into a courthouse; beats: the homeowners sue, the city sues. */
const Shot69: React.FC = () => {
  const f = useCurrentFrame();
  const court = at(69, "S85:court");
  return (
    <Navy>
      <TwoStories left={{ title: "THE DEVELOPER", quote: "Construction by others", p: 1, cardP: 1 }} right={{ title: "THE TRANSIT AGENCY", quote: "Heavy building, no rock", p: 1, cardP: 1 }} toCourt={ramp(f, court - 22, court + 8)} />
      <SuitCard x={400} y={420} who="THE HOMEOWNERS SUE" p={ramp(f, beatAt(69, 0) - 2, beatAt(69, 0) + 10)} rot={-3} />
      <SuitCard x={1520} y={420} who="THE CITY SUES" p={ramp(f, beatAt(69, 1) - 2, beatAt(69, 1) + 10)} rot={2.5} />
    </Navy>
  );
};

/** 70: a web of arrows between the parties; a lawyer's briefcase grows. */
const Shot70: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <LawsuitWeb p={ramp(f, 0, 30)} arrows={ramp(f, at(70, "S88:everyone") - 6, at(70, "S88:lawsuit") + 10)} brief={ramp(f, at(70, "S88:lawyers"), at(70, "S88:well") + 20)} court={ramp(f, 0, 20)} />
      <TopTag from={at(70, "S88:named")} size={42} top={790}>
        EVERYONE NAMED SOMEONE
      </TopTag>
    </Navy>
  );
};

// ---------------------------------------------------------------------
// Is it safe in an earthquake?
// ---------------------------------------------------------------------

/** 71: card. */
const Shot71: React.FC = () => {
  const f = useCurrentFrame();
  const u = at(71, "S89:urgent");
  return (
    <Navy>
      <Statement
        size={110}
        from={2}
        text={
          <>
            A MORE <span style={{ color: colors.redBright, opacity: 0.35 + 0.65 * ramp(f, u - 4, u + 6) }}>URGENT</span>
            <br />
            QUESTION
          </>
        }
      />
    </Navy>
  );
};

/** 72: the leaning tower with a seismograph trace across the bottom. */
const Shot72: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-150, 280, -1650], target: [-20, 300, 0], fov: 34 }, CAM.tiltWide, shotLen(72), f);
  const eq = at(72, "S90:earthquake");
  return (
    <AbsoluteFill>
      <MillenniumScene mood="dusk" camera={cam} streetProps={{ clearRadius: 450 }}>
        <Tower tilt={3} sink={3} />
        <MidRise />
      </MillenniumScene>
      <Seismo f={f} y={720} h={110} env={(fr) => 0.08 + 0.92 * ramp(fr, eq - 10, eq + 10)} p={ramp(f, 0, 8)} />
      <TopTag from={at(72, "S90:survive") - 4} size={46} top={60}>
        CAN IT SURVIVE A BIG ONE?
      </TopTag>
      <TiltTag y={150} />
    </AbsoluteFill>
  );
};

/** 73: three expert cards (silhouettes, no names) around a review table. */
const Shot73: React.FC = () => {
  const f = useCurrentFrame();
  const t3 = at(73, "S91:three");
  const chk = at(73, "S91:check");
  return (
    <Navy>
      <L>
        <ellipse cx={960} cy={730} rx={620} ry={95} fill="#5a3f28" stroke={OUT} strokeWidth={5} opacity={ramp(f, 0, 10)} />
        <ellipse cx={960} cy={722} rx={600} ry={82} fill="#7a5634" opacity={ramp(f, 0, 10)} />
        {[0, 1, 2].map((i) => (
          <ExpertCard key={i} x={560 + i * 400} y={420} n={i + 1} p={ramp(f, 2 + i * 8, 16 + i * 8)} />
        ))}
        <g opacity={ramp(f, chk - 4, chk + 8)} transform={`translate(960 ${lerp(760, 720, ramp(f, chk - 4, chk + 8))})`}>
          <rect x={-150} y={-40} width={300} height={70} fill="#f4f1e8" stroke={OUT} strokeWidth={3} transform="skewX(-25)" />
          <Tx x={-10} y={8} size={22} color={colors.ink}>
            THE TOWER'S DATA
          </Tx>
        </g>
      </L>
      <TopTag from={t3} size={44} top={60}>
        3 OUTSIDE EXPERTS
      </TopTag>
    </Navy>
  );
};

/** 74: wireframe computer model, tilted and settled, shaken with a 1906-size motion. */
const GridFloor: React.FC = () => (
  <gridHelper args={[2400, 48, "#2b6b8a", "#183447"]} position={[0, -0.5, 0]} />
);
const Shot74: React.FC = () => {
  const f = useCurrentFrame();
  const cam = orbit([0, 200, 0], 1950, 420, 2.2, 1.8, shotLen(74), f, 40);
  const mdl = at(74, "S92:model");
  const tl = at(74, "S92:tilted");
  const st = at(74, "S92:settled");
  const sh = at(74, "S92:shook");
  const big = at(74, "S92:nineteenohsix");
  const env = (fr: number) => 0.05 + 0.5 * ramp(fr, sh, sh + 15) + 0.45 * ramp(fr, big - 15, big + 5);
  const tilt = 3 * ramp(f, tl - 4, tl + 16);
  const sink = 3 * ramp(f, st - 4, st + 14);
  const sway = 34 * quake(f * 0.85) * (env(f) - 0.05);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="night" streets={false} camera={cam}>
        <GridFloor />
        <group position={[Math.sin(f * 1.3) * 3 * (env(f) - 0.05), 0, 0]}>
          <Tower wire tilt={tilt} sink={sink} sway={sway} />
        </group>
      </MillenniumScene>
      <Build f={f} y={60} parts={[["MODEL", mdl], ["TILTED + SETTLED", tl], ["1906-SIZE SHAKING", big - 4]]} />
      <Seismo f={f} y={810} h={80} env={env} label={f >= big - 4 ? "GROUND MOTION · 1906-SIZE" : "GROUND MOTION"} p={ramp(f, sh - 20, sh - 6)} />
      <TiltTag y={150} p={ramp(f, tl, tl + 10)} />
      <div style={{ position: "absolute", left: 80, top: 160, opacity: ramp(f, 4, 16), ...mono, fontSize: 26, letterSpacing: 4, color: "#5fe3ff", background: "rgba(0,0,0,0.6)", border: "2px solid #5fe3ff", padding: "6px 16px" }}>COMPUTER MODEL</div>
    </AbsoluteFill>
  );
};

/** 75: report card, 2017, with a big YES. */
const Shot75: React.FC = () => {
  return (
    <Navy>
      <Doc source="INDEPENDENT SEISMIC REVIEW" date="2017" x={900} y={430} w={1180} from={0} title="Can the tilted, settled tower survive a major earthquake?">
        <div style={{ display: "flex", flexDirection: "column", gap: 12, marginTop: 24 }}>
          {[1, 0.94, 0.7].map((wd, j) => (
            <div key={j} style={{ height: 12, width: `${wd * 100}%`, background: "#d5cfbf" }} />
          ))}
        </div>
      </Doc>
      <Stamp text="YES" at={at(75, "S93:yes") - 2} x={1340} y={560} size={150} color={colors.ok} rot={-10} />
    </Navy>
  );
};

/** 76: checklist: earthquake resistance OK. */
const Shot76: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Checklist
        title="Seismic review"
        y={500}
        w={1240}
        p={ramp(f, 0, 8)}
        rows={[
          { text: "TILT + SETTLEMENT MODELED", at: 4 },
          { text: "EARTHQUAKE RESISTANCE → OK", at: at(76, "S94:earthquake") - 4 },
        ]}
      />
      <TopTag from={at(76, "S94:hurt") - 4} size={44} top={60}>
        SETTLEMENT DIDN'T HURT IT
      </TopTag>
    </Navy>
  );
};

/** 77: card. */
const Shot77: React.FC = () => {
  const f = useCurrentFrame();
  const t = at(77, "S95:test");
  return (
    <Navy>
      <Statement
        size={110}
        from={2}
        text={
          <>
            A REAL <span style={{ color: colors.gold, opacity: 0.35 + 0.65 * ramp(f, t - 4, t + 6) }}>TEST</span>
            <br />
            ON FILE
          </>
        }
      />
    </Navy>
  );
};

/** Slide a camera (and its target) sideways by s ft to its right, so the subject sits left of center. */
const shiftCam = (c: CameraSpec, s: number): CameraSpec => {
  const dx = c.target[0] - c.position[0];
  const dz = c.target[2] - c.position[2];
  const n = Math.hypot(dx, dz) || 1;
  const r: V3 = [(-dz / n) * s, 0, (dx / n) * s];
  return { ...c, position: [c.position[0] + r[0], c.position[1], c.position[2] + r[2]], target: [c.target[0] + r[0], c.target[1], c.target[2] + r[2]] };
};

/** 78: ghost tower with 32 sensors on 10 floors; Napa 2014 trace; roof moved less than 1.2 in. */
const Shot78: React.FC = () => {
  const f = useCurrentFrame();
  const cam = shiftCam(orbit([0, 320, 0], 1600, 420, 2.0, 2.45, shotLen(78), f, 40), 380);
  const sen = at(78, "S96:sensors");
  const n32 = at(78, "S96:thirtytwo");
  const napa = at(78, "S96:napa");
  const less = at(78, "S96:less");
  const env = (fr: number) => 0.06 + 0.94 * ramp(fr, napa, napa + 12) * (1 - 0.7 * ramp(fr, napa + 70, napa + 140));
  const n = 32 * ramp(f, sen - 6, n32 + 10);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="night" streets={false} camera={cam}>
        <GridFloor />
        <Tower wire sway={2.5 * quake(f * 0.85) * (env(f) - 0.06)}>
          <Sensors n={n} frame={f} />
        </Tower>
      </MillenniumScene>
      <div style={{ position: "absolute", left: 90, top: 80, opacity: ramp(f, sen - 6, sen + 6), ...mono, fontSize: 44, letterSpacing: 4, color: "#3cff8a", background: "rgba(0,0,0,0.7)", border: "2px solid #3cff8a", padding: "10px 24px" }}>{`${Math.round(n)} SENSORS`}</div>
      <Seismo f={f} x={1080} w={700} y={150} h={130} env={env} label="NAPA EARTHQUAKE · 2014" p={ramp(f, napa - 10, napa + 2)} />
      <div style={{ position: "absolute", left: 1430, top: 380, translate: "-50% 0", opacity: ramp(f, less - 4, less + 8), ...mono, fontSize: 44, letterSpacing: 4, color: colors.gold, background: "rgba(0,0,0,0.75)", border: `2px solid ${colors.gold}`, padding: "10px 24px", whiteSpace: "nowrap" }}>ROOF MOVED &lt; 1.2 IN</div>
    </AbsoluteFill>
  );
};

/** 79: THE CAUSE card; beat: pile close-up, intact, green check. */
const Shot79: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(79, 0);
  const pl = at(79, "S98:piles");
  return (
    <Navy>
      <Statement text="THE CAUSE" from={at(79, "S97:cause") - 6} size={140} />
      <div style={{ position: "absolute", top: 270, width: "100%", textAlign: "center", ...mono, fontSize: 36, letterSpacing: 6, color: INK, opacity: ramp(f, 2, 12) * (1 - ramp(f, b - 8, b)) }}>THE EXPERTS AGREED ON</div>
      <FadeIn f={f} a={b - 8} n={8}>
        <Navy>
          <L>
            <rect x={0} y={250} width={1920} height={640} fill={colors.sand} opacity={0.85} />
            <rect x={0} y={170} width={1920} height={80} fill={colors.bayMud} opacity={0.9} />
            <rect x={720} y={140} width={480} height={60} fill={colors.concrete} stroke={OUT} strokeWidth={4} />
            <rect x={915} y={200} width={90} height={640} fill={colors.pile} stroke={OUT} strokeWidth={5} />
            {Array.from({ length: 9 }, (_, i) => (
              <circle key={i} cx={930 + ((i * 37) % 60)} cy={240 + i * 66} r={3} fill="#9a9488" />
            ))}
            <path d="M 915 840 L 960 880 L 1005 840" fill={colors.pile} stroke={OUT} strokeWidth={5} />
            <Tx x={1060} y={560} size={28} anchor="start" color="#3a2f1e">
              CONCRETE PILE · INTACT
            </Tx>
          </L>
          <Mark kind="check" x={1250} y={380} s={2} p={ramp(f, pl - 6, pl + 8)} />
          <TopTag from={pl - 6} size={46} top={50}>
            NOT THE PILES
          </TopTag>
        </Navy>
      </FadeIn>
    </Navy>
  );
};

/** 80: camera drops to the clay layer, which glows; ruler 90–220 ft. */
const CAM80A: CameraSpec = { position: [-40, -100, 620], target: [-20, -110, 0], fov: 40 };
const CAM80B: CameraSpec = { position: [-60, -170, 540], target: [-40, -165, 0], fov: 40 };
const Shot80: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt(CAM80A, CAM80B, shotLen(80), f);
  const cut = { face: "south" as const, at: 0 };
  const c = at(80, "S99:clay");
  const [ax, ay] = p2(cam, rulerPoint(cut, 90));
  const [bx, by] = p2(cam, rulerPoint(cut, 220));
  const [kx, ky] = p2(cam, [-300, -155, 1]);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="underground" camera={cam} cut={cut}>
        <GroundCutaway ruler={1} clayGlow={ramp(f, c - 6, c + 16)} />
        <Foundation />
        <Tower />
      </MillenniumScene>
      <L>
        <BoxTag x={ax + 110} y={ay} text="90 FT" size={32} color={colors.gold} border={colors.gold} p={ramp(f, at(80, "S99:ninety"), at(80, "S99:ninety") + 8)} />
        <BoxTag x={bx + 120} y={by} text="220 FT" size={32} color={colors.gold} border={colors.gold} p={ramp(f, at(80, "S99:twenty"), at(80, "S99:twenty") + 8)} />
        <BoxTag x={Math.max(220, kx)} y={ky} text="OLD CLAY" size={34} color={INK} p={ramp(f, c, c + 10)} />
      </L>
      <TopTag from={c} size={44} top={60}>
        THE OLD CLAY · 90–220 FT
      </TopTag>
    </AbsoluteFill>
  );
};

/** 81: load arrows from the tower through the piles into the clay; pressure bulb spreads. */
const CAM81A: CameraSpec = { position: [80, -20, 1050], target: [0, -40, 0], fov: 40 };
const CAM81B: CameraSpec = { position: [40, -60, 900], target: [0, -80, 0], fov: 40 };
const Shot81: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt(CAM81A, CAM81B, shotLen(81), f);
  const w = at(81, "S100:weight");
  const c = at(81, "S100:clay");
  const [bx, by] = p2(cam, [0, -150, 1]);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="underground" camera={cam} cut={{ face: "south", at: 0 }}>
        <GroundCutaway clayGlow={0.3} />
        <Foundation load={ramp(f, w - 10, w + 16)} bulb={ramp(f, c - 4, at(81, "S100:does") + 10)} />
        <Tower />
        <MidRise />
      </MillenniumScene>
      <L>
        <BoxTag x={bx + 330} y={by} text="PRESSURE IN THE CLAY" size={28} color={colors.gold} border={colors.gold} p={ramp(f, c, c + 10)} />
      </L>
      <TopTag from={w - 4} size={44} top={60}>
        WEIGHT ONTO THE CLAY
      </TopTag>
    </AbsoluteFill>
  );
};

/** 82: clay particles: water slowly escaping; beat: rate tag. */
const Shot82: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(82, 0);
  return (
    <Navy>
      <ClayParticles x={900} y={560} r={300} press={1} squeeze={lerp(0.15, 0.85, ramp(f, 0, shotLen(82), 0, 1))} clock={ramp(f, 0, shotLen(82), 0, 1)} />
      <TopTag from={at(82, "S101:squeezing") - 4} size={44} top={50}>
        SQUEEZING OUT WATER
      </TopTag>
      <L>
        <BoxTag x={1500} y={600} text="~1 IN PER YEAR" size={40} color={colors.gold} border={colors.gold} p={ramp(f, b - 4, b + 8)} />
      </L>
    </Navy>
  );
};

/** 83: SAFE check, then the settlement line keeps heading down off the chart. */
const Shot83: React.FC = () => {
  const f = useCurrentFrame();
  const sf = at(83, "S103:safe");
  const b = beatAt(83, 0);
  return (
    <Navy>
      <Mark kind="check" x={330} y={330} s={2.4} p={ramp(f, sf - 8, sf + 6)} />
      <div style={{ position: "absolute", left: 330, top: 500, translate: "-50% 0", opacity: ramp(f, sf - 4, sf + 6), ...mono, fontSize: 90, letterSpacing: 10, color: colors.ok }}>SAFE</div>
      <SettlementChart x={1200} y={440} w={1240} h={620} until={2017.5} p={ramp(f, 0, 10)} projection={{ from: 2017.5, rate: 1, p: ramp(f, b - 4, shotLen(83) - 4) }} />
      <L>
        <BoxTag x={1540} y={300} text="NOT GOING TO STOP" size={36} color="#ff8a7a" border={colors.redBright} p={ramp(f, b, b + 10)} />
      </L>
    </Navy>
  );
};

export const CHC: Record<number, React.FC> = {
  54: Shot54,
  55: Shot55,
  56: Shot56,
  57: Shot57,
  58: Shot58,
  59: Shot59,
  60: Shot60,
  61: Shot61,
  62: Shot62,
  63: Shot63,
  64: Shot64,
  65: Shot65,
  66: Shot66,
  67: Shot67,
  68: Shot68,
  69: Shot69,
  70: Shot70,
  71: Shot71,
  72: Shot72,
  73: Shot73,
  74: Shot74,
  75: Shot75,
  76: Shot76,
  77: Shot77,
  78: Shot78,
  79: Shot79,
  80: Shot80,
  81: Shot81,
  82: Shot82,
  83: Shot83,
};
