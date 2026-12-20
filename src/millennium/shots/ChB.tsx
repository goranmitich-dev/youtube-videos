import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { NEIGHBOR_PATHS, US_PATH, WEST_PATH, project } from "../../grid/map";
import { shotByNumber } from "../data";
import { REMIND_FROM } from "../remind";
import { colors, fonts } from "../theme";
import { Basement, FloorInterior, Foundation, GroundCutaway, SurveyLevel, Worker } from "../three/Ground";
import { MidRise, MillenniumScene, Tower, toScreen, type CameraSpec, type V3 } from "../three/Tower";
import { at, beatAt, PhotoPrint, ramp, shotLen, Tag, TopTag } from "./common";
import { ArrowLine, BoxTag, BudgetBar, Envelope, INK, MtLikeSubscribe, Navy, SettlementChart, Svg, Tx, YearStrip } from "./mt";

/*
 * Chapters "A six-inch promise" and "Six inches before move-in" (shots 28–53):
 * construction, the tower's numbers, concrete, the mat and ~950 piles that stop in the sand,
 * the 2005 geotech estimate (1 + 5 = 6 in), six inches spent before move-in, the settlement
 * chart to 2010, crack gauges, the letter to the city, SOLD, seven quiet years, like and subscribe.
 */

const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;
const OUT = "#14161c";
const cl = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const mix3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
/** Eased camera between two specs (t 0..1, already eased by ramp). */
const camMix = (a: CameraSpec, b: CameraSpec, t: number): CameraSpec => ({ position: mix3(a.position, b.position, t), target: mix3(a.target, b.target, t), fov: lerp(a.fov ?? 40, b.fov ?? 40, t) });

/** HTML label pinned at screen (x, y), centered; clamped inside the top two-thirds. */
const Pin: React.FC<{ x: number; y: number; from: number; children: React.ReactNode; color?: string; size?: number }> = ({ x, y, from, children, color, size = 36 }) => (
  <div style={{ position: "absolute", left: Math.min(1700, Math.max(220, x)), top: Math.min(780, Math.max(170, y)), translate: "-50% -50%" }}>
    <Tag from={from} size={size} color={color}>
      {children}
    </Tag>
  </div>
);

/** Real photo as a print over its own blurred copy, with a slow zoom. */
const PhotoShot: React.FC<{ src: string; credit: string; w: number; h: number; x?: number; y?: number; zoom?: [number, number]; d: number; children?: React.ReactNode; origin?: string }> = ({ src, credit, w, h, x = 960, y = 450, zoom = [1, 1.06], d, children, origin = "50% 45%" }) => {
  const f = useCurrentFrame();
  const s = interpolate(f, [0, d], zoom, C);
  return (
    <AbsoluteFill style={{ background: "#05070f" }}>
      <Img src={staticFile(src)} style={{ position: "absolute", inset: 0, width: 1920, height: 1080, objectFit: "cover", filter: "blur(30px) brightness(0.45)", scale: "1.15" }} />
      <AbsoluteFill style={{ scale: String(s), transformOrigin: origin }}>
        <PhotoPrint src={src} x={x} y={y} w={w} h={h} credit={credit} />
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Parchment tag box (date tags on photos). */
const ParchTag: React.FC<{ text: string; x: number; y: number; p: number; size?: number; anchor?: "left" | "right" }> = ({ text, x, y, p, size = 44, anchor = "left" }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: `${anchor === "right" ? "-100%" : "0"} ${(1 - p) * 20}px`, opacity: p, background: colors.parchment, color: colors.ink, border: `2px solid ${colors.ink}`, boxShadow: "6px 8px 0 rgba(0,0,0,0.4)", fontFamily: fonts.mono, fontWeight: 600, fontSize: size, letterSpacing: 4, padding: "10px 26px", whiteSpace: "nowrap" }}>{text}</div>
);

// =====================================================================
// 28: construction photo, 2006
// =====================================================================

const Shot28: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(28);
  return (
    <AbsoluteFill>
      <PhotoShot src="millennium/photos/construction-2006.jpg" credit="Cheers. Trance addict, CC BY-SA 3.0, via Wikimedia Commons" w={1000} h={750} y={440} d={d} zoom={[1, 1.07]} />
      <ParchTag text="STARTED 2006" x={400} y={700} p={ramp(f, at(28, "S36:started") - 6, at(28, "S36:started") + 8)} size={52} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 29: the tower builds floor by floor; callouts
// =====================================================================

const BUILD_A: CameraSpec = { position: [-1150, 560, 1250], target: [0, 250, 0], fov: 38 };
const BUILD_B: CameraSpec = { position: [-1380, 500, 1120], target: [0, 290, 0], fov: 38 };

const Shot29: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(29);
  const floors = ramp(f, 0, 78, 0, 58, (t) => t);
  const cam = camMix(BUILD_A, BUILD_B, ramp(f, 0, d));
  const base = toScreen(cam, [-48, 0, 60]);
  const top = toScreen(cam, [-48, 645, -60]);
  const left = Math.min(base[0], top[0]) - 70;
  const dim = ramp(f, at(29, "S37:six") - 4, at(29, "S37:feet") + 4);
  const yTop = top[1];
  const yBase = base[1];
  const midC = toScreen(cam, [48, 330, 60]);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="day" streetProps={{ clearRadius: 700 }} camera={cam}>
        <Tower floors={floors} />
        <MidRise />
      </MillenniumScene>
      <Svg>
        <g opacity={cl(dim * 3)}>
          <line x1={left} x2={left} y1={yBase} y2={lerp(yBase, yTop, dim)} stroke={colors.gold} strokeWidth={5} />
          <line x1={left - 18} x2={left + 18} y1={yBase} y2={yBase} stroke={colors.gold} strokeWidth={5} />
          {dim > 0.98 ? <line x1={left - 18} x2={left + 18} y1={yTop} y2={yTop} stroke={colors.gold} strokeWidth={5} /> : null}
        </g>
      </Svg>
      <div style={{ position: "absolute", left: 80, top: 80, background: "rgba(0,0,0,0.78)", border: "2px solid rgba(255,255,255,0.3)", padding: "12px 26px", opacity: ramp(f, 0, 8) }}>
        <div style={{ ...mono, fontSize: 64, color: colors.gold, letterSpacing: 3 }}>{String(Math.floor(floors)).padStart(2, "0")}</div>
        <div style={{ ...mono, fontSize: 26, color: colors.white, letterSpacing: 4 }}>STORIES</div>
      </div>
      <Pin x={left - 120} y={(yTop + yBase) / 2 - 60} from={at(29, "S37:forty-five")} color={colors.gold} size={44}>
        645 FT
      </Pin>
      <Pin x={midC[0] + 230} y={midC[1]} from={at(29, "S37:concrete") - 4} size={40}>
        ALMOST ALL CONCRETE
      </Pin>
      <TopTag from={at(29, "S37:stories") - 4} size={46}>
        58 STORIES · 645 FT · CONCRETE
      </TopTag>
    </AbsoluteFill>
  );
};

// =====================================================================
// 30: map of the western U.S., pin in San Francisco
// =====================================================================

const SF: [number, number] = [-122.42, 37.79];

