import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { toScreen } from "../../gimli/three/World";
import { camAt, orbit, TANK, WaterfrontScene, EL, FIREHOUSE } from "../three/Waterfront";
import { colors, fonts } from "../theme";
import { at, Blueprint, ramp, shotLen, Statement, TopTag } from "./common";
import { Arrow, ShipIcon, TankSection } from "./diagrams";
import { ChapterOpen, Dark, PinLabel } from "./kit";

const OUT = "#14161c";

/** Kitchen jar and industrial drum. */
const Jar: React.FC<{ x: number; y: number; p?: number }> = ({ x, y, p = 1 }) => (
  <svg width={220} height={300} viewBox="0 0 220 300" style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p }}>
    <rect x={30} y={60} width={160} height={220} rx={28} fill={colors.molasses} stroke={OUT} strokeWidth={8} />
    <rect x={44} y={30} width={132} height={36} rx={8} fill="#c9b27a" stroke={OUT} strokeWidth={8} />
    <rect x={50} y={140} width={120} height={60} fill="#efe8d2" stroke={OUT} strokeWidth={6} />
  </svg>
);
const Drum: React.FC<{ x: number; y: number; p?: number; s?: number }> = ({ x, y, p = 1, s = 1 }) => (
  <svg width={360 * s} height={460 * s} viewBox="0 0 360 460" style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p }}>
    <rect x={30} y={40} width={300} height={400} rx={20} fill="#6f767c" stroke={OUT} strokeWidth={10} />
    {[140, 240, 340].map((yy) => (
      <rect key={yy} x={24} y={yy} width={312} height={18} fill="#4d545a" stroke={OUT} strokeWidth={6} />
    ))}
    <ellipse cx={180} cy={44} rx={150} ry={26} fill="#8d949b" stroke={OUT} strokeWidth={10} />
    <text x={180} y={215} textAnchor="middle" fontFamily={fonts.mono} fontWeight={700} fontSize={40} fill="#f4efe2">
      MOLASSES
    </text>
  </svg>
);

/** 12: chapter card; the jar slides aside for an industrial drum. */
const Shot12: React.FC = () => {
  const f = useCurrentFrame();
  const until = 45;
  const slide = ramp(f, at(12, "S18") - 6, at(12, "S18") + 14);
  return (
    <ChapterOpen title="WHY BOSTON NEEDED A TANK" sub="1915" until={until}>
      <Dark>
        <Jar x={960 - 500 * slide} y={520} p={1 - 0.6 * slide} />
        <Drum x={960 + 300 * (1 - slide)} y={500} p={slide} />
        <TopTag from={until + 4} size={50}>
          1915 · AN INDUSTRIAL RAW MATERIAL
        </TopTag>
      </Dark>
    </ChapterOpen>
  );
};

const FlowBox: React.FC<{ x: number; text: string; p: number; color?: string }> = ({ x, text, p, color = colors.parchment }) => (
  <div style={{ position: "absolute", left: x, top: 420, translate: "-50% -50%", opacity: p, scale: String(0.85 + 0.15 * p), background: color, border: `4px solid ${OUT}`, padding: "22px 34px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, letterSpacing: 3, color: colors.ink, boxShadow: "10px 12px 0 rgba(0,0,0,0.45)" }}>{text}</div>
);
const Use: React.FC<{ x: number; text: string; p: number; icon: React.ReactNode }> = ({ x, text, p, icon }) => (
  <div style={{ position: "absolute", left: x, top: 720, translate: "-50% -50%", opacity: p, scale: String(0.7 + 0.3 * p), textAlign: "center" }}>
    <svg width={140} height={140} viewBox="0 0 140 140">
      {icon}
    </svg>
    <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, letterSpacing: 4, color: colors.white, marginTop: 6 }}>{text}</div>
  </div>
);

