import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { shotByNumber } from "../data";
import { REMIND_FROM, remindClicks } from "../remind";
import { camAt, MANHOLE, TANK, Waterfront } from "../three/Waterfront";
import { colors, fonts } from "../theme";
import { Checklist, Doc, PriceTag, QuoteCard, Stamp } from "./cards";
import { at, beatAt, Blueprint, ramp, shotLen, Statement, TopTag } from "./common";
import { Arrow, Bars, Plate, Svg, T, TankSection } from "./diagrams";
import { ChapterOpen } from "./kit";

const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const W = colors.white;

/** Faceless silhouette (head and shoulders), drawn in SVG. */
export const Silhouette: React.FC<{ x: number; y: number; s?: number; color?: string; o?: number }> = ({ x, y, s = 1, color = "#2a3556", o = 1 }) => (
  <g transform={`translate(${x},${y}) scale(${s})`} opacity={o}>
    <path d="M-120 0 Q-112 -120 0 -132 Q112 -120 120 0 Z" fill={color} stroke="#0b0f1c" strokeWidth={5} />
    <ellipse cx={0} cy={-196} rx={62} ry={72} fill={color} stroke="#0b0f1c" strokeWidth={5} />
  </g>
);

/** 24: chapter card; then a silhouette with a name tag. */
const Shot24: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(24, 0);
  const p = ramp(f, 38, 52);
  return (
    <ChapterOpen title="THE TREASURER" until={34}>
      <Blueprint>
        <Svg>
          <Silhouette x={960} y={780} s={1.5} o={p} />
        </Svg>
        <div style={{ position: "absolute", left: 960, top: 830, translate: "-50% 0", opacity: p, textAlign: "center" }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 64, color: W }}>ARTHUR JELL</div>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, letterSpacing: 5, color: colors.gold, opacity: ramp(f, b, b + 10) }}>TREASURER, USIA</div>
        </div>
      </Blueprint>
    </ChapterOpen>
  );
};

/** 25: no engineering training; the plans turn upside down. */
const Shot25: React.FC = () => {
  const f = useCurrentFrame();
  const flip = ramp(f, at(25, "S31:couldn't") - 6, at(25, "S31:plans") + 4);
  return (
    <Blueprint>
      <Checklist title="Arthur Jell" x={560} y={430} w={760} size={34} rows={[{ text: "ENGINEERING TRAINING", at: 8, mark: "cross" }, { text: "CAN READ THE PLANS", at: at(25, "S31:couldn't"), mark: "cross" }]} />
      <div style={{ position: "absolute", left: 1440, top: 440, width: 520, height: 380, translate: "-50% -50%", rotate: `${flip * 180}deg`, border: `4px solid ${W}`, background: "#18407a" }}>
        <svg width={520} height={380} viewBox="0 0 520 380">
          <rect x={150} y={70} width={220} height={250} fill="none" stroke={W} strokeWidth={4} />
          {[1, 2, 3, 4, 5].map((k) => (
            <line key={k} x1={150} x2={370} y1={70 + k * 42} y2={70 + k * 42} stroke={W} strokeOpacity={0.5} strokeWidth={2} />
          ))}
          <line x1={400} y1={70} x2={400} y2={320} stroke={colors.gold} strokeWidth={3} />
          <text x={40} y={50} fontFamily="IBM Plex Mono" fontSize={24} fill={W} fontWeight={600}>
            TANK · ELEVATION
          </text>
        </svg>
      </div>
    </Blueprint>
  );
};

/** 26: the design check, skipped. */
const Shot26: React.FC = () => (
  <Blueprint>
    <Doc title="Design check" sub="INDEPENDENT ENGINEER'S REVIEW" w={1000} rows={[{ text: "REVIEWED BY: ____________", at: 0, mark: "blank" }, { text: "DATE: ____________", at: 0, mark: "blank" }]} />
    <Stamp text="SKIPPED" at={at(26, "S32:check") - 4} x={1100} y={520} size={90} rot={-8} />
  </Blueprint>
);