const Shot30: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(30);
  const [sx, sy] = project(...SF);
  // the whole country, drifting in toward the west
  const s = interpolate(f, [0, d], [0.95, 1.2], C);
  const [fx, fy] = project(-108, 40);
  const tx = interpolate(f, [0, d], [960, 860], C) - fx * s;
  const ty = 590 - fy * s;
  const pin = ramp(f, 8, 22);
  const tall = ramp(f, at(30, "S38:tallest") - 2, at(30, "S38:tallest") + 16);
  const P = [sx * s + tx, sy * s + ty];
  return (
    <Navy>
      <Svg>
        <defs>
          <clipPath id="us30">
            <path d={US_PATH} />
          </clipPath>
        </defs>
        <g transform={`translate(${tx} ${ty}) scale(${s})`}>
          {NEIGHBOR_PATHS.map((p, i) => (
            <path key={i} d={p} fill="rgba(233,241,251,0.05)" stroke="rgba(233,241,251,0.25)" strokeWidth={1.2 / s} />
          ))}
          <path d={US_PATH} fill="#26355c" stroke={INK} strokeWidth={2 / s} />
          <g clipPath="url(#us30)">
            <path d={WEST_PATH} fill="rgba(212,162,58,0.38)" opacity={ramp(f, 4, 24)} />
          </g>
        </g>
        {/* the west label */}
        {(() => {
          const [wx, wy] = project(-113.5, 41.5);
          return (
            <Tx x={wx * s + tx} y={wy * s + ty} size={40} serif color={colors.gold} opacity={ramp(f, 10, 26)} ls={6}>
              THE WEST
            </Tx>
          );
        })()}
        {/* pin (tip on the city) + a tiny tower rising beside it */}
        <g transform={`translate(${P[0]} ${P[1]})`}>
          <circle r={40 * tall} fill={colors.redBright} opacity={0.3 * tall * (1 - ramp(f, at(30, "S38:tallest") + 10, d))} />
          <rect x={14} y={-120 * tall} width={20} height={120 * tall} fill={colors.glass} stroke={OUT} strokeWidth={3} opacity={tall > 0.02 ? 1 : 0} />
          <g transform={`translate(0 ${-(1 - pin) * 80})`} opacity={pin}>
            <path d="M 0 0 L -18 -34 A 21 21 0 1 1 18 -34 Z" fill={colors.redBright} stroke={OUT} strokeWidth={3} />
            <circle cx={0} cy={-48} r={8} fill="#fff" />
          </g>
        </g>
        <BoxTag x={P[0] + 170} y={P[1] + 50} text="SAN FRANCISCO" size={28} p={ramp(f, 12, 26)} />
      </Svg>
      <TopTag from={at(30, "S38:tallest")} size={48}>
        TALLEST CONCRETE BUILDING IN THE WEST
      </TopTag>
    </Navy>
  );
};

// =====================================================================
// 31: one floor, cut open: a calm living room, thick core walls
// =====================================================================

const ROOM_A: CameraSpec = { position: [10, 34, 100], target: [-24, 3, 22], fov: 40 };
const ROOM_B: CameraSpec = { position: [-6, 24, 80], target: [-22, 3, 18], fov: 40 };

const Shot31: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(31);
  const cam = camMix(ROOM_A, ROOM_B, ramp(f, 0, d, 0, 1, (t) => t));
  const core = toScreen(cam, [0, 12, 18]);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="day" streets={false} camera={cam}>
        <FloorInterior />
      </MillenniumScene>
      <Pin x={core[0] + 60} y={core[1] - 60} from={4} size={34}>
        THICK CONCRETE CORE
      </Pin>
      <TopTag from={at(31, "S39:good") - 6} size={48}>
        CONCRETE: GOOD FOR A HOME
      </TopTag>
    </AbsoluteFill>
  );
};

// =====================================================================
// 32: STIFF · QUIET · LITTLE SWAY
// =====================================================================

const Check: React.FC<{ x: number; y: number; p: number }> = ({ x, y, p }) =>
  p <= 0 ? null : (
    <g transform={`translate(${x} ${y})`} opacity={cl(p * 3)}>
      <circle r={36} fill="rgba(0,0,0,0.6)" stroke={colors.ok} strokeWidth={5} />
      <path d="M -18 2 L -5 15 L 20 -13" fill="none" stroke={colors.ok} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - cl(p * 1.4)} />
    </g>
  );

const Shot32: React.FC = () => {
  const f = useCurrentFrame();
  const a = [at(32, "S40:stiff"), at(32, "S40:quiet"), at(32, "S40:sway")];

  const P = a.map((t) => ramp(f, t - 4, t + 10));
  const xs = [400, 960, 1520];
  const y = 420;
  // wind arrow: flies in from the left, bounces off the little tower
  const wt = f - (at(32, "S40:wind") - 14);
  const wx = wt < 14 ? lerp(-260, -70, wt / 14) : -70 - (wt - 14) * 9;
  const wo = wt < 0 ? 0 : wt < 14 ? 1 : Math.max(0, 1 - (wt - 14) / 14);
  const sway = Math.sin(f * 0.5) * 2 * Math.exp(-Math.max(0, wt - 12) / 10) * (wt > 12 ? 1 : 0);
  // load on the stiff beam
  const press = ramp(f, a[0] + 4, a[0] + 14);
  return (
    <Navy>
      <Svg>
        {/* STIFF: a thick concrete beam on two supports; a weight sits on it, no bend */}
        <g opacity={P[0]} transform={`translate(${xs[0]} ${y}) scale(1.4)`}>
          <rect x={-170} y={-30} width={340} height={60} fill={colors.concrete} stroke={OUT} strokeWidth={4} />
          <path d="M -150 30 l -26 50 h 52 Z M 150 30 l -26 50 h 52 Z" fill="#6a6f7a" stroke={OUT} strokeWidth={4} />
          <rect x={-40} y={-30 - 70 + (1 - press) * -60} width={80} height={70} fill="#4a5570" stroke={OUT} strokeWidth={4} opacity={press} />
          <line x1={-190} x2={190} y1={-30} y2={-30} stroke={colors.gold} strokeWidth={3} strokeDasharray="10 8" opacity={press} />
        </g>
        {/* QUIET: speaker, sound waves fading */}
        <g opacity={P[1]} transform={`translate(${xs[1]} ${y}) scale(1.4)`}>
          <path d="M -90 -30 h 40 l 50 -50 v 160 l -50 -50 h -40 Z" fill={INK} stroke={OUT} strokeWidth={4} />
          {[0, 1, 2].map((i) => (
            <path key={i} d={`M ${30 + i * 32} -${40 + i * 18} q ${30 + i * 8} ${40 + i * 18} 0 ${80 + i * 36}`} fill="none" stroke={INK} strokeWidth={6} strokeLinecap="round" opacity={(1 - ramp(f, a[1] + 4, a[1] + 26)) * 0.8 + 0.08} />
          ))}
          <Tx x={0} y={-100} size={34} color={colors.gold} opacity={ramp(f, a[1] + 8, a[1] + 20)}>
            shh
          </Tx>
        </g>
        {/* LITTLE SWAY: a small tower; wind arrow bounces off */}
        <g opacity={P[2]} transform={`translate(${xs[2]} ${y + 120}) scale(1.4)`}>
          <line x1={-150} x2={150} y1={0} y2={0} stroke={INK} strokeWidth={4} />
          <g transform={`rotate(${sway})`}>
            <rect x={-28} y={-230} width={56} height={230} fill={colors.glass} stroke={OUT} strokeWidth={4} />
            {Array.from({ length: 9 }, (_, i) => (
              <line key={i} x1={-28} x2={28} y1={-22 - i * 23} y2={-22 - i * 23} stroke={colors.glassDark} strokeWidth={2} />
            ))}
          </g>
          {wo > 0 ? (
            <g opacity={wo} transform={`translate(${wx} -150) scale(${wt < 14 ? 1 : -1} 1)`}>
              <ArrowLine x1={-110} y1={0} x2={0} y2={0} color="#9fd3ff" w={7} head={24} />
              <path d="M -100 -26 q 30 -12 60 0" fill="none" stroke="#9fd3ff" strokeWidth={4} opacity={0.7} />
            </g>
          ) : null}
        </g>
        {[["STIFF", 0], ["QUIET", 1], ["LITTLE SWAY", 2]].map(([t, i]) => (
          <g key={t as string}>
            <Tx x={xs[i as number]} y={660} size={54} opacity={P[i as number]}>
              {t}
            </Tx>
            <Check x={xs[i as number]} y={745} p={ramp(f, a[i as number] + 6, a[i as number] + 20)} />
          </g>
        ))}
      </Svg>
      <div style={{ position: "absolute", left: 0, right: 0, top: 70, textAlign: "center", ...mono, fontSize: 30, letterSpacing: 6, color: colors.gold, opacity: ramp(f, 0, 10) }}>WHY CONCRETE</div>
    </Navy>
  );
};

// =====================================================================
// 33: a scale tips hard under a concrete block
// =====================================================================

