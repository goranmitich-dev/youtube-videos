import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import type { CameraSpec } from "../../gimli/three/World";
import { toScreen } from "../../gimli/three/World";
import { lerp, SlowZoom } from "../../grid/ui";
import { BoxBeam, CapacityBars } from "../diagrams";
import { colors, fonts } from "../theme";
import { camAt, AtriumShot } from "../three/AtriumScene";
import { Y4 } from "../three/Atrium";
import { at, Blueprint, PhotoPrint, ramp, shotLen, Tag, TopTag } from "./common";

const INK = "#1d1d1d";
const PAPER = "#ece5d3";

/* ---------------- newspaper ---------------- */

/** The front-page sketch: one continuous rod vs. two offset rods. */
export const MiniRods: React.FC<{ circle?: number }> = ({ circle = 0 }) => {
  const panel = (x0: number, asBuilt: boolean, label: string) => (
    <g>
      <rect x={x0} y={0} width={250} height={300} fill="#f6f1e4" stroke={INK} strokeWidth={3} />
      <line x1={x0 + 20} y1={30} x2={x0 + 230} y2={30} stroke={INK} strokeWidth={3} />
      <rect x={x0 + 70} y={110} width={110} height={26} fill="none" stroke={INK} strokeWidth={3} />
      <rect x={x0 + 70} y={220} width={110} height={26} fill="none" stroke={INK} strokeWidth={3} />
      {asBuilt ? (
        <g stroke={INK} strokeWidth={5}>
          <line x1={x0 + 112} y1={30} x2={x0 + 112} y2={146} />
          <line x1={x0 + 138} y1={110} x2={x0 + 138} y2={256} />
        </g>
      ) : (
        <line x1={x0 + 125} y1={30} x2={x0 + 125} y2={256} stroke={INK} strokeWidth={5} />
      )}
      <text x={x0 + 125} y={288} textAnchor="middle" fontFamily={fonts.mono} fontSize={20} fill={INK} letterSpacing={2}>
        {label}
      </text>
      {circle > 0 ? (
        <ellipse cx={x0 + 125} cy={150} rx={150} ry={170} fill="none" stroke={colors.overload} strokeWidth={8} strokeDasharray={1010} strokeDashoffset={1010 * (1 - circle)} transform={`rotate(-6 ${x0 + 125} 150)`} />
      ) : null}
    </g>
  );
  return (
    <svg width={600} height={330} viewBox="-20 -20 600 340" style={{ overflow: "visible" }}>
      {panel(0, false, "DESIGNED")}
      {panel(310, true, "BUILT")}
    </svg>
  );
};

/** Stylized front page with a generic masthead. */
const Newspaper: React.FC<{ circleA?: number }> = ({ circleA = 0 }) => (
  <div style={{ position: "absolute", left: 960, top: 560, width: 1100, height: 1100, translate: "-50% -30%", background: PAPER, border: `3px solid ${INK}`, boxShadow: "14px 16px 0 rgba(0,0,0,0.35)", padding: "30px 50px", boxSizing: "border-box", color: INK }}>
    <div style={{ textAlign: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 96, letterSpacing: 6, borderBottom: `4px double ${INK}`, paddingBottom: 6 }}>THE STAR</div>
    <div style={{ display: "flex", justifyContent: "space-between", fontFamily: fonts.mono, fontSize: 20, letterSpacing: 3, padding: "8px 0", borderBottom: `2px solid ${INK}` }}>
      <span>KANSAS CITY, MO.</span>
      <span>JULY 1981</span>
    </div>
    {[92, 70].map((w, i) => (
      <div key={i} style={{ height: 40, width: `${w}%`, background: "#3a3632", margin: "22px auto 0" }} />
    ))}
    <div style={{ display: "flex", gap: 40, marginTop: 34 }}>
      <div style={{ flex: "0 0 600px", position: "relative" }}>
        <div style={{ display: "flex" }}>
          <MiniRods circle={Math.max(circleA, 0)} />
        </div>
      </div>
      <div style={{ flex: 1 }}>
        {Array.from({ length: 12 }, (_, i) => (
          <div key={i} style={{ height: 10, background: "#b9b1a0", marginBottom: 14, width: `${80 + ((i * 37) % 20)}%` }} />
        ))}
      </div>
    </div>
  </div>
);