/** 27: a ship sails toward a deadline flag. */
const Shot27: React.FC = () => {
  const f = useCurrentFrame();
  const u = ramp(f, at(27, "S34:ship") - 10, shotLen(27));
  const x = 260 + u * 1180;
  return (
    <Blueprint>
      <Svg>
        <line x1={240} y1={600} x2={1500} y2={600} stroke={W} strokeOpacity={0.6} strokeWidth={4} strokeDasharray="16 14" />
        <g transform={`translate(${x},600)`}>
          <path d="M-90 -10 L90 -10 L66 34 L-74 34 Z" fill={W} stroke="#14161c" strokeWidth={4} />
          <rect x={-20} y={-50} width={40} height={40} fill={colors.redBright} stroke="#14161c" strokeWidth={4} />
          <rect x={-60} y={-36} width={30} height={26} fill={colors.molasses} stroke="#14161c" strokeWidth={3} />
          <rect x={30} y={-36} width={30} height={26} fill={colors.molasses} stroke="#14161c" strokeWidth={3} />
        </g>
        <line x1={1600} y1={700} x2={1600} y2={380} stroke={W} strokeWidth={8} />
        <path d="M1604 384 L1760 430 L1604 476 Z" fill={colors.redBright} stroke="#14161c" strokeWidth={4} />
        <T x={1600} y={760} size={40} color={colors.gold}>
          DEADLINE
        </T>
        <T x={760} y={700} size={30} o={ramp(f, at(27, "S34:molasses"), at(27, "S34:molasses") + 10)}>
          A SHIP FULL OF MOLASSES
        </T>
      </Svg>
      <TopTag from={4}>THE TANK HAD TO BE READY</TopTag>
    </Blueprint>
  );
};

/** 28: the test: fill with water, all the way, then watch for leaks. */
const Shot28: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(28, 0);
  const water = ramp(f, at(28, "S36:fill") - 4, at(28, "S36:way") + 6);
  return (
    <Blueprint>
      <Svg>
        <TankSection cx={700} base={820} w={460} h={480} water={water * 0.97} drops={f > b ? (f - b) / 60 : 0} />
      </Svg>
      <div style={{ position: "absolute", left: 1080, top: 340, fontFamily: fonts.mono, fontWeight: 600, color: W, fontSize: 46, letterSpacing: 3, lineHeight: 1.6 }}>
        <div style={{ opacity: ramp(f, 6, 16) }}>STEP 1: FILL WITH WATER</div>
        <div style={{ opacity: ramp(f, b - 4, b + 8), color: colors.gold }}>STEP 2: WATCH FOR LEAKS</div>
      </div>
    </Blueprint>
  );
};

/** 29: price tags. */
const Shot29: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <PriceTag x={620} y={430} text="WATER: CHEAP" p={ramp(f, 4, 14)} color="#7fc4ef" />
      <PriceTag x={1280} y={560} text="MOLASSES: NOT" p={ramp(f, at(29, "S38:molasses") - 4, at(29, "S38:molasses") + 8)} color={colors.amber} rot={5} />
    </Blueprint>
  );
};

/** 30: a few inches of water; then molasses floods up. */
const Shot30: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(30, 0);
  const mol = ramp(f, b - 2, shotLen(30) - 4);
  return (
    <Blueprint>
      <Svg>
        <TankSection cx={700} base={820} w={460} h={480} water={0.035} fill={0.035 + mol * 0.92} />
        <line x1={960} y1={803} x2={1010} y2={803} stroke={colors.gold} strokeWidth={4} opacity={1 - mol} />
      </Svg>
      <div style={{ position: "absolute", left: 1080, top: 380, fontFamily: fonts.mono, fontWeight: 600, fontSize: 52, letterSpacing: 3, lineHeight: 1.6 }}>
        <div style={{ color: "#7fc4ef", opacity: ramp(f, 6, 16) }}>WATER TEST: A FEW INCHES</div>
        <div style={{ color: colors.amber, opacity: ramp(f, b - 4, b + 8) }}>THEN: MOLASSES</div>
      </div>
    </Blueprint>
  );
};

