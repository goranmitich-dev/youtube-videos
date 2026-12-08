import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import { rand } from "../../gimli/three/toon";
import { clamp, GridBackground, lerp, SlowZoom } from "../../grid/ui";
import { B2_Y, B4_Y, ReviewStamp, RodDiagram, Rope, ROD2_X, ROD_X } from "../diagrams";
import { colors, fonts } from "../theme";
import { Bubble, Desk, DESK_L, DESK_R } from "./Chapter3";
import { at, beatAt, Blueprint, ramp, shotLen, SideTag, TopTag } from "./common";

/* ---------------- steel shop ---------------- */

const SteelShop: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #1a1e27 0%, #2a2f3a 60%, #3a3d44 100%)" }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
        {/* roof trusses and skylights */}
        {Array.from({ length: 7 }, (_, i) => (
          <g key={i}>
            <path d={`M${i * 320 - 60},160 L${i * 320 + 100},60 L${i * 320 + 260},160`} stroke="#4a505c" strokeWidth={10} fill="none" />
            <rect x={i * 320 + 40} y={84} width={120} height={40} fill="#3e5670" opacity={0.6} />
          </g>
        ))}
        {/* gantry crane beam */}
        <rect x={0} y={200} width={1920} height={46} fill={colors.orange} stroke="#111" strokeWidth={4} />
        {Array.from({ length: 24 }, (_, i) => (
          <line key={i} x1={i * 80} y1={200} x2={i * 80 + 40} y2={246} stroke="#111" strokeWidth={4} opacity={0.5} />
        ))}
        <rect x={1180} y={246} width={60} height={50} fill="#2b2f38" />
        <line x1={1210} y1={296} x2={1210} y2={420} stroke="#111" strokeWidth={5} />
        {/* racks of long rods */}
        {[560, 680, 800].map((y, r) => (
          <g key={y}>
            {[200, 700, 1200, 1700].map((x) => (
              <rect key={x} x={x - 14} y={y} width={28} height={1000 - y} fill="#4a505c" stroke="#111" strokeWidth={3} />
            ))}
            {Array.from({ length: 6 }, (_, i) => (
              <rect key={i} x={40} y={y - 10 - i * 12} width={1840} height={9} rx={4} fill={i === 2 && r === 1 ? colors.steelLight : "#8a96a3"} stroke="#111" strokeWidth={2} />
            ))}
          </g>
        ))}
        {/* welding sparks, far right */}
        {Array.from({ length: 40 }, (_, i) => {
          const t = ((f * 1.4 + i * 7) % 30) / 30;
          const a = rand(i) * Math.PI - Math.PI;
          const v = 60 + rand(i + 9) * 120;
          return <circle key={i} cx={1650 + Math.cos(a) * v * t} cy={470 + Math.sin(a) * v * t + 200 * t * t} r={3} fill="#ffd27a" opacity={1 - t} />;
        })}
        <circle cx={1650} cy={470} r={26 + Math.sin(f / 2) * 6} fill="#fff1c4" opacity={0.7} />
        <rect x={0} y={1000} width={1920} height={80} fill="#24272e" />
      </svg>
    </AbsoluteFill>
  );
};

/** 33: Havens Steel, the fabricator's shop. */
const Shot33: React.FC = () => {
  const d = shotLen(33);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06}>
        <SteelShop />
      </SlowZoom>
      <TopTag from={8} color={colors.warm}>
        HAVENS STEEL · FABRICATOR
      </TopTag>
    </AbsoluteFill>
  );
};

/** 34: track along one very long rod. */
const Shot34: React.FC = () => {
  const d = shotLen(34);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.8} to={1.8} origin="30% 62%" pan={[-420, 0]}>
        <SteelShop />
      </SlowZoom>
      <TopTag from={10}>LONG RODS</TopTag>
    </AbsoluteFill>
  );
};

const NUT4 = B4_Y + 64; // top of the 4th-floor washer
const ROD_END = B2_Y + 64 + 60;