const Shot33: React.FC = () => {
  const f = useCurrentFrame();
  const drop = at(33, "S41:very") - 6;
  const fall = ramp(f, drop, drop + 10, 0, 1, (t) => t * t);
  const landed = f >= drop + 10;
  const kick = landed ? Math.exp(-(f - drop - 10) / 6) * Math.sin((f - drop - 10) * 0.9) * 3 : 0;
  const tilt = landed ? 14 + kick : 0;
  const px = 960;
  const py = 360;
  const arm = 330;
  const rad = (tilt * Math.PI) / 180;
  const L: [number, number] = [px - arm * Math.cos(rad), py + arm * Math.sin(rad)];
  const R: [number, number] = [px + arm * Math.cos(rad), py - arm * Math.sin(rad)];
  const pan = (x: number, y: number) => (
    <g>
      <line x1={x} y1={y} x2={x - 90} y2={y + 150} stroke={INK} strokeWidth={3} />
      <line x1={x} y1={y} x2={x + 90} y2={y + 150} stroke={INK} strokeWidth={3} />
      <path d={`M ${x - 120} ${y + 150} h 240 q -20 34 -120 34 q -100 0 -120 -34 Z`} fill="#8c949c" stroke={OUT} strokeWidth={4} />
    </g>
  );
  const blockY = lerp(-260, L[1] + 150 - 130, fall);
  return (
    <Navy>
      <Svg>
        <path d={`M ${px} ${py} L ${px - 70} 820 L ${px + 70} 820 Z`} fill="#5e6a76" stroke={OUT} strokeWidth={4} />
        <rect x={px - 200} y={810} width={400} height={30} fill="#4a5570" stroke={OUT} strokeWidth={4} />
        <line x1={L[0]} y1={L[1]} x2={R[0]} y2={R[1]} stroke={INK} strokeWidth={14} strokeLinecap="round" />
        <circle cx={px} cy={py} r={18} fill={colors.gold} stroke={OUT} strokeWidth={4} />
        {pan(L[0], L[1])}
        {pan(R[0], R[1])}
        <g transform={`translate(${L[0]} ${blockY})`}>
          <rect x={-100} y={0} width={200} height={130} fill={colors.concrete} stroke={OUT} strokeWidth={5} />
          {[18, 52, 90].map((yy, i) => (
            <circle key={i} cx={-60 + i * 55} cy={yy} r={5} fill="#8d8778" />
          ))}
          <Tx x={0} y={78} size={30} color={colors.ink}>
            CONCRETE
          </Tx>
        </g>
        {landed ? <path d={`M ${px + 150} 250 q 40 -30 80 0`} fill="none" stroke={colors.gold} strokeWidth={5} opacity={1 - ramp(f, drop + 10, drop + 30)} /> : null}
      </Svg>
      <TopTag from={at(33, "S41:heavy") - 2} size={56} color={colors.gold}>
        ALSO VERY HEAVY
      </TopTag>
    </Navy>
  );
};

// =====================================================================
// 34 + 35: cutaway; the 10-ft slab, then ~950 piles into the sand; not to bedrock
// =====================================================================

const CUT = { face: "south" as const, at: 0 };
const MAT_A: CameraSpec = { position: [40, 150, 760], target: [0, 90, 0], fov: 40 };
const MAT_B: CameraSpec = { position: [15, 6, 380], target: [0, -8, 0], fov: 40 };
const PILE_A: CameraSpec = { position: [30, -40, 360], target: [0, -50, 0], fov: 40 };
const PILE_B: CameraSpec = { position: [30, -150, 560], target: [0, -150, 0], fov: 40 };

const Shot34: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(34);
  const cam = camMix(MAT_A, MAT_B, ramp(f, 0, d));
  const slab = at(34, "S42:slab");
  const mat = ramp(f, slab - 6, slab + 20);
  const ten = at(34, "S42:ten");
  const a = toScreen(cam, [55, -1.5, 0]);
  const b = toScreen(cam, [55, -11.5, 0]);
  const dimP = ramp(f, ten - 4, ten + 12);
  const weight = ramp(f, at(34, "S42:weight") - 6, at(34, "S42:weight") + 10) * (1 - ramp(f, slab + 10, slab + 30));
  const tw = toScreen(cam, [0, 40, 0]);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="underground" camera={cam} cut={CUT}>
        <GroundCutaway />
        <Foundation mat={mat} piles={0} count={0} />
        <Tower />
        <MidRise />
      </MillenniumScene>
      <Svg>
        {weight > 0
          ? [-1, 0, 1].map((k) => <ArrowLine key={k} x1={tw[0] + k * 90} y1={tw[1] - 140} x2={tw[0] + k * 90} y2={tw[1] - 20} p={weight} color={colors.gold} w={9} head={28} />)
          : null}
        {dimP > 0 ? (
          <g opacity={cl(dimP * 2)}>
            <line x1={a[0] + 30} x2={a[0] + 30} y1={a[1]} y2={lerp(a[1], b[1], dimP)} stroke={colors.gold} strokeWidth={5} />
            <line x1={a[0] + 14} x2={a[0] + 46} y1={a[1]} y2={a[1]} stroke={colors.gold} strokeWidth={5} />
            <line x1={a[0] + 14} x2={a[0] + 46} y1={b[1]} y2={b[1]} stroke={colors.gold} strokeWidth={5} opacity={dimP > 0.95 ? 1 : 0} />
            <BoxTag x={a[0] + 200} y={(a[1] + b[1]) / 2} text="10 FT" size={40} color={colors.gold} border={colors.gold} p={dimP} />
          </g>
        ) : null}
      </Svg>
      <TopTag from={slab} size={50}>
        10-FT CONCRETE SLAB
      </TopTag>
    </AbsoluteFill>
  );
};

const Shot35: React.FC = () => {
  const f = useCurrentFrame();
  const beat = beatAt(35, 0);
  const t0 = at(35, "S43:nine") - 4;
  const piles = ramp(f, t0, at(35, "S43:driven"), 0, 1, (t) => t);
  const toPile = ramp(f, 0, 50);
  const toTips = ramp(f, beat - 20, beat + 18);
  const cam = toTips > 0 ? camMix(PILE_A, PILE_B, toTips) : camMix(MAT_B, PILE_A, toPile);
  const count = Math.round(piles * 945);
  // length bracket along the right edge of the pile block
  const p80 = ramp(f, at(35, "S43:eighty") - 4, at(35, "S43:eighty") + 14);
  const a = toScreen(cam, [55, -11.5, 0]);
  const b = toScreen(cam, [55, -86.5, 0]);
  const sand = toScreen(cam, [-160, -65, 0]);
  const clay = toScreen(cam, [-160, -155, 0]);
  const rock = toScreen(cam, [0, -228, 0]);
  const xP = ramp(f, at(35, "S44:bedrock"), at(35, "S44:bedrock") + 14);
  const gap = ramp(f, beat - 6, beat + 16);
  const tip = toScreen(cam, [0, -86.5, 0]);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="underground" camera={cam} cut={CUT}>
        <GroundCutaway />
        <Foundation mat={1} piles={piles} tips={ramp(f, at(35, "S43:sand"), at(35, "S43:sand") + 14)} />
        <Tower />
        <MidRise />
      </MillenniumScene>
      <Svg>
        {p80 > 0 ? (
          <g opacity={cl(p80 * 2) * (1 - gap)}>
            <line x1={a[0] + 30} x2={a[0] + 30} y1={a[1]} y2={lerp(a[1], b[1], p80)} stroke={colors.gold} strokeWidth={5} />
            <line x1={a[0] + 14} x2={a[0] + 46} y1={a[1]} y2={a[1]} stroke={colors.gold} strokeWidth={5} />
            <line x1={a[0] + 14} x2={a[0] + 46} y1={b[1]} y2={b[1]} stroke={colors.gold} strokeWidth={5} opacity={p80 > 0.95 ? 1 : 0} />
            <BoxTag x={a[0] + 190} y={(a[1] + b[1]) / 2} text="~80 FT" size={40} color={colors.gold} border={colors.gold} p={p80} />
          </g>
        ) : null}
        {gap > 0 ? (
          <g opacity={gap}>
            {/* the gap: from the pile tips down to the rock */}
            <line x1={tip[0] + 260} x2={tip[0] + 260} y1={tip[1]} y2={lerp(tip[1], rock[1] - 20, gap)} stroke={colors.redBright} strokeWidth={5} strokeDasharray="14 10" />
            <path d={`M ${tip[0] + 244} ${tip[1]} h 32`} stroke={colors.redBright} strokeWidth={5} />
          </g>
        ) : null}
        {xP > 0 ? (
          <g transform={`translate(${tip[0] + 260} ${rock[1]})`} opacity={cl(xP * 3)} stroke={colors.redBright} strokeWidth={14} strokeLinecap="round">
            <line x1={-34} y1={-34} x2={lerp(-34, 34, cl(xP * 2))} y2={lerp(-34, 34, cl(xP * 2))} />
            {xP > 0.5 ? <line x1={34} y1={-34} x2={lerp(34, -34, cl(xP * 2 - 1))} y2={lerp(-34, 34, cl(xP * 2 - 1))} /> : null}
          </g>
        ) : null}
      </Svg>
      {/* layer labels */}
      <div style={{ opacity: ramp(f, at(35, "S43:sand") - 4, at(35, "S43:sand") + 8) * (1 - gap) }}>
        <Pin x={sand[0]} y={sand[1]} from={0} size={32} color={colors.sand}>
          SAND
        </Pin>
      </div>
      <div style={{ opacity: gap }}>
        <Pin x={clay[0]} y={clay[1]} from={0} size={34} color="#b9cbe0">
          CLAY
        </Pin>
        <Pin x={tip[0] + 470} y={rock[1] - 10} from={0} size={34}>
          BEDROCK
        </Pin>
      </div>
      <div style={{ position: "absolute", left: 80, top: 80, background: "rgba(0,0,0,0.78)", border: "2px solid rgba(255,255,255,0.3)", padding: "12px 26px", opacity: ramp(f, t0 - 4, t0 + 6) * (1 - gap) }}>
        <div style={{ ...mono, fontSize: 60, color: colors.gold, letterSpacing: 3 }}>{piles >= 1 ? "~950" : String(count)}</div>
        <div style={{ ...mono, fontSize: 26, color: colors.white, letterSpacing: 4 }}>PRECAST PILES</div>
      </div>
      <div style={{ opacity: 1 - gap }}>
        <TopTag from={at(35, "S43:eighty")} size={48}>
          ~950 PILES · ~80 FT
        </TopTag>
      </div>
      {f >= beat - 2 ? (
        <TopTag from={at(35, "S44:not")} size={56} color="#ff8a7a">
          NOT TO BEDROCK
        </TopTag>
      ) : null}
    </AbsoluteFill>
  );
};

