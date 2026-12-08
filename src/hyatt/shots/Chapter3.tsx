import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import { GridBackground, lerp, SlowZoom } from "../../grid/ui";
import { BoxBeam, RodDiagram, Rope } from "../diagrams";
import { colors, fonts } from "../theme";
import { at, beatAt, Blueprint, ramp, shotLen, SideTag, Tag, TopTag } from "./common";

/** 21: blueprint draws on: ORIGINAL DESIGN. */
const Shot21: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(21);
  return (
    <Blueprint style={{ opacity: ramp(f, 0, 8) }}>
      <SlowZoom durationInFrames={d} from={0.9} to={0.93} origin="50% 96%">
        <RodDiagram frame={ramp(f, 4, 50)} rod={0} nuts={0} title="ORIGINAL DESIGN" titleOpacity={ramp(f, 30, 44)} />
      </SlowZoom>
      <TopTag from={10}>ORIGINAL DESIGN</TopTag>
    </Blueprint>
  );
};

/** 22: one long rod from the roof, through the 4th-floor beam, on through the 2nd-floor beam. */
const Shot22: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(22);
  const b = beatAt(22, 0);
  const kept = at(22, "S29:kept");
  const rod = f < kept ? ramp(f, at(22, "S28:came"), at(22, "S28:roof") + 10, 0, 0.47) : ramp(f, kept, at(22, "S29:below"), 0.47, 1);
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={0.93} to={0.98} origin="50% 96%">
        <RodDiagram rod={rod} nuts={0} title="ORIGINAL DESIGN" rodGlow={ramp(f, 0, 10) * (1 - ramp(f, d - 30, d))} />
      </SlowZoom>
      {f >= b ? <TopTag from={b + 4}>ONE CONTINUOUS ROD</TopTag> : null}
    </Blueprint>
  );
};

/** 23: a nut under each beam. */
const Shot23: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(23);
  const nut = at(23, "S30:nut");
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={0.98} to={1.1} origin="50% 60%">
        <RodDiagram nuts={ramp(f, nut - 4, nut + 10)} focus4={0} title="ORIGINAL DESIGN" />
      </SlowZoom>
      <TopTag from={nut}>A NUT UNDER EACH BEAM</TopTag>
    </Blueprint>
  );
};

/** 24: the rope: two people hanging from the same rope; their grips. */
const Shot24: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(24);
  const b = beatAt(24, 0);
  return (
    <GridBackground>
      <AbsoluteFill style={{ opacity: ramp(f, 0, 10) }}>
        <SlowZoom durationInFrames={d} from={1.0} to={1.05} origin="47% 55%">
          <Rope meters={ramp(f, b, b + 12)} />
        </SlowZoom>
      </AbsoluteFill>
      <SideTag from={8}>THE ROPE</SideTag>
    </GridBackground>
  );
};

/** 25: the rope carries both; each grip carries only its own person. */
const Shot25: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(25);
  const b = beatAt(25, 0);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.05} to={1.1} origin="47% 55%">
        <Rope meters={1} ropeGlow={ramp(f, 4, 16) * (1 - ramp(f, b, b + 12))} />
      </SlowZoom>
      <SideTag from={6} color={colors.load}>
        {f < b ? "ROPE: CARRIES BOTH" : "EACH GRIP: 1×"}
      </SideTag>
    </GridBackground>
  );
};

/** 26: rope and blueprint side by side: each nut holds one walkway. */
const Shot26: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(26);
  const b1 = beatAt(26, 0);
  const b2 = beatAt(26, 1);
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04}>
        <div style={{ position: "absolute", left: -120, top: 120, width: 1920, height: 1080, scale: "0.62", transformOrigin: "0 0", opacity: 0.95 }}>
          <Rope meters={1} />
        </div>
        <div style={{ position: "absolute", left: 640, top: 140, width: 1920, height: 1080, scale: "0.66", transformOrigin: "0 0" }}>
          <RodDiagram load4={ramp(f, b1, b1 + 12)} load2={ramp(f, b2, b2 + 12)} focus4={0} labels={1} />
        </div>
      </SlowZoom>
      <TopTag from={4}>ORIGINAL</TopTag>
      <div style={{ position: "absolute", right: 120, bottom: 190, display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-end" }}>
        <Tag from={b1 + 4} size={34} color={colors.load}>
          4TH-FLOOR NUT: 1 WALKWAY
        </Tag>
        {f >= b2 ? (
          <Tag from={b2 + 4} size={34} color={colors.load}>
            2ND-FLOOR NUT: 1 WALKWAY
          </Tag>
        ) : null}
      </div>
    </Blueprint>
  );
};

