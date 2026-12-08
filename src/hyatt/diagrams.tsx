import React from "react";
import { useCurrentFrame } from "remotion";
import { clamp, lerp } from "../grid/ui";
import { colors, fonts } from "./theme";

const L = colors.line;
const mono = fonts.mono;

/* ------------------------------------------------------------------ */
/* Arrows and labels                                                   */
/* ------------------------------------------------------------------ */

/** Vertical load arrow from (x, y) of length len (down if len > 0). */
export const LoadArrow: React.FC<{ x: number; y: number; len: number; color?: string; width?: number; opacity?: number; label?: string; labelSide?: 1 | -1 }> = ({
  x,
  y,
  len,
  color = colors.load,
  width = 14,
  opacity = 1,
  label,
  labelSide = 1,
}) => {
  if (opacity <= 0 || Math.abs(len) < 2) return null;
  const dir = Math.sign(len);
  const head = Math.min(34, Math.abs(len) * 0.5) * dir;
  const tip = y + len;
  return (
    <g opacity={opacity}>
      <line x1={x} y1={y} x2={x} y2={tip - head} stroke={color} strokeWidth={width} strokeLinecap="round" />
      <polygon points={`${x - width * 1.5},${tip - head} ${x + width * 1.5},${tip - head} ${x},${tip}`} fill={color} />
      {label ? (
        <text x={x + labelSide * (width * 2 + 30)} y={y + len / 2 + 14} fill={color} fontFamily={mono} fontWeight={600} fontSize={40} textAnchor={labelSide > 0 ? "start" : "end"}>
          {label}
        </text>
      ) : null}
    </g>
  );
};

/** Line that draws itself on (0..1). */
const DrawLine: React.FC<{ x1: number; y1: number; x2: number; y2: number; p: number; color?: string; width?: number; dash?: string }> = ({ x1, y1, x2, y2, p, color = L, width = 4, dash }) =>
  p > 0 ? <line x1={x1} y1={y1} x2={lerp(x1, x2, clamp(p))} y2={lerp(y1, y2, clamp(p))} stroke={color} strokeWidth={width} strokeDasharray={dash} /> : null;

/** Hex nut with a washer, seen from the side, centered on (x, y) (y = top of washer). */
const Nut: React.FC<{ x: number; y: number; s?: number; color?: string; glow?: number }> = ({ x, y, s = 1, color = L, glow = 0 }) => (
  <g>
    {glow > 0 ? <ellipse cx={x} cy={y + 18 * s} rx={60 * s} ry={40 * s} fill={colors.overload} opacity={0.35 * glow} /> : null}
    <rect x={x - 34 * s} y={y} width={68 * s} height={9 * s} fill={colors.blueDeep} stroke={color} strokeWidth={3} />
    <rect x={x - 24 * s} y={y + 9 * s} width={48 * s} height={26 * s} fill={colors.blueDeep} stroke={color} strokeWidth={3} />
    <line x1={x - 8 * s} y1={y + 9 * s} x2={x - 8 * s} y2={y + 35 * s} stroke={color} strokeWidth={2} />
    <line x1={x + 8 * s} y1={y + 9 * s} x2={x + 8 * s} y2={y + 35 * s} stroke={color} strokeWidth={2} />
  </g>
);

/* ------------------------------------------------------------------ */
/* Rod diagram: roof, 4th-floor beam, 2nd-floor beam                   */
/* ------------------------------------------------------------------ */

export const ROOF_Y = 205;
export const B4_Y = 430;
export const B2_Y = 760;
const BEAM_H = 64;
const BEAM_W = 300;
const DECK_W = 700;
const CX = 960;
/** Rod x positions. */
export const ROD_X = CX;
export const ROD1_X = CX - 40;
export const ROD2_X = CX + 40;