/** 77: the Star's front page with an engineer's drawing. */
const Shot77: React.FC = () => {
  const d = shotLen(77);
  return (
    <AbsoluteFill style={{ background: colors.blueDeep }}>
      <SlowZoom durationInFrames={d} from={0.82} to={0.9} origin="50% 40%">
        <Newspaper />
      </SlowZoom>
      <TopTag from={8}>THE KANSAS CITY STAR</TopTag>
    </AbsoluteFill>
  );
};

/** 78: the one-rod and two-rod drawings circled in red. */
const Shot78: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(78);
  return (
    <AbsoluteFill style={{ background: colors.blueDeep }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06} origin="30% 60%">
        <AbsoluteFill style={{ translate: "0px -10px" }}>
          <Newspaper circleA={ramp(f, 8, 34)} />
        </AbsoluteFill>
      </SlowZoom>
      <TopTag from={10} color={colors.overload}>
        FOUND: THE ROD CHANGE
      </TopTag>
    </AbsoluteFill>
  );
};

/** Gold medal icon. */
const Medal: React.FC<{ p: number }> = ({ p }) => (
  <svg width={300} height={400} viewBox="0 0 300 400" style={{ position: "absolute", left: 1500, top: 560, translate: "-50% -50%", scale: String(lerp(1.5, 1, p)), opacity: Math.min(1, p * 2) }}>
    <polygon points="90,0 140,170 160,170 110,0" fill="#2a5aa8" stroke={INK} strokeWidth={4} />
    <polygon points="210,0 160,170 140,170 190,0" fill="#b23a32" stroke={INK} strokeWidth={4} />
    <circle cx={150} cy={250} r={110} fill="#d9a628" stroke={INK} strokeWidth={6} />
    <circle cx={150} cy={250} r={82} fill="none" stroke="#8a6512" strokeWidth={5} />
    <polygon points="150,192 166,232 208,234 175,260 187,302 150,278 113,302 125,260 92,234 134,232" fill="#f3d36b" stroke="#8a6512" strokeWidth={3} />
  </svg>
);

/** 79: a gold medal stamps beside the paper. */
const Shot79: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(79);
  const m = at(79, "S103:pulitzer");
  return (
    <AbsoluteFill style={{ background: colors.blueDeep }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <div style={{ position: "absolute", left: -300, top: 0, width: 1920, height: 1080, scale: "0.7" }}>
          <Newspaper circleA={1} />
        </div>
        <Medal p={ramp(f, m - 4, m + 6, 0, 1, Easing.out(Easing.cubic))} />
      </SlowZoom>
      <TopTag from={m + 4} color={colors.load}>
        PULITZER PRIZE
      </TopTag>
    </AbsoluteFill>
  );
};

/* ---------------- the federal report ---------------- */