/** 13: MOLASSES → FERMENT → ALCOHOL; then fuel, chemicals, munitions. */
const Shot13: React.FC = () => {
  const f = useCurrentFrame();
  const a = ramp(f, 4, 14);
  const b = ramp(f, 24, 34);
  const c = ramp(f, 44, 54);
  return (
    <Blueprint>
      <FlowBox x={460} text="MOLASSES" p={a} color="#c99a6b" />
      <FlowBox x={960} text="FERMENT" p={b} />
      <FlowBox x={1460} text="ALCOHOL" p={c} color="#dfe8f0" />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g opacity={b}>
          <Arrow x1={650} y1={420} x2={770} y2={420} />
        </g>
        <g opacity={c}>
          <Arrow x1={1150} y1={420} x2={1270} y2={420} />
        </g>
      </svg>
      <Use
        x={560}
        text="FUEL"
        p={ramp(f, at(13, "S21"), at(13, "S21") + 8)}
        icon={<path d="M70 14 Q30 70 40 100 Q50 130 70 130 Q90 130 100 100 Q110 70 70 14 Z" fill={colors.orange} stroke={OUT} strokeWidth={6} />}
      />
      <Use
        x={960}
        text="CHEMICALS"
        p={ramp(f, at(13, "S22"), at(13, "S22") + 8)}
        icon={
          <g>
            <path d="M52 14 L52 60 L18 124 L122 124 L88 60 L88 14 Z" fill="#9fd3c7" stroke={OUT} strokeWidth={6} strokeLinejoin="round" />
            <line x1={44} y1={14} x2={96} y2={14} stroke={OUT} strokeWidth={6} />
          </g>
        }
      />
      <Use
        x={1360}
        text="MUNITIONS"
        p={ramp(f, at(13, "S23:munitions"), at(13, "S23:munitions") + 8)}
        icon={
          <g>
            <path d="M48 130 L48 50 Q70 4 92 50 L92 130 Z" fill={colors.gold} stroke={OUT} strokeWidth={6} />
            <line x1={48} y1={104} x2={92} y2={104} stroke={OUT} strokeWidth={6} />
          </g>
        }
      />
    </Blueprint>
  );
};

/** 14: a dotted shipping line from the Caribbean to Boston Harbor (schematic, not to scale). */
const Shot14: React.FC = () => {
  const f = useCurrentFrame();
  const line = ramp(f, 14, 100);
  return (
    <AbsoluteFill style={{ background: "#5f8ea3" }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {/* schematic US east coast */}
        <path d="M 0 0 L 1060 0 L 1110 90 L 1170 120 L 1120 200 L 1040 260 L 990 330 L 960 420 L 900 470 L 880 560 L 820 640 L 760 700 L 740 800 L 780 900 L 760 960 L 700 900 L 640 840 L 560 860 L 0 860 Z" fill="#d9cfb3" stroke={OUT} strokeWidth={5} />
        {/* Caribbean islands */}
        {[
          [980, 980, 160, 26],
          [1180, 1000, 90, 20],
          [1320, 1010, 60, 16],
          [860, 940, 70, 16],
        ].map(([x, y, w, h], i) => (
          <ellipse key={i} cx={x} cy={y} rx={w / 2} ry={h} fill="#d9cfb3" stroke={OUT} strokeWidth={4} />
        ))}
        <path d="M 1120 990 C 1400 800 1350 300 1150 130" fill="none" stroke={colors.molasses} strokeWidth={9} strokeDasharray="4 22" strokeLinecap="round" pathLength={1} style={{ strokeDasharray: `${line * 1} 1` }} />
        <path d="M 1120 990 C 1400 800 1350 300 1150 130" fill="none" stroke="#5f8ea3" strokeWidth={12} strokeDasharray="10 18" />
        <circle cx={1150} cy={130} r={16} fill={colors.redBright} stroke={OUT} strokeWidth={4} opacity={ramp(f, 90, 100)} />
      </svg>
      <div style={{ position: "absolute", left: 1190, top: 100, fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, letterSpacing: 3, color: OUT, background: "rgba(240,232,210,0.9)", padding: "2px 10px" }}>BOSTON HARBOR</div>
      <div style={{ position: "absolute", left: 1420, top: 930, translate: "0 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 3, color: OUT, background: "rgba(240,232,210,0.9)", padding: "2px 10px" }}>CARIBBEAN</div>
      <div style={{ position: "absolute", left: 60, top: 1020, fontFamily: fonts.mono, fontSize: 20, color: OUT, opacity: 0.7 }}>SCHEMATIC · NOT TO SCALE</div>
      <TopTag from={10} size={50} top={420}>
        PURITY DISTILLING CO.
      </TopTag>
    </AbsoluteFill>
  );
};

/** 15: the waterfront lot from above; the tank's footprint draws on. */
const Shot15: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [20, 120, 70], target: [TANK.x, 0, 0], fov: 40 }, { position: [24, 105, 60], target: [TANK.x, 0, 0], fov: 40 }, shotLen(15), f);
  const d = ramp(f, 20, 70);
  return (
    <AbsoluteFill>
      <WaterfrontScene camera={cam} tank={false}>
        {d > 0 ? (
          <mesh position={[TANK.x, 0.06, TANK.z]} rotation={[-Math.PI / 2, 0, 0]}>
            <ringGeometry args={[TANK.r - 0.6, TANK.r + 0.6, 96, 1, 0, Math.PI * 2 * d]} />
            <meshBasicMaterial color={colors.redBright} />
          </mesh>
        ) : null}
      </WaterfrontScene>
      <TopTag from={8} size={48}>
        COMMERCIAL STREET · ON THE WATER
      </TopTag>
    </AbsoluteFill>
  );
};