export type RodDiagramProps = {
  /** 0..1 draw of roof and the two beams. */
  frame?: number;
  /** "original" = one continuous rod; "asbuilt" = two rods offset at the 4th-floor beam. */
  mode?: "original" | "asbuilt";
  /** 0..1 draw of the (first) rod from the roof down. */
  rod?: number;
  /** 0..1 draw of the second rod (as built). */
  rod2?: number;
  /** 0..1 nuts appear. */
  nuts?: number;
  /** Load arrows at the nuts (0..1 visibility). */
  load4?: number;
  load2?: number;
  /** 0..1 the arrow at the 4th-floor nut grows to 2× and turns red. */
  double?: number;
  /** 0..1 loads travel up the rod(s) to the roof. */
  up?: number;
  /** 0..1 a question mark / glow at the 4th-floor nut. */
  focus4?: number;
  /** 0..1 the 4th-floor beam drops a step at the connection (failure). */
  fail?: number;
  /** 0..1 the decks drop to the floor line (diagram of the collapse), then fade. */
  fall?: number;
  /** 0..1 a "sketch" look on the 4th-floor connection (pencil, no numbers). */
  sketch?: number;
  /** Labels on the beams. */
  labels?: number;
  /** Rod color glow (load path), 0..1. */
  rodGlow?: number;
  title?: string;
  titleOpacity?: number;
  /** Red outline around the whole drawing (NOT THE SAME). */
  redOutline?: number;
};

const Beam: React.FC<{ y: number; p: number; label?: string; labelOp?: number; dy?: number; tilt?: number }> = ({ y, p, label, labelOp = 0, dy = 0, tilt = 0 }) => {
  if (p <= 0) return null;
  return (
    <g opacity={clamp(p * 1.5)} transform={`translate(0 ${dy}) rotate(${tilt} ${CX - DECK_W / 2} ${y})`}>
      {/* deck slab */}
      <rect x={CX - DECK_W / 2} y={y - 28} width={DECK_W * clamp(p)} height={28} fill="rgba(233,241,251,0.12)" stroke={L} strokeWidth={3} />
      {/* box beam: two channels welded toe to toe */}
      <rect x={CX - BEAM_W / 2} y={y} width={BEAM_W} height={BEAM_H} fill={colors.blueDeep} stroke={L} strokeWidth={4} />
      <line x1={CX - BEAM_W / 2} y1={y + BEAM_H / 2} x2={CX + BEAM_W / 2} y2={y + BEAM_H / 2} stroke={L} strokeWidth={1.5} strokeDasharray="10 8" opacity={0.6} />
      {/* railing posts */}
      {[-1, 1].map((e) => (
        <g key={e}>
          <line x1={CX + (e * DECK_W) / 2 - e * 10} y1={y - 28} x2={CX + (e * DECK_W) / 2 - e * 10} y2={y - 110} stroke={L} strokeWidth={3} opacity={0.7} />
          <line x1={CX + (e * DECK_W) / 2 - e * 10} y1={y - 110} x2={CX + (e * DECK_W) / 2 - e * 120} y2={y - 110} stroke={L} strokeWidth={3} opacity={0.7} />
        </g>
      ))}
      {label ? (
        <text x={CX - DECK_W / 2 - 30} y={y + 20} fill={L} fontFamily={mono} fontSize={34} fontWeight={600} textAnchor="end" opacity={labelOp}>
          {label}
        </text>
      ) : null}
    </g>
  );
};