/** 27: both loads travel up the rod to the roof. */
const Shot27: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(27);
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={0.92} to={0.96} origin="50% 96%">
        <RodDiagram load4={1 - ramp(f, 10, 22)} load2={1 - ramp(f, 10, 22)} up={ramp(f, 10, 70) < 1 ? ramp(f, 10, 70) : 1.01} rodGlow={ramp(f, 6, 20)} />
      </SlowZoom>
      <TopTag from={6}>THE ROD CARRIES BOTH</TopTag>
    </Blueprint>
  );
};

/** 28: push toward the 4th-floor nut; a question mark. */
const Shot28: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(28);
  const c = at(28, "S39:catch");
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.0} to={1.7} origin="50% 47%">
        <RodDiagram focus4={ramp(f, c, c + 14)} labels={0.5} />
      </SlowZoom>
      <TopTag from={c + 4} color={colors.warm}>
        ONE CATCH
      </TopTag>
    </Blueprint>
  );
};

/** 29: cutaway of the connection: nut, washer, beam; then it turns into a rough sketch. */
const Shot29: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(29);
  const b = beatAt(29, 0);
  const nut = at(29, "S40:nut");
  const washer = at(29, "S40:washer");
  const beam = at(29, "S40:beam");
  const sk = ramp(f, b - 6, b + 8);
  return (
    <AbsoluteFill>
      <Blueprint style={{ opacity: 1 - sk }}>
        <SlowZoom durationInFrames={d} from={1.0} to={1.08} origin="50% 70%">
          <BoxBeam labels={ramp(f, beam, beam + 10)} />
          <div style={{ position: "absolute", left: 1090, top: 770, display: "flex", flexDirection: "column", gap: 10 }}>
            <Tag from={washer} size={34}>
              ← WASHER
            </Tag>
            <Tag from={nut} size={34}>
              ← NUT
            </Tag>
          </div>
        </SlowZoom>
      </Blueprint>
      {sk > 0 ? (
        <AbsoluteFill style={{ opacity: sk, background: "#ece5d2" }}>
          <SlowZoom durationInFrames={d - b + 6} from={1.0} to={1.04}>
            <AbsoluteFill style={{ filter: "grayscale(1) contrast(1.2)", mixBlendMode: "multiply", opacity: 0.75 }}>
              <BoxBeam labels={0} />
            </AbsoluteFill>
            <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
              <path d="M1180,760 q60,-40 140,-10 q60,20 120,-20" stroke="#3a3a3a" strokeWidth={5} fill="none" />
              <text x={1200} y={860} fontFamily={fonts.serif} fontStyle="italic" fontSize={64} fill="#3a3a3a">
                detail: by others?
              </text>
            </svg>
          </SlowZoom>
          <TopTag from={b + 4} color={colors.overload}>
            SKETCHED, NOT DESIGNED
          </TopTag>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/* ---------------- two desks: engineers and fabricator ---------------- */

export const Desk: React.FC<{ x: number; label: string; sub: string; color: string }> = ({ x, label, sub, color }) => (
  <div style={{ position: "absolute", left: x, top: 560, width: 560, translate: "-50% 0" }}>
    <div style={{ height: 34, background: "#6b4a32", border: "3px solid #1a1a1a", borderRadius: 4 }} />
    <div style={{ display: "flex", justifyContent: "space-between", padding: "0 30px" }}>
      <div style={{ width: 26, height: 180, background: "#4f3524", border: "3px solid #1a1a1a" }} />
      <div style={{ width: 26, height: 180, background: "#4f3524", border: "3px solid #1a1a1a" }} />
    </div>
    <div style={{ position: "absolute", top: -170, left: 60, width: 150, height: 150, background: "#2b2f38", border: "3px solid #111", borderRadius: 10 }}>
      <div style={{ margin: 14, height: 90, background: color, opacity: 0.5, borderRadius: 4 }} />
    </div>
    <div style={{ position: "absolute", top: 260, width: "100%", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, letterSpacing: 4, color }}>
      {label}
      <div style={{ fontSize: 24, letterSpacing: 3, opacity: 0.7, color: colors.white, marginTop: 6 }}>{sub}</div>
    </div>
  </div>
);

/** The connection sketch sheet at (x, y). */
export const SketchSheet: React.FC<{ x: number; y: number; rot?: number; owner?: string; ownerOpacity?: number }> = ({ x, y, rot = 0, owner, ownerOpacity = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: 220, height: 280, translate: "-50% -50%", rotate: `${rot}deg`, background: "#efe9da", border: "3px solid #1a1a1a", boxShadow: "6px 8px 0 rgba(0,0,0,0.35)", padding: 16, fontFamily: fonts.mono, fontSize: 18, color: "#2a2a2a" }}>
    <div style={{ fontWeight: 600 }}>CONNECTION</div>
    <div style={{ fontWeight: 600 }}>DETAIL</div>
    <svg width={186} height={150} viewBox="0 0 186 150" style={{ marginTop: 10 }}>
      <rect x={40} y={40} width={106} height={40} fill="none" stroke="#3a3a3a" strokeWidth={3} />
      <line x1={93} y1={0} x2={93} y2={120} stroke="#3a3a3a" strokeWidth={4} />
      <rect x={78} y={84} width={30} height={16} fill="none" stroke="#3a3a3a" strokeWidth={3} />
      <text x={110} y={140} fontSize={26} fill={colors.overload} fontFamily={fonts.serif}>
        ??
      </text>
    </svg>
    {owner ? <div style={{ position: "absolute", bottom: 10, left: 16, color: colors.overload, fontWeight: 600, opacity: ownerOpacity }}>{owner}</div> : null}
  </div>
);

export const DESK_L = 500;
export const DESK_R = 1420;

/** Thought / speech bubble. */
export const Bubble: React.FC<{ x: number; y: number; text: string; p: number; tail?: "left" | "right"; width?: number }> = ({ x, y, text, p, tail = "left", width = 620 }) => (
  <div style={{ position: "absolute", left: x, top: y, width, translate: "-50% -50%", opacity: p, scale: String(lerp(0.85, 1, p)) }}>
    <div style={{ background: colors.white, color: colors.ink, border: "4px solid #1a1a1a", borderRadius: 40, padding: "22px 34px", fontFamily: fonts.serif, fontWeight: 600, fontSize: 46, textAlign: "center", lineHeight: 1.15 }}>{text}</div>
    <div style={{ position: "absolute", bottom: -26, [tail]: 90, width: 40, height: 40, background: colors.white, border: "4px solid #1a1a1a", borderTop: "none", borderLeft: tail === "left" ? "4px solid #1a1a1a" : "none", borderRight: tail === "right" ? "4px solid #1a1a1a" : "none", rotate: "45deg" }} />
  </div>
);

/** 30: the sketch slides from the engineers' desk to the fabricator's. */
const Shot30: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(30);
  const go = at(30, "S42:fabricator");
  const t = ramp(f, go - 30, go + 10, 0, 1, Easing.inOut(Easing.cubic));
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04}>
        <Desk x={DESK_L} label="ENGINEERS" sub="STRUCTURAL DESIGN" color={colors.line} />
        <Desk x={DESK_R} label="FABRICATOR" sub="STEEL SHOP" color={colors.warm} />
        <SketchSheet x={lerp(DESK_L + 120, DESK_R + 120, t)} y={lerp(470, 470, t) - Math.sin(t * Math.PI) * 140} rot={lerp(-6, 5, t)} />
      </SlowZoom>
      <TopTag from={go + 6} size={42} color={colors.warm}>
        "THE FABRICATOR WILL WORK IT OUT"
      </TopTag>
    </GridBackground>
  );
};