const ReportCover: React.FC<{ x?: number; y?: number; rot?: number; flip?: number }> = ({ x = 960, y = 570, rot = -2, flip = 0 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: 680, height: 860, translate: "-50% -50%", rotate: `${rot}deg`, perspective: 2000 }}>
    {/* page underneath with an empty bar chart */}
    <div style={{ position: "absolute", inset: 0, background: "#f3efe4", border: `3px solid ${INK}`, padding: 50, boxSizing: "border-box", fontFamily: fonts.mono, color: INK }}>
      <div style={{ fontSize: 22, letterSpacing: 3 }}>CONNECTION CAPACITY</div>
      <svg width={560} height={420} style={{ marginTop: 50 }}>
        <line x1={40} y1={10} x2={40} y2={390} stroke={INK} strokeWidth={4} />
        <line x1={40} y1={390} x2={550} y2={390} stroke={INK} strokeWidth={4} />
        {[0, 1, 2].map((i) => (
          <rect key={i} x={80} y={60 + i * 110} width={[440, 264, 132][i]} height={60} fill="none" stroke={INK} strokeWidth={3} strokeDasharray="10 8" />
        ))}
      </svg>
      {Array.from({ length: 5 }, (_, i) => (
        <div key={i} style={{ height: 10, background: "#cfc8b6", marginTop: 16, width: `${90 - i * 7}%` }} />
      ))}
    </div>
    {/* cover */}
    <div style={{ position: "absolute", inset: 0, transformOrigin: "0% 50%", rotate: `y ${-170 * flip}deg`, backfaceVisibility: "hidden", background: "#d8d2bd", border: `3px solid ${INK}`, boxShadow: "12px 14px 0 rgba(0,0,0,0.35)", padding: "60px 56px", boxSizing: "border-box", fontFamily: fonts.mono, color: INK, opacity: flip > 0.5 ? 0 : 1 }}>
      <div style={{ fontSize: 24, letterSpacing: 4 }}>NBS BUILDING SCIENCE SERIES 143</div>
      <div style={{ height: 6, background: INK, margin: "26px 0" }} />
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 54, lineHeight: 1.15 }}>Investigation of the Kansas City Hyatt Regency Walkways Collapse</div>
      <div style={{ position: "absolute", left: 56, right: 56, bottom: 60, fontSize: 24, letterSpacing: 3, lineHeight: 1.6 }}>
        U.S. DEPARTMENT OF COMMERCE
        <br />
        NATIONAL BUREAU OF STANDARDS
        <br />
        MAY 1982
      </div>
    </div>
  </div>
);

/** 80: the federal report cover slides in. */
const Shot80: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(80);
  const p = ramp(f, 0, 26, 0, 1, Easing.out(Easing.cubic));
  return (
    <AbsoluteFill style={{ background: colors.blueDeep }}>
      <SlowZoom durationInFrames={d} from={0.86} to={0.92} origin="50% 55%">
        <ReportCover y={lerp(1500, 600, p)} />
      </SlowZoom>
      <TopTag from={20} size={44}>
        NATIONAL BUREAU OF STANDARDS · 1982
      </TopTag>
    </AbsoluteFill>
  );
};

/** 81: the 4th-floor walkway; the east end of the middle beam glows red. */
const Shot81: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(81);
  const from: CameraSpec = { position: [9, 7.5, 9], target: [-4, 11, 0], fov: 50 };
  const to: CameraSpec = { position: [5, 8.2, 5.5], target: [-3.5, 11, 0], fov: 46 };
  const cam = camAt(from, to, d, f);
  const end: [number, number, number] = [-3.05, Y4 - 0.45, 0];
  const [x, y] = toScreen(cam, end);
  const g = ramp(f, at(81, "S105:east") - 4, at(81, "S105:east") + 10);
  const pulse = 0.75 + 0.25 * Math.sin(f / 6);
  return (
    <AbsoluteFill>
      <AtriumShot d={d} mood="day" hideThird glow4={0.5} from={from} to={to} />
      <div style={{ position: "absolute", left: x, top: y, width: 90, height: 90, translate: "-50% -50%", borderRadius: "50%", border: `6px solid ${colors.overload}`, background: "rgba(224,70,58,0.3)", opacity: g * pulse, scale: String(lerp(1.6, 1, g)) }} />
      <div style={{ position: "absolute", left: x, top: y + 70, translate: "-50% 0" }}>
        <Tag from={at(81, "S105:east") + 6} size={32} color={colors.overload}>
          EAST END · MIDDLE BEAM · 4TH FLOOR
        </Tag>
      </div>
      <PhotoPrint src="hyatt/photos/beam-support.png" x={1540} y={330} w={400} h={277} rot={2} opacity={ramp(f, at(81, "S105:east") + 40, at(81, "S105:east") + 56)} credit="4th-floor beam, 1981 · Lee Lowery Jr. · public domain" />
      <TopTag from={10}>WHERE IT STARTED</TopTag>
    </AbsoluteFill>
  );
};