/** Threads drawn along the rod between y0 and y1 (0..1 drawn). */
const Threads: React.FC<{ y0: number; y1: number; p: number; x?: number }> = ({ y0, y1, p, x = ROD_X }) => {
  const n = Math.floor((y1 - y0) / 12);
  return (
    <g stroke="#f2c230" strokeWidth={3}>
      {Array.from({ length: Math.floor(n * clamp(p)) }, (_, i) => (
        <line key={i} x1={x - 9} y1={y0 + i * 12 + 6} x2={x + 9} y2={y0 + i * 12} />
      ))}
    </g>
  );
};

/** 35: threads along a long stretch of the rod. */
const Shot35: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(35);
  const th = at(35, "S47:threads");
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={0.95} to={1.1} origin="50% 62%">
        <RodDiagram nuts={0} labels={0.8} focus4={ramp(f, 10, 24) * (1 - ramp(f, th, th + 10))} />
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          <Threads y0={NUT4 + 40} y1={ROD_END} p={ramp(f, th, th + 50)} />
          <line x1={ROD_X + 50} y1={NUT4 + 40} x2={ROD_X + 50} y2={lerp(NUT4 + 40, ROD_END, ramp(f, th, th + 50))} stroke="#f2c230" strokeWidth={4} />
        </svg>
      </SlowZoom>
      {f >= th ? <TopTag from={th + 6}>THREADS ALONG THE ROD</TopTag> : null}
    </Blueprint>
  );
};

/** A nut spinning up the thread from the bottom of the rod to the 4th floor, with a turn counter. */
const SpinUp: React.FC<{ t: number; turns: number }> = ({ t, turns }) => {
  const f = useCurrentFrame();
  const y = lerp(ROD_END - 20, NUT4, t);
  const wob = Math.sin(f * 1.3) * 6;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <Threads y0={NUT4 + 40} y1={ROD_END} p={1} />
      <rect x={ROD_X - 24 + wob * 0.2} y={y} width={48} height={30} fill={colors.blueDeep} stroke={colors.line} strokeWidth={3} />
      <line x1={ROD_X - 8 + wob} y1={y} x2={ROD_X - 8 + wob} y2={y + 30} stroke={colors.line} strokeWidth={2} />
      <line x1={ROD_X + 8 + wob} y1={y} x2={ROD_X + 8 + wob} y2={y + 30} stroke={colors.line} strokeWidth={2} />
      <path d={`M${ROD_X + 50},${y + 30} a40,14 0 1 0 0,-28`} stroke={colors.load} strokeWidth={4} fill="none" />
      <g fontFamily={fonts.mono} fontWeight={600}>
        <rect x={1300} y={470} width={420} height={130} fill="rgba(0,0,0,0.7)" stroke={colors.lineDim} strokeWidth={2} />
        <text x={1330} y={520} fill={colors.line} fontSize={30} opacity={0.7}>
          TURNS
        </text>
        <text x={1330} y={585} fill={colors.load} fontSize={64}>
          {Math.floor(turns).toLocaleString("en-US")}
        </text>
      </g>
    </svg>
  );
};

/** 36: every nut spun up over all that thread. */
const Shot36: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(36);
  const t = ramp(f, 6, d + 40, 0, 0.75, Easing.linear);
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.1} to={1.14} origin="50% 62%">
        <RodDiagram nuts={0} labels={0.8} />
        <SpinUp t={t} turns={t * 160} />
      </SlowZoom>
    </Blueprint>
  );
};

/** 37: still spinning; awkward to make and build. */
const Shot37: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(37);
  const t = lerp(0.75 * ((shotLen(36) - 6) / (shotLen(36) + 34)), 1, ramp(f, 0, d, 0, 1, Easing.linear));
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.14} to={1.17} origin="50% 62%">
        <RodDiagram nuts={0} labels={0.8} />
        <SpinUp t={t} turns={t * 160} />
      </SlowZoom>
      <TopTag from={6} color={colors.warm}>
        AWKWARD TO MAKE AND BUILD
      </TopTag>
    </Blueprint>
  );
};