export const RodDiagram: React.FC<RodDiagramProps> = ({
  frame = 1,
  mode = "original",
  rod = 1,
  rod2 = 1,
  nuts = 1,
  load4 = 0,
  load2 = 0,
  double = 0,
  up = 0,
  focus4 = 0,
  fail = 0,
  fall = 0,
  sketch = 0,
  labels = 1,
  rodGlow = 0,
  title,
  titleOpacity = 1,
  redOutline = 0,
}) => {
  const f = useCurrentFrame();
  const asb = mode === "asbuilt";
  // collapse diagram: 4th drops onto 2nd, then both to the floor line
  const FLOOR = 1010;
  const drop4 = fall > 0 ? lerp(0, B2_Y - B4_Y - 40, clamp(fall / 0.45)) + lerp(0, FLOOR - B2_Y - 70, clamp((fall - 0.5) / 0.4)) : 0;
  const drop2 = fall > 0 ? lerp(0, FLOOR - B2_Y - 70, clamp((fall - 0.5) / 0.4)) : 0;
  const failDrop = fail * 34;
  const fadeAll = fall > 0 ? 1 - clamp((fall - 0.92) / 0.08) : 1;
  const rodC = rodGlow > 0 ? `rgba(242,194,48,${0.5 + 0.5 * rodGlow})` : L;
  const nutTop4 = B4_Y + BEAM_H;
  const nutTop2 = B2_Y + BEAM_H;
  const loadLen = 110;
  const len4 = loadLen * (1 + double);
  const c4 = double > 0.5 ? colors.overload : colors.load;
  const upT = clamp(up);
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0, opacity: fadeAll }}>
      {/* roof */}
      {frame > 0 ? (
        <g opacity={clamp(frame * 2)}>
          <line x1={CX - 520} y1={ROOF_Y} x2={CX - 520 + 1040 * clamp(frame * 1.4)} y2={ROOF_Y} stroke={L} strokeWidth={5} />
          {Array.from({ length: 26 }, (_, i) => (
            <line key={i} x1={CX - 510 + i * 40} y1={ROOF_Y} x2={CX - 490 + i * 40} y2={ROOF_Y - 26} stroke={L} strokeWidth={2} opacity={clamp(frame * 1.4 - i / 26)} />
          ))}
          <text x={CX - 530} y={ROOF_Y - 40} fill={L} fontFamily={mono} fontSize={30} opacity={labels}>
            ROOF
          </text>
        </g>
      ) : null}
      {/* rods (behind the beams) */}
      {!asb ? (
        <DrawLine x1={ROD_X} y1={ROOF_Y} x2={ROD_X} y2={nutTop2 + 60 + drop2} p={rod} color={rodC} width={10} />
      ) : (
        <>
          <DrawLine x1={ROD1_X} y1={ROOF_Y} x2={ROD1_X} y2={nutTop4 + 60 + (fail > 0 ? 0 : 0)} p={rod} color={rodC} width={10} />
          <DrawLine x1={ROD2_X} y1={B4_Y - 30 + failDrop + drop4} x2={ROD2_X} y2={nutTop2 + 60 + drop2} p={rod2} color={rodC} width={10} />
        </>
      )}
      {/* load travelling up the rod(s) */}
      {upT > 0 && upT < 1 ? (
        <g>
          {(asb ? [ROD1_X] : [ROD_X]).map((x) => (
            <circle key={x} cx={x} cy={lerp(nutTop2, ROOF_Y, upT)} r={18} fill={colors.load} opacity={Math.sin(upT * Math.PI)} />
          ))}
        </g>
      ) : null}
      {upT >= 1 ? <circle cx={asb ? ROD1_X : ROD_X} cy={ROOF_Y} r={22 + Math.sin(f / 6) * 3} fill={colors.load} opacity={0.85} /> : null}
      {/* beams */}
      <Beam y={B4_Y} p={frame} label="4TH FLOOR" labelOp={labels} dy={failDrop + drop4} tilt={fail * 1.5} />
      <Beam y={B2_Y} p={frame} label="2ND FLOOR" labelOp={labels} dy={drop2} />
      {/* nuts */}
      {nuts > 0 ? (
        <g opacity={clamp(nuts * 2)}>
          {!asb ? (
            <>
              <Nut x={ROD_X} y={nutTop4 + failDrop + drop4} glow={focus4} />
              <Nut x={ROD_X} y={nutTop2 + drop2} />
            </>
          ) : (
            <>
              <Nut x={ROD1_X} y={nutTop4 + failDrop * (1 - fail) + drop4} glow={Math.max(focus4, double)} />
              {/* rod 2 hangs from a nut on top of the 4th-floor beam */}
              <g transform={`translate(0 ${failDrop + drop4}) scale(1 -1) translate(0 ${-2 * (B4_Y - 2)})`}>
                <Nut x={ROD2_X} y={B4_Y - 2 - 35} s={0.9} />
              </g>
              <Nut x={ROD2_X} y={nutTop2 + drop2} />
            </>
          )}
        </g>
      ) : null}
      {/* sketch marker on the 4th-floor connection */}
      {sketch > 0 ? (
        <g opacity={sketch}>
          <ellipse cx={asb ? ROD1_X : ROD_X} cy={nutTop4 + 10} rx={120} ry={70} fill="none" stroke="#f6e7a8" strokeWidth={4} strokeDasharray="14 10" />
          <text x={(asb ? ROD1_X : ROD_X) + 140} y={nutTop4 + 26} fill="#f6e7a8" fontFamily={fonts.serif} fontStyle="italic" fontSize={44}>
            ?? (detail by others)
          </text>
        </g>
      ) : null}
      {/* load arrows */}
      <LoadArrow x={(asb ? ROD1_X : ROD_X) - 180} y={nutTop4 - BEAM_H - 140 + failDrop} len={len4} color={c4} opacity={load4} label={double > 0.5 ? "2×" : "1×"} labelSide={-1} />
      <LoadArrow x={(asb ? ROD2_X : ROD_X) - 180} y={nutTop2 - BEAM_H - 140} len={loadLen} opacity={load2} label="1×" labelSide={-1} />
      {focus4 > 0 && fail === 0 ? (
        <text x={(asb ? ROD1_X : ROD_X) + 90} y={nutTop4 + 50} fill={colors.overload} fontFamily={fonts.serif} fontWeight={700} fontSize={96} opacity={focus4 * (0.75 + 0.25 * Math.sin(f / 8))}>
          ?
        </text>
      ) : null}
      {/* title block */}
      {title ? (
        <g opacity={titleOpacity}>
          <rect x={1400} y={190} width={440} height={110} fill={colors.blueDeep} stroke={L} strokeWidth={3} />
          <line x1={1400} y1={230} x2={1840} y2={230} stroke={L} strokeWidth={2} />
          <text x={1416} y={220} fill={L} fontFamily={mono} fontSize={22} opacity={0.7}>
            HANGER ROD DETAIL · NOT TO SCALE
          </text>
          <text x={1416} y={280} fill={L} fontFamily={mono} fontWeight={600} fontSize={44}>
            {title}
          </text>
        </g>
      ) : null}
      {redOutline > 0 ? <rect x={300} y={70} width={1320} height={930} fill="none" stroke={colors.overload} strokeWidth={8} opacity={redOutline} rx={6} /> : null}
    </svg>
  );
};