/** 31: the project checklist; the last row stays empty. */
const Shot31: React.FC = () => (
  <Blueprint>
    <Checklist
      title="Tank project · status"
      rows={[
        { text: "SCHEDULE MET", at: at(31, "S42:schedule") },
        { text: "BUDGET MET", at: at(31, "S43:budget") },
        { text: "EVERY BOX TICKED", at: at(31, "S44:every") },
        { text: "WILL IT HOLD?", at: at(31, "S45:hold") - 6, mark: "none", color: colors.redBright },
      ]}
    />
  </Blueprint>
);

/** 32: chapter card; then the section with arrows pushing outward. */
const Shot32: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <ChapterOpen title="THE PHYSICS OF A TANK" until={30}>
      <Blueprint>
        <Svg>
          <TankSection cx={960} base={820} w={520} h={520} fill={0.95} arrows={ramp(f, 40, 70)} />
        </Svg>
      </Blueprint>
    </ChapterOpen>
  );
};

/** 33: the arrows grow with depth; density tag. */
const Shot33: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <Svg>
        <TankSection cx={760} base={820} w={460} h={520} fill={0.95} arrows={0.6 + 0.4 * ramp(f, 0, at(33, "S47:pushes"))} />
      </Svg>
      <div style={{ position: "absolute", left: 1330, top: 300, opacity: ramp(f, at(33, "S47:forty") - 6, at(33, "S47:forty") + 6), fontFamily: fonts.mono, fontWeight: 600, color: W }}>
        <div style={{ fontSize: 40, letterSpacing: 3, opacity: 0.8 }}>MOLASSES ≈</div>
        <div style={{ fontSize: 120, color: colors.amber }}>1.4×</div>
        <div style={{ fontSize: 40, letterSpacing: 3, opacity: 0.8 }}>AS HEAVY AS WATER</div>
      </div>
    </Blueprint>
  );
};

/** 34: the bottom arrow; 30 psi. */
const Shot34: React.FC = () => {
  const f = useCurrentFrame();
  const hi = ramp(f, at(34, "S48:bottom") - 4, at(34, "S48:bottom") + 6);
  const n = 30;
  return (
    <Blueprint>
      <Svg>
        <TankSection cx={760} base={820} w={460} h={520} fill={0.95} arrows={1} bottom={hi} />
      </Svg>
      <div style={{ position: "absolute", left: 1290, top: 380, fontFamily: fonts.mono, fontWeight: 600, color: W, opacity: ramp(f, at(34, "S48:thirty") - 6, at(34, "S48:thirty") + 6) }}>
        <div style={{ fontSize: 120, color: colors.gold }}>≈ {n} PSI</div>
        <div style={{ fontSize: 36, letterSpacing: 3, opacity: 0.85 }}>AT THE BOTTOM</div>
        <div style={{ fontSize: 30, letterSpacing: 3, opacity: 0.6 * ramp(f, at(34, "S49:doesn't"), at(34, "S49:doesn't") + 10), marginTop: 20 }}>(POUNDS PER SQUARE INCH)</div>
      </div>
    </Blueprint>
  );
};

/** 35: plan view: 90 ft across. */
const Shot35: React.FC = () => {
  const f = useCurrentFrame();
  const d = ramp(f, 6, 26);
  return (
    <Blueprint>
      <Svg>
        <circle cx={960} cy={500} r={330} fill="rgba(90,58,38,0.35)" stroke={W} strokeWidth={6} />
        <Arrow x1={960} y1={500} x2={960 - 320 * d} y2={500} color={colors.gold} w={6} />
        <Arrow x1={960} y1={500} x2={960 + 320 * d} y2={500} color={colors.gold} w={6} />
        <T x={960} y={470} size={60} color={colors.gold} o={d}>
          90 FT
        </T>
        <T x={960} y={890} size={30} o={0.7}>
          PLAN VIEW
        </T>
      </Svg>
    </Blueprint>
  );
};