/** 82: two channels slide together; the weld draws along the seam. */
const Shot82: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(82);
  const w = at(82, "S106:welded");
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <BoxBeam join={ramp(f, 6, w)} weld={ramp(f, w, w + 24)} rod={0} nut={0} labels={ramp(f, 10, 24)} />
      </SlowZoom>
      <TopTag from={w}>TWO CHANNELS, WELDED</TopTag>
    </Blueprint>
  );
};

/** 83: the rod drops through the seam; washer and nut underneath. */
const Shot83: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(83);
  const n = at(83, "S107:nut");
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.05} to={1.1}>
        <BoxBeam rod={ramp(f, 6, 40)} nut={ramp(f, n - 2, n + 8)} labels={1} />
      </SlowZoom>
      <TopTag from={8}>ROD THROUGH THE SEAM</TopTag>
    </Blueprint>
  );
};

/** The NBS photo of a pulled-through connection, over a dark overlay (shots 84 → 85). */
const NutPhoto: React.FC<{ opacity: number }> = ({ opacity }) =>
  opacity <= 0 ? null : (
    <>
      <AbsoluteFill style={{ background: "rgba(8,16,32,0.75)", opacity }} />
      <PhotoPrint src="hyatt/photos/nbs-fig-5-7.jpg" x={960} y={560} w={760} h={600} opacity={opacity} credit="NBS investigation, Fig. 5.7 · NIST · public domain" />
    </>
  );

/** 84: the doubled load; flanges bend and tear; the nut pulls through. */
const Shot84: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(84);
  const b = at(84, "S108:bent");
  const p = at(84, "S108:pulled");
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.1} to={1.18} origin="50% 60%">
        <BoxBeam load={ramp(f, 4, 20)} labels={0} tear={interpolate(f, [b - 6, p, p + 30], [0, 0.55, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      </SlowZoom>
      <NutPhoto opacity={ramp(f, p + 26, p + 38)} />
      <TopTag from={p + 6} color={colors.overload}>
        THE NUT PULLED THROUGH
      </TopTag>
    </Blueprint>
  );
};

/** 85: the report flips to a page with a bar chart. */
const Shot85: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(85);
  return (
    <AbsoluteFill style={{ background: colors.blueDeep }}>
      <SlowZoom durationInFrames={d} from={0.86} to={0.94} origin="50% 55%">
        <ReportCover y={600} flip={ramp(f, at(85, "S109:uncomfortable") - 20, at(85, "S109:uncomfortable") + 6)} />
      </SlowZoom>
      {/* the photo from 84 stays up across the cut (about 3 s in all), then clears for the report */}
      <NutPhoto opacity={ramp(f, 52, 62, 1, 0)} />
    </AbsoluteFill>
  );
};

/** 86–89: capacity bars. */
const Bars: React.FC<{ n: number; code: number; original: number; asBuilt?: number; nightLoad?: number; originalRed?: number; tag: string; tagFrom: number; color?: string }> = ({ n, tag, tagFrom, color = colors.white, ...rest }) => {
  const d = shotLen(n);
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04} origin="45% 55%">
        <AbsoluteFill style={{ top: 60 }}>
          <CapacityBars {...rest} />
        </AbsoluteFill>
      </SlowZoom>
      <TopTag from={tagFrom} color={color} size={46}>
        {tag}
      </TopTag>
    </Blueprint>
  );
};