/** 31: the fabricator assumes the engineers did. */
const Shot31: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(31);
  const e = at(31, "S43:engineers");
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.04} to={1.07}>
        <Desk x={DESK_L} label="ENGINEERS" sub="STRUCTURAL DESIGN" color={colors.line} />
        <Desk x={DESK_R} label="FABRICATOR" sub="STEEL SHOP" color={colors.warm} />
        <SketchSheet x={DESK_R + 120} y={470} rot={5} />
        <Bubble x={DESK_R - 120} y={250} text="The engineers worked it out." p={ramp(f, e - 10, e + 4)} tail="right" width={560} />
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          <path d={`M${DESK_R - 380},${250} Q${960},${120} ${DESK_L + 120},${340}`} stroke={colors.white} strokeWidth={5} fill="none" strokeDasharray="16 12" opacity={ramp(f, e + 6, e + 20)} />
        </svg>
      </SlowZoom>
    </GridBackground>
  );
};

/** 32: the sketch floats in the gap between the desks. */
const Shot32: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(32);
  const t = ramp(f, 0, 24, 0, 1, Easing.inOut(Easing.cubic));
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.07} to={1.2} origin="50% 45%">
        <Desk x={DESK_L} label="ENGINEERS" sub="STRUCTURAL DESIGN" color={colors.line} />
        <Desk x={DESK_R} label="FABRICATOR" sub="STEEL SHOP" color={colors.warm} />
        <SketchSheet x={lerp(DESK_R + 120, 960, t)} y={lerp(470, 430, t) + Math.sin(f / 12) * 8} rot={lerp(5, 0, t) + Math.sin(f / 15) * 2} />
      </SlowZoom>
      <TopTag from={10} color={colors.overload}>
        THE GAP
      </TopTag>
    </GridBackground>
  );
};

export const CH3: Record<number, React.FC> = { 21: Shot21, 22: Shot22, 23: Shot23, 24: Shot24, 25: Shot25, 26: Shot26, 27: Shot27, 28: Shot28, 29: Shot29, 30: Shot30, 31: Shot31, 32: Shot32 };
