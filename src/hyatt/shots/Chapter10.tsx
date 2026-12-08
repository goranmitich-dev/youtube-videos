import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import { GridBackground, lerp, SlowZoom } from "../../grid/ui";
import { ReviewStamp, Rope } from "../diagrams";
import { colors, fonts } from "../theme";
import { AtriumShot } from "../three/AtriumScene";
import { AtriumSection } from "./Chapter5";
import { Desk, DESK_L, DESK_R, SketchSheet } from "./Chapter3";
import { MiniRods } from "./Chapter8";
import { at, beatAt, Blueprint, ramp, shotLen, SideTag, TopTag } from "./common";

const INK = "#1d1d1d";

/** 100: a doctor's chart: DIAGNOSIS, five empty lines. */
const Shot100: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(100);
  const b = beatAt(100, 0);
  return (
    <AbsoluteFill style={{ background: colors.blueDeep }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06} origin="50% 45%">
        <div style={{ position: "absolute", left: 960, top: 540, width: 700, height: 860, translate: "-50% -50%", background: "#8a5a35", border: `4px solid ${INK}`, borderRadius: 24, boxShadow: "14px 16px 0 rgba(0,0,0,0.35)" }}>
          <div style={{ position: "absolute", left: 210, top: -26, width: 280, height: 70, background: "#b8bec7", border: `4px solid ${INK}`, borderRadius: 12 }} />
          <div style={{ position: "absolute", left: 50, top: 70, right: 50, bottom: 50, background: "#f4f1e8", border: `3px solid ${INK}`, padding: "40px 44px", boxSizing: "border-box", fontFamily: fonts.mono, color: INK }}>
            <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 64, letterSpacing: 4 }}>DIAGNOSIS</div>
            <div style={{ fontSize: 22, letterSpacing: 3, marginTop: 6, color: "#6a6455" }}>PATIENT: HYATT REGENCY WALKWAYS</div>
            {Array.from({ length: 5 }, (_, i) => (
              <div key={i} style={{ display: "flex", alignItems: "flex-end", gap: 18, marginTop: 44, opacity: ramp(f, b + i * 4, b + i * 4 + 8) }}>
                <div style={{ fontSize: 34, fontWeight: 700 }}>{i + 1}.</div>
                <div style={{ flex: 1, borderBottom: "3px solid #9a9282", height: 30 }} />
              </div>
            ))}
          </div>
        </div>
      </SlowZoom>
      <SideTag from={b + 18} left={1420} top={520} color={colors.load} size={44}>
        5 SYMPTOMS
      </SideTag>
    </AbsoluteFill>
  );
};

/** A numbered symptom card. */
const SymptomCard: React.FC<{ n: number; text: string }> = ({ n, text }) => {
  const f = useCurrentFrame();
  const d = shotLen([101, 103, 106, 108, 110][n - 1]);
  const p = ramp(f, 0, 18, 0, 1, Easing.out(Easing.cubic));
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <div style={{ position: "absolute", left: lerp(1200, 960, p), top: 500, width: 1300, translate: "-50% -50%", opacity: p, display: "flex", alignItems: "center", gap: 50, background: "#f4f1e8", border: `4px solid ${INK}`, boxShadow: "14px 16px 0 rgba(0,0,0,0.35)", padding: "50px 60px", boxSizing: "border-box" }}>
          <div style={{ flex: "0 0 170px", height: 170, borderRadius: "50%", background: colors.stamp, color: "#fff", fontFamily: fonts.serif, fontWeight: 700, fontSize: 110, display: "flex", alignItems: "center", justifyContent: "center" }}>{n}</div>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 70, lineHeight: 1.12, color: INK }}>{text}</div>
        </div>
      </SlowZoom>
    </Blueprint>
  );
};

const Shot101: React.FC = () => <SymptomCard n={1} text="A small change, judged by how it looks" />;
const Shot103: React.FC = () => <SymptomCard n={2} text="A part nobody owned" />;
const Shot106: React.FC = () => <SymptomCard n={3} text="A stamp that meant less than it looked" />;
const Shot108: React.FC = () => <SymptomCard n={4} text="A warning filed as bad luck" />;
const Shot110: React.FC = () => <SymptomCard n={5} text={"“It’s been fine for a year”"} />;