/** 36: 3D cutaway; the bottom foot of wall glows gold. */
const Shot36: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-50, 30, -30], target: [0, 6, TANK.z], fov: 40 }, { position: [-40, 22, -18], target: [0, 3, TANK.z], fov: 40 }, shotLen(36), f);
  return (
    <AbsoluteFill>
      <Waterfront camera={cam} tank={{ paint: 0, cutaway: 1, fill: 0.95, hoop: ramp(f, at(36, "S51:band") - 6, at(36, "S51:band") + 10) }} />
      <TopTag from={at(36, "S51:foot")}>ONE FOOT OF WALL · AT THE BOTTOM</TopTag>
    </AbsoluteFill>
  );
};

/** 37: the band as a ring split in half, two halves pulled apart; 200 tons; then HOOP STRESS. */
const Shot37: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(37, 0);
  const s = ramp(f, 6, 30) * 40;
  const t = ramp(f, at(37, "S52:two") - 6, at(37, "S52:tons") + 4);
  return (
    <Blueprint>
      <Svg>
        <path d={`M ${960 - s} 200 A 260 260 0 0 0 ${960 - s} 720`} fill="none" stroke={colors.gold} strokeWidth={34} />
        <path d={`M ${960 + s} 200 A 260 260 0 0 1 ${960 + s} 720`} fill="none" stroke={colors.gold} strokeWidth={34} />
        <circle cx={960} cy={460} r={226} fill={colors.molasses} opacity={0.8} />
        <Arrow x1={760 - s} y1={460} x2={500 - s - 120 * t} y2={460} color={colors.pressure} w={14} head={40} />
        <Arrow x1={1160 + s} y1={460} x2={1420 + s + 120 * t} y2={460} color={colors.pressure} w={14} head={40} />
        <T x={960} y={480} size={80} o={t} color={W}>
          ≈ 200 TONS
        </T>
      </Svg>
      <TopTag from={b} color={colors.gold}>
        HOOP STRESS
      </TopTag>
    </Blueprint>
  );
};

/** 38: the wall profile: thick at the base, thin at the top. */
const Shot38: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(38, 0);
  const d = ramp(f, b - 4, b + 10);
  return (
    <Blueprint>
      <Svg>
        <polygon points="840,180 870,180 930,860 840,860" fill="#8d9397" stroke="#14161c" strokeWidth={4} />
        <polygon points="870,180 930,860 1180,860 1180,180" fill={colors.molasses} opacity={0.5} />
        <line x1={600} y1={860} x2={1300} y2={860} stroke={W} strokeOpacity={0.6} strokeWidth={4} />
        <T x={600} y={200} size={34} anchor="start" o={ramp(f, 4, 14)}>
          TOP
        </T>
        <T x={600} y={840} size={34} anchor="start" o={ramp(f, 4, 14)}>
          BASE
        </T>
        <g opacity={d}>
          <T x={1000} y={210} size={44} anchor="start" color={colors.gold}>
            ≈ 0.31 IN (8 MM)
          </T>
          <T x={1000} y={820} size={44} anchor="start" color={colors.gold}>
            ≈ 0.67 IN (17 MM)
          </T>
        </g>
      </Svg>
      <TopTag from={6} top={70}>
        THICKER AT THE BOTTOM
      </TopTag>
    </Blueprint>
  );
};

/** 39 */
const Shot39: React.FC = () => (
  <Blueprint>
    <Statement text="HOW MUCH MARGIN?" size={120} />
  </Blueprint>
);

