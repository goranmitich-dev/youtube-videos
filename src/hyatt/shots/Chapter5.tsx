import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { lerp, SlowZoom } from "../../grid/ui";
import { shotByNumber } from "../data";
import { RodDiagram } from "../diagrams";
import { REMIND_FROM, REMIND_VO_DELAY, REMIND_WORDS } from "../remind";
import { HotelExterior } from "../scenes";
import { colors, fonts } from "../theme";
import { AtriumShot } from "../three/AtriumScene";
import { at, beatAt, Blueprint, ramp, shotLen, Statement, Tag, TopTag } from "./common";

/* ---------------- atrium cross-section (sketch) ---------------- */

const LINE = colors.line;
const ROOF = 250;
const FLOOR = 900;
const WALL_L = 300;
const WALL_R = 1620;
const DROP_L = 900;
const DROP_R = 1180;

/** Section through the atrium: roof truss, walls, and the three hanging walkways. */
export const AtriumSection: React.FC<{ walkways?: number; drop?: number; glowConn?: number; roofLabel?: number; allConn?: number }> = ({ walkways = 1, drop = 0, glowConn = 0, roofLabel = 0, allConn = 0 }) => {
  const truss = (x0: number, x1: number, key: string) => {
    const n = Math.round((x1 - x0) / 70);
    const w = (x1 - x0) / n;
    return (
      <g key={key}>
        <line x1={x0} y1={ROOF} x2={x1} y2={ROOF} />
        <line x1={x0} y1={ROOF - 50} x2={x1} y2={ROOF - 50} />
        {Array.from({ length: n }, (_, i) => (
          <polyline key={i} points={`${x0 + i * w},${ROOF} ${x0 + (i + 0.5) * w},${ROOF - 50} ${x0 + (i + 1) * w},${ROOF}`} fill="none" />
        ))}
      </g>
    );
  };
  // falling section: drops, tilts, and fades as it reaches the floor
  const fy = lerp(0, FLOOR - ROOF - 72, Easing.in(Easing.quad)(drop));
  const rot = lerp(0, 14, drop);
  const walk = (x: number, y: number, w = 300) => (
    <g>
      <rect x={x - w / 2} y={y} width={w} height={18} fill="rgba(233,241,251,0.12)" />
      <line x1={x - w / 2} y1={y - 40} x2={x + w / 2} y2={y - 40} strokeDasharray="10 8" opacity={0.6} />
    </g>
  );
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }} stroke={LINE} strokeWidth={4} fill="none" strokeLinecap="round">
      {/* walls and floor */}
      <line x1={WALL_L} y1={ROOF - 60} x2={WALL_L} y2={FLOOR} strokeWidth={6} />
      <line x1={WALL_R} y1={ROOF - 60} x2={WALL_R} y2={FLOOR} strokeWidth={6} />
      <line x1={WALL_L - 120} y1={FLOOR} x2={WALL_R + 120} y2={FLOOR} strokeWidth={6} />
      {Array.from({ length: 30 }, (_, i) => (
        <line key={i} x1={WALL_L - 110 + i * 50} y1={FLOOR + 6} x2={WALL_L - 140 + i * 50} y2={FLOOR + 36} strokeWidth={2} opacity={0.6} />
      ))}
      {/* roof truss, with the section that fails */}
      {truss(WALL_L, DROP_L, "a")}
      {truss(DROP_R, WALL_R, "b")}
      {drop > 0 ? (
        <g strokeDasharray="12 10" opacity={0.45}>
          <rect x={DROP_L} y={ROOF - 50} width={DROP_R - DROP_L} height={50} />
        </g>
      ) : null}
      <g transform={`translate(0 ${fy}) rotate(${rot} ${DROP_L} ${ROOF})`} stroke={drop > 0 ? colors.overload : LINE} opacity={1 - 0.3 * ramp(drop, 0.85, 1)}>
        {truss(DROP_L, DROP_R, "c")}
      </g>
      {roofLabel > 0 ? (
        <text x={WALL_L + 20} y={ROOF + 44} fill={LINE} stroke="none" fontFamily={fonts.mono} fontSize={28} letterSpacing={3} opacity={roofLabel}>
          ATRIUM ROOF
        </text>
      ) : null}
      {/* walkways: 4th and 2nd stacked on one set of rods, 3rd offset */}
      <g opacity={walkways}>
        {[760, 1040].map((x) => (
          <g key={x}>
            <line x1={x - 110} y1={ROOF} x2={x - 110} y2={720} strokeWidth={3} />
            <line x1={x + 110} y1={ROOF} x2={x + 110} y2={720} strokeWidth={3} />
          </g>
        ))}
        {walk(900, 470, 420)}
        {walk(900, 720, 420)}
        <line x1={1390} y1={ROOF} x2={1390} y2={600} strokeWidth={3} />
        <line x1={1530} y1={ROOF} x2={1530} y2={600} strokeWidth={3} />
        {walk(1460, 600, 230)}
        <g stroke="none" fill={LINE} fontFamily={fonts.mono} fontSize={26} letterSpacing={2}>
          <text x={WALL_L + 24} y={484}>4TH</text>
          <text x={WALL_L + 24} y={614}>3RD</text>
          <text x={WALL_L + 24} y={734}>2ND</text>
        </g>
        {glowConn > 0
          ? [650, 1150].map((x) => <circle key={x} cx={x} cy={479} r={34} stroke={colors.overload} strokeWidth={6} opacity={glowConn} fill="rgba(224,70,58,0.18)" />)
          : null}
        {allConn > 0
          ? [
              [650, 479], [1150, 479], [650, 729], [1150, 729], [1390, 609], [1530, 609],
              [650, ROOF], [1150, ROOF], [1390, ROOF], [1530, ROOF],
            ].map(([x, y], i) => (
              <circle key={i} cx={x} cy={y} r={26} stroke={colors.load} strokeWidth={5} fill="rgba(212,162,58,0.2)" opacity={ramp(allConn, i * 0.07, i * 0.07 + 0.3)} />
            ))
          : null}
      </g>
    </svg>
  );
};