/* ------------------------------------------------------------------ */
/* Box beam cutaway: two channels, rod through the seam, nut pulls out  */
/* ------------------------------------------------------------------ */

export const BoxBeam: React.FC<{
  /** 0..1 channels slide together. */
  join?: number;
  /** 0..1 weld line draws. */
  weld?: number;
  /** 0..1 rod drops in. */
  rod?: number;
  /** 0..1 washer and nut appear. */
  nut?: number;
  /** 0..1 doubled load arrow. */
  load?: number;
  /** 0..1 flanges bend and tear, nut pulls through. */
  tear?: number;
  labels?: number;
}> = ({ join = 1, weld = 1, rod = 1, nut = 1, load = 0, tear = 0, labels = 1 }) => {
  const cx = 960;
  const cy = 560;
  const W = 440; // beam depth (vertical, as seen end-on)
  const H = 300; // beam width
  const gap = lerp(260, 0, clamp(join));
  const bend = clamp(tear / 0.6) * 40;
  const pull = clamp((tear - 0.55) / 0.45);
  const t = 18; // steel thickness
  const ch = (side: 1 | -1) => {
    const x0 = cx + side * (gap / 2);
    const outer = x0 + side * (H / 2);
    const top = cy - W / 2;
    const bot = cy + W / 2;
    // channel: web (outer) + two flanges toward the seam; bottom flange bends down near the seam when tearing
    return (
      <g>
        <path
          d={`M${x0},${top} L${outer},${top} L${outer},${bot} L${x0},${bot + bend * 0} L${x0},${bot - t} L${outer - side * t},${bot - t} L${outer - side * t},${top + t} L${x0},${top + t} Z`}
          fill={colors.steel}
          stroke={colors.ink}
          strokeWidth={4}
        />
        {/* bottom flange near the seam bends down under the nut */}
        <path d={`M${x0},${bot - t} Q${x0 + side * 40},${bot - t} ${x0 + side * 70},${bot - t} L${x0 + side * 70},${bot} L${x0},${bot + bend}`} fill={colors.steelDark} stroke={colors.ink} strokeWidth={3} opacity={tear > 0 ? 1 : 0} />
      </g>
    );
  };
  const nutY = cy + W / 2 + bend + pull * 140;
  const rodTop = lerp(cy - W / 2 - 420, cy - W / 2 - 220, clamp(rod));
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
      {ch(-1)}
      {ch(1)}
      {weld > 0 && gap < 4 ? (
        <>
          <line x1={cx} y1={cy - W / 2} x2={cx} y2={lerp(cy - W / 2, cy - W / 2 + t + 2, clamp(weld))} stroke="#f2c230" strokeWidth={10} />
          <line x1={cx} y1={cy + W / 2 - t} x2={cx} y2={lerp(cy + W / 2 - t, cy + W / 2, clamp(weld))} stroke="#f2c230" strokeWidth={10} />
          <circle cx={cx} cy={lerp(cy - W / 2, cy + W / 2, clamp(weld))} r={8} fill="#fff3c0" opacity={weld < 1 ? 1 : 0} />
        </>
      ) : null}
      {/* tear marks */}
      {tear > 0.3 ? (
        <g stroke={colors.overload} strokeWidth={5} opacity={clamp((tear - 0.3) * 3)}>
          <path d={`M${cx - 40},${cy + W / 2 + bend - 6} l-12,-16 l10,-4 l-14,-18`} fill="none" />
          <path d={`M${cx + 40},${cy + W / 2 + bend - 6} l12,-16 l-10,-4 l14,-18`} fill="none" />
        </g>
      ) : null}
      {/* rod */}
      {rod > 0 ? <rect x={cx - 14} y={rodTop} width={28} height={nutY + 60 - rodTop} fill={colors.steelLight} stroke={colors.ink} strokeWidth={3} opacity={clamp(rod * 2)} /> : null}
      {/* washer + nut */}
      {nut > 0 ? (
        <g opacity={clamp(nut * 2)} transform={`translate(0 ${lerp(-30, 0, clamp(nut))})`}>
          <rect x={cx - 70} y={nutY} width={140} height={16} fill={colors.steelLight} stroke={colors.ink} strokeWidth={3} />
          <rect x={cx - 48} y={nutY + 16} width={96} height={52} fill={colors.steel} stroke={colors.ink} strokeWidth={3} />
          <line x1={cx - 16} y1={nutY + 16} x2={cx - 16} y2={nutY + 68} stroke={colors.ink} strokeWidth={2} />
          <line x1={cx + 16} y1={nutY + 16} x2={cx + 16} y2={nutY + 68} stroke={colors.ink} strokeWidth={2} />
        </g>
      ) : null}
      {/* doubled load: arrow pushing down on top of the beam from the rods' pull */}
      {load > 0 ? <LoadArrow x={cx - 300} y={cy - 200} len={200 * (0.6 + 0.4 * clamp(load))} color={colors.overload} opacity={load} label="2×" labelSide={-1} width={18} /> : null}
      {labels > 0 ? (
        <g fontFamily={mono} fontSize={32} fontWeight={600} fill={colors.white} opacity={labels}>
          <text x={cx - H - 30 - gap / 2} y={cy - W / 2 - 30} textAnchor="end">
            CHANNEL
          </text>
          <text x={cx + H + 30 + gap / 2} y={cy - W / 2 - 30}>
            CHANNEL
          </text>
          {weld > 0.6 ? (
            <text x={cx + 30} y={cy - W / 2 - 70} fill="#f2c230">
              WELDED SEAM
            </text>
          ) : null}
        </g>
      ) : null}
    </svg>
  );
};