/** 40: expert testimony. */
const Shot40: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <Doc
        title="Expert testimony"
        sub="DAMAGE HEARINGS · ENGINEERING ANALYSIS"
        w={1100}
        p={ramp(f, 0, 10)}
        rows={[
          { text: "SUBJECT: molasses tank, Commercial St.", at: 6 },
          { text: "STRESS IN SHELL PLATES: computed", at: 18 },
          { text: "FACTOR OF SAFETY: ______", at: 30, mark: "blank" },
        ]}
      />
    </Blueprint>
  );
};

/** 41: factor of safety bars: 1.8; then normal practice 3–4. */
const Shot41: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(41, 0);
  return (
    <Blueprint>
      <Svg>
        <Bars
          x0={640}
          gap={460}
          scale={140}
          base={820}
          unitLine={1}
          bars={[
            { label: "THIS TANK", value: 1.8, color: colors.danger, p: ramp(f, at(41, "S58:one") - 6, at(41, "S58:eight") + 4) },
            { label: "NORMAL PRACTICE", value: 3, range: 4, text: "3–4", color: colors.safe, p: ramp(f, b - 4, b + 14) },
          ]}
        />
      </Svg>
      <TopTag from={4} top={70}>
        FACTOR OF SAFETY
      </TopTag>
    </Blueprint>
  );
};

/** 42: capacity bar: load plus margin; four tags drop into the margin; then most of it is used. */
const Shot42: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(42, 0);
  const b2 = beatAt(42, 1);
  const x0 = 360;
  const wTot = 1200;
  const load = 1 / 3.5; // normal design: load is a fraction of capacity
  const used = ramp(f, b2 - 6, b2 + 30);
  const loadW = wTot * (load + (1 / 1.8 - load) * used);
  const tags = ["BAD STEEL", "BAD RIVETS", "BAD LUCK", "BAD DAYS"];
  const cues = ["S61:steel", "S61:rivets", "S61:luck", "S61:days"];
  return (
    <Blueprint>
      <Svg>
        <rect x={x0} y={420} width={wTot} height={140} fill="rgba(60,207,110,0.25)" stroke={W} strokeWidth={4} />
        <rect x={x0} y={420} width={loadW} height={140} fill={used > 0.5 ? colors.danger : colors.pressure} />
        <T x={x0 + loadW / 2} y={505} size={40} color="#14161c">
          LOAD
        </T>
        <T x={x0 + loadW + (wTot - loadW) / 2} y={505} size={40}>
          MARGIN
        </T>
        <T x={x0 + wTot + 20} y={505} size={28} anchor="start" o={0.8}>
          FAILS
        </T>
        <line x1={x0 + wTot} y1={390} x2={x0 + wTot} y2={590} stroke={colors.danger} strokeWidth={6} />
        {tags.map((t, i) => {
          const p = interpolate(f, [at(42, cues[i]) - 4, at(42, cues[i]) + 8], [0, 1], C);
          return (
            <T key={i} x={x0 + 380 + i * 230} y={660 + (1 - p) * -60} size={30} o={p * (1 - used * 0.6)} color={colors.gold}>
              {t}
            </T>
          );
        })}
      </Svg>
      <TopTag from={4} top={140}>
        THE PART YOU HOPE YOU NEVER USE
      </TopTag>
      <AbsoluteFill style={{ opacity: ramp(f, b2, b2 + 10) }}>
        <div style={{ position: "absolute", top: 760, width: "100%", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 48, color: colors.danger, letterSpacing: 4 }}>MOSTLY USED UP ON A GOOD DAY</div>
      </AbsoluteFill>
      <div style={{ display: "none" }}>{b1}</div>
    </Blueprint>
  );
};

/** 43: bad steel. */
const Shot43: React.FC = () => (
  <Blueprint>
    <Svg>
      <Plate x={960} y={480} t={90} w={900} />
    </Svg>
    <TopTag from={2}>BAD STEEL</TopTag>
  </Blueprint>
);