/** 38: PROPOSED CHANGE: the long rod splits into two. */
const Shot38: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(38);
  const b = beatAt(38, 0);
  const split = ramp(f, b, b + 24);
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={0.92} to={0.96} origin="50% 96%">
        <RodDiagram mode={split > 0.5 ? "asbuilt" : "original"} nuts={split > 0.5 ? ramp(f, b + 12, b + 24) : 0} title="PROPOSED CHANGE" titleOpacity={ramp(f, 4, 16)} rodGlow={split > 0 && split < 1 ? 1 : 0} />
      </SlowZoom>
      <TopTag from={6} color={colors.warm}>
        {f < b ? "THE CHANGE" : "TWO RODS INSTEAD OF ONE"}
      </TopTag>
    </Blueprint>
  );
};

/** 39: rod 1: roof to the 4th-floor walkway. */
const Shot39: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(39);
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={0.92} to={0.95} origin="50% 96%">
        <RodDiagram mode="asbuilt" rod={ramp(f, 6, at(39, "S52:stop") + 10)} rod2={0} nuts={ramp(f, at(39, "S52:stop"), at(39, "S52:stop") + 10)} title="AS BUILT" rodGlow={1} />
      </SlowZoom>
      <TopTag from={6}>ROD 1: ROOF → 4TH FLOOR</TopTag>
    </Blueprint>
  );
};

/** 40: rod 2: from the same 4th-floor beam, a few inches over, down to the 2nd. */
const Shot40: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(40);
  const over = at(40, "S53:over");
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={0.95} to={1.0} origin="50% 70%">
        <RodDiagram mode="asbuilt" rod={1} rod2={ramp(f, over - 10, at(40, "S53:down") + 30)} nuts={1} title="AS BUILT" />
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          <g opacity={ramp(f, over - 6, over + 6) * (1 - ramp(f, over + 50, over + 60))}>
            <line x1={ROD_X - 40} y1={B4_Y - 70} x2={ROD2_X} y2={B4_Y - 70} stroke={colors.warm} strokeWidth={4} />
            <text x={ROD_X} y={B4_Y - 84} fill={colors.warm} fontFamily={fonts.mono} fontWeight={600} fontSize={30} textAnchor="middle">
              A FEW INCHES
            </text>
          </g>
        </svg>
      </SlowZoom>
      <TopTag from={6}>ROD 2: 4TH FLOOR → 2ND</TopTag>
    </Blueprint>
  );
};

/** Two drawings side by side. */
const SideBySide: React.FC<{ red?: number; hl?: number; double?: number }> = ({ red = 0, hl = 0, double = 0 }) => (
  <>
    <div style={{ position: "absolute", left: -110, top: 170, width: 1920, height: 1080, scale: "0.62", transformOrigin: "0 0" }}>
      <RodDiagram mode="original" labels={0.8} rodGlow={hl} title="ORIGINAL" />
    </div>
    <div style={{ position: "absolute", left: 850, top: 170, width: 1920, height: 1080, scale: "0.62", transformOrigin: "0 0" }}>
      <RodDiagram mode="asbuilt" labels={0.8} rodGlow={hl} title="AS BUILT" redOutline={red} double={double} load4={double} />
    </div>
  </>
);

/** 41: the same thing? Same rods, same nuts, same walkways. Not the same thing. */
const Shot41: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(41);
  const b1 = beatAt(41, 0);
  const b2 = beatAt(41, 1);
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04}>
        <SideBySide hl={ramp(f, b1, b1 + 10) * (1 - ramp(f, b2 - 10, b2))} red={ramp(f, b2, b2 + 8)} />
      </SlowZoom>
      <TopTag from={6} color={f >= b2 ? colors.overload : colors.white}>
        {f < b2 ? "SAME THING?" : "NOT THE SAME THING"}
      </TopTag>
    </Blueprint>
  );
};

/** 42: back to the rope: the second person lets go and holds the first one's belt. */
const Shot42: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(42);
  const b1 = beatAt(42, 0);
  const b2 = beatAt(42, 1);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04} origin="47% 55%">
        <Rope meters={ramp(f, 0, 10)} letGo={ramp(f, b1 + 10, b1 + 30)} belt={ramp(f, b2 - 10, b2 + 16)} />
      </SlowZoom>
      <SideTag from={6}>{f < b2 ? "THE ROPE" : "HOLDING THE BELT"}</SideTag>
    </GridBackground>
  );
};