/* ------------------------------------------------------------------ */
/* Rope analogy                                                        */
/* ------------------------------------------------------------------ */

/** Simple faceless figure: head, body, arms up to a grip point (hx, hy). */
const Person: React.FC<{ x: number; y: number; hx: number; hy: number; color: string; belt?: boolean }> = ({ x, y, hx, hy, color, belt }) => (
  <g>
    {/* arms from the shoulders up to the grip, outside the head */}
    <path d={`M${x - 30},${y + 80} C${x - 62},${y + 20} ${hx - 40},${hy + 30} ${hx - 9},${hy}`} stroke={color} strokeWidth={15} fill="none" strokeLinecap="round" />
    <path d={`M${x + 30},${y + 80} C${x + 62},${y + 20} ${hx + 40},${hy + 30} ${hx + 9},${hy}`} stroke={color} strokeWidth={15} fill="none" strokeLinecap="round" />
    <rect x={x - 38} y={y + 66} width={76} height={128} rx={30} fill={color} />
    <circle cx={x} cy={y + 34} r={28} fill={color} stroke="#0b1329" strokeWidth={4} />
    {belt ? <rect x={x - 40} y={y + 150} width={80} height={14} fill={colors.gold} /> : null}
    <rect x={x - 32} y={y + 180} width={24} height={110} rx={12} fill={color} />
    <rect x={x + 8} y={y + 180} width={24} height={110} rx={12} fill={color} />
  </g>
);