// =====================================================================
// 36–38: the geotech report (2005): cover opens; the math writes itself; ~6 in lifetime
// =====================================================================

const PAGE = { x: 960, y: 490, w: 1100, h: 640 };

/** Type a string on between frames a and b. */
const typed = (s: string, f: number, a: number, b: number) => s.slice(0, Math.round(s.length * ramp(f, a, b, 0, 1, (t) => t)));

const CalcRow: React.FC<{ label: string; value: string; f: number; a: number; b: number; y: number; hi?: number }> = ({ label, value, f, a, b, y, hi = 0 }) => {
  const dots = ".".repeat(Math.max(3, 30 - label.length));
  const full = `${label} ${dots} `;
  const t1 = lerp(a, b, 0.7);
  return (
    <div style={{ position: "absolute", left: PAGE.x - PAGE.w / 2 + 80, top: y, ...mono, fontSize: 40, letterSpacing: 2, color: colors.ink, whiteSpace: "pre", opacity: f >= a ? 1 : 0 }}>
      {typed(full, f, a, t1)}
      <span style={{ color: "#8b1a10", background: hi > 0 ? `rgba(242,201,76,${0.7 * hi})` : undefined, padding: "0 6px" }}>{typed(value, f, t1, b)}</span>
    </div>
  );
};

/** The report's calculation page; rows appear at given frames. */
const CalcPage: React.FC<{ f: number; rows: { a: number; b: number; hi?: number }[]; sum?: { a: number; b: number; line: number }; drift?: number; even?: number }> = ({ f, rows, sum, drift = 0, even = 0 }) => {
  const R = [
    { label: "DURING CONSTRUCTION", value: "~1 IN" },
    { label: "LONG TERM (CLAY)", value: "~5 IN" },
    { label: "DISTRIBUTION", value: "EVEN" },
  ];
  const top = PAGE.y - PAGE.h / 2;
  return (
    <AbsoluteFill style={{ translate: `0px ${drift}px` }}>
      <div style={{ position: "absolute", left: PAGE.x - PAGE.w / 2, top, width: PAGE.w, height: PAGE.h, background: "#f7f5ef", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", rotate: "-0.6deg" }}>
        <div style={{ position: "absolute", left: 60, right: 60, top: 36, display: "flex", justifyContent: "space-between", ...mono, fontSize: 24, letterSpacing: 3, color: "#555", borderBottom: "3px solid #1a1a1a", paddingBottom: 10 }}>
          <span>SETTLEMENT ESTIMATE · MAT ON PILES</span>
          <span>P. 14</span>
        </div>
        {/* faint working at the foot of the page */}
        <div style={{ position: "absolute", left: 80, bottom: 40, ...mono, fontSize: 22, letterSpacing: 1, color: "#b9b19c" }}>S = Cc · H / (1 + e) · log(P1 / P0)</div>
      </div>
      {R.map((r, i) => (rows[i] ? <CalcRow key={i} label={r.label} value={r.value} f={f} a={rows[i].a} b={rows[i].b} y={top + 110 + i * 70} hi={rows[i].hi} /> : null))}
      {/* small slab with even arrows for "EVEN" */}
      {even > 0 ? (
        <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
          <g transform={`translate(${PAGE.x + 330} ${top + 330})`} opacity={even}>
            <rect x={-150} y={-12} width={300} height={24} fill={colors.concrete} stroke={OUT} strokeWidth={3} />
            {[-120, -60, 0, 60, 120].map((x) => (
              <path key={x} d={`M ${x} 16 v ${26 * even} m -9 -10 l 9 10 l 9 -10`} fill="none" stroke="#8b1a10" strokeWidth={4} />
            ))}
          </g>
        </svg>
      ) : null}
      {sum ? (
        <>
          <div style={{ position: "absolute", left: PAGE.x - PAGE.w / 2 + 80, top: top + 400, width: PAGE.w - 160, height: 4, background: colors.ink, opacity: ramp(f, sum.a - 8, sum.a) }} />
          <div style={{ position: "absolute", left: PAGE.x - PAGE.w / 2 + 80, top: top + 418, ...mono, fontSize: 52, letterSpacing: 2, color: "#8b1a10", whiteSpace: "pre" }}>{typed("= ~6 INCHES, LIFETIME", f, sum.a, sum.b)}</div>
          <div style={{ position: "absolute", left: PAGE.x - PAGE.w / 2 + 80, top: top + 492, height: 7, width: 690 * sum.line, background: colors.redBright }} />
        </>
      ) : null}
    </AbsoluteFill>
  );
};

const Shot36: React.FC = () => {
  const f = useCurrentFrame();
  const open = ramp(f, at(36, "S45:math") - 10, at(36, "S45:math") + 12);
  const enter = ramp(f, 0, 14);
  const ang = open * 180;
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: ramp(f, at(36, "S45:math") - 8, at(36, "S45:math") + 4) }}>
        <CalcPage f={f} rows={[]} />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: PAGE.x - PAGE.w / 2, top: PAGE.y - PAGE.h / 2 + (1 - enter) * 60, width: PAGE.w, height: PAGE.h, perspective: 2400, opacity: enter }}>
        {ang < 88 ? (
          <div style={{ position: "absolute", inset: 0, transformOrigin: "0% 50%", transform: `rotateY(${-ang}deg)`, backfaceVisibility: "hidden", background: "#2c3e5c", border: `4px solid ${OUT}`, boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 24 }}>
            <div style={{ ...mono, fontSize: 30, letterSpacing: 8, color: "#c9d3e6" }}>REPORT</div>
            <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 82, color: colors.parchment, textAlign: "center", lineHeight: 1.05 }}>
              GEOTECHNICAL
              <br />
              INVESTIGATION
            </div>
            <div style={{ width: 520, height: 4, background: colors.gold }} />
            <div style={{ ...mono, fontSize: 30, letterSpacing: 4, color: "#c9d3e6" }}>PROPOSED 58-STORY TOWER</div>
            <div style={{ ...mono, fontSize: 56, letterSpacing: 6, color: colors.gold }}>2005</div>
          </div>
        ) : null}
      </div>
      <TopTag from={at(36, "S45:geotechnical")} size={46} top={70}>
        THE GEOTECH REPORT, 2005
      </TopTag>
    </Navy>
  );
};

const Shot37: React.FC = () => {
  const f = useCurrentFrame();
  const one = at(37, "S46:one");
  const five = at(37, "S46:five");
  const ev = at(37, "S46:evenly");
  return (
    <Navy>
      <CalcPage
        f={f}
        rows={[
          { a: 2, b: one + 14 },
          { a: five - 28, b: five + 14 },
          { a: ev - 30, b: ev + 10 },
        ]}
        even={ramp(f, ev, ev + 16)}
      />
      <TopTag from={one} size={46} top={70}>
        1 IN + 5 IN · EVENLY
      </TopTag>
    </Navy>
  );
};