/** 16: ship → tank → pipeline to the plant in Cambridge (schematic). */
const Shot16: React.FC = () => {
  const f = useCurrentFrame();
  const s1 = ramp(f, 10, 50);
  const s2 = ramp(f, at(16, "S26:pipeline") - 4, at(16, "S26:pipeline") + 60);
  const node = (x: number, y: number, t: string, p: number) => (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p, fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, letterSpacing: 3, color: OUT, background: colors.parchment, border: `3px solid ${OUT}`, padding: "8px 18px", whiteSpace: "nowrap" }}>{t}</div>
  );
  return (
    <AbsoluteFill style={{ background: "#d9cfb3" }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={1450} y={0} width={470} height={1080} fill="#5f8ea3" />
        <path d="M 0 300 C 300 330 500 260 700 300 C 800 320 850 380 900 420 L 900 560 C 800 520 600 470 400 520 C 250 550 120 520 0 520 Z" fill="#5f8ea3" />
        <path d="M 1560 560 L 1080 560" stroke={colors.molasses} strokeWidth={10} strokeDasharray="22 14" pathLength={1} style={{ strokeDasharray: `${s1} 1` }} fill="none" />
        <path d="M 1000 560 C 800 600 520 520 300 210" stroke={colors.molasses} strokeWidth={10} pathLength={1} style={{ strokeDasharray: `${s2} 1` }} fill="none" />
        <circle cx={1040} cy={560} r={40} fill="#9aa1a8" stroke={OUT} strokeWidth={5} />
      </svg>
      <ShipIcon x={1640} y={560} s={0.9} />
      {node(1040, 640, "TANK", 1)}
      {node(300, 160, "PLANT · CAMBRIDGE", ramp(f, at(16, "S26:pipeline") + 40, at(16, "S26:pipeline") + 52))}
      {node(560, 420, "CHARLES RIVER", 0.85)}
      <div style={{ position: "absolute", left: 60, top: 1020, fontFamily: fonts.mono, fontSize: 20, color: OUT, opacity: 0.7 }}>SCHEMATIC · NOT TO SCALE</div>
      <TopTag from={at(16, "S26:pipeline")} size={48} top={60}>
        PIPELINE TO CAMBRIDGE
      </TopTag>
    </AbsoluteFill>
  );
};