const Meter: React.FC<{ x: number; y: number; v: number; label?: string }> = ({ x, y, v, label }) => {
  const c = v > 1.4 ? colors.overload : colors.load;
  return (
    <g>
      <rect x={x} y={y} width={180} height={34} fill="rgba(0,0,0,0.55)" stroke={colors.white} strokeWidth={3} rx={6} />
      <rect x={x + 4} y={y + 4} width={172 * clamp(v / 2)} height={26} fill={c} rx={4} />
      <line x1={x + 90} y1={y - 6} x2={x + 90} y2={y + 40} stroke={colors.white} strokeWidth={2} opacity={0.6} />
      <text x={x + 196} y={y + 29} fill={c} fontFamily={mono} fontWeight={600} fontSize={34}>
        {label ?? `${v.toFixed(v % 1 ? 1 : 0)}×`}
      </text>
    </g>
  );
};

export const Rope: React.FC<{
  /** 0..1 the lower person moves from the rope to the upper person's belt. */
  belt?: number;
  /** 0..1 grip meters visible. */
  meters?: number;
  /** 0..1 rope glow. */
  ropeGlow?: number;
  /** 0..1 the lower person lets go (hands drift off the rope before reaching the belt). */
  letGo?: number;
  x?: number;
}> = ({ belt = 0, meters = 0, ropeGlow = 0, letGo = 0, x = 900 }) => {
  const f = useCurrentFrame();
  const sway = Math.sin(f / 35) * 4;
  const topY = 210;
  const upperY = 330;
  const lowerY = 680;
  const b = clamp(belt);
  // lower person's grip: on the rope (x, lowerY - 40) → on the upper person's belt (x, upperY + 157)
  const gripY = lerp(lowerY - 40, upperY + 157 + 290 - 300, b);
  const lowerYNow = lerp(lowerY, upperY + 157 + 60, b);
  const loose = clamp(letGo) * (1 - b);
  const upperGrip = 1 + b;
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
      {/* beam */}
      <rect x={x - 260} y={topY - 50} width={520} height={50} fill={colors.steel} stroke={colors.ink} strokeWidth={4} />
      {/* rope */}
      <path d={`M${x},${topY} Q${x + sway},${(topY + 1000) / 2} ${x + sway * 0.5},1000`} stroke={ropeGlow > 0 ? `rgba(242,194,48,${0.6 + 0.4 * ropeGlow})` : "#c9a46a"} strokeWidth={ropeGlow > 0 ? 18 : 14} fill="none" />
      {/* upper person */}
      <Person x={x + sway * 0.3} y={upperY} hx={x + sway * 0.3} hy={upperY - 40} color="#5a6b8a" belt={b > 0} />
      {/* lower person */}
      <Person x={x + 110 * b + sway * 0.6 + loose * 60} y={lowerYNow} hx={x + 40 * b + sway * 0.6 + loose * 70} hy={gripY} color="#8a5a6b" />
      {/* grip meters */}
      {meters > 0 ? (
        <g opacity={meters}>
          <Meter x={x + 170} y={upperY - 60} v={upperGrip} />
          <Meter x={x + 230} y={gripY - 16 + 0} v={1} />
        </g>
      ) : null}
    </svg>
  );
};