const Shot38: React.FC = () => {
  const f = useCurrentFrame();
  const six = at(38, "S47:six");
  const stampAt = at(38, "S47:over") - 8;
  const sp = ramp(f, stampAt, stampAt + 6);
  const all = [{ a: -99, b: -98 }, { a: -99, b: -98 }, { a: -99, b: -98 }];
  return (
    <Navy>
      <CalcPage f={f} rows={all} even={1} sum={{ a: six - 10, b: six + 12, line: ramp(f, six + 14, six + 30) }} />
      {f >= stampAt ? (
        <div style={{ position: "absolute", left: 1310, top: 748, translate: "-50% -50%", rotate: "-9deg", scale: String(1.6 - 0.6 * sp), opacity: sp, border: `8px solid ${colors.redBright}`, color: colors.redBright, ...mono, fontSize: 52, letterSpacing: 6, padding: "8px 26px", whiteSpace: "nowrap", background: "rgba(255,245,240,0.15)" }}>LIFETIME</div>
      ) : null}
      <TopTag from={six} size={46} top={70}>
        = ~6 INCHES, LIFETIME
      </TopTag>
    </Navy>
  );
};

// =====================================================================
// 39: to scale: 6 in on a 600-ft tower; a zoom bubble
// =====================================================================

const Shot39: React.FC = () => {
  const f = useCurrentFrame();
  const g = 860; // ground line
  const k = 1.05; // px per ft
  const H = 600 * k;
  const tx = 620;
  const draw = ramp(f, 0, 18);
  const bub = ramp(f, at(39, "S48:inches") - 2, at(39, "S48:inches") + 16);
  const nothing = at(39, "S48:nothing");
  const bx = 1250;
  const by = 520;
  const br = 230;
  const sink = ramp(f, at(39, "S48:inches") + 8, at(39, "S48:inches") + 36, 0, 72); // 6 in at 12 px per inch
  return (
    <Navy>
      <Svg>
        <line x1={260} x2={1000} y1={g} y2={g} stroke={INK} strokeWidth={4} />
        <rect x={tx - 45} y={g - H * draw} width={90} height={H * draw} fill={colors.glass} stroke={OUT} strokeWidth={3} />
        {/* 600 ft dimension */}
        <g opacity={ramp(f, 10, 22)}>
          <line x1={tx - 110} x2={tx - 110} y1={g} y2={g - H} stroke={colors.gold} strokeWidth={4} />
          <line x1={tx - 126} x2={tx - 94} y1={g - H} y2={g - H} stroke={colors.gold} strokeWidth={4} />
          <line x1={tx - 126} x2={tx - 94} y1={g} y2={g} stroke={colors.gold} strokeWidth={4} />
          <Tx x={tx - 140} y={g - H / 2} size={40} anchor="end" color={colors.gold}>
            600 FT
          </Tx>
        </g>
        {/* the "6 in" mark at the base (less than a pixel) and the bubble */}
        <circle cx={tx + 45} cy={g} r={16} fill="none" stroke={colors.redBright} strokeWidth={3} opacity={bub} />
        {bub > 0 ? (
          <g opacity={bub}>
            <line x1={tx + 58} y1={g - 10} x2={bx - br * 0.72} y2={by + br * 0.68} stroke={colors.redBright} strokeWidth={3} />
            <defs>
              <clipPath id="bub39">
                <circle cx={bx} cy={by} r={br * bub} />
              </clipPath>
            </defs>
            <circle cx={bx} cy={by} r={br * bub} fill="#0e1630" />
            <g clipPath="url(#bub39)">
              {/* magnified 120×: 12 px per inch; the ground stays, the building sinks 6 in into it */}
              <rect x={bx - br} y={by} width={2 * br} height={br} fill="#5b4a37" />
              <rect x={bx - br - 10} y={by - 400 + sink} width={br - 10} height={400} fill={colors.glass} stroke={OUT} strokeWidth={4} />
              <line x1={bx - br} x2={bx + br} y1={by} y2={by} stroke={INK} strokeWidth={4} strokeDasharray="14 10" opacity={0.8} />
              <g opacity={ramp(sink, 20, 50)}>
                <line x1={bx + 10} x2={bx + 10} y1={by} y2={by + sink} stroke={colors.redBright} strokeWidth={5} />
                <line x1={bx - 4} x2={bx + 24} y1={by + sink} y2={by + sink} stroke={colors.redBright} strokeWidth={5} />
                <Tx x={bx + 36} y={by + 50} size={40} anchor="start" color="#ff8a7a">
                  6 IN
                </Tx>
              </g>
            </g>
            <circle cx={bx} cy={by} r={br * bub} fill="none" stroke={INK} strokeWidth={8} />
            <Tx x={bx} y={by - br - 26} size={26} opacity={0.85}>
              MAGNIFIED
            </Tx>
          </g>
        ) : null}
      </Svg>
      <TopTag from={nothing - 2} size={50} color={colors.ok}>
        6 IN ON 600 FT = NOTHING
      </TopTag>
    </Navy>
  );
};

// =====================================================================
// 40: pipes and sidewalk with flexible joints; green checks
// =====================================================================

const Shot40: React.FC = () => {
  const f = useCurrentFrame();
  const settle = Math.sin(ramp(f, 6, 60, 0, Math.PI)) * 14; // the building edge dips a little and the joints flex
  const g = 520; // street level
  const wx = 760; // building face
  return (
    <Navy>
      <Svg>
        {/* soil */}
        <rect x={0} y={g + 40} width={1920} height={400} fill="#3f3528" opacity={0.7} />
        {/* building (left) */}
        <g transform={`translate(0 ${settle})`}>
          <rect x={200} y={120} width={wx - 200} height={g + 80 - 120} fill={colors.glass} stroke={OUT} strokeWidth={4} />
          {Array.from({ length: 6 }, (_, i) => (
            <line key={i} x1={200} x2={wx} y1={170 + i * 70} y2={170 + i * 70} stroke={colors.glassDark} strokeWidth={3} />
          ))}
          <rect x={200} y={g + 40} width={wx - 200} height={60} fill={colors.concrete} stroke={OUT} strokeWidth={4} />
          {/* pipe stub leaving the building */}
          <rect x={wx - 40} y={g + 150} width={90} height={36} fill="#8c949c" stroke={OUT} strokeWidth={3} />
          {/* sidewalk slab next to the face */}
          <rect x={wx + 6} y={g} width={300} height={40} fill={colors.sidewalk} stroke={OUT} strokeWidth={4} />
        </g>
        {/* flexible pipe joint (bellows) */}
        {(() => {
          const x0 = wx + 50;
          const x1 = wx + 190;
          const y0 = g + 168 + settle;
          const y1 = g + 168;
          const n = 8;
          let d = "";
          for (let i = 0; i <= n; i++) {
            const t = i / n;
            const x = lerp(x0, x1, t);
            const y = lerp(y0, y1, t);
            d += `M ${x} ${y - 24} L ${x} ${y + 24} `;
          }
          return (
            <g>
              <path d={`M ${x0} ${y0 - 20} L ${x1} ${y1 - 20} L ${x1} ${y1 + 20} L ${x0} ${y0 + 20} Z`} fill="#5e6a76" stroke={OUT} strokeWidth={3} />
              <path d={d} stroke={colors.gold} strokeWidth={4} />
            </g>
          );
        })()}
        <rect x={wx + 190} y={g + 150} width={900} height={36} fill="#8c949c" stroke={OUT} strokeWidth={3} />
        {/* street sidewalk with a hinge joint */}
        <rect x={wx + 320} y={g} width={760} height={40} fill={colors.sidewalk} stroke={OUT} strokeWidth={4} />
        <path d={`M ${wx + 306} ${g + settle * 0.5} L ${wx + 320} ${g} L ${wx + 320} ${g + 40} L ${wx + 306} ${g + 40 + settle * 0.5} Z`} fill={colors.gold} stroke={OUT} strokeWidth={2} />
        <Tx x={wx + 120} y={g + 250} size={30} color={INK} opacity={ramp(f, at(40, "S49:pipes"), at(40, "S49:pipes") + 10)}>
          FLEXIBLE JOINT
        </Tx>
        <Tx x={wx + 314} y={g - 30} size={30} color={INK} opacity={ramp(f, at(40, "S49:sidewalks"), at(40, "S49:sidewalks") + 10)}>
          HINGED SLAB
        </Tx>
        <Check x={wx + 120} y={g + 330} p={ramp(f, at(40, "S49:pipes") + 4, at(40, "S49:pipes") + 18)} />
        <Check x={wx + 314} y={g - 110} p={ramp(f, at(40, "S49:sidewalks") + 4, at(40, "S49:sidewalks") + 18)} />
      </Svg>
      <TopTag from={at(40, "S49:built") - 2} size={52} color={colors.ok}>
        BUILT TO TAKE IT
      </TopTag>
    </Navy>
  );
};