/* ---------------- shots ---------------- */

/** Yellow tower crane (lattice mast, jib, hook), drawn in video pixels. */
const TowerCrane: React.FC<{ x: number }> = ({ x }) => {
  const f = useCurrentFrame();
  const hook = 360 + Math.sin(f / 40) * 20;
  const Y = "#d9a628";
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }} stroke="#2a2416" strokeWidth={3}>
      <rect x={x - 22} y={150} width={44} height={650} fill={Y} />
      {Array.from({ length: 16 }, (_, i) => (
        <line key={i} x1={x - 22} y1={150 + i * 40} x2={x + 22} y2={190 + i * 40} />
      ))}
      <rect x={x - 520} y={128} width={1000} height={26} fill={Y} />
      {Array.from({ length: 25 }, (_, i) => (
        <line key={i} x1={x - 520 + i * 40} y1={154} x2={x - 500 + i * 40} y2={128} />
      ))}
      <polygon points={`${x - 30},150 ${x},70 ${x + 30},150`} fill={Y} />
      <line x1={x} y1={70} x2={x - 400} y2={130} strokeWidth={4} />
      <line x1={x} y1={70} x2={x + 400} y2={130} strokeWidth={4} />
      <rect x={x + 330} y={150} width={140} height={60} fill="#7a7f88" />
      <rect x={x - 70} y={150} width={60} height={50} fill="#f2efe6" />
      <line x1={x - 360} y1={154} x2={x - 360} y2={hook} strokeWidth={4} />
      <path d={`M${x - 360},${hook} q0,26 -18,20`} fill="none" strokeWidth={6} />
    </svg>
  );
};

/** 53: the hotel under construction. */
const Shot53: React.FC = () => {
  const d = shotLen(53);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.04} to={1.1} origin="52% 55%">
        <HotelExterior time="day" construction />
        <TowerCrane x={1640} />
      </SlowZoom>
      <TopTag from={6}>A WARNING</TopTag>
    </AbsoluteFill>
  );
};