/** Calculator with a timer. */
const Calculator: React.FC<{ x: number; y: number; time: string; red?: boolean }> = ({ x, y, time, red = false }) => (
  <div style={{ position: "absolute", left: x, top: y, width: 330, height: 460, translate: "-50% -50%", background: "#2b2f38", border: `4px solid #111`, borderRadius: 26, boxShadow: "12px 14px 0 rgba(0,0,0,0.35)", padding: 26, boxSizing: "border-box" }}>
    <div style={{ height: 90, background: "#9fb59a", borderRadius: 8, fontFamily: fonts.mono, fontWeight: 700, fontSize: 56, color: red ? colors.stamp : "#1d2a1b", display: "flex", alignItems: "center", justifyContent: "flex-end", padding: "0 18px" }}>{time}</div>
    <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 14, marginTop: 24 }}>
      {Array.from({ length: 16 }, (_, i) => (
        <div key={i} style={{ height: 54, borderRadius: 10, background: i % 4 === 3 ? colors.load : "#c9ced6" }} />
      ))}
    </div>
  </div>
);

/** 102: one rod vs two rods; a few minutes of math nobody spent. */
const Shot102: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(102);
  const calc = beatAt(102, 0);
  const none = beatAt(102, 1);
  const cp = ramp(f, calc - 6, calc + 12, 0, 1, Easing.out(Easing.cubic));
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06} origin="45% 50%">
        <div style={{ position: "absolute", left: lerp(960, 640, cp), top: 520, translate: "-50% -50%", scale: "1.35" }}>
          <MiniRods />
        </div>
        <div style={{ opacity: cp }}>
          <Calculator x={1420} y={520} time={f >= none ? "0:00" : "5:00"} red={f >= none} />
        </div>
      </SlowZoom>
      <TopTag from={calc} color={colors.load} size={44}>
        A FEW MINUTES OF MATH
      </TopTag>
      <TopTag from={none} top={190} color={colors.overload} size={44}>
        NOBODY SPENT THEM
      </TopTag>
    </Blueprint>
  );
};

/** Dashed pointing arrow between the desks. */
const PointArrow: React.FC<{ from: number; to: number; y: number; p: number; color: string }> = ({ from, to, y, p, color }) => {
  if (p <= 0) return null;
  const x2 = lerp(from, to, p);
  const dir = Math.sign(to - from);
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <line x1={from} y1={y} x2={x2} y2={y} stroke={color} strokeWidth={8} strokeDasharray="18 14" />
      <polygon points={`${x2 + dir * 26},${y} ${x2 - dir * 6},${y - 20} ${x2 - dir * 6},${y + 20}`} fill={color} />
    </svg>
  );
};

/** 104: the engineers point at the fabricator; the fabricator points back. */
const Shot104: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(104);
  const back = beatAt(104, 0);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04}>
        <Desk x={DESK_L} label="ENGINEERS" sub="STRUCTURAL DESIGN" color={colors.line} />
        <Desk x={DESK_R} label="FABRICATOR" sub="STEEL SHOP" color={colors.warm} />
        <PointArrow from={DESK_L + 200} to={DESK_R - 230} y={330} p={ramp(f, at(104, "S136:fabricator") - 6, at(104, "S136:fabricator") + 18)} color={colors.line} />
        <PointArrow from={DESK_R - 200} to={DESK_L + 230} y={420} p={ramp(f, back - 4, back + 20)} color={colors.warm} />
      </SlowZoom>
    </GridBackground>
  );
};