// =====================================================================
// 41: EVERY BUILDING SETTLES ... A LITTLE
// =====================================================================

const Shot41: React.FC = () => {
  const f = useCurrentFrame();
  const beat = beatAt(41, 0);
  const p1 = ramp(f, 0, 12);
  const p2 = ramp(f, beat, beat + 12);
  const under = ramp(f, at(41, "S51:a") - 2, at(41, "S51:little") + 10);
  const sink = ramp(f, 10, 60);
  const hs = [170, 260, 120, 210];
  return (
    <Navy>
      <Svg>
        <line x1={560} x2={1360} y1={330} y2={330} stroke={INK} strokeWidth={3} strokeDasharray="14 10" opacity={0.6} />
        {hs.map((h, i) => (
          <rect key={i} x={600 + i * 190} y={330 - h + sink * (6 + i * 2)} width={130} height={h} fill={i === 1 ? colors.glass : "#7c8596"} stroke={OUT} strokeWidth={4} />
        ))}
        <rect x={540} y={330 + 1} width={840} height={60} fill="#3f3528" opacity={0.75} />
      </Svg>
      <div style={{ position: "absolute", left: 0, right: 0, top: 470, textAlign: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 104, color: INK, letterSpacing: 3, opacity: p1, translate: `0 ${(1 - p1) * 20}px` }}>EVERY BUILDING SETTLES</div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 620, display: "flex", justifyContent: "center", opacity: p2, translate: `0 ${(1 - p2) * 20}px` }}>
        <div style={{ position: "relative", fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 700, fontSize: 110, color: colors.gold }}>
          ...
          <span style={{ position: "relative" }}>
            a little
            <span style={{ position: "absolute", left: 0, bottom: 4, height: 9, width: `${(under * 100).toFixed(1)}%`, background: colors.redBright }} />
          </span>
        </div>
      </div>
    </Navy>
  );
};

// =====================================================================
// 42: construction photo, early 2008
// =====================================================================

const Shot42: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(42);
  return (
    <AbsoluteFill>
      <PhotoShot src="millennium/photos/construction-2008-jan.jpg" credit="Public domain, via Wikimedia Commons" w={570} h={760} x={700} y={445} d={d} zoom={[1, 1.06]} origin="40% 30%" />
      <ParchTag text="FEB 2008" x={1130} y={300} p={ramp(f, at(42, "S52:february") - 4, at(42, "S52:february") + 10)} size={56} />
      <div style={{ position: "absolute", left: 1130, top: 430 }}>
        <Tag from={at(42, "S52:frame")} size={44}>
          FRAME TOPPED OUT
        </Tag>
      </div>
    </AbsoluteFill>
  );
};

// =====================================================================
// 43: surveyors in the basement; then ALREADY 6 IN
// =====================================================================

const SURV_A: CameraSpec = { position: [64, 22, 84], target: [24, 5, 16], fov: 40 };
const SURV_B: CameraSpec = { position: [56, 16, 72], target: [22, 5, 14], fov: 40 };

/** Settlement gauge: 0..8 in, the 6-in lifetime line, a red needle dropping to `value`. */
const SettleGauge: React.FC<{ value: number; flash: number; x?: number; y?: number; h?: number; p?: number }> = ({ value, flash, x = 1580, y = 200, h = 400, p = 1 }) => {
  const max = 8;
  const k = h / max;
  return (
    <Svg opacity={p}>
      <rect x={x - 110} y={y - 70} width={340} height={h + 180} fill="rgba(0,0,0,0.78)" stroke="rgba(255,255,255,0.3)" strokeWidth={2} />
      <Tx x={x + 55} y={y - 28} size={24} color={colors.gold}>
        SETTLEMENT
      </Tx>
      <rect x={x - 20} y={y} width={40} height={h} fill="#1b2235" stroke={INK} strokeWidth={3} />
      <rect x={x - 20} y={y} width={40} height={cl(value / max) * h} fill={colors.redBright} />
      {Array.from({ length: max + 1 }, (_, i) => (
        <g key={i}>
          <line x1={x + 20} x2={x + 38} y1={y + i * k} y2={y + i * k} stroke={INK} strokeWidth={2} />
          {i % 2 === 0 ? (
            <Tx x={x + 48} y={y + i * k + 9} size={24} anchor="start">
              {i}
            </Tx>
          ) : null}
        </g>
      ))}
      <g opacity={0.45 + 0.55 * flash}>
        <line x1={x - 60} x2={x + 200} y1={y + 6 * k} y2={y + 6 * k} stroke={colors.gold} strokeWidth={5} strokeDasharray="12 8" />
        <Tx x={x + 78} y={y + 6 * k - 12} size={22} color={colors.gold} anchor="start">
          LIFETIME
        </Tx>
      </g>
      <path d={`M ${x - 26} ${y + cl(value / max) * h} l -22 -14 l 0 28 Z`} fill={colors.gold} />
      <Tx x={x + 55} y={y + h + 80} size={52} color={value >= 5.95 ? "#ff8a7a" : colors.gold}>
        {`${value.toFixed(1)} IN`}
      </Tx>
    </Svg>
  );
};

