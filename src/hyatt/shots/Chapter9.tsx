import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import { lerp, SlowZoom } from "../../grid/ui";
import { ReviewStamp } from "../diagrams";
import { colors, fonts } from "../theme";
import { Bubble } from "./Chapter3";
import { at, beatAt, ramp, shotLen, TopTag } from "./common";

const INK = "#1d1d1d";
const DESK_BG = `radial-gradient(ellipse at 50% 45%, #5a3d2a 0%, #3b281b 70%, #24180f 100%)`;

/** A professional engineer's license card. */
const License: React.FC<{ name: string; x: number; y: number; rot?: number; scale?: number }> = ({ name, x, y, rot = 0, scale = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: 560, height: 340, translate: "-50% -50%", rotate: `${rot}deg`, scale: String(scale), background: "#f1ecdc", border: `4px solid ${INK}`, borderRadius: 14, boxShadow: "10px 12px 0 rgba(0,0,0,0.35)", padding: "26px 34px", boxSizing: "border-box", fontFamily: fonts.mono, color: INK }}>
    <div style={{ fontSize: 20, letterSpacing: 3 }}>STATE OF MISSOURI</div>
    <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 40, marginTop: 6 }}>Professional Engineer</div>
    <div style={{ height: 3, background: INK, margin: "14px 0 22px" }} />
    <div style={{ fontSize: 34, fontWeight: 600, letterSpacing: 2 }}>{name}</div>
    <div style={{ height: 10, width: "60%", background: "#cfc8b6", marginTop: 22 }} />
    <div style={{ height: 10, width: "40%", background: "#cfc8b6", marginTop: 12 }} />
    <div style={{ position: "absolute", right: 30, bottom: 26, width: 86, height: 86, borderRadius: "50%", border: `4px double ${colors.blue}`, opacity: 0.7 }} />
  </div>
);

const Licenses: React.FC = () => (
  <>
    <License name="DANIEL DUNCAN" x={640} y={520} rot={-5} />
    <License name="JACK D. GILLUM" x={1280} y={540} rot={4} />
  </>
);

/** 93: two license cards on a desk. */
const Shot93: React.FC = () => {
  const d = shotLen(93);
  return (
    <AbsoluteFill style={{ background: DESK_BG }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06}>
        <Licenses />
      </SlowZoom>
      <TopTag from={at(93, "S117:licenses") - 6}>LICENSES</TopTag>
    </AbsoluteFill>
  );
};

/** 94: the Missouri board hearing; the names appear in turn. */
const Shot94: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(94);
  const rows: [string, string, number][] = [
    ["DANIEL DUNCAN", "PROJECT ENGINEER", at(94, "S118:duncan")],
    ["JACK D. GILLUM", "ENGINEER OF RECORD", at(94, "S118:gillum")],
    ["THEIR FIRM", "G.C.E. INTERNATIONAL", at(94, "S118:firm")],
  ];
  const g = at(94, "S118:grossly");
  return (
    <AbsoluteFill style={{ background: colors.blueDeep }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <div style={{ position: "absolute", left: 960, top: 560, width: 1240, height: 700, translate: "-50% -50%", background: "#f1ecdc", border: `4px solid ${INK}`, boxShadow: "14px 16px 0 rgba(0,0,0,0.35)", padding: "44px 70px", boxSizing: "border-box", fontFamily: fonts.mono, color: INK }}>
          <div style={{ fontSize: 26, letterSpacing: 4 }}>MISSOURI BOARD · ARCHITECTS, PROFESSIONAL ENGINEERS & LAND SURVEYORS</div>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 60, marginTop: 10 }}>Findings · 1984</div>
          <div style={{ height: 4, background: INK, margin: "18px 0 26px" }} />
          {rows.map(([name, role, from]) => {
            const p = ramp(f, from - 4, from + 10);
            return (
              <div key={name} style={{ display: "flex", alignItems: "baseline", gap: 30, marginTop: 20, opacity: p, translate: `${(1 - p) * -20}px 0px` }}>
                <div style={{ width: 460, fontSize: 42, fontWeight: 700, letterSpacing: 2 }}>{name}</div>
                <div style={{ fontSize: 28, letterSpacing: 3, color: "#5a5446" }}>{role}</div>
              </div>
            );
          })}
          <div style={{ marginTop: 44, fontSize: 40, fontWeight: 700, letterSpacing: 4, color: colors.stamp, opacity: ramp(f, g, g + 10) }}>FOUND: GROSSLY NEGLIGENT</div>
        </div>
      </SlowZoom>
      <TopTag from={6} size={44}>
        1984
      </TopTag>
    </AbsoluteFill>
  );
};