/** 43: the rope carries the same total; the top grip now carries both. */
const Shot43: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(43);
  const b = beatAt(43, 0);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.04} to={1.08} origin="47% 40%">
        <Rope belt={1} meters={1} ropeGlow={ramp(f, 4, 14) * (1 - ramp(f, b - 8, b))} />
      </SlowZoom>
      <SideTag from={6} color={f >= b ? colors.overload : colors.load}>
        {f < b ? "ROPE: SAME TOTAL" : "TOP GRIP: 2×"}
      </SideTag>
    </GridBackground>
  );
};

/** 44: as built: the 2nd-floor load goes up rod 2 into the 4th-floor beam, onto the same nut. */
const Shot44: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(44);
  const second = at(44, "S62:entire");
  const up = ramp(f, second, second + 50);
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={0.95} to={1.08} origin="50% 52%">
        <RodDiagram mode="asbuilt" title="AS BUILT" load4={ramp(f, 10, 22)} load2={ramp(f, second - 10, second)} double={ramp(f, second + 40, second + 60)} focus4={ramp(f, 30, 44)} />
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          {up > 0 && up < 1 ? <circle cx={ROD2_X} cy={lerp(B2_Y + 64, B4_Y, up)} r={18} fill={colors.load} opacity={Math.sin(up * Math.PI)} /> : null}
        </svg>
      </SlowZoom>
      <TopTag from={10} color={colors.warm}>
        4TH-FLOOR NUT: BOTH WALKWAYS
      </TopTag>
    </Blueprint>
  );
};

/** 45: the load on that one connection doubles. */
const Shot45: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(45);
  const dbl = at(45, "S63:doubled");
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.25} to={1.45} origin="48% 48%">
        <RodDiagram mode="asbuilt" load4={1} double={ramp(f, dbl - 30, dbl + 6)} focus4={1} labels={0.5} />
      </SlowZoom>
      <TopTag from={dbl} color={colors.overload} size={60}>
        LOAD × 2
      </TopTag>
    </Blueprint>
  );
};

/* ---------------- the approval ---------------- */

/** Shop drawing sheet (parchment) with the as-built detail. */
const ShopDrawing: React.FC<{ x: number; y: number; scale?: number; rot?: number; children?: React.ReactNode }> = ({ x, y, scale = 1, rot = 0, children }) => (
  <div style={{ position: "absolute", left: x, top: y, width: 760, height: 540, translate: "-50% -50%", scale: String(scale), rotate: `${rot}deg`, background: "#efe9da", border: "3px solid #1a1a1a", boxShadow: "10px 12px 0 rgba(0,0,0,0.35)", overflow: "hidden" }}>
    <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, scale: "0.4", transformOrigin: "0 0", filter: "invert(1) hue-rotate(180deg) saturate(0.2) contrast(1.4)", opacity: 0.85 }}>
      <RodDiagram mode="asbuilt" labels={1} />
    </div>
    <div style={{ position: "absolute", right: 0, bottom: 0, width: 300, height: 84, borderTop: "3px solid #1a1a1a", borderLeft: "3px solid #1a1a1a", fontFamily: fonts.mono, fontSize: 20, padding: 10, color: "#2a2a2a", background: "#efe9da" }}>
      SHOP DRAWING · HANGER CONN.
      <div style={{ fontWeight: 600, fontSize: 24 }}>HAVENS STEEL CO.</div>
    </div>
    {children}
  </div>
);