const Shot43: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(43);
  const beat = beatAt(43, 0);
  const cam = camMix(SURV_A, SURV_B, ramp(f, 0, d));
  const laser = ramp(f, at(43, "S53:measured") - 4, at(43, "S53:measured") + 20, 0, 42);
  const gp = ramp(f, beat - 4, beat + 10);
  const v = ramp(f, beat + 6, at(43, "S54:six") + 4, 0, 6);
  const fl = f > at(43, "S54:six") ? 0.5 + 0.5 * Math.cos((f - at(43, "S54:six")) * 0.6) : 0;
  return (
    <AbsoluteFill>
      <MillenniumScene mood="underground" streets={false} camera={cam}>
        <Basement count={0} />
        <SurveyLevel position={[24, 0, 26]} heading={0.15} laser={laser} />
        <Worker position={[19, 0, 29]} heading={0.7} />
        <Worker position={[62, 0, 20]} heading={-2.2} vest="#e8d23a" />
        {/* the staff at the far end of the beam */}
        <mesh position={[66.5, 4, 19]}>
          <boxGeometry args={[0.5, 8, 0.5]} />
          <meshBasicMaterial color="#f4f1e8" />
        </mesh>
      </MillenniumScene>
      <TopTag from={2} size={50}>
        SURVEY
      </TopTag>
      {gp > 0 ? <SettleGauge value={v} flash={fl} p={gp} /> : null}
      {f >= beat ? (
        <div style={{ position: "absolute", left: 80, top: 200 }}>
          <Tag from={at(43, "S54:six")} size={52} color="#ff8a7a">
            ALREADY 6 IN
          </Tag>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

// =====================================================================
// 44: the lifetime budget, spent before move-in
// =====================================================================

const Shot44: React.FC = () => {
  const f = useCurrentFrame();
  const fill = ramp(f, 2, at(44, "S55:budget") + 6);
  const tl = ramp(f, at(44, "S55:spent") - 4, at(44, "S55:spent") + 12);
  const mv = ramp(f, at(44, "S55:moved") - 2, at(44, "S55:moved") + 10);
  return (
    <Navy>
      <BudgetBar fill={fill} timeline={tl} y={400} />
      <Svg>
        <circle cx={960 - 650 + 0.86 * 1300} cy={400 + 230} r={26 + 10 * Math.sin(f * 0.4)} fill="none" stroke={colors.ok} strokeWidth={4} opacity={mv} />
      </Svg>
      <TopTag from={at(44, "S55:spent")} size={46} top={80}>
        WHOLE BUDGET · BEFORE MOVE-IN
      </TopTag>
    </Navy>
  );
};

// =====================================================================
// 45: AHEAD OF SCHEDULE; the party horn droops
// =====================================================================

const Shot45: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(45);
  const blow = ramp(f, at(45, "S56:early"), at(45, "S56:early") + 10);
  const droop = ramp(f, at(45, "S56:news") + 4, d - 4);
  const p = ramp(f, 0, 12);
  // blower: a paper tube that unrolls straight, then sags
  const pts: [number, number][] = [];
  const len = 300 * blow;
  const n = 24;
  for (let i = 0; i <= n; i++) {
    const s = (i / n) * len;
    const sag = droop * (s / 300) ** 2 * 140;
    pts.push([s, sag]);
  }
  const path = pts.map(([x, y], i) => `${i ? "L" : "M"} ${x} ${y}`).join(" ");
  const curl = (1 - blow) * 1;
  return (
    <Navy>
      <Svg>
        <g transform={`translate(720 330) scale(1.3) rotate(${-8 + 14 * droop})`} opacity={p}>
          {/* horn cone */}
          <path d="M -260 -10 L -40 -48 L -40 48 L -260 10 Z" fill={colors.gold} stroke={OUT} strokeWidth={5} />
          {[-200, -140, -80].map((x) => (
            <line key={x} x1={x} x2={x} y1={-((x + 260) / 220) * 38 - 10} y2={((x + 260) / 220) * 38 + 10} stroke={colors.redBright} strokeWidth={8} />
          ))}
          <g transform="translate(-40 0)">
            {blow > 0.02 ? <path d={path} fill="none" stroke="#5fb0e8" strokeWidth={30} strokeLinecap="round" /> : null}
            {curl > 0.1 ? <circle cx={14} cy={0} r={20} fill="none" stroke="#5fb0e8" strokeWidth={10} /> : null}
          </g>
          {blow > 0.5 && droop < 0.3
            ? [0, 1, 2, 3, 4].map((i) => (
                <rect key={i} x={260 + i * 40} y={-90 + ((i * 37) % 60) + (f - at(45, "S56:early")) * 2} width={14} height={8} fill={[colors.redBright, colors.gold, colors.ok, "#5fb0e8", "#fff"][i]} opacity={1 - droop * 3} />
              ))
            : null}
        </g>
      </Svg>
      <div style={{ position: "absolute", left: 0, right: 0, top: 640, textAlign: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 110, color: INK, letterSpacing: 3, opacity: ramp(f, at(45, "S56:finishing") - 4, at(45, "S56:finishing") + 8) }}>AHEAD OF SCHEDULE</div>
    </Navy>
  );
};

// =====================================================================
// 46–47: settlement chart to 2010; ~1 in per year
// =====================================================================

const CH = { x: 960, y: 450, w: 1500, h: 680, x0: 2006, x1: 2014 };
const chPx = (yr: number) => {
  const L = CH.x - CH.w / 2 + 130;
  const R = CH.x + CH.w / 2 - 50;
  return L + ((yr - CH.x0) / (CH.x1 - CH.x0)) * (R - L);
};
const chPy = (v: number) => {
  const T = CH.y - CH.h / 2 + 90;
  const B = CH.y + CH.h / 2 - 100;
  return T + (v / 22) * (B - T);
};

const Shot46: React.FC = () => {
  const f = useCurrentFrame();
  const beat = beatAt(46, 0);
  const nine = at(46, "S57:nine");
  const ten = at(46, "S58:ten");
  const until = f < beat ? interpolate(f, [4, nine], [2006.6, 2009.6], C) : interpolate(f, [beat, ten], [2009.6, 2010.5], C);
  return (
    <Navy>
      <SettlementChart
        {...CH}
        until={until}
        p={ramp(f, 0, 10)}
        tags={[
          { year: 2009.6, text: "AUG 2009 · 9 IN", sub: "TOWER COMPLETE", p: ramp(f, nine - 2, nine + 14), dx: -80, dy: 130 },
          { year: 2010.5, text: "2010 · ~10 IN", p: ramp(f, ten - 4, ten + 12), dx: 80, dy: -40 },
        ]}
      />
    </Navy>
  );
};

const Shot47: React.FC = () => {
  const f = useCurrentFrame();
  const inch = at(47, "S59:inch");
  const sl = ramp(f, 6, inch + 6);
  const until = interpolate(f, [0, shotLen(47)], [2010.5, 2011.2], C);
  // slope guide: 1 in per year, laid along the line from mid-2009 and carried on, dashed
  const y0 = 2009.6;
  const v0 = 8.5;
  const y1 = lerp(y0, 2013.2, sl);
  const v1 = v0 + (y1 - y0) * 1;
  return (
    <Navy>
      <SettlementChart
        {...CH}
        until={until}
        tags={[
          { year: 2009.6, text: "AUG 2009 · 9 IN", sub: "TOWER COMPLETE", p: 1 - ramp(f, 0, 10), dx: -80, dy: 130 },
          { year: 2010.5, text: "2010 · ~10 IN", p: 1 - ramp(f, 0, 10), dx: 80, dy: -40 },
        ]}
      />
      <Svg>
        <line x1={chPx(y0)} y1={chPy(v0)} x2={chPx(y1)} y2={chPy(v1)} stroke={colors.gold} strokeWidth={6} strokeDasharray="18 12" />
        <BoxTag x={chPx(2012.4)} y={chPy(15.5)} text="~1 IN PER YEAR" size={40} color={colors.gold} border={colors.gold} p={ramp(f, inch - 4, inch + 10)} />
      </Svg>
    </Navy>
  );
};

// =====================================================================
// 48: NOT A SECRET
// =====================================================================

const Shot48: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 10);
  const sec = ramp(f, at(48, "S60:secret") - 4, at(48, "S60:secret") + 8);
  const sub = ramp(f, at(48, "S60:people") - 4, at(48, "S60:people") + 8);
  return (
    <Navy>
      {/* an open folder of survey sheets */}
      <Svg>
        <g transform="translate(960 300)" opacity={p}>
          <path d="M -300 -120 h 200 l 30 30 h 370 v 250 h -600 Z" fill="#c9a35a" stroke={OUT} strokeWidth={5} />
          {[0, 1, 2].map((i) => (
            <g key={i} transform={`translate(${-230 + i * 150} ${-80 - ramp(f, 4 + i * 4, 20 + i * 4) * 40}) rotate(${-6 + i * 6})`}>
              <rect x={0} y={0} width={180} height={220} fill="#f7f5ef" stroke={OUT} strokeWidth={3} />
              <polyline points="20,40 60,80 100,110 140,130 165,140" fill="none" stroke={colors.redBright} strokeWidth={5} />
              {[160, 180, 200].map((y) => (
                <line key={y} x1={20} x2={160} y1={y} y2={y} stroke="#cfc8b4" strokeWidth={6} />
              ))}
            </g>
          ))}
          <path d="M -300 10 h 600 l -30 120 h -540 Z" fill="#dcb86c" stroke={OUT} strokeWidth={5} />
        </g>
      </Svg>
      <div style={{ position: "absolute", left: 0, right: 0, top: 560, textAlign: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 120, color: INK, letterSpacing: 4, opacity: sec, scale: String(0.94 + 0.06 * sec) }}>NOT A SECRET</div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 720, textAlign: "center", ...mono, fontSize: 34, color: colors.gold, letterSpacing: 5, opacity: sub }}>TO THE PEOPLE BUILDING IT</div>
    </Navy>
  );
};

// =====================================================================
// 49: basement walls, crack gauges pop on to 103
// =====================================================================

const BASE_A: CameraSpec = { position: [78, 26, 96], target: [22, 5, 14], fov: 40 };
const BASE_B: CameraSpec = { position: [44, 12, 58], target: [14, 5, 6], fov: 40 };