/** 54: during construction, part of the atrium roof falls (sketch only). */
const Shot54: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(54);
  const c = at(54, "S74:collapsed");
  const b = beatAt(54, 0);
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.0} to={1.07} origin="54% 60%">
        <AtriumSection walkways={0} drop={ramp(f, c - 10, c + 22, 0, 1, Easing.linear)} roofLabel={ramp(f, 4, 16)} />
      </SlowZoom>
      <TopTag from={8} size={42} color={colors.load}>
        ROOF COLLAPSE DURING CONSTRUCTION
      </TopTag>
      <TopTag from={b} size={36} top={520}>
        NO ONE KILLED
      </TopTag>
    </Blueprint>
  );
};

/** 55: the roof investigation folder and the memo line. */
const Shot55: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(55);
  const r = at(55, "S76:reportedly");
  const memo = ramp(f, 14, 40, 0, 1, Easing.out(Easing.cubic));
  const line = ramp(f, r - 4, r + 30, 0, 1, Easing.linear);
  const text = "...WILL REVIEW THE STEEL CONNECTIONS IN THE ATRIUM.";
  return (
    <AbsoluteFill style={{ background: colors.blueDeep }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.08} origin="50% 55%">
        {/* folder */}
        <div style={{ position: "absolute", left: 460, top: 300, width: 1000, height: 640, background: "#c9a86a", border: "4px solid #1a1a1a", borderRadius: 10, boxShadow: "12px 14px 0 rgba(0,0,0,0.35)" }}>
          <div style={{ position: "absolute", left: 40, top: -58, width: 260, height: 60, background: "#c9a86a", border: "4px solid #1a1a1a", borderBottom: "none", borderRadius: "10px 10px 0 0", fontFamily: fonts.mono, fontWeight: 700, fontSize: 34, letterSpacing: 6, display: "flex", alignItems: "center", justifyContent: "center", color: "#2a2216" }}>
            ROOF
          </div>
          <div style={{ position: "absolute", right: 40, bottom: 30, fontFamily: fonts.mono, fontSize: 26, letterSpacing: 3, color: "#4a3c22" }}>INVESTIGATION · OCT. 1979</div>
        </div>
        {/* memo sliding out */}
        <div style={{ position: "absolute", left: 540, top: lerp(420, 250, memo), width: 840, height: 520, background: "#f3efe4", border: "3px solid #1a1a1a", opacity: ramp(f, 12, 20), fontFamily: fonts.mono, color: "#2a2a2a", padding: "36px 44px", boxSizing: "border-box" }}>
          <div style={{ fontSize: 34, fontWeight: 700, letterSpacing: 6 }}>MEMO</div>
          <div style={{ fontSize: 22, marginTop: 8, letterSpacing: 2, color: "#6a6455" }}>RE: ATRIUM ROOF</div>
          {[0, 1].map((i) => (
            <div key={i} style={{ height: 14, background: "#d8d2c2", marginTop: 26, width: `${88 - i * 14}%` }} />
          ))}
          <div style={{ fontSize: 30, marginTop: 36, lineHeight: 1.4, letterSpacing: 1, minHeight: 90 }}>{text.slice(0, Math.round(text.length * line))}</div>
          <div style={{ height: 14, background: "#d8d2c2", marginTop: 22, width: "70%" }} />
        </div>
        <div style={{ position: "absolute", left: 1190, top: 690, rotate: "-8deg", fontFamily: fonts.serif, fontStyle: "italic", fontSize: 48, color: colors.stamp, opacity: ramp(f, r, r + 10) }}>reportedly</div>
      </SlowZoom>
      <TopTag from={r + 30} size={42}>
        "REVIEW THE CONNECTIONS" (REPORTEDLY)
      </TopTag>
    </AbsoluteFill>
  );
};

/** 56: zoom out from the roof to the whole section; the walkway hangers are in the same drawing. */
const Shot56: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(56);
  const s = lerp(1.45, 1.0, Easing.inOut(Easing.cubic)(ramp(f, 0, d - 20, 0, 1, Easing.linear)));
  return (
    <Blueprint>
      <AbsoluteFill style={{ scale: String(s), transformOrigin: "56% 30%" }}>
        <AtriumSection walkways={ramp(f, 16, 40)} glowConn={ramp(f, 46, 62)} roofLabel={1} />
      </AbsoluteFill>
      <TopTag from={20} size={44} top={80}>
        SAME ATRIUM
      </TopTag>
    </Blueprint>
  );
};