/** 95: REVOKED across the license cards. */
const Shot95: React.FC = () => {
  const d = shotLen(95);
  const r = at(95, "S119:revoked");
  return (
    <AbsoluteFill style={{ background: DESK_BG }}>
      <SlowZoom durationInFrames={d} from={1.06} to={1.1}>
        <Licenses />
        <ReviewStamp at={r - 2} text="REVOKED" sub="MISSOURI" x={960} y={540} size={1.3} rotate={-10} />
      </SlowZoom>
    </AbsoluteFill>
  );
};

/** 96: an appeal folder, stamped DENIED. */
const Shot96: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(96);
  const p = ramp(f, 0, 14, 0, 1, Easing.out(Easing.cubic));
  return (
    <AbsoluteFill style={{ background: DESK_BG }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04}>
        <div style={{ position: "absolute", left: 960, top: lerp(1300, 560, p), width: 900, height: 580, translate: "-50% -50%", background: "#c9a86a", border: `4px solid ${INK}`, borderRadius: 10, boxShadow: "12px 14px 0 rgba(0,0,0,0.35)" }}>
          <div style={{ position: "absolute", left: 40, top: -58, width: 300, height: 60, background: "#c9a86a", border: `4px solid ${INK}`, borderBottom: "none", borderRadius: "10px 10px 0 0", fontFamily: fonts.mono, fontWeight: 700, fontSize: 34, letterSpacing: 6, display: "flex", alignItems: "center", justifyContent: "center", color: "#2a2216" }}>
            APPEAL
          </div>
        </div>
        <ReviewStamp at={at(96, "S120:lost") - 4} text="DENIED" sub="APPEAL" x={960} y={560} size={1.2} rotate={-8} />
      </SlowZoom>
      <TopTag from={at(96, "S120:lost")}>APPEALS LOST</TopTag>
    </AbsoluteFill>
  );
};

/** 97: the firm's side of the argument (paraphrased); the bubble shrinks away. */
const Shot97: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(97);
  const away = beatAt(97, 0);
  const p = ramp(f, at(97, "S121:personally") - 10, at(97, "S121:personally") + 6) * (1 - ramp(f, away, away + 16));
  return (
    <AbsoluteFill style={{ background: colors.blueDeep }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04}>
        <Bubble x={960} y={460} width={980} p={p} text="I didn't personally do the work." />
        <div style={{ position: "absolute", top: 600, width: "100%", textAlign: "center", fontFamily: fonts.mono, fontSize: 26, letterSpacing: 4, color: colors.steelLight, opacity: p }}>
          GILLUM'S ARGUMENT, PARAPHRASED
        </div>
      </SlowZoom>
      <TopTag from={10} size={44}>
        HIS DEFENSE
      </TopTag>
    </AbsoluteFill>
  );
};