/** 105: the connection sketch floats in the gap, nobody's name on it. */
const Shot105: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(105);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.04} to={1.14} origin="50% 45%">
        <Desk x={DESK_L} label="ENGINEERS" sub="STRUCTURAL DESIGN" color={colors.line} />
        <Desk x={DESK_R} label="FABRICATOR" sub="STEEL SHOP" color={colors.warm} />
        <SketchSheet x={960} y={400 + Math.sin(f / 12) * 8} rot={Math.sin(f / 15) * 2} owner="NAME: ______" ownerOpacity={ramp(f, 20, 34)} />
      </SlowZoom>
      <TopTag from={at(105, "S138:assumes") - 4} color={colors.overload}>
        EVERYONE ASSUMED
      </TopTag>
    </GridBackground>
  );
};

/** 107: the review stamp: CHECKED, then it flips to SEEN. */
const Shot107: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(107);
  const flip = beatAt(107, 0);
  const t = ramp(f, flip - 8, flip + 8, 0, 1, Easing.inOut(Easing.cubic));
  const sy = Math.abs(Math.cos(t * Math.PI));
  return (
    <AbsoluteFill style={{ background: "#e9e2cf" }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06}>
        <AbsoluteFill style={{ opacity: 0.35, filter: "invert(1) hue-rotate(180deg) saturate(0.2)" }}>
          <Blueprint />
        </AbsoluteFill>
        <AbsoluteFill style={{ scale: `1 ${Math.max(0.02, sy)}`, transformOrigin: "50% 50%" }}>
          <ReviewStamp at={6} text={t < 0.5 ? "CHECKED" : "SEEN"} sub="" x={960} y={480} size={1.6} rotate={-6} />
        </AbsoluteFill>
      </SlowZoom>
    </AbsoluteFill>
  );
};

/** 109: the roof folder; every atrium connection lights up; filed as a roof problem. */
const Shot109: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(109);
  const filed = beatAt(109, 0);
  const every = at(109, "S145:every");
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04}>
        <div style={{ position: "absolute", left: -200, top: 40, width: 1920, height: 1080, scale: "0.72" }}>
          <AtriumSection walkways={1} roofLabel={1} allConn={ramp(f, every - 6, every + 40, 0, 1, Easing.linear) * (1 - 0.7 * ramp(f, filed, filed + 14))} />
        </div>
        <div style={{ position: "absolute", left: 1480, top: 560, width: 520, height: 380, translate: "-50% -50%", background: "#c9a86a", border: `4px solid ${INK}`, borderRadius: 10, boxShadow: "12px 14px 0 rgba(0,0,0,0.35)" }}>
          <div style={{ position: "absolute", left: 30, top: -52, width: 200, height: 54, background: "#c9a86a", border: `4px solid ${INK}`, borderBottom: "none", borderRadius: "10px 10px 0 0", fontFamily: fonts.mono, fontWeight: 700, fontSize: 30, letterSpacing: 6, display: "flex", alignItems: "center", justifyContent: "center", color: "#2a2216" }}>
            ROOF
          </div>
          <div style={{ position: "absolute", left: 30, top: 40, fontFamily: fonts.mono, fontSize: 24, letterSpacing: 3, color: "#4a3c22" }}>CONSTRUCTION INCIDENT · 1979</div>
        </div>
        <ReviewStamp at={filed} text="FILED" sub="ROOF PROBLEM" x={1480} y={600} size={0.7} rotate={-8} />
      </SlowZoom>
      <TopTag from={filed + 6} color={colors.load}>
        "A ROOF PROBLEM"
      </TopTag>
    </Blueprint>
  );
};