/** 57: the doubled load is still there; the review item stays unchecked. */
const Shot57: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(57);
  const b = beatAt(57, 0);
  const row = (label: string, done: boolean, y: number) => (
    <div style={{ display: "flex", alignItems: "center", gap: 18, marginTop: y }}>
      <div style={{ width: 40, height: 40, border: `4px solid ${colors.line}`, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 34, color: colors.load }}>{done ? "✓" : ""}</div>
      <div>{label}</div>
    </div>
  );
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.2} to={1.3} origin="50% 45%">
        <RodDiagram mode="asbuilt" load4={1} double={1} focus4={1} labels={0.5} />
      </SlowZoom>
      <div style={{ position: "absolute", left: 1330, top: 520, padding: "26px 30px", background: "rgba(10,25,50,0.85)", border: `2px solid ${colors.lineDim}`, fontFamily: fonts.mono, fontSize: 30, letterSpacing: 2, color: colors.line, opacity: ramp(f, 30, 42) }}>
        <div style={{ fontSize: 24, letterSpacing: 4, opacity: 0.7 }}>CONNECTION REVIEW</div>
        {row("ROOF", true, 22)}
        {row("WALKWAY HANGERS", false, 18)}
        <div style={{ marginTop: 22, display: "flex", justifyContent: "center" }}>
          <Tag from={b} size={34} color={colors.overload}>
            NOT CAUGHT
          </Tag>
        </div>
      </div>
      <TopTag from={6} size={56} color={colors.overload}>
        STILL 2×
      </TopTag>
    </Blueprint>
  );
};

const MONTHS = ["JUL", "AUG", "SEP", "OCT", "NOV", "DEC", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL"];

/** Tear-off calendar that flips through the year. */
const Calendar: React.FC<{ p: number }> = ({ p }) => {
  const i = Math.min(MONTHS.length - 1, Math.floor(p * (MONTHS.length - 1) + 0.0001));
  const frac = p * (MONTHS.length - 1) - i;
  const year = i >= 6 ? 1981 : 1980;
  const page = (k: number, extra: React.CSSProperties = {}) => (
    <div style={{ position: "absolute", inset: 0, background: "#f4efe2", border: "4px solid #1a1a1a", fontFamily: fonts.mono, color: "#222", display: "flex", flexDirection: "column", alignItems: "center", transformOrigin: "50% 0%", ...extra }}>
      <div style={{ width: "100%", height: 44, background: colors.stamp, color: "#fff", fontSize: 26, fontWeight: 700, letterSpacing: 4, display: "flex", alignItems: "center", justifyContent: "center" }}>{k >= 6 ? 1981 : 1980}</div>
      <div style={{ fontSize: 76, fontWeight: 700, marginTop: 30, letterSpacing: 4 }}>{MONTHS[k]}</div>
    </div>
  );
  return (
    <div style={{ position: "absolute", right: 110, top: 250, width: 230, height: 220, perspective: 800 }} data-year={year}>
      {page(Math.min(i + 1, MONTHS.length - 1))}
      {i < MONTHS.length - 1 ? page(i, { rotate: `x ${-lerp(0, 100, Easing.in(Easing.quad)(Math.min(1, frac * 1.6)))}deg`, opacity: 1 - ramp(frac, 0.45, 0.62) }) : page(i)}
    </div>
  );
};

/** 58: the finished atrium in daylight; a year goes by. */
const Shot58: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(58);
  return (
    <AbsoluteFill>
      <AtriumShot d={d} mood="day" walkers={4} from={{ position: [18, 3, 14], target: [-4, 8, -4], fov: 58 }} to={{ position: [16, 4, 10], target: [-4, 8.6, -5], fov: 56 }} />
      <Calendar p={ramp(f, 20, d - 10, 0, 1, Easing.linear)} />
      <TopTag from={8}>ONE YEAR</TopTag>
    </AbsoluteFill>
  );
};