const Shot86: React.FC = () => {
  const f = useCurrentFrame();
  const o = at(86, "S110:sixty");
  return <Bars n={86} code={ramp(f, at(86, "S110:code") - 40, at(86, "S110:code"))} original={ramp(f, o - 20, o + 10)} tag="ORIGINAL ≈ 60% OF CODE" tagFrom={o + 10} color={colors.load} />;
};
const Shot87: React.FC = () => {
  const f = useCurrentFrame();
  return <Bars n={87} code={1} original={1} originalRed={ramp(f, 8, 20)} tag="ALREADY SHORT" tagFrom={at(87, "S111:short") - 6} color={colors.overload} />;
};
const Shot88: React.FC = () => {
  const f = useCurrentFrame();
  return <Bars n={88} code={1} original={1} originalRed={1} asBuilt={ramp(f, at(88, "S112:half") - 24, at(88, "S112:half") + 4)} tag="AS BUILT ≈ 30%" tagFrom={at(88, "S112:half")} color={colors.overload} />;
};
const Shot89: React.FC = () => {
  const f = useCurrentFrame();
  const t = at(89, "S113:three");
  return <Bars n={89} code={1} original={1} originalRed={1} asBuilt={1} nightLoad={ramp(f, 20, 40)} tag="FAILED AT ~1/3 OF CODE LOAD" tagFrom={t} />;
};

/** 90: a load bar with a big margin above it. */
const Shot90: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(90);
  const m = ramp(f, 6, 30);
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          <rect x={760} y={260} width={400} height={600} fill="none" stroke={colors.lineDim} strokeWidth={3} />
          <rect x={760} y={260 + 600 * (1 - m)} width={400} height={600 * m} fill="rgba(233,241,251,0.12)" />
          <rect x={760} y={680} width={400} height={180} fill={colors.load} opacity={0.9} />
          <line x1={740} y1={680} x2={1180} y2={680} stroke={colors.white} strokeWidth={4} strokeDasharray="12 10" />
          <g fontFamily={fonts.mono} fontWeight={600} fontSize={34} fill={colors.white}>
            <text x={1200} y={280}>CAPACITY</text>
            <text x={1200} y={780} fill={colors.load}>NORMAL LOAD</text>
            <text x={1200} y={480} opacity={m}>MARGIN</text>
          </g>
          <line x1={1340} y1={500} x2={1340} y2={660} stroke={colors.white} strokeWidth={3} opacity={m} />
          <line x1={1340} y1={460} x2={1340} y2={290} stroke={colors.white} strokeWidth={3} opacity={m} />
        </svg>
      </SlowZoom>
      <TopTag from={6}>SAFETY FACTORS</TopTag>
    </Blueprint>
  );
};

/** Tear-off calendar sheet. */
const CalSheet: React.FC<{ label: string; x: number; y: number; cross?: number; size?: number }> = ({ label, x, y, cross = 0, size = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: 420 * size, height: 380 * size, translate: "-50% -50%", background: "#f4efe2", border: `4px solid ${INK}`, fontFamily: fonts.mono, color: INK, textAlign: "center", boxShadow: "10px 12px 0 rgba(0,0,0,0.3)" }}>
    <div style={{ height: 70 * size, background: colors.stamp, color: "#fff", fontSize: 34 * size, fontWeight: 700, letterSpacing: 4, display: "flex", alignItems: "center", justifyContent: "center" }}>FRIDAY</div>
    <div style={{ fontSize: 56 * size, fontWeight: 700, marginTop: 90 * size, letterSpacing: 3 }}>{label}</div>
    {cross > 0 ? (
      <svg width={420 * size} height={380 * size} style={{ position: "absolute", inset: 0 }}>
        <line x1={30} y1={30} x2={30 + (420 * size - 60) * cross} y2={30 + (380 * size - 60) * cross} stroke={colors.overload} strokeWidth={14} strokeLinecap="round" />
        <line x1={420 * size - 30} y1={30} x2={420 * size - 30 - (420 * size - 60) * ramp(cross, 0.5, 1)} y2={30 + (380 * size - 60) * ramp(cross, 0.5, 1)} stroke={colors.overload} strokeWidth={14} strokeLinecap="round" opacity={cross > 0.5 ? 1 : 0} />
      </svg>
    ) : null}
  </div>
);