/** 111: load over time: a flat line of normal days, then one spike. */
const Shot111: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(111);
  const worst = beatAt(111, 0);
  const draw = ramp(f, 4, worst - 10, 0, 1, Easing.linear);
  const X0 = 260;
  const X1 = 1660;
  const base = 700;
  const pts: [number, number][] = [];
  for (let i = 0; i <= 140; i++) {
    const x = X0 + ((X1 - X0) * i) / 140;
    const spike = i >= 128 && i <= 134 ? Math.sin(((i - 128) / 6) * Math.PI) * 360 : 0;
    pts.push([x, base - 30 * Math.abs(Math.sin(i * 1.7) * Math.cos(i * 0.6)) - spike]);
  }
  const n = Math.max(2, Math.round(pts.length * draw));
  const red = ramp(f, worst, worst + 8);
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05} origin="80% 55%">
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          <line x1={X0} y1={260} x2={X0} y2={base + 40} stroke={colors.lineDim} strokeWidth={3} />
          <line x1={X0} y1={base + 40} x2={X1 + 40} y2={base + 40} stroke={colors.lineDim} strokeWidth={3} />
          <text x={X0 - 20} y={280} fill={colors.line} fontFamily={fonts.mono} fontSize={28} textAnchor="end">
            LOAD
          </text>
          <text x={X1 + 40} y={base + 90} fill={colors.line} fontFamily={fonts.mono} fontSize={28} textAnchor="end">
            DAYS →
          </text>
          <polyline points={pts.slice(0, n).map((p) => p.join(",")).join(" ")} fill="none" stroke={colors.line} strokeWidth={5} strokeLinejoin="round" />
          {n >= 135 ? <polyline points={pts.slice(127, 136).map((p) => p.join(",")).join(" ")} fill="none" stroke={colors.overload} strokeWidth={8} opacity={red} strokeLinejoin="round" /> : null}
          <text x={pts[131][0]} y={pts[131][1] - 30} fill={colors.overload} fontFamily={fonts.mono} fontWeight={700} fontSize={34} textAnchor="middle" opacity={red}>
            FRIDAY NIGHT
          </text>
        </svg>
      </SlowZoom>
      <TopTag from={at(111, "S149:average") - 4}>NOT THE AVERAGE DAY</TopTag>
      <TopTag from={worst + 4} top={190} color={colors.overload} size={44}>
        THE WORST ONE
      </TopTag>
    </Blueprint>
  );
};

/** 112: the walkways on a Friday night, warm light, people on the rails. */
const Shot112: React.FC = () => {
  const d = shotLen(112);
  return <AtriumShot d={d} mood="evening" dancers={44} band onWalkways={48} from={{ position: [15, 3, 12], target: [-5, 7, -2], fov: 56 }} to={{ position: [13, 3.4, 9], target: [-5, 7.6, -3], fov: 54 }} />;
};

/** 113: back to the rope: two grips, then the belt. */
const Shot113: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(113);
  const b1 = beatAt(113, 0);
  const b2 = beatAt(113, 1);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04}>
        <Rope meters={ramp(f, b1, b1 + 12)} letGo={ramp(f, b2 - 12, b2 + 4)} belt={ramp(f, b2, b2 + 24)} />
      </SlowZoom>
      <SideTag from={6}>THE ROPE</SideTag>
    </GridBackground>
  );
};

/** 114: same rope, same people, twice the load on one grip. */
const Shot114: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(114);
  const l2 = beatAt(114, 0);
  const l3 = beatAt(114, 1);
  const line = (text: string, from: number, top: number, color: string, size = 54) => (
    <div style={{ position: "absolute", left: 1400, top, fontFamily: fonts.mono, fontWeight: 700, fontSize: size, letterSpacing: 3, color, opacity: ramp(f, from, from + 10), translate: `${(1 - ramp(f, from, from + 10)) * 20}px 0px`, maxWidth: 470, lineHeight: 1.2 }}>{text}</div>
  );
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.04} to={1.08}>
        <Rope belt={1} meters={1} ropeGlow={ramp(f, l3, l3 + 10) * 0.6} />
      </SlowZoom>
      {line("SAME ROPE.", 2, 400, colors.white, 46)}
      {line("SAME PEOPLE.", l2, 480, colors.white, 46)}
      {line("TWICE THE LOAD ON ONE GRIP", l3, 580, colors.overload, 44)}
    </GridBackground>
  );
};

export const CH10: Record<number, React.FC> = {
  100: Shot100, 101: Shot101, 102: Shot102, 103: Shot103, 104: Shot104, 105: Shot105, 106: Shot106, 107: Shot107,
  108: Shot108, 109: Shot109, 110: Shot110, 111: Shot111, 112: Shot112, 113: Shot113, 114: Shot114,
};