const Shot49: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(49);
  const cam = camMix(BASE_A, BASE_B, ramp(f, 0, d));
  const g0 = at(49, "S61:engineers");
  const n = ramp(f, g0, at(49, "S61:walls") + 6, 0, 103, (t) => t);
  const res = ramp(f, at(49, "S61:first") - 4, at(49, "S61:first") + 8) * (1 - ramp(f, g0 - 6, g0 + 4));
  return (
    <AbsoluteFill>
      <MillenniumScene mood="underground" streets={false} camera={cam}>
        <Basement count={n} />
      </MillenniumScene>
      <ParchTag text="APRIL 2009" x={80} y={80} p={ramp(f, at(49, "S61:april") - 4, at(49, "S61:april") + 10) * (1 - ramp(f, at(49, "S61:crack") - 6, at(49, "S61:crack") + 4))} size={44} />
      {/* move-in: the tower's windows light up, one apartment after another */}
      <Svg opacity={ramp(f, 14, 26) * (1 - ramp(f, g0 - 6, g0 + 4))}>
        <rect x={1380} y={230} width={360} height={540} fill="rgba(0,0,0,0.72)" stroke="rgba(255,255,255,0.3)" strokeWidth={2} />
        <rect x={1480} y={290} width={160} height={400} fill={colors.glassDark} stroke={OUT} strokeWidth={4} />
        {Array.from({ length: 48 }, (_, i) => {
          const c = i % 4;
          const r = Math.floor(i / 4);
          const on = f > at(49, "S61:first") + ((i * 29) % 48) * 0.9;
          return <rect key={i} x={1492 + c * 37} y={302 + r * 32} width={26} height={20} fill={on ? colors.glassLit : "#2b3a4c"} />;
        })}
        <Tx x={1560} y={740} size={26} color={colors.ok}>
          MOVE-IN
        </Tx>
      </Svg>
      <div style={{ position: "absolute", left: 80, top: 190, opacity: res }}>
        <Tag from={0} size={34} color={colors.ok}>
          FIRST RESIDENTS MOVE IN
        </Tag>
      </div>
      <div style={{ position: "absolute", right: 80, top: 80, background: "rgba(0,0,0,0.78)", border: "2px solid rgba(255,255,255,0.3)", padding: "12px 26px", textAlign: "right", opacity: ramp(f, g0 - 4, g0 + 6) }}>
        <div style={{ ...mono, fontSize: 64, color: colors.gold, letterSpacing: 3 }}>{Math.ceil(n)}</div>
        <div style={{ ...mono, fontSize: 26, color: colors.white, letterSpacing: 4 }}>CRACK GAUGES</div>
      </div>
      <TopTag from={at(49, "S61:crack") - 4} size={44} top={80}>
        APRIL 2009 · 103 CRACK GAUGES
      </TopTag>
    </AbsoluteFill>
  );
};

// =====================================================================
// 50: the envelope to the city, 2009
// =====================================================================

const Shot50: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(50);
  const p = ramp(f, 0, 24, 0.3, 1);
  const drift = interpolate(f, [26, d], [0, 30], C);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 40%, #6b4a2e 0%, #3a2618 70%, #1d130c 100%)" }}>
      <AbsoluteFill style={{ backgroundImage: "repeating-linear-gradient(92deg, rgba(0,0,0,0.08) 0 3px, transparent 3px 46px)", opacity: 0.8 }} />
      <Envelope p={p} x={960 + drift} y={470} year="2009" />
      <TopTag from={at(50, "S62:wrote") - 2} size={48} top={70}>
        2009 · LETTER TO THE CITY
      </TopTag>
    </AbsoluteFill>
  );
};

// =====================================================================
// 51: the finished tower (2019 photo); SOLD stickers; A LANDMARK
// =====================================================================

const STICKERS: [number, number, number][] = [
  [-120, -170, -8],
  [60, -110, 6],
  [-60, -10, -4],
  [120, 40, 9],
  [-150, 120, 5],
  [40, 170, -7],
  [150, 250, 4],
  [-70, 270, -10],
];

const Shot51: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(51);
  const sold = at(51, "S63:sold");
  const px = 760;
  const py = 445;
  return (
    <AbsoluteFill>
      <PhotoShot src="millennium/photos/tower-2019.jpg" credit="Michaelgimbel, CC BY-SA 4.0, via Wikimedia Commons" w={520} h={782} x={px} y={py} d={d} zoom={[1, 1.06]}>
        {STICKERS.map(([dx, dy, r], i) => {
          const t = sold - 10 + i * 3;
          const p = ramp(f, t, t + 5);
          if (f < t) return null;
          return (
            <div key={i} style={{ position: "absolute", left: px + dx, top: py + dy, translate: "-50% -50%", rotate: `${r}deg`, scale: String(1.5 - 0.5 * p), opacity: p, background: colors.redBright, color: "#fff", border: "3px solid #fff", borderRadius: 8, ...mono, fontSize: 30, letterSpacing: 3, padding: "4px 14px", boxShadow: "3px 4px 0 rgba(0,0,0,0.4)" }}>
              SOLD
            </div>
          );
        })}
      </PhotoShot>
      <div style={{ position: "absolute", left: 1150, top: 300 }}>
        <Tag from={sold - 2} size={60} color="#ff8a7a">
          SOLD
        </Tag>
      </div>
      <div style={{ position: "absolute", left: 1150, top: 430 }}>
        <Tag from={at(51, "S64:landmark") - 2} size={48} color={colors.gold}>
          A LANDMARK
        </Tag>
      </div>
    </AbsoluteFill>
  );
};

// =====================================================================
// 52: 2009 → 2016 slides past; a curtain closes over the chart
// =====================================================================

const Shot52: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(52);
  const year = interpolate(f, [4, d - 8], [2009, 2016], { ...C, easing: (t) => t * t * (3 - 2 * t) });
  const cur = ramp(f, 6, 40);
  const cw = 760;
  const cx = 960;
  const cy = 640;
  const ch = 330;
  const drape = (side: -1 | 1) => {
    const w = (cw / 2) * cur + 20;
    const x0 = side < 0 ? cx - cw / 2 - 20 : cx + cw / 2 + 20 - w;
    return (
      <g>
        <rect x={x0} y={cy - ch / 2 - 10} width={w} height={ch + 20} fill="#7a1f1a" stroke={OUT} strokeWidth={4} />
        {Array.from({ length: 6 }, (_, i) => (
          <line key={i} x1={x0 + ((i + 0.5) * w) / 6} x2={x0 + ((i + 0.5) * w) / 6} y1={cy - ch / 2 - 10} y2={cy + ch / 2 + 10} stroke="#4f1210" strokeWidth={6} />
        ))}
      </g>
    );
  };
  const pts = [2006.6, 2007, 2007.5, 2008.1, 2008.8, 2009.6, 2010.5, 2012, 2014, 2016.4];
  const vals = [0, 1.5, 3.5, 5.5, 7.5, 8.5, 9.2, 10.5, 12.3, 14.5];
  const line = pts.map((yr, i) => `${i ? "L" : "M"} ${cx - cw / 2 + 40 + ((yr - 2006.6) / 9.8) * (cw - 80)} ${cy - ch / 2 + 40 + (vals[i] / 15) * (ch - 80)}`).join(" ");
  return (
    <Navy>
      <YearStrip from={2008} to={2017} year={year} y={300} mark={{ 2009: "MOVE-IN", 2016: "NEWS" }} />
      <Svg>
        <rect x={cx - cw / 2} y={cy - ch / 2} width={cw} height={ch} fill="rgba(5,9,22,0.85)" stroke="rgba(233,241,251,0.3)" strokeWidth={3} />
        <path d={line} fill="none" stroke={colors.redBright} strokeWidth={7} strokeLinejoin="round" />
        <Tx x={cx - cw / 2 + 30} y={cy - ch / 2 + 32} size={22} anchor="start" color={colors.gold}>
          SETTLEMENT
        </Tx>
        {drape(-1)}
        {drape(1)}
        <rect x={cx - cw / 2 - 40} y={cy - ch / 2 - 30} width={cw + 80} height={26} fill="#5a3a1e" stroke={OUT} strokeWidth={3} />
      </Svg>
      <TopTag from={at(52, "S65:seven") - 4} size={50} top={90}>
        7 YEARS OF QUIET
      </TopTag>
    </Navy>
  );
};

// =====================================================================
// 53: like and subscribe (mid-video)
// =====================================================================

const Shot53: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + shotByNumber(53).from - REMIND_FROM;
  return <MtLikeSubscribe g={g} />;
};

export const CHB: Record<number, React.FC> = {
  28: Shot28,
  29: Shot29,
  30: Shot30,
  31: Shot31,
  32: Shot32,
  33: Shot33,
  34: Shot34,
  35: Shot35,
  36: Shot36,
  37: Shot37,
  38: Shot38,
  39: Shot39,
  40: Shot40,
  41: Shot41,
  42: Shot42,
  43: Shot43,
  44: Shot44,
  45: Shot45,
  46: Shot46,
  47: Shot47,
  48: Shot48,
  49: Shot49,
  50: Shot50,
  51: Shot51,
  52: Shot52,
  53: Shot53,
};