/** 98: the drawing's title block; ENGINEER OF RECORD highlights, the seal presses on. */
const Shot98: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(98);
  const seal = beatAt(98, 0);
  const push = beatAt(98, 1);
  const hl = ramp(f, 6, 18);
  const sp = ramp(f, seal - 4, seal + 6, 0, 1, Easing.out(Easing.cubic));
  const zoom = 1 + 0.25 * ramp(f, push, d, 0, 1, Easing.inOut(Easing.cubic));
  return (
    <AbsoluteFill style={{ background: "#e9e2cf" }}>
      <AbsoluteFill style={{ scale: String(zoom), transformOrigin: "66% 62%" }}>
        {/* drawing sheet lines */}
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          <rect x={80} y={60} width={1760} height={960} fill="none" stroke={INK} strokeWidth={5} />
          {Array.from({ length: 9 }, (_, i) => (
            <line key={i} x1={160} y1={180 + i * 44} x2={160 + 600 + ((i * 73) % 300)} y2={180 + i * 44} stroke="#b9b1a0" strokeWidth={8} />
          ))}
        </svg>
        {/* title block */}
        <div style={{ position: "absolute", left: 980, top: 520, width: 860, height: 500, border: `5px solid ${INK}`, background: "#efe8d6", fontFamily: fonts.mono, color: INK }}>
          {[
            ["PROJECT", "HYATT REGENCY · KANSAS CITY"],
            ["SHEET", "STRUCTURAL"],
          ].map(([k, v]) => (
            <div key={k} style={{ display: "flex", borderBottom: `3px solid ${INK}`, padding: "14px 22px", fontSize: 26 }}>
              <div style={{ width: 170, opacity: 0.7 }}>{k}</div>
              <div style={{ fontWeight: 600 }}>{v}</div>
            </div>
          ))}
          <div style={{ display: "flex", padding: "18px 22px", fontSize: 30, background: `rgba(212,162,58,${0.45 * hl})`, borderBottom: `3px solid ${INK}` }}>
            <div style={{ fontWeight: 700, letterSpacing: 2 }}>ENGINEER OF RECORD</div>
          </div>
          <div style={{ position: "absolute", left: 22, bottom: 30, fontFamily: fonts.mono, fontSize: 24, opacity: 0.7 }}>SEAL</div>
          <div style={{ position: "absolute", left: 300, top: 220, width: 230, height: 230, borderRadius: "50%", border: `8px double ${colors.blue}`, color: colors.blue, display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center", fontSize: 22, fontWeight: 700, letterSpacing: 2, lineHeight: 1.3, opacity: sp, scale: String(lerp(1.5, 1, sp)), rotate: "-8deg" }}>
            PROFESSIONAL
            <br />
            ENGINEER
            <br />
            MISSOURI
          </div>
        </div>
      </AbsoluteFill>
      <TopTag from={8}>ENGINEER OF RECORD</TopTag>
      <TopTag from={seal + 4} top={190} size={40} color={colors.warm}>
        HIS SEAL
      </TopTag>
      <TopTag from={push + 4} top={270} size={40} color={colors.overload}>
        HIS RESPONSIBILITY
      </TopTag>
    </AbsoluteFill>
  );
};

/** 99: stacks of legal files; a total rolls up. */
const Shot99: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(99);
  const m = at(99, "S126:million");
  const v = Math.round(140 * ramp(f, 10, m + 4, 0, 1, Easing.out(Easing.cubic)));
  return (
    <AbsoluteFill style={{ background: DESK_BG }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        {[360, 620, 1300, 1560].map((x, k) => (
          <div key={x} style={{ position: "absolute", left: x, bottom: 140, translate: "-50% 0", display: "flex", flexDirection: "column-reverse" }}>
            {Array.from({ length: 6 + (k % 2) * 3 }, (_, i) => {
              const p = ramp(f, i * 3 + k * 4, i * 3 + k * 4 + 8);
              return <div key={i} style={{ width: 240, height: 44, marginTop: -2, background: i % 2 ? "#c9a86a" : "#d7b97c", border: `3px solid ${INK}`, opacity: p, translate: `${((i * 13) % 20) - 10}px ${(1 - p) * -40}px` }} />;
            })}
          </div>
        ))}
        <div style={{ position: "absolute", left: 960, top: 320, translate: "-50% -50%", fontFamily: fonts.mono, fontWeight: 700, fontSize: 130, color: colors.white, letterSpacing: 4, whiteSpace: "nowrap", textShadow: "0 6px 0 rgba(0,0,0,0.4)" }}>~${v} MILLION</div>
        <div style={{ position: "absolute", left: 960, top: 440, translate: "-50% -50%", fontFamily: fonts.mono, fontSize: 36, color: colors.warm, letterSpacing: 6, opacity: ramp(f, m, m + 12) }}>IN SETTLEMENTS</div>
      </SlowZoom>
    </AbsoluteFill>
  );
};

export const CH9: Record<number, React.FC> = { 93: Shot93, 94: Shot94, 95: Shot95, 96: Shot96, 97: Shot97, 98: Shot98, 99: Shot99 };