/** 91: "not there for the normal day". */
const Shot91: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(91);
  const n = at(91, "S115:normal");
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <CalSheet label="NORMAL DAY" x={960} y={520} cross={ramp(f, n + 4, n + 26, 0, 1, Easing.linear)} />
      </SlowZoom>
    </Blueprint>
  );
};

/** Unchecked drawing icon. */
const DrawingIcon: React.FC = () => (
  <svg width={300} height={260} viewBox="0 0 300 260">
    <rect x={10} y={10} width={280} height={240} fill="#efe9da" stroke={INK} strokeWidth={5} />
    <line x1={150} y1={30} x2={150} y2={200} stroke={INK} strokeWidth={6} />
    <rect x={100} y={90} width={100} height={22} fill="none" stroke={INK} strokeWidth={4} />
    <rect x={100} y={170} width={100} height={22} fill="none" stroke={INK} strokeWidth={4} />
    <rect x={210} y={200} width={40} height={40} fill="#fff" stroke={colors.overload} strokeWidth={5} />
  </svg>
);

/** Crowd silhouettes (faceless). */
const CrowdIcon: React.FC = () => (
  <svg width={320} height={260} viewBox="0 0 320 260">
    {[40, 100, 160, 220, 280].map((x, i) => (
      <g key={x} fill={i % 2 ? colors.steelLight : colors.steel}>
        <circle cx={x} cy={i % 2 ? 90 : 110} r={26} />
        <rect x={x - 32} y={(i % 2 ? 90 : 110) + 32} width={64} height={120} rx={28} />
      </g>
    ))}
  </svg>
);

/** 92: three icons, one per phrase. */
const Shot92: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(92);
  const cues = [at(92, "S116:plan"), at(92, "S116:check"), at(92, "S116:watch")];
  const pop = (i: number) => ramp(f, cues[i] - 8, cues[i] + 4, 0, 1, Easing.out(Easing.back(1.8)));
  const items: [React.ReactNode, string][] = [
    [<CalSheet key="c" label="?" x={160} y={130} size={0.75} />, "THE DAY YOU DIDN'T PLAN"],
    [<DrawingIcon key="d" />, "THE DRAWING YOU DIDN'T CHECK"],
    [<CrowdIcon key="p" />, "THE CROWD THAT CAME TO WATCH"],
  ];
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04}>
        <AbsoluteFill style={{ flexDirection: "row", justifyContent: "center", alignItems: "center", gap: 90, paddingBottom: 60 }}>
          {items.map(([icon, label], i) => (
            <div key={label} style={{ width: 380, display: "flex", flexDirection: "column", alignItems: "center", opacity: Math.min(1, pop(i) * 2), scale: String(0.7 + 0.3 * pop(i)) }}>
              <div style={{ width: 320, height: 270, position: "relative", display: "flex", justifyContent: "center", alignItems: "center" }}>{icon}</div>
              <div style={{ marginTop: 30, fontFamily: fonts.mono, fontWeight: 600, fontSize: 28, letterSpacing: 2, color: colors.white, textAlign: "center", lineHeight: 1.3 }}>{label}</div>
            </div>
          ))}
        </AbsoluteFill>
      </SlowZoom>
    </Blueprint>
  );
};

export const CH8: Record<number, React.FC> = {
  77: Shot77, 78: Shot78, 79: Shot79, 80: Shot80, 81: Shot81, 82: Shot82, 83: Shot83, 84: Shot84,
  85: Shot85, 86: Shot86, 87: Shot87, 88: Shot88, 89: Shot89, 90: Shot90, 91: Shot91, 92: Shot92,
};