/** 44: low manganese; brittle in the cold. */
const Shot44: React.FC = () => {
  const f = useCurrentFrame();
  const crack = ramp(f, at(44, "S64:brittle") - 2, at(44, "S64:brittle") + 12);
  const cold = ramp(f, at(44, "S64:cold") - 6, at(44, "S64:cold") + 6);
  return (
    <Blueprint>
      <Svg>
        <Plate x={960} y={560} t={90} w={900} cracked={crack} />
        <rect x={420} y={180} width={200} height={200} fill="#1d2a4a" stroke={W} strokeWidth={4} />
        <T x={520} y={300} size={90}>
          Mn
        </T>
        <T x={520} y={420} size={28} color={colors.danger}>
          LOW
        </T>
        <g opacity={cold} transform="translate(1400,280)">
          {[0, 60, 120].map((a) => (
            <line key={a} x1={-80 * Math.cos((a * Math.PI) / 180)} y1={-80 * Math.sin((a * Math.PI) / 180)} x2={80 * Math.cos((a * Math.PI) / 180)} y2={80 * Math.sin((a * Math.PI) / 180)} stroke={colors.cold} strokeWidth={12} strokeLinecap="round" />
          ))}
        </g>
      </Svg>
      <div style={{ position: "absolute", top: 720, width: "100%", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: W, letterSpacing: 4, opacity: crack }}>BRITTLE, ESPECIALLY IN THE COLD</div>
    </Blueprint>
  );
};

/** 45: specified vs. used. */
const Shot45: React.FC = () => (
  <Blueprint>
    <Svg>
      <Plate x={960} y={330} t={110} w={900} label="WHAT THE LOAD CALLED FOR" />
      <Plate x={960} y={640} t={64} w={900} label="WHAT WAS USED" color="#a6563d" />
    </Svg>
  </Blueprint>
);

/** 46: the plate shrinks to half. */
const Shot46: React.FC = () => {
  const f = useCurrentFrame();
  const k = ramp(f, at(46, "S66:half") - 10, at(46, "S66:half") + 14);
  return (
    <Blueprint>
      <Svg>
        <rect x={510} y={430 - 70} width={900} height={140} fill="none" stroke={W} strokeWidth={3} strokeDasharray="14 10" opacity={0.6} />
        <Plate x={960} y={430} t={140 - 70 * k} w={900} color="#a6563d" />
        <T x={960} y={620} size={56} color={colors.gold} o={k}>
          ≈ HALF AS THICK AS NEEDED
        </T>
        <T x={960} y={690} size={30} o={k * 0.85}>
          2014 ANALYSIS · EVEN BY 1919 STANDARDS
        </T>
      </Svg>
    </Blueprint>
  );
};

/** 47: the manhole at the base; a ring of stress around it. */
const Shot47: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [MANHOLE[0] - 2, 2.2, MANHOLE[2] - 11], target: [MANHOLE[0], 1.6, MANHOLE[2]], fov: 40 }, { position: [MANHOLE[0] - 1, 2, MANHOLE[2] - 8], target: [MANHOLE[0], 1.4, MANHOLE[2]], fov: 40 }, shotLen(47), f);
  const glow = ramp(f, at(47, "S67:stress") - 10, at(47, "S67:stress") + 6);
  const pulse = 0.75 + 0.25 * Math.sin(f / 5);
  return (
    <AbsoluteFill>
      <Waterfront camera={cam} tank={{ paint: 0 }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: glow * pulse }}>
        <div style={{ width: 520, height: 520, borderRadius: "50%", border: `14px solid ${colors.pressure}`, boxShadow: `0 0 60px ${colors.pressure}`, marginTop: 150 }} />
      </AbsoluteFill>
      <TopTag from={at(47, "S67:manhole") - 4}>A HOLE CARRIES EXTRA STRESS</TopTag>
    </AbsoluteFill>
  );
};