/** 17: the tank rises; dimension lines for height and diameter. */
const Shot17: React.FC = () => {
  const f = useCurrentFrame();
  const cam: Parameters<typeof toScreen>[0] = { position: [TANK.x + 30, 6, 40], target: [TANK.x, 7, 0], fov: 42 };
  const built = ramp(f, 0, 50);
  const dims = ramp(f, 50, 66);
  const e: [number, number] = [-0.8, 0.6]; // silhouette edge as seen from the harbor side
  const a = toScreen(cam, [TANK.x + TANK.r * e[0], 0, TANK.z + TANK.r * e[1]]);
  const b = toScreen(cam, [TANK.x + TANK.r * e[0], TANK.h, TANK.z + TANK.r * e[1]]);
  const l = toScreen(cam, [TANK.x + TANK.r * e[0], 0, TANK.z + TANK.r * e[1]]);
  const r = toScreen(cam, [TANK.x - TANK.r * e[0], 0, TANK.z - TANK.r * e[1]]);
  return (
    <AbsoluteFill>
      <WaterfrontScene camera={cam} tank={{ built }} />
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: dims }}>
        <line x1={a[0] - 40} y1={a[1]} x2={b[0] - 40} y2={b[1]} stroke={colors.gold} strokeWidth={6} />
        <line x1={a[0] - 60} y1={a[1]} x2={a[0] - 20} y2={a[1]} stroke={colors.gold} strokeWidth={6} />
        <line x1={b[0] - 60} y1={b[1]} x2={b[0] - 20} y2={b[1]} stroke={colors.gold} strokeWidth={6} />
        <line x1={l[0]} y1={l[1] + 40} x2={r[0]} y2={r[1] + 40} stroke={colors.gold} strokeWidth={6} />
      </svg>
      <div style={{ position: "absolute", left: a[0] - 60, top: (a[1] + b[1]) / 2, translate: "-100% -50%", opacity: dims, fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.white, background: "rgba(0,0,0,0.6)", padding: "4px 14px" }}>50 FT</div>
      <div style={{ position: "absolute", left: (l[0] + r[0]) / 2, top: (l[1] + r[1]) / 2 + 70, translate: "-50% 0", opacity: dims, fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.white, background: "rgba(0,0,0,0.6)", padding: "4px 14px" }}>90 FT ACROSS</div>
      <TopTag from={56} size={44}>
        50 FT TALL · 90 FT ACROSS (15 m × 27 m)
      </TopTag>
    </AbsoluteFill>
  );
};

/** 18: cross-section fills; a counter runs up. */
const Shot18: React.FC = () => {
  const f = useCurrentFrame();
  const fill = ramp(f, 6, 80);
  return (
    <Blueprint>
      <TankSection fill={fill} ruler={1} dy={60} />
      <TopTag from={4} size={58} top={100}>
        {(2.3 * fill).toFixed(1)} MILLION GALLONS
      </TopTag>
      <TopTag from={70} size={34} top={200} color={colors.gold}>
        8.7 MILLION LITERS
      </TopTag>
    </Blueprint>
  );
};

/** 19: ≈ 13,000 tons. */
const Shot19: React.FC = () => (
  <Dark>
    <Statement text="≈ 13,000 TONS" size={170} from={0} />
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 280 }}>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, letterSpacing: 8, color: colors.gold }}>OF MOLASSES</div>
    </AbsoluteFill>
  </Dark>
);

/** 20: wide shot; labels pin to the neighbors. */
const Shot20: React.FC = () => {
  const f = useCurrentFrame();
  const cam = orbit([TANK.x - 10, 4, 0], 95, 40, 2.2, 2.35, shotLen(20), f, 40);
  const pin = (cue: string) => ramp(f, at(20, cue) - 2, at(20, cue) + 10);
  const ws = at(20, "S30:warship");
  return (
    <AbsoluteFill>
      <WaterfrontScene camera={cam} />
      <PinLabel at={toScreen(cam, [TANK.x, TANK.h + 1.5, TANK.z])} text="2.3 MILLION GALLONS" p={ramp(f, 4, 16)} dy={-90} />
      <PinLabel at={toScreen(cam, [EL.x, EL.y + 0.5, 25])} text="ELEVATED RAILWAY" p={pin("S30:elevated")} dx={-60} dy={-140} />
      <PinLabel at={toScreen(cam, [FIREHOUSE[0], 9.5, FIREHOUSE[2]])} text="FIREHOUSE" p={pin("S30:firehouse")} dx={40} dy={-130} />
      <PinLabel at={toScreen(cam, [-15, 13, 50])} text="HOMES" p={pin("S30:homes")} dx={-30} dy={-110} />
      <TopTag from={ws} size={40} top={60}>
        HEAVIER THAN THE STEEL OF A SMALL WARSHIP
      </TopTag>
    </AbsoluteFill>
  );
};

export const CH2: Record<number, React.FC> = { 12: Shot12, 13: Shot13, 14: Shot14, 15: Shot15, 16: Shot16, 17: Shot17, 18: Shot18, 19: Shot19, 20: Shot20 };