/* ------------------------------------------------------------------ */
/* Review stamp                                                        */
/* ------------------------------------------------------------------ */

/** Red rubber stamp that thumps down at `at` (local frame). Uneven ink. */
export const ReviewStamp: React.FC<{ at: number; text?: string; sub?: string; x?: number; y?: number; size?: number; rotate?: number }> = ({ at, text = "REVIEWED", sub = "SHOP DRAWINGS", x = 960, y = 540, size = 1, rotate = -8 }) => {
  const f = useCurrentFrame();
  const p = clamp((f - at) / 6);
  if (f < at - 2) return null;
  const scale = lerp(1.6, 1, p);
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        translate: "-50% -50%",
        rotate: `${rotate}deg`,
        scale: String(scale * size),
        opacity: clamp(p * 1.4),
        border: `10px solid ${colors.stamp}`,
        borderRadius: 18,
        padding: "16px 44px 12px",
        color: colors.stamp,
        fontFamily: mono,
        fontWeight: 600,
        textAlign: "center",
        maskImage: "radial-gradient(circle at 30% 40%, #000 55%, rgba(0,0,0,0.75) 70%, #000 85%)",
        WebkitMaskImage: "radial-gradient(circle at 30% 40%, #000 55%, rgba(0,0,0,0.75) 70%, #000 85%)",
      }}
    >
      <div style={{ fontSize: 96, letterSpacing: 8, lineHeight: 1 }}>{text}</div>
      {sub ? <div style={{ fontSize: 30, letterSpacing: 6, marginTop: 6 }}>{sub}</div> : null}
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* Capacity bars                                                       */
/* ------------------------------------------------------------------ */

export const CapacityBars: React.FC<{ code?: number; original?: number; asBuilt?: number; nightLoad?: number; originalRed?: number }> = ({ code = 0, original = 0, asBuilt = 0, nightLoad = 0, originalRed = 0 }) => {
  const x0 = 520;
  const full = 1000;
  const rows: [string, number, number, string][] = [
    ["CODE REQUIRES", code, 1, colors.line],
    ["ORIGINAL DESIGN", original, 0.6, colors.load],
    ["AS BUILT", asBuilt, 0.3, colors.overload],
  ];
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
      {rows.map(([label, p, v, c], i) => {
        const y = 300 + i * 170;
        if (p <= 0) return null;
        const w = full * v * clamp(p);
        return (
          <g key={label} opacity={clamp(p * 3)}>
            <text x={x0 - 30} y={y + 58} fill={colors.white} fontFamily={mono} fontWeight={600} fontSize={40} textAnchor="end">
              {label}
            </text>
            <rect x={x0} y={y} width={full} height={86} fill="rgba(0,0,0,0.25)" stroke={colors.lineDim} strokeWidth={2} />
            <rect x={x0} y={y} width={w} height={86} fill={c} opacity={0.9} />
            {i === 1 && originalRed > 0 ? <rect x={x0 - 6} y={y - 6} width={full * 0.6 + 12} height={98} fill="none" stroke={colors.overload} strokeWidth={7} opacity={originalRed} /> : null}
            <text x={x0 + w + (i === 2 ? 40 : 20)} y={y + 60} fill={c} fontFamily={mono} fontWeight={600} fontSize={48}>
              {i === 0 ? "100%" : i === 1 ? "~60%" : "~30%"}
            </text>
          </g>
        );
      })}
      {nightLoad > 0 ? (
        <g opacity={nightLoad}>
          <line x1={x0 + full * 0.31} y1={260} x2={x0 + full * 0.31} y2={850} stroke={colors.white} strokeWidth={5} strokeDasharray="14 10" />
          <text x={x0 + full * 0.31} y={240} fill={colors.white} fontFamily={mono} fontWeight={600} fontSize={34} textAnchor="middle">
            LOAD THAT NIGHT
          </text>
        </g>
      ) : null}
    </svg>
  );
};