/** 48: fatigue: fill level cycles. */
const Shot48: React.FC = () => {
  const f = useCurrentFrame();
  const lvl = 0.15 + 0.8 * (0.5 - 0.5 * Math.cos(Math.max(0, f - at(48, "S69:fill") + 6) / 18));
  return (
    <Blueprint>
      <Svg>
        <TankSection cx={700} base={820} w={460} h={480} fill={lvl} />
      </Svg>
      <TopTag from={4}>FATIGUE</TopTag>
      <div style={{ position: "absolute", left: 1060, top: 440, fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: W, letterSpacing: 3, lineHeight: 1.6, opacity: ramp(f, at(48, "S69:stretches") - 4, at(48, "S69:stretches") + 8) }}>
        FILL: STEEL STRETCHES
        <br />
        EMPTY: IT RELAXES
      </div>
    </Blueprint>
  );
};

/** 49: a crack grows a little each cycle. */
const Shot49: React.FC = () => {
  const f = useCurrentFrame();
  const steps = Math.min(5, Math.floor(f / 12) + 1);
  return (
    <Blueprint>
      <Svg>
        <rect x={460} y={360} width={1000} height={200} fill="#8d9397" stroke="#14161c" strokeWidth={4} />
        <polyline points={`960,360 ${[0, 1, 2, 3, 4].slice(0, steps).map((k) => `${960 + (k % 2 ? 14 : -10)},${390 + k * 32}`).join(" ")}`} fill="none" stroke={colors.danger} strokeWidth={8} />
      </Svg>
      <TopTag from={2}>CRACKS GROW A LITTLE EACH TIME</TopTag>
    </Blueprint>
  );
};

/** 50: tally of full fills; each leaves a mark. Then the reminder card comes up in the music hold. */
const Shot50: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(50, 0);
  const remind = REMIND_FROM - shotByNumber(50).from;
  const away = ramp(f, remind, remind + 12);
  return (
    <AbsoluteFill>
      <Blueprint>
        <Svg>
          {Array.from({ length: 8 }, (_, k) => {
            const p = ramp(f, 8 + k * 7, 14 + k * 7);
            const x = 520 + k * 110 + (k >= 4 ? 60 : 0);
            const cm = ramp(f, b + k * 5, b + k * 5 + 8);
            return (
              <g key={k} opacity={p}>
                {<line x1={x} y1={300} x2={x} y2={560} stroke={W} strokeWidth={14} strokeLinecap="round" />}
                <polyline points={`${x},${620} ${x + 8},${650} ${x - 6},${680} ${x + 4},${700 + cm * 20}`} fill="none" stroke={colors.danger} strokeWidth={6} opacity={cm} />
              </g>
            );
          })}
        </Svg>
        <TopTag from={4} top={130}>
          FILLED TO THE TOP: 8 TIMES
        </TopTag>
        <div style={{ position: "absolute", top: 800, width: "100%", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: colors.gold, letterSpacing: 4, opacity: ramp(f, b + 10, b + 22) }}>EVERY FILL LEFT ITS MARK</div>
      </Blueprint>
      {f >= remind ? (
        <AbsoluteFill style={{ opacity: away }}>
          <Blueprint>
            <LikeSubscribe g={f - remind} clicks={remindClicks()} title="FINDING THIS USEFUL?" />
          </Blueprint>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** 51: the reminder card continues. */
const Shot51: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + shotByNumber(51).from - REMIND_FROM;
  return (
    <Blueprint>
      <LikeSubscribe g={g} clicks={remindClicks()} title="FINDING THIS USEFUL?" />
    </Blueprint>
  );
};

void QuoteCard;

export const CH2: Record<number, React.FC> = {
  24: Shot24, 25: Shot25, 26: Shot26, 27: Shot27, 28: Shot28, 29: Shot29, 30: Shot30, 31: Shot31, 32: Shot32, 33: Shot33,
  34: Shot34, 35: Shot35, 36: Shot36, 37: Shot37, 38: Shot38, 39: Shot39, 40: Shot40, 41: Shot41, 42: Shot42, 43: Shot43,
  44: Shot44, 45: Shot45, 46: Shot46, 47: Shot47, 48: Shot48, 49: Shot49, 50: Shot50, 51: Shot51,
};