/** Desk phone; rings when `ring` is true. */
const Phone: React.FC<{ x: number; y: number; ring?: boolean; dim?: boolean }> = ({ x, y, ring = false, dim = false }) => {
  const f = useCurrentFrame();
  const shake = ring ? Math.sin(f * 2.2) * 5 : 0;
  return (
    <svg width={260} height={220} viewBox="0 0 260 220" style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: dim ? 0.55 : 1 }}>
      <g transform={`rotate(${shake} 130 120)`}>
        <rect x={30} y={90} width={200} height={110} rx={24} fill="#3a3f4a" stroke="#111" strokeWidth={5} />
        <path d="M20,80 Q130,10 240,80 L215,105 Q130,60 45,105 Z" fill="#2b2f38" stroke="#111" strokeWidth={5} />
        {Array.from({ length: 9 }, (_, i) => (
          <circle key={i} cx={95 + (i % 3) * 35} cy={120 + Math.floor(i / 3) * 24} r={8} fill="#c9ced6" />
        ))}
      </g>
      {ring
        ? [0, 1].map((i) => (
            <path key={i} d={`M${10 - i * 8},${60 - i * 14} q-14,-30 6,-50 M${250 + i * 8},${60 - i * 14} q14,-30 -6,-50`} stroke={colors.warm} strokeWidth={5} fill="none" opacity={0.5 + 0.5 * Math.sin(f / 3 + i)} />
          ))
        : null}
    </svg>
  );
};

/** 46: how was the change approved? The question splits in two. */
const Shot46: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(46);
  const b = beatAt(46, 0);
  const split = ramp(f, b, b + 16);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04}>
        <ShopDrawing x={960} y={560} scale={0.9} />
        <div style={{ position: "absolute", left: lerp(960, 560, split), top: 330, fontFamily: fonts.serif, fontWeight: 700, fontSize: 200, color: colors.overload, translate: "-50% -50%", opacity: ramp(f, 4, 14), textShadow: "0 6px 20px rgba(0,0,0,0.6)" }}>?</div>
        <div style={{ position: "absolute", left: lerp(960, 1360, split), top: 330, fontFamily: fonts.serif, fontWeight: 700, fontSize: 200, color: colors.overload, translate: "-50% -50%", opacity: split, textShadow: "0 6px 20px rgba(0,0,0,0.6)" }}>?</div>
      </SlowZoom>
      <TopTag from={4}>HOW WAS IT APPROVED?</TopTag>
    </GridBackground>
  );
};

/** 47: Havens: we called, and were told it was fine. */
const Shot47: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(47);
  const b = beatAt(47, 0);
  const call = at(47, "S66:called");
  const cord = ramp(f, call, call + 30);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <Desk x={DESK_L} label="HAVENS STEEL" sub="FABRICATOR" color={colors.warm} />
        <Phone x={DESK_L + 120} y={480} ring={f > call && f < call + 60} />
        {/* the door sign of the engineering firm */}
        <div style={{ position: "absolute", left: 1420, top: 420, translate: "-50% -50%", width: 520, padding: "20px 24px", background: "#2a2018", border: "4px solid #c9a46a", color: "#e9d6ae", fontFamily: fonts.serif, fontSize: 40, fontWeight: 600, textAlign: "center", lineHeight: 1.2, opacity: ramp(f, call + 20, call + 34) }}>
          Jack D. Gillum
          <br />
          and Associates
          <div style={{ fontFamily: fonts.mono, fontSize: 22, letterSpacing: 3, marginTop: 8, opacity: 0.8 }}>STRUCTURAL ENGINEERS</div>
        </div>
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          <path d={`M${DESK_L + 200},${470} C${900},${300} ${1000},${600} ${lerp(DESK_L + 200, 1150, cord)},${lerp(470, 430, cord)}`} stroke={colors.white} strokeWidth={4} fill="none" strokeDasharray="14 10" opacity={cord > 0 ? 0.8 : 0} />
        </svg>
        <Bubble x={DESK_L + 40} y={260} text={'"We called."'} p={ramp(f, call - 4, call + 8)} width={420} />
        {f >= b ? <Bubble x={1420} y={250} text={'"It\'s fine."'} p={ramp(f, b + 20, b + 32)} tail="right" width={420} /> : null}
      </SlowZoom>
      <TopTag from={call + 10} size={40} color={colors.warm}>
        HAVENS' ACCOUNT
      </TopTag>
    </GridBackground>
  );
};