/** 59: guests with luggage, kids running, then the empty walkway at night. */
const Shot59: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(59);
  const night = beatAt(59, 1);
  const cross = ramp(f, night - 8, night + 8);
  const cam = { from: { position: [6, 6.2, 15] as [number, number, number], target: [-5, 5.6, 0] as [number, number, number], fov: 50 }, to: { position: [5, 6.4, 13] as [number, number, number], target: [-5, 5.8, -1] as [number, number, number], fov: 48 } };
  return (
    <AbsoluteFill>
      {cross < 1 ? <AtriumShot d={d} mood="day" walkers={10} runners={f >= beatAt(59, 0) - 10 ? 4 : 0} from={cam.from} to={cam.to} /> : null}
      {cross > 0 ? (
        <AbsoluteFill style={{ opacity: cross }}>
          <AtriumShot d={d} mood="night" from={cam.from} to={cam.to} />
        </AbsoluteFill>
      ) : null}
      <TopTag from={night + 4} size={50}>
        NOTHING HAPPENED
      </TopTag>
    </AbsoluteFill>
  );
};

/** Click times of the reminder, in frames from REMIND_FROM. */
const remindClicks = (): [number, number, number] => {
  const words = REMIND_WORDS.map((w) => w[0].toLowerCase().replace(/[^a-z]/g, ""));
  const clickAt = (w: string) => REMIND_VO_DELAY + Math.round(REMIND_WORDS[words.indexOf(w)][1] * 30);
  return [clickAt("like"), clickAt("subscribe"), clickAt("support")];
};

/** 60: "the thing that hasn't failed yet"; then the reminder in the music-only hold. */
const Shot60: React.FC = () => {
  const f = useCurrentFrame();
  const s = shotByNumber(60);
  const remind = REMIND_FROM - s.from;
  const away = ramp(f, remind - 6, remind + 6);
  return (
    <Blueprint>
      <AbsoluteFill style={{ opacity: 1 - away }}>
        <SlowZoom durationInFrames={remind} from={1.0} to={1.06}>
          <TopTag from={at(60, "S84:dangerous")} size={40} color={colors.load} top={300}>
            THE MOST DANGEROUS EVIDENCE
          </TopTag>
          <Statement from={at(60, "S84:hasn't") - 4} text={"“It hasn’t failed yet.”"} size={120} />
        </SlowZoom>
      </AbsoluteFill>
      {f >= remind - 6 ? (
        <AbsoluteFill style={{ opacity: away }}>
          <LikeSubscribe g={f - remind} clicks={remindClicks()} title="FINDING THIS USEFUL?" />
        </AbsoluteFill>
      ) : null}
    </Blueprint>
  );
};

/** 61: the reminder finishes, then the quiet atrium at night (music only). */
const Shot61: React.FC = () => {
  const f = useCurrentFrame();
  const s = shotByNumber(61);
  const d = shotLen(61);
  const g = f + s.from - REMIND_FROM;
  const bell = remindClicks()[2];
  const out = bell + 16 - (s.from - REMIND_FROM);
  const night = ramp(f, out, out + 16);
  return (
    <AbsoluteFill>
      <Blueprint />
      {night > 0 ? (
        <AbsoluteFill style={{ opacity: night }}>
          <AtriumShot d={d} mood="night" from={{ position: [14, 2.2, 14], target: [-4, 7, -2], fov: 58 }} to={{ position: [13, 2.4, 12.5], target: [-4, 7.3, -2], fov: 57 }} />
        </AbsoluteFill>
      ) : null}
      {night < 1 ? (
        <AbsoluteFill style={{ opacity: 1 - night }}>
          <LikeSubscribe g={g} clicks={remindClicks()} title="FINDING THIS USEFUL?" />
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

export const CH5: Record<number, React.FC> = { 53: Shot53, 54: Shot54, 55: Shot55, 56: Shot56, 57: Shot57, 58: Shot58, 59: Shot59, 60: Shot60, 61: Shot61 };