/** 48: the engineers: no such call. */
const Shot48: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(48);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <Desk x={DESK_R} label="ENGINEERS" sub="STRUCTURAL ENGINEERS" color={colors.line} />
        <Phone x={DESK_R + 120} y={480} dim />
        <Bubble x={DESK_R - 60} y={260} text={'"We never got that call."'} p={ramp(f, 6, 18)} tail="right" width={560} />
      </SlowZoom>
      <TopTag from={10} size={40} color={colors.line}>
        THE ENGINEERS' ACCOUNT
      </TopTag>
    </GridBackground>
  );
};

/** 49: what nobody disputes: the shop drawings. */
const Shot49: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(49);
  const p = ramp(f, 0, 20, 0, 1, Easing.out(Easing.cubic));
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <ShopDrawing x={960} y={lerp(700, 560, p)} scale={lerp(0.7, 0.95, p)} rot={lerp(-4, 0, p)} />
      </SlowZoom>
      <TopTag from={8} color={colors.load}>
        UNDISPUTED
      </TopTag>
    </GridBackground>
  );
};

/** 50: the drawings go to the engineers and come back stamped. */
const Shot50: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(50);
  const stamp = at(50, "S70:stamp");
  const go = ramp(f, 4, 40, 0, 1, Easing.inOut(Easing.cubic));
  const back = ramp(f, stamp - 40, stamp - 10, 0, 1, Easing.inOut(Easing.cubic));
  const x = lerp(lerp(DESK_L, DESK_R, go), 960, back);
  const y = 430 - Math.sin(go * Math.PI) * 120 * (1 - back) + back * 100;
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04}>
        <Desk x={DESK_L} label="HAVENS STEEL" sub="FABRICATOR" color={colors.warm} />
        <Desk x={DESK_R} label="ENGINEERS" sub="REVIEW" color={colors.line} />
        <ShopDrawing x={x} y={y} scale={lerp(0.45, 0.9, back)}>
          <ReviewStamp at={stamp} x={500} y={190} size={0.8} />
        </ShopDrawing>
      </SlowZoom>
    </GridBackground>
  );
};

/** 51: a stamp means somebody checked it... */
const Shot51: React.FC = () => {
  const d = shotLen(51);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.25} to={1.45} origin="58% 40%">
        <ShopDrawing x={960} y={530} scale={0.9}>
          <ReviewStamp at={-20} x={500} y={190} size={0.8} />
        </ShopDrawing>
      </SlowZoom>
      <TopTag from={6}>STAMP = CHECKED?</TopTag>
    </GridBackground>
  );
};

/** 52: ...but the calculation box for that connection is empty. */
const Shot52: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(52);
  const n = at(52, "S72:numbers");
  return (
    <AbsoluteFill style={{ background: "#e9e2cf" }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06}>
        <div style={{ position: "absolute", left: 300, top: 250, width: 1320, height: 700, fontFamily: fonts.mono, color: "#2a2a2a" }}>
          <div style={{ fontSize: 40, fontWeight: 600, letterSpacing: 4 }}>CALCULATIONS · HANGER ROD CONNECTION, 4TH FLOOR</div>
          {["LOAD ON NUT:", "BEAM CAPACITY:", "SAFETY FACTOR:"].map((l, i) => (
            <div key={l} style={{ display: "flex", alignItems: "center", gap: 30, marginTop: 60, fontSize: 44 }}>
              <div style={{ width: 460 }}>{l}</div>
              <div style={{ width: 520, height: 80, border: "4px dashed #8a7f68", background: ramp(f, n + i * 8, n + i * 8 + 10) > 0 ? `rgba(192,57,43,${0.12 * ramp(f, n + i * 8, n + i * 8 + 10)})` : "transparent" }} />
            </div>
          ))}
        </div>
      </SlowZoom>
      <TopTag from={n + 20} color={colors.overload}>
        NO CALCULATION
      </TopTag>
    </AbsoluteFill>
  );
};

export const CH4: Record<number, React.FC> = {
  33: Shot33, 34: Shot34, 35: Shot35, 36: Shot36, 37: Shot37, 38: Shot38, 39: Shot39, 40: Shot40, 41: Shot41, 42: Shot42,
  43: Shot43, 44: Shot44, 45: Shot45, 46: Shot46, 47: Shot47, 48: Shot48, 49: Shot49, 50: Shot50, 51: Shot51, 52: Shot52,
};
