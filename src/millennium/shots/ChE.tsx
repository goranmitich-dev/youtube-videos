import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Fix, FIX_PILES, Foundation, GroundCutaway } from "../three/Ground";
import { CAM, MidRise, MillenniumScene, Tower, camAt, toScreen, towerFrame, type CameraSpec, type V3 } from "../three/Tower";
import { colors, fonts } from "../theme";
import { at, beatAt, ramp, shotLen, TopTag } from "./common";
import { ArrowLine, AwardPlaque, Big, KipCard, LeanBar, LoadStepsChart, MtEndCard, MtLikeSubscribe, Navy, PileCountOptions, ReportStack, RoofLeanChart, SettlementChart, Stamp, TiltTag, Tx, valueAt, SERIES } from "./mt";

/*
 * Group E: shots 106–145. "Eighteen piles" (the redesign and the jacking), "Where it stands now"
 * (the latest data, the lean, the award), "The six-inch syndrome" (diagnosis form, four symptoms, callback)
 * and "Thanks for watching" (like and subscribe, end card).
 */

const OUT = "#14161c";
const INK = "#e9f1fb";
const PAPER = colors.parchment;
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;
const serif = { fontFamily: fonts.serif, fontWeight: 700 } as const;
const cl = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

/** Full-frame SVG layer. */
const Svg: React.FC<{ children: React.ReactNode; opacity?: number }> = ({ children, opacity = 1 }) => (
  <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", left: 0, top: 0, overflow: "visible", opacity }}>
    {children}
  </svg>
);

/** Black mono label box (HTML), centered on (x, y), fades/slides in with p. */
const Box: React.FC<{ x: number; y: number; text: React.ReactNode; sub?: string; p: number; size?: number; color?: string; border?: string; anchor?: "center" | "left" | "right" }> = ({ x, y, text, sub, p, size = 40, color = colors.white, border = "rgba(255,255,255,0.3)", anchor = "center" }) =>
  p <= 0.001 ? null : (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        translate: `${anchor === "center" ? "-50%" : anchor === "right" ? "-100%" : "0%"} ${-50 + (1 - p) * 25}%`,
        opacity: cl(p * 1.4),
        background: "rgba(0,0,0,0.8)",
        border: `2px solid ${border}`,
        padding: `${size * 0.22}px ${size * 0.55}px`,
        textAlign: "center",
        whiteSpace: "nowrap",
      }}
    >
      <div style={{ ...mono, fontSize: size, letterSpacing: size * 0.08, color }}>{text}</div>
      {sub ? <div style={{ ...mono, fontSize: size * 0.55, letterSpacing: 3, color: colors.white, opacity: 0.85, marginTop: 2 }}>{sub}</div> : null}
    </div>
  );

/** Parchment card (HTML) centered on (x, y). */
const Card: React.FC<{ x: number; y: number; w: number; p?: number; rot?: number; children: React.ReactNode; pad?: string; style?: React.CSSProperties }> = ({ x, y, w, p = 1, rot = -0.8, children, pad = "30px 44px", style }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, translate: `-50% ${-50 + (1 - p) * 8}%`, rotate: `${rot}deg`, opacity: cl(p * 1.5), background: PAPER, color: colors.ink, padding: pad, border: "2px solid #b8ab84", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", ...style }}>
    {children}
  </div>
);

/** Plumb line beside a tilted tower (screen space from 3D points). */
const Plumb: React.FC<{ cam: CameraSpec; tilt: number; p: number; corner?: V3 }> = ({ cam, tilt, p, corner = [-48, 605, -60] }) => {
  if (p <= 0) return null;
  const top = towerFrame(tilt, 0).at(corner);
  const a = toScreen(cam, top);
  const b = toScreen(cam, [top[0], 0, top[2]]);
  const ey = lerp(a[1], b[1], p);
  return (
    <Svg>
      <line x1={a[0]} y1={a[1]} x2={a[0]} y2={ey} stroke={colors.gold} strokeWidth={4} strokeDasharray="14 10" />
      <circle cx={a[0]} cy={a[1]} r={7} fill={colors.gold} />
      <path d={`M ${a[0] - 12} ${ey} L ${a[0] + 12} ${ey} L ${a[0]} ${ey + 22} Z`} fill={colors.gold} stroke={OUT} strokeWidth={2} />
    </Svg>
  );
};

// =====================================================================
// Eighteen piles (106–118)
// =====================================================================

/** Zoomed settlement chart, 2019–2024, 15–18 in (the 2021 steep part and the flattening). */
const MiniSettle: React.FC<{ until: number; p: number; flat: number; x?: number; y?: number; w?: number; h?: number }> = ({ until, p, flat, x = 1270, y = 470, w = 1060, h = 600 }) => {
  const L = x - w / 2 + 120;
  const R = x + w / 2 - 50;
  const T = y - h / 2 + 90;
  const B = y + h / 2 - 90;
  const x0 = 2019;
  const x1 = 2024;
  const v0 = 15;
  const v1 = 18;
  const px = (yr: number) => L + ((yr - x0) / (x1 - x0)) * (R - L);
  const py = (v: number) => T + ((v - v0) / (v1 - v0)) * (B - T);
  const pts = SERIES.settlement as [number, number][];
  const u = Math.min(until, x1);
  const sel: [number, number][] = [[x0, valueAt(pts, x0)], ...pts.filter(([yr]) => yr > x0 && yr < u), [u, valueAt(pts, u)]];
  const d = sel.map(([yr, v], i) => `${i ? "L" : "M"} ${px(yr).toFixed(1)} ${py(v).toFixed(1)}`).join(" ");
  const head = sel[sel.length - 1];
  return (
    <Svg opacity={p}>
      <rect x={x - w / 2} y={y - h / 2} width={w} height={h} fill="rgba(5,9,22,0.82)" stroke="rgba(233,241,251,0.3)" strokeWidth={2.5} />
      <Tx x={x - w / 2 + 40} y={y - h / 2 + 54} size={32} anchor="start" color={colors.gold}>
        SETTLEMENT (IN) · ZOOMED IN
      </Tx>
      <rect x={px(2021.7)} y={T} width={(px(2023) - px(2021.7)) * flat} height={B - T} fill="rgba(60,207,110,0.14)" />
      <Tx x={px(2022.35)} y={T + 34} size={24} color={colors.ok} opacity={flat}>
        FLATTENS
      </Tx>
      <rect x={px(2021.35)} y={T} width={px(2021.7) - px(2021.35)} height={B - T} fill="rgba(192,57,43,0.18)" />
      <Tx x={px(2021.5)} y={B - 14} size={20} color="#ff8a7a">
        STEEP
      </Tx>
      {[15, 16, 17, 18].map((v) => (
        <g key={v}>
          <line x1={L} x2={R} y1={py(v)} y2={py(v)} stroke="rgba(233,241,251,0.12)" strokeWidth={2} />
          <Tx x={L - 16} y={py(v) + 9} size={24} anchor="end" opacity={0.85}>{`${v} IN`}</Tx>
        </g>
      ))}
      {[2019, 2020, 2021, 2022, 2023, 2024].map((yr) => (
        <Tx key={yr} x={px(yr)} y={B + 44} size={24} opacity={0.85}>
          {yr}
        </Tx>
      ))}
      <line x1={L} x2={R} y1={B} y2={B} stroke="rgba(233,241,251,0.6)" strokeWidth={2.5} />
      <line x1={L} x2={L} y1={T} y2={B} stroke="rgba(233,241,251,0.6)" strokeWidth={2.5} />
      <path d={d} fill="none" stroke={colors.redBright} strokeWidth={8} strokeLinejoin="round" strokeLinecap="round" />
      <circle cx={px(head[0])} cy={py(head[1])} r={10} fill={colors.redBright} stroke={OUT} strokeWidth={3} />
    </Svg>
  );
};

const Shot106: React.FC = () => {
  const f = useCurrentFrame();
  const changed = at(106, "S129:changed");
  const stopped = at(106, "S129:stopped");
  const card = ramp(f, 0, 14);
  const strike = ramp(f, changed + 4, changed + 18);
  const newP = ramp(f, at(106, "S129:drilled") - 4, at(106, "S129:drilled") + 10);
  const check = ramp(f, at(106, "S129:drilled") + 6, at(106, "S129:drilled") + 22);
  const until = interpolate(f, [0, stopped - 10, stopped + 14], [2021.15, 2021.7, 2023], C);
  return (
    <Navy>
      <MiniSettle until={until} p={ramp(f, 0, 12)} flat={ramp(f, stopped - 6, stopped + 10)} />
      <Card x={420} y={460} w={600} p={card} pad="30px 40px 36px">
        <div style={{ ...mono, fontSize: 26, letterSpacing: 4, color: "#5a4a30" }}>DRILLING METHOD</div>
        <div style={{ position: "relative", display: "flex", alignItems: "center", gap: 20, marginTop: 26, height: 80 }}>
          <div style={{ ...serif, fontSize: 56, opacity: 1 - 0.45 * strike }}>OLD</div>
          <div style={{ position: "absolute", left: -8, top: "50%", width: `${strike * 150}px`, height: 7, background: colors.redBright, rotate: "-3deg" }} />
          <svg width={60} height={60} style={{ marginLeft: "auto" }}>
            <g transform="translate(30 30)" stroke={colors.redBright} strokeWidth={9} strokeLinecap="round" opacity={strike}>
              <line x1={-18} y1={-18} x2={lerp(-18, 18, cl(strike * 2))} y2={lerp(-18, 18, cl(strike * 2))} />
              {strike > 0.5 ? <line x1={18} y1={-18} x2={lerp(18, -18, cl(strike * 2 - 1))} y2={lerp(-18, 18, cl(strike * 2 - 1))} /> : null}
            </g>
          </svg>
        </div>
        <div style={{ height: 2, background: "rgba(26,26,26,0.3)", margin: "14px 0" }} />
        <div style={{ display: "flex", alignItems: "center", gap: 20, height: 80, opacity: newP }}>
          <div style={{ ...serif, fontSize: 56, color: "#1d5a2e" }}>NEW</div>
          <svg width={60} height={60} style={{ marginLeft: "auto" }}>
            <path d="M 8 30 L 24 46 L 54 12" fill="none" stroke="#1f9a4c" strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - check} />
          </svg>
        </div>
      </Card>
      <TopTag from={changed - 6} top={60} color={colors.gold}>
        NEW DRILLING METHOD
      </TopTag>
      <Box x={1270} y={820} text="EXTRA SINKING STOPPED" p={ramp(f, stopped, stopped + 12)} size={32} color={colors.ok} border={colors.ok} />
    </Navy>
  );
};

/** A tall tank that drains (fill 0..1) with an icon above. */
const Tank: React.FC<{ x: number; y: number; fill: number; color: string; label: string; icon: React.ReactNode; p: number }> = ({ x, y, fill, color, label, icon, p }) => {
  const h = 360;
  const w = 180;
  return (
    <g opacity={p} transform={`translate(${x} ${y})`}>
      <g transform="translate(0 -70)">{icon}</g>
      <rect x={-w / 2} y={0} width={w} height={h} rx={14} fill="rgba(0,0,0,0.5)" stroke={INK} strokeWidth={5} />
      <rect x={-w / 2 + 8} y={8 + (h - 16) * (1 - fill)} width={w - 16} height={(h - 16) * fill} rx={8} fill={color} />
      {fill > 0.02 ? <ellipse cx={0} cy={8 + (h - 16) * (1 - fill)} rx={w / 2 - 8} ry={6} fill="rgba(255,255,255,0.35)" /> : null}
      <Tx x={0} y={h + 52} size={34}>
        {label}
      </Tx>
    </g>
  );
};

const Shot107: React.FC = () => {
  const f = useCurrentFrame();
  const time = at(107, "S130:time");
  const money = at(107, "S130:money");
  const p = ramp(f, 0, 10);
  const tFill = interpolate(f, [time - 8, time + 40], [0.95, 0.12], C);
  const mFill = interpolate(f, [money - 6, money + 40], [0.95, 0.1], C);
  const hand = f * 0.12;
  return (
    <Navy>
      <Svg>
        <Tank
          x={720}
          y={300}
          fill={tFill}
          color="#7fb6e0"
          label="TIME"
          p={p}
          icon={
            <g>
              <circle r={50} fill={PAPER} stroke={OUT} strokeWidth={5} />
              <line x1={0} y1={0} x2={Math.sin(hand) * 34} y2={-Math.cos(hand) * 34} stroke={OUT} strokeWidth={6} strokeLinecap="round" />
              <line x1={0} y1={0} x2={Math.sin(hand / 12) * 22} y2={-Math.cos(hand / 12) * 22} stroke={OUT} strokeWidth={7} strokeLinecap="round" />
            </g>
          }
        />
        <Tank
          x={1200}
          y={300}
          fill={mFill}
          color="#9ad49a"
          label="MONEY"
          p={ramp(f, 4, 14)}
          icon={
            <g>
              <circle r={50} fill={colors.gold} stroke={OUT} strokeWidth={5} />
              <Tx x={0} y={20} size={58} color={OUT}>
                $
              </Tx>
            </g>
          }
        />
              </Svg>
      <TopTag from={money - 4} top={60} color={colors.gold}>
        TIME + MONEY GONE
      </TopTag>
    </Navy>
  );
};

const Shot108: React.FC = () => {
  const f = useCurrentFrame();
  const asked = at(108, "S131:asked");
  const few = at(108, "S131:few");
  // 52 dots thin out toward "few"
  const thin = ramp(f, few - 6, few + 30);
  return (
    <Navy>
      <Svg>
        {Array.from({ length: 52 }, (_, i) => {
          const row = Math.floor(i / 13);
          const col = i % 13;
          const keep = col >= 4 && col <= 9 && row >= 1;
          const o = keep ? 1 : 1 - thin;
          return <circle key={i} cx={600 + col * 60} cy={560 + row * 56} r={13} fill={keep && thin > 0.5 ? colors.newPile : colors.pile} opacity={o * 0.85 * ramp(f, i * 0.4, i * 0.4 + 10)} />;
        })}
      </Svg>
      <Big text="HOW FEW PILES?" serif y={330} size={130} p={ramp(f, asked - 16, asked)} />
    </Navy>
  );
};

const Shot109: React.FC = () => {
  const f = useCurrentFrame();
  const studied = at(109, "S132:studied");
  const six = at(109, "S132:six");
  const fifty = at(109, "S132:fifty-two");
  const eighteen = at(109, "S132:eighteen");
  return (
    <Navy>
      <PileCountOptions y={300} p={interpolate(f, [six - 6, fifty + 8], [0.1, 1], C)} circle={ramp(f, eighteen - 2, eighteen + 18)} />
      <TopTag from={studied} top={70} color={colors.gold}>
        STUDIED 6 TO 52 · PICKED 18
      </TopTag>
    </Navy>
  );
};

const Shot110: React.FC = () => {
  const f = useCurrentFrame();
  const len = shotLen(110);
  const six = at(110, "S133:Six");
  const twelve = at(110, "S133:twelve");
  const cam = camAt({ position: [-20, 340, 0.1], target: [-20, 0, -40], fov: 40 }, { position: [-25, 300, 0.1], target: [-25, 0, -45], fov: 40 }, len, f);
  const trim = ramp(f, 6, 30);
  const mLab = toScreen(cam, [10, 0, -118]);
  const fp = ([[-48, -46], [-34, -60], [34, -60], [48, -46], [48, 46], [34, 60], [-34, 60], [-48, 46]] as [number, number][]).map(([x, z]) => toScreen(cam, [x, 0, z]));
  const tc = toScreen(cam, [10, 0, 10]);
  const fLab = toScreen(cam, [-112, 0, 0]);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="day" camera={cam} streetProps={{ context: false }}>
        <Foundation piles={0} />
        <Fix plan={52} trim={trim} markers={1} drill={0} collar={0} />
      </MillenniumScene>
      <Svg>
        <path d={`M ${fp.map((q) => q.join(" ")).join(" L ")} Z`} fill="rgba(127,155,179,0.35)" stroke={colors.glassDark} strokeWidth={4} strokeDasharray="14 10" />
        <Tx x={tc[0]} y={tc[1]} size={34} color={OUT}>
          TOWER
        </Tx>
      </Svg>
      <Box x={mLab[0]} y={mLab[1]} text="6 ON MISSION" p={ramp(f, six - 2, six + 10)} size={38} color={colors.newPile} border={colors.newPile} />
      <div style={{ position: "absolute", left: fLab[0], top: fLab[1], translate: "-50% -50%", rotate: "-90deg" }}>
        <Box x={0} y={0} text="12 ON FREMONT" p={ramp(f, twelve - 2, twelve + 10)} size={38} color={colors.newPile} border={colors.newPile} />
      </div>
      <Box x={1460} y={120} text="STREET PLAN · NORTH UP" p={ramp(f, 0, 10)} size={26} />
    </AbsoluteFill>
  );
};

const Shot111: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(111, 0);
  const approved = at(111, "S134:approved");
  const out = ramp(f, b - 10, b + 4);
  const card = ramp(f, 0, 14) * (1 - out);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: 1 - out, translate: `0 ${-out * 40}px` }}>
        <Card x={960} y={440} w={1040} p={card} pad="36px 56px 44px">
          <div style={{ ...serif, fontSize: 52, textAlign: "center", letterSpacing: 3 }}>BUILDING PERMIT</div>
          <div style={{ height: 3, background: colors.ink, marginTop: 8 }} />
          <div style={{ ...mono, fontSize: 28, letterSpacing: 3, color: "#3a3a3a", marginTop: 22, display: "flex", justifyContent: "space-between" }}>
            <span>FOUNDATION RETROFIT · REVISED</span>
            <span>AUG 2022</span>
          </div>
          <div style={{ ...mono, fontSize: 38, letterSpacing: 2, marginTop: 26, whiteSpace: "nowrap" }}>18 PILES · 6 MISSION · 12 FREMONT</div>
          <div style={{ display: "flex", flexDirection: "column", gap: 14, marginTop: 28 }}>
            {[1, 0.9, 0.6].map((w, i) => (
              <div key={i} style={{ height: 12, width: `${w * 100}%`, background: "#cfc8b4" }} />
            ))}
          </div>
          <div style={{ height: 110 }} />
        </Card>
        <Stamp text="APPROVED" at={approved} x={1180} y={600} size={78} rot={-9} color="#1f8a44" />
        <TopTag from={at(111, "S134:August") - 4} top={60} color={colors.gold}>
          AUG 2022 · APPROVED
        </TopTag>
      </AbsoluteFill>
      {f > b - 6 ? (
        <AbsoluteFill>
          <JackGlyph x={960} y={330} p={ramp(f, b - 4, b + 10)} lift={ramp(f, b + 14, b + 60)} />
          <Big text="THE JACKING" serif y={640} size={120} p={ramp(f, b, b + 14)} />
        </AbsoluteFill>
      ) : null}
    </Navy>
  );
};

/** A simple hydraulic jack: body and piston rising with lift. */
const JackGlyph: React.FC<{ x: number; y: number; p: number; lift: number; s?: number }> = ({ x, y, p, lift, s = 1 }) => (
  <Svg opacity={p}>
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <rect x={-150} y={40 - lift * 40} width={300} height={34} fill={PAPER} stroke={OUT} strokeWidth={5} />
      <rect x={-30} y={74 - lift * 40} width={60} height={60 + lift * 40} fill={colors.newPile} stroke={OUT} strokeWidth={5} />
      <rect x={-70} y={130} width={140} height={110} rx={8} fill="#30343b" stroke={OUT} strokeWidth={5} />
      <rect x={-100} y={236} width={200} height={24} fill="#555c6a" stroke={OUT} strokeWidth={5} />
      {[0, 1].map((i) => (
        <ArrowLine key={i} x1={-110 + i * 220} y1={-10} x2={-110 + i * 220} y2={-10 - 60 * lift} p={lift > 0.05 ? 1 : 0} color={colors.newPile} w={6} head={18} />
      ))}
    </g>
  </Svg>
);

/** Data box for a load readout. */
const LoadReadout: React.FC<{ kips: number; label: string; p: number; x?: number; y?: number }> = ({ kips, label, p, x = 1600, y = 330 }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p, background: "rgba(0,0,0,0.82)", border: `3px solid ${colors.newPile}`, padding: "14px 34px", textAlign: "center" }}>
    <div style={{ ...mono, fontSize: 24, letterSpacing: 4, color: colors.white, opacity: 0.85, whiteSpace: "nowrap" }}>{label}</div>
    <div style={{ ...mono, fontSize: 84, color: colors.newPile, lineHeight: 1.1 }}>{Math.round(kips)}</div>
    <div style={{ ...mono, fontSize: 26, letterSpacing: 4, color: colors.white }}>KIPS</div>
  </div>
);

/** 2D up-arrows over the jacks of one side (screen-space glow so they read at any distance). */
const JackArrows: React.FC<{ cam: CameraSpec; side: "mission" | "fremont"; load: number; p: number }> = ({ cam, side, load, p }) => (
  <Svg opacity={p}>
    {FIX_PILES.filter((q) => q.final && q.side === side).map((q, i) => {
      const a = toScreen(cam, [q.x, -17, q.z]);
      const b = toScreen(cam, [q.x, -2, q.z]);
      const h = Math.max(30, a[1] - b[1]);
      return (
        <g key={i}>
          <circle cx={a[0]} cy={a[1]} r={14 + 10 * load} fill={colors.newPile} opacity={0.25 + 0.4 * load} />
          <ArrowLine x1={a[0]} y1={a[1]} x2={a[0]} y2={a[1] - h - 20} p={load > 0.02 ? 1 : 0} color={load > 0.98 ? colors.newPile : "#ffcf6a"} w={6} head={16} />
        </g>
      );
    })}
  </Svg>
);

const Shot112: React.FC = () => {
  const f = useCurrentFrame();
  const len = shotLen(112);
  const jan = at(112, "S136:January");
  const six = at(112, "S136:six");
  const loaded = at(112, "S136:loaded");
  const kips = at(112, "S136:kips");
  const cam = camAt({ position: [-130, -5, -330], target: [-5, -30, -74], fov: 40 }, { position: [-100, -8, -285], target: [-5, -25, -74], fov: 40 }, len, f);
  const load = ramp(f, loaded - 6, kips + 4);
  const jacks = ramp(f, 0, six + 4);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="day" camera={cam} cut={{ face: "north", at: -74 }}>
        <GroundCutaway />
        <Foundation />
        <Fix plan={18} jacks={jacks} load={{ mission: load, fremont: 0 }} />
        <Tower />
        <MidRise />
      </MillenniumScene>
      <JackArrows cam={cam} side="mission" load={load} p={jacks} />
      <Box x={80} y={110} anchor="left" text="JAN 2023" p={ramp(f, jan - 4, jan + 10)} size={40} color={colors.gold} border={colors.gold} />
      <Box x={80} y={200} anchor="left" text="6 PILES · MISSION ST" p={ramp(f, six - 4, six + 10)} size={34} />
      <LoadReadout kips={500 * load} label="LOAD PER PILE" p={ramp(f, loaded - 10, loaded)} x={1640} y={260} />
      <Box x={1640} y={440} text="500 KIPS EACH" p={ramp(f, kips, kips + 10)} size={34} color={colors.newPile} border={colors.newPile} />
    </AbsoluteFill>
  );
};

const Shot113: React.FC = () => {
  const f = useCurrentFrame();
  const kip = at(113, "S137:kip");
  const so = at(113, "S137:so");
  const pounds = at(113, "S137:pounds#2");
  return (
    <Navy>
      <KipCard y={440} p={ramp(f, 0, 12)} p1={ramp(f, kip - 2, kip + 10)} p2={ramp(f, so, so + 12)} cars={ramp(f, so + 10, pounds + 20)} />
    </Navy>
  );
};

const Shot114: React.FC = () => {
  const f = useCurrentFrame();
  const len = shotLen(114);
  const june = at(114, "S138:June");
  const twelve = at(114, "S138:twelve");
  const same = at(114, "S138:same");
  const cam = camAt({ position: [-330, -5, 90], target: [-63, -30, 0], fov: 40 }, { position: [-290, -8, 70], target: [-63, -25, 0], fov: 40 }, len, f);
  const load = ramp(f, twelve, same + 10);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="day" camera={cam} cut={{ face: "west", at: -63 }}>
        <GroundCutaway />
        <Foundation />
        <Fix plan={18} jacks={1} load={{ mission: 1, fremont: load }} />
        <Tower />
        <MidRise />
      </MillenniumScene>
      <JackArrows cam={cam} side="fremont" load={load} p={1} />
      <Box x={80} y={110} anchor="left" text="JUNE 2023" p={ramp(f, june - 4, june + 8)} size={40} color={colors.gold} border={colors.gold} />
      <Box x={80} y={200} anchor="left" text="12 PILES · FREMONT ST" p={ramp(f, twelve - 4, twelve + 8)} size={34} />
      <LoadReadout kips={500 * load} label="LOAD PER PILE" p={ramp(f, 0, 10)} x={1640} y={260} />
      <Box x={1640} y={440} text="500 KIPS" p={ramp(f, same, same + 10)} size={34} color={colors.newPile} border={colors.newPile} />
    </AbsoluteFill>
  );
};

const Shot115: React.FC = () => {
  const f = useCurrentFrame();
  const raised = at(115, "S139:raised");
  const thousand = at(115, "S139:thousand");
  const day = at(115, "S139:day");
  const survey = at(115, "S139:survey");
  const step = at(115, "S139:step");
  const p = interpolate(f, [raised, step + 6], [0, 0.8], C);
  return (
    <Navy>
      <LoadStepsChart x={790} y={470} w={1300} h={620} p={p} enter={ramp(f, 0, 12)} />
      <Box x={1715} y={220} text="ALL 18" p={ramp(f, at(115, "S139:eighteen") - 4, at(115, "S139:eighteen") + 8)} size={40} color={colors.newPile} border={colors.newPile} />
      <Box x={1715} y={320} text="→ 1,000 KIPS" p={ramp(f, thousand, thousand + 10)} size={34} color={colors.gold} border={colors.gold} />
      <Box x={1715} y={410} text="100 A DAY" p={ramp(f, day - 6, day + 6)} size={34} />
      <Box x={1715} y={540} text="SURVEY ✓" sub="EVERY MORNING" p={ramp(f, survey - 4, survey + 8)} size={34} color={colors.ok} border={colors.ok} />
    </Navy>
  );
};

const Shot116: React.FC = () => {
  const f = useCurrentFrame();
  const june = at(116, "S140:June");
  const last = at(116, "S140:last");
  const on = at(116, "S140:on#2");
  return (
    <Navy>
      <LoadStepsChart x={790} y={470} w={1300} h={620} p={interpolate(f, [last - 6, on + 6], [0.8, 1], C)} dateTag={ramp(f, june - 2, june + 12)} />
      <Box x={1715} y={220} text="ALL 18" p={1} size={40} color={colors.newPile} border={colors.newPile} />
      <Box x={1715} y={320} text="→ 1,000 KIPS" p={1} size={34} color={colors.gold} border={colors.gold} />
      <Box x={1715} y={410} text="100 A DAY" p={1} size={34} />
    </Navy>
  );
};

const Shot117: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(117, 0);
  const worked = at(117, "S141:worked");
  const until = interpolate(f, [0, worked + 6], [2023.0, 2026.55], C);
  return (
    <Navy>
      <SettlementChart y={480} h={660} until={until} check={ramp(f, worked - 2, worked + 14)} checkAt={[560, 560]} tags={[{ year: 2025, text: "SETTLEMENT STOPPED", p: ramp(f, b - 2, b + 10), dy: -150, color: colors.ok }]} />
      <Box x={560} y={660} text="IT WORKED" p={ramp(f, worked, worked + 10)} size={40} color={colors.ok} border={colors.ok} />
    </Navy>
  );
};

const Shot118: React.FC = () => {
  const f = useCurrentFrame();
  const len = shotLen(118);
  const risen = at(118, "S143:risen");
  const slightly = at(118, "S143:slightly");
  const cam = camAt({ position: [0, 20, 560], target: [0, 20, 0], fov: 40 }, { position: [0, 10, 470], target: [0, 10, 0], fov: 40 }, len, f);
  const rise = ramp(f, risen - 6, risen + 30);
  const up = 3 * rise; // exaggerated: the real rise is a fraction of an inch
  const l = toScreen(cam, [-70, 0, 62]);
  const r = toScreen(cam, [70, 0, 62]);
  const c0 = toScreen(cam, [0, 0, 62]);
  const c1 = toScreen(cam, [0, up, 62]);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="day" camera={cam} cut={{ face: "south", at: 0 }}>
        <GroundCutaway />
        <group position={[0, up, 0]}>
          <Foundation />
        </group>
        <Tower sink={-up} />
        <MidRise />
      </MillenniumScene>
      <Svg>
        <line x1={l[0]} y1={l[1]} x2={r[0]} y2={r[1]} stroke={colors.gold} strokeWidth={4} strokeDasharray="16 10" opacity={ramp(f, 0, 12)} />
        
        <ArrowLine x1={c0[0]} y1={c0[1] + 30} x2={c1[0]} y2={Math.min(c1[1], c0[1]) - 90} p={rise} color={colors.ok} w={10} head={30} />
      </Svg>
      <Box x={r[0] + 20} y={r[1]} anchor="left" text="BEFORE" p={ramp(f, 0, 12)} size={26} color={colors.gold} border={colors.gold} />
      <Box x={960} y={150} text="RISEN" p={ramp(f, risen - 2, risen + 10)} size={50} color={colors.ok} border={colors.ok} />
      <Box x={960} y={250} text="VERY SLIGHTLY" sub="(RISE EXAGGERATED)" p={ramp(f, slightly - 2, slightly + 10)} size={34} />
    </AbsoluteFill>
  );
};

// =====================================================================
// Where it stands now (119–128)
// =====================================================================

const Shot119: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <div style={{ position: "absolute", inset: 0, scale: String(1 + 0.04 * ramp(f, 0, 74)) }}>
        <ReportStack y={490} p={ramp(f, 0, 36)} />
      </div>
      <TopTag from={at(119, "S144:publishes") - 6} top={50} color={colors.gold}>
        THE CITY STILL PUBLISHES THE DATA
      </TopTag>
    </Navy>
  );
};

const Shot120: React.FC = () => {
  const f = useCurrentFrame();
  const july = at(120, "S145:July");
  const flat = at(120, "S145:flat");
  return (
    <Navy>
      <SettlementChart
        y={470}
        reveal={interpolate(f, [0, july + 4], [0, 1], C)}
        highlight={{ from: 2023.46, to: 2026.55, p: ramp(f, flat - 4, flat + 14), color: colors.ok }}
        tags={[
          { year: 2026.55, text: "JULY 2026", sub: "REPORT No. 143", p: ramp(f, july - 2, july + 10), dx: -40, dy: -260 },
          { year: 2024.5, text: "A FLAT LINE", p: ramp(f, flat, flat + 10), dx: -260, dy: -110, color: colors.ok },
        ]}
      />
    </Navy>
  );
};

const Shot121: React.FC = () => {
  const f = useCurrentFrame();
  const fifteen = at(121, "S146:fifteen");
  const three = at(121, "S146:three");
  return (
    <Navy>
      <SettlementChart
        y={470}
        highlight={{ from: 2023.46, to: 2026.55, p: 1, color: colors.ok }}
        brackets={[
          { from: 2006.6, to: 2021.7, text: "15 YEARS SINKING", p: ramp(f, fifteen - 4, fifteen + 22), color: colors.redBright },
          { from: 2023.46, to: 2026.55, text: "3 YEARS STOPPED", p: ramp(f, three - 4, three + 14), color: colors.ok, value: 12 },
        ]}
      />
    </Navy>
  );
};

/** Two vertical rulers (0–20 in) with red levels: average and the northwest corner. */
const TwinRuler: React.FC<{ avg: number; nw: number; pA: number; pN: number; x?: number; y?: number; p?: number }> = ({ avg, nw, pA, pN, x = 1500, y = 170, p = 1 }) => {
  const h = 440;
  const k = h / 20;
  const col = (cx: number, v: number, q: number, label: string, text: string) => (
    <g opacity={0.35 + 0.65 * q}>
      <rect x={cx - 22} y={y} width={44} height={h} fill="#1b2235" stroke={INK} strokeWidth={3} />
      <rect x={cx - 22} y={y} width={44} height={v * k} fill={colors.redBright} />
      <Tx x={cx} y={y + h + 50} size={40} color={colors.gold} opacity={q}>
        {text}
      </Tx>
      <Tx x={cx} y={y + h + 86} size={22} opacity={0.9}>
        {label}
      </Tx>
    </g>
  );
  return (
    <Svg opacity={p}>
      <rect x={x - 230} y={y - 70} width={460} height={h + 180} fill="rgba(0,0,0,0.75)" stroke="rgba(255,255,255,0.3)" strokeWidth={2} />
      <Tx x={x} y={y - 26} size={26} color={colors.white}>
        SUNK SINCE 2006 (IN)
      </Tx>
      {Array.from({ length: 21 }, (_, i) => (
        <g key={i}>
          <line x1={x - 20} x2={x + (i % 5 === 0 ? 20 : 8) - 20} y1={y + i * k} y2={y + i * k} stroke={INK} strokeWidth={i % 5 === 0 ? 3 : 1.5} />
          {i % 5 === 0 ? (
            <Tx x={x - 2} y={y + i * k + 8} size={20} anchor="start" opacity={0.8}>
              {i}
            </Tx>
          ) : null}
        </g>
      ))}
      {col(x - 120, avg, pA, "AVERAGE", "~17.5")}
      {col(x + 120, nw, pN, "NW CORNER", "~20")}
    </Svg>
  );
};

const Shot122: React.FC = () => {
  const f = useCurrentFrame();
  const len = shotLen(122);
  const seventeen = at(122, "S147:seventeen");
  const twenty = at(122, "S147:twenty");
  const corner = at(122, "S147:corner");
  const cam = camAt({ position: [-60, 20, 560], target: [-60, 0, 0], fov: 40 }, { position: [-70, 10, 470], target: [-70, -5, 0], fov: 40 }, len, f);
  const avg = interpolate(f, [seventeen - 10, seventeen + 30], [0, 17.5], C);
  const nw = interpolate(f, [seventeen - 10, seventeen + 30, twenty - 6, twenty + 20], [0, 17.5, 17.5, 20], C);
  // sink drawn exaggerated (feet on screen for inches in reality)
  const down = interpolate(f, [seventeen - 10, seventeen + 30], [0, 5], C);
  const lineP = ramp(f, 4, 24);
  const l = toScreen(cam, [-75, 0, 62]);
  const r = toScreen(cam, [75, 0, 62]);
  const w0 = toScreen(cam, [-48, 0, 62]);
  const w1 = toScreen(cam, [-48, -down - 1.2 * ramp(f, twenty - 4, twenty + 16), 62]);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="day" camera={cam} cut={{ face: "south", at: 0 }}>
        <GroundCutaway />
        <group position={[0, -down, 0]}>
          <Foundation />
        </group>
        <Tower sink={down} />
        <MidRise />
      </MillenniumScene>
      <Svg>
        <g opacity={lineP}>
          <line x1={l[0]} y1={l[1]} x2={r[0]} y2={r[1]} stroke={colors.gold} strokeWidth={5} strokeDasharray="16 10" />
          <ArrowLine x1={w0[0] - 30} y1={w0[1]} x2={w1[0] - 30} y2={w1[1]} p={ramp(f, seventeen - 6, seventeen + 20)} color={colors.redBright} w={6} head={16} />
        </g>
      </Svg>
      <Box x={l[0] - 20} y={l[1]} anchor="right" text="2006 LEVEL" p={lineP} size={26} color={colors.gold} border={colors.gold} />
      <Box x={w1[0] - 50} y={w1[1] + 70} anchor="right" text="WORST CORNER (NW)" p={ramp(f, corner - 6, corner + 6)} size={26} color="#ff8a7a" border={colors.redBright} />
      <Box x={120} y={110} anchor="left" text="~17.5 IN DOWN" sub="ON AVERAGE" p={ramp(f, seventeen - 2, seventeen + 10)} size={40} color={colors.gold} border={colors.gold} />
      <Box x={120} y={240} anchor="left" text="~20 IN" sub="AT THE WORST CORNER" p={ramp(f, twenty - 2, twenty + 10)} size={40} color="#ff8a7a" border={colors.redBright} />
      <TwinRuler avg={avg} nw={nw} pA={ramp(f, seventeen - 4, seventeen + 8)} pN={ramp(f, twenty - 4, twenty + 8)} p={ramp(f, 0, 12)} x={1560} />
      <Box x={120} y={350} anchor="left" text="SINKING DRAWN EXAGGERATED" p={lineP} size={20} />
    </AbsoluteFill>
  );
};

const TILT = 4;

const Shot123: React.FC = () => {
  const f = useCurrentFrame();
  const len = shotLen(123);
  const cam = camAt(CAM.tiltWide, { position: [-150, 250, -1380], target: [-30, 300, 0], fov: 34 }, len, f);
  const tilt = interpolate(f, [0, 20], [TILT * 0.6, TILT], { ...C, easing: (t) => t * (2 - t) });
  return (
    <AbsoluteFill>
      <MillenniumScene mood="day" camera={cam}>
        <Tower tilt={tilt} sink={1.5} />
        <MidRise />
      </MillenniumScene>
      <Plumb cam={cam} tilt={tilt} p={ramp(f, 4, 24)} />
      <TiltTag p={ramp(f, 0, 8)} />
      <TopTag from={at(123, "S148:leans") - 4} top={100} size={56} color={colors.gold}>
        STILL LEANS
      </TopTag>
    </AbsoluteFill>
  );
};

const PEAK = 2023.5;
const leanAt = (y: number) => valueAt(SERIES.leanTotal as [number, number][], y);

const Shot124: React.FC = () => {
  const f = useCurrentFrame();
  const thirty = at(124, "S149:thirty");
  const nw = at(124, "S149:northwest");
  return (
    <Navy>
      <RoofLeanChart
        y={470}
        until={interpolate(f, [0, thirty + 4], [2009.5, PEAK], C)}
        rings={[{ year: PEAK, value: leanAt(PEAK), p: ramp(f, thirty - 2, thirty + 14), text: "PEAK ~30 IN", dx: -330, dy: 120, color: colors.redBright }]}
        tags={[{ year: 2016, text: "TOWARD THE NORTHWEST", p: ramp(f, nw - 4, nw + 8), value: leanAt(2016), dx: -40, dy: -110 }]}
      />
    </Navy>
  );
};

const Shot125: React.FC = () => {
  const f = useCurrentFrame();
  const back = at(125, "S150:back");
  const two = at(125, "S150:two");
  return (
    <Navy>
      <RoofLeanChart
        y={470}
        until={interpolate(f, [0, back + 6], [PEAK, 2026.55], C)}
        rings={[{ year: PEAK, value: leanAt(PEAK), p: 1, color: colors.redBright }]}
        highlight={{ from: PEAK, to: 2026.55, p: ramp(f, back - 2, back + 16), color: colors.ok }}
        tags={[{ year: 2026.3, text: "BACK ~2 IN", p: ramp(f, two - 8, two + 6), dx: -80, dy: 120, color: colors.ok }]}
      />
    </Navy>
  );
};

const Shot126: React.FC = () => {
  const f = useCurrentFrame();
  const len = shotLen(126);
  const str = at(126, "S151:straightening");
  const cam = camAt({ position: [-320, 260, -1450], target: [-20, 300, 0], fov: 34 }, { position: [80, 280, -1450], target: [-20, 300, 0], fov: 34 }, len, f);
  const tilt = interpolate(f, [10, len], [TILT, TILT - 0.6], C);
  const yr = interpolate(f, [8, len - 6], [2026, 2032.95], C);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="dusk" camera={cam}>
        <Tower tilt={tilt} sink={1.5} />
        <MidRise />
      </MillenniumScene>
      <Plumb cam={cam} tilt={tilt} p={1} />
      <TiltTag />
      <TopTag from={str - 4} top={100} color={colors.gold}>
        STRAIGHTENING · SLOWLY
      </TopTag>
      <div style={{ position: "absolute", left: 1640, top: 400, translate: "-50% -50%", background: PAPER, border: `4px solid ${colors.ink}`, boxShadow: "10px 12px 0 rgba(0,0,0,0.4)", width: 260, textAlign: "center", opacity: ramp(f, 0, 10) }}>
        <div style={{ height: 40, background: colors.redBright }} />
        <div style={{ ...mono, fontSize: 84, color: colors.ink, padding: "10px 0", translate: `0 ${(yr % 1 > 0.8 ? (yr % 1 - 0.8) * 5 : 0) * -30}px`, opacity: yr % 1 > 0.8 ? 1 - (yr % 1 - 0.8) * 5 : 1 }}>{Math.floor(yr)}</div>
        <div style={{ ...mono, fontSize: 22, color: "#5a4a30", letterSpacing: 3, paddingBottom: 12 }}>YEARS GO BY</div>
      </div>
    </AbsoluteFill>
  );
};

const Shot127: React.FC = () => {
  const f = useCurrentFrame();
  const award = at(127, "S152:award");
  return (
    <Navy>
      <div style={{ position: "absolute", inset: 0, scale: String(0.94 + 0.06 * ramp(f, 0, shotLen(127))) }}>
        <AwardPlaque y={460} p={ramp(f, 0, 16)} />
      </div>
      <TopTag from={at(127, "S152:national") - 4} top={50} color={colors.gold}>
        2025 · NATIONAL AWARD
      </TopTag>
      <Box x={960} y={820} text="STRUCTURAL ENGINEERING" p={ramp(f, award + 8, award + 20)} size={28} />
    </Navy>
  );
};

const Shot128: React.FC = () => {
  const f = useCurrentFrame();
  const prize = at(128, "S153:prize");
  const sinking = at(128, "S153:sinking");
  return (
    <Navy>
      <div style={{ position: "absolute", inset: 0, scale: "1" }}>
        <AwardPlaque y={450} ribbon={ramp(f, prize - 6, prize + 20)} />
      </div>
      <TopTag from={sinking - 2} top={40} color={colors.gold}>
        A PRIZE FOR NOT SINKING
      </TopTag>
    </Navy>
  );
};

// =====================================================================
// The six-inch syndrome (129–143)
// =====================================================================

const SYMPTOMS = ["The prediction became a promise", "Heavy and cheap don't mix", "Known before the story", "The fix has its own failure modes"];
const SYMPTOM_TAGS = ["THE PREDICTION BECAME A PROMISE", "HEAVY AND CHEAP DON'T MIX", "KNOWN BEFORE THE STORY", "THE FIX HAS ITS OWN FAILURE MODES"];

/** The post-mortem form (as in the opening), with the DIAGNOSIS row and four numbered symptom lines. */
const DiagForm: React.FC<{ p?: number; diag?: number; diagHi?: number; lines?: number; fill?: number[]; hi?: number; x?: number; y?: number; underline?: number }> = ({ p = 1, diag = 1, diagHi = 0, lines = 1, fill = [0, 0, 0, 0], hi = -1, x = 960, y = 470, underline = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: 1300, translate: `-50% ${-50 + (1 - p) * 6}%`, rotate: "-0.8deg", opacity: p, background: PAPER, color: colors.ink, padding: "28px 56px 30px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84" }}>
    <div style={{ position: "relative", ...serif, fontSize: 56, lineHeight: 1.1, display: "inline-block" }}>
      PROJECT POST-MORTEM
      <div style={{ position: "absolute", left: 0, bottom: -8, height: 7, width: `${underline * 100}%`, background: colors.redBright, borderRadius: 4 }} />
    </div>
    <div style={{ display: "flex", alignItems: "baseline", gap: 24, borderBottom: "2px solid rgba(26,26,26,0.35)", padding: "18px 0 8px" }}>
      <div style={{ ...mono, fontSize: 24, letterSpacing: 3, color: "#5a4a30", width: 250, flexShrink: 0 }}>PROJECT</div>
      <div style={{ ...serif, fontStyle: "italic", fontSize: 44, color: "#1d3a8a", whiteSpace: "nowrap" }}>Millennium Tower</div>
    </div>
    <div style={{ position: "relative", display: "flex", alignItems: "baseline", gap: 24, borderBottom: "2px solid rgba(26,26,26,0.35)", padding: "12px 0 8px" }}>
      <div style={{ position: "absolute", left: -20, right: -20, top: 2, bottom: 2, background: "rgba(242,201,76,0.55)", opacity: diagHi, transformOrigin: "left", scale: `${cl(diagHi * 1.3)} 1` }} />
      <div style={{ position: "relative", ...mono, fontSize: 24, letterSpacing: 3, color: "#5a4a30", width: 250, flexShrink: 0 }}>DIAGNOSIS</div>
      <div style={{ position: "relative", ...serif, fontStyle: "italic", fontSize: 52, color: colors.redBright, whiteSpace: "nowrap", clipPath: `inset(0 ${(1 - diag) * 100}% 0 0)`, minHeight: 60 }}>The six-inch syndrome</div>
    </div>
    <div style={{ ...mono, fontSize: 24, letterSpacing: 3, color: "#5a4a30", marginTop: 16, opacity: cl(lines * 3) }}>
      SYMPTOMS <span style={{ color: colors.redBright }}>(4)</span>
    </div>
    {[0, 1, 2, 3].map((i) => {
      const q = cl(lines * 4 - i);
      return (
        <div key={i} style={{ position: "relative", display: "flex", alignItems: "flex-end", gap: 20, height: 62, opacity: q }}>
          {hi === i ? <div style={{ position: "absolute", left: -20, right: -20, top: 6, bottom: 0, background: "rgba(242,201,76,0.45)" }} /> : null}
          <div style={{ position: "relative", ...mono, fontSize: 32, color: colors.redBright, width: 50 }}>{i + 1}.</div>
          <div style={{ position: "relative", flex: 1, height: 58, borderBottom: "2px solid rgba(26,26,26,0.45)", display: "flex", alignItems: "flex-end" }}>
            <div style={{ ...serif, fontStyle: "italic", fontSize: 44, color: "#1d3a8a", whiteSpace: "nowrap", clipPath: `inset(0 ${(1 - fill[i]) * 100}% 0 0)`, paddingBottom: 2 }}>{SYMPTOMS[i]}</div>
          </div>
        </div>
      );
    })}
  </div>
);

/** Symptom strip at the top: "N. TEXT" with four progress dots (for the shots inside each symptom). */
const Strip: React.FC<{ n: number; p?: number }> = ({ n, p = 1 }) => (
  <>
    <div style={{ position: "absolute", left: 960, top: 110, translate: `-50% ${-50 + (1 - p) * -30}%`, opacity: p, background: PAPER, border: "2px solid #b8ab84", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", padding: "10px 40px", whiteSpace: "nowrap", ...serif, fontSize: 46, color: colors.ink }}>
      <span style={{ color: colors.redBright }}>{n}.</span> {SYMPTOM_TAGS[n - 1]}
    </div>
    <div style={{ position: "absolute", left: 960, top: 172, translate: "-50% 0", display: "flex", gap: 16, opacity: p }}>
      {[0, 1, 2, 3].map((i) => (
        <div key={i} style={{ width: 16, height: 16, borderRadius: 8, background: i < n ? colors.gold : "rgba(255,255,255,0.25)" }} />
      ))}
    </div>
  </>
);

const Shot129: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(129, 0);
  const b2 = beatAt(129, 1);
  const diagnosis = at(129, "S154:diagnosis");
  return (
    <Navy>
      <DiagForm y={490} p={ramp(f, 0, 14)} underline={ramp(f, 8, 26)} diagHi={ramp(f, diagnosis - 6, diagnosis + 10)} diag={ramp(f, at(129, "S155:six-inch") - 4, at(129, "S155:syndrome") + 14)} lines={ramp(f, b2 - 6, b2 + 14)} />
      <TopTag from={b2} top={36} size={40} color={colors.gold}>
        4 SYMPTOMS
      </TopTag>
      {f < b2 ? (
        <TopTag from={diagnosis - 4} top={36} size={40} color={colors.gold}>
          {f >= b1 ? "THE SIX-INCH SYNDROME" : "THE DIAGNOSIS"}
        </TopTag>
      ) : null}
    </Navy>
  );
};

/** A "line N fills" shot: the form, the earlier lines filled, line n writes on the sentence after "One/Two/…". */
const LineFill: React.FC<{ n: number; shot: number; s: number }> = ({ n, shot, s }) => {
  const f = useCurrentFrame();
  const start = at(shot, `S${s + 1}`);
  const len = shotLen(shot);
  const fill = [0, 1, 2, 3].map((i) => (i < n - 1 ? 1 : i === n - 1 ? ramp(f, start - 2, Math.min(len - 8, start + 40)) : 0));
  const big = ramp(f, 0, 8) * (1 - ramp(f, start - 4, start + 8));
  return (
    <Navy>
      <div style={{ position: "absolute", inset: 0, scale: String(1 + 0.03 * ramp(f, 0, len)) }}>
        <DiagForm y={500} hi={n - 1} fill={fill} />
      </div>
      {big > 0.01 ? (
        <div style={{ position: "absolute", left: 1640, top: 720, translate: "-50% -50%", opacity: big, scale: String(0.8 + 0.2 * big), width: 220, height: 220, borderRadius: 110, background: PAPER, border: `8px solid ${colors.redBright}`, boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", display: "flex", alignItems: "center", justifyContent: "center", ...serif, fontSize: 170, color: colors.redBright, lineHeight: 1 }}>{n}</div>
      ) : null}
    </Navy>
  );
};

const Shot130: React.FC = () => <LineFill n={1} shot={130} s={157} />;

const Shot131: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(131, 0);
  const calc = at(131, "S159:calculation");
  const assume = at(131, "S159:assumptions");
  const rows = ["ASSUMED: HOW STIFF THE CLAY IS", "ASSUMED: HOW FAST THE CLAY SQUEEZES", "ASSUMED: HOW FAR THE LOAD SPREADS", "ASSUMED: IT SETTLES EVENLY"];
  return (
    <Navy>
      <Strip n={1} p={ramp(f, 0, 10)} />
      <Card x={960} y={560} w={1080} p={ramp(f, 2, 16)} rot={-1} pad="30px 50px 34px">
        <div style={{ display: "flex", justifyContent: "space-between", ...mono, fontSize: 24, letterSpacing: 3, color: "#5a4a30" }}>
          <span>SETTLEMENT ESTIMATE</span>
          <span>2005</span>
        </div>
        <div style={{ height: 2, background: colors.ink, margin: "10px 0 14px" }} />
        <div style={{ display: "flex", alignItems: "center", gap: 40 }}>
          <div style={{ flex: 1 }}>
            {rows.map((r, i) => (
              <div key={i} style={{ ...mono, fontSize: 22, letterSpacing: 1, color: "#3a3a3a", marginTop: 12, opacity: ramp(f, assume - 8 + i * 5, assume + 2 + i * 5), background: ramp(f, assume - 8 + i * 5, assume + 2 + i * 5) > 0.5 ? "rgba(242,201,76,0.35)" : "transparent", padding: "2px 6px" }}>
                {r}
              </div>
            ))}
            {[0.9, 0.7].map((w, i) => (
              <div key={i} style={{ height: 9, width: `${w * 100}%`, background: "#c9c0a4", marginTop: 16, opacity: ramp(f, 4, 16) }} />
            ))}
          </div>
          <div style={{ width: 300, textAlign: "center", opacity: ramp(f, calc - 6, calc + 6) }}>
            <div style={{ ...mono, fontSize: 24, letterSpacing: 3, color: "#5a4a30" }}>RESULT</div>
            <div style={{ ...serif, fontSize: 130, lineHeight: 1, color: colors.ink, borderTop: `4px double ${colors.ink}`, paddingTop: 10 }}>6 IN</div>
          </div>
        </div>
      </Card>
      <Box x={960} y={300} text="A CALCULATION, FULL OF ASSUMPTIONS" p={ramp(f, calc - 4, calc + 10) * (1 - ramp(f, b - 6, b))} size={34} color={colors.gold} border={colors.gold} />
      <Box x={960} y={300} text="TREATED LIKE A FACT" p={ramp(f, b, b + 10)} size={34} color="#ff8a7a" border={colors.redBright} />
      <Stamp text="FACT" at={at(131, "S160:fact")} x={1300} y={700} size={80} rot={-12} color={colors.redBright} />
    </Navy>
  );
};

const Shot132: React.FC = () => {
  const f = useCurrentFrame();
  const six = at(132, "S161:six");
  const moment = at(132, "S161:moment");
  const wrong = at(132, "S161:wrong");
  return (
    <Navy>
      <Strip n={1} />
      <SettlementChart
        y={560}
        h={600}
        x0={2006}
        x1={2011}
        until={interpolate(f, [0, six], [2006.6, 2008.1], C)}
        head
        rings={[{ year: 2008.1, p: ramp(f, moment - 6, moment + 14), text: "", dx: 0, dy: 0, color: colors.redBright }]}
        tags={[{ year: 2008.1, text: "FEB 2008 · ~6 IN", sub: "BEFORE MOVE-IN", p: ramp(f, six - 4, six + 10), dx: 80, dy: 160, color: colors.gold }]}
      />
      <Box x={1460} y={330} text="THE MOMENT TO RECHECK" p={ramp(f, moment, moment + 12)} size={30} color={colors.gold} border={colors.gold} />
      <Box x={1460} y={410} text="CALCULATION = WRONG?" p={ramp(f, wrong - 6, wrong + 6)} size={26} color="#ff8a7a" border={colors.redBright} />
    </Navy>
  );
};

const Shot133: React.FC = () => <LineFill n={2} shot={133} s={162} />;

/** A balance scale: concrete tower (left) outweighs a steel tower (right). */
const Balance: React.FC<{ tilt: number; p: number; x?: number; y?: number }> = ({ tilt, p, x = 960, y = 430 }) => {
  const a = (tilt * Math.PI) / 180;
  const L = 400;
  const lx = x - Math.cos(a) * L;
  const ly = y - Math.sin(a) * L;
  const rx = x + Math.cos(a) * L;
  const ry = y + Math.sin(a) * L;
  const pan = (px: number, py: number, kind: "concrete" | "steel") => (
    <g>
      <line x1={px} y1={py} x2={px - 110} y2={py + 150} stroke={INK} strokeWidth={3} />
      <line x1={px} y1={py} x2={px + 110} y2={py + 150} stroke={INK} strokeWidth={3} />
      <path d={`M ${px - 140} ${py + 150} L ${px + 140} ${py + 150} L ${px + 110} ${py + 175} L ${px - 110} ${py + 175} Z`} fill="#555c6a" stroke={OUT} strokeWidth={4} />
      {kind === "concrete" ? (
        <g>
          <rect x={px - 50} y={py - 60} width={100} height={210} fill={colors.concrete} stroke={OUT} strokeWidth={4} />
          {Array.from({ length: 7 }, (_, i) => (
            <line key={i} x1={px - 50} x2={px + 50} y1={py - 30 + i * 28} y2={py - 30 + i * 28} stroke="#8a8474" strokeWidth={3} />
          ))}
        </g>
      ) : (
        <g>
          <rect x={px - 45} y={py - 60} width={90} height={210} fill="rgba(127,155,179,0.25)" stroke="#7fb6e0" strokeWidth={4} />
          {Array.from({ length: 7 }, (_, i) => (
            <line key={i} x1={px - 45} x2={px + 45} y1={py - 30 + i * 28} y2={py - 30 + i * 28} stroke="#7fb6e0" strokeWidth={3} />
          ))}
          {Array.from({ length: 7 }, (_, i) => (
            <line key={`d${i}`} x1={px - 45} x2={px + 45} y1={py - 58 + i * 28} y2={py - 30 + i * 28} stroke="#7fb6e0" strokeWidth={2} />
          ))}
        </g>
      )}
    </g>
  );
  return (
    <Svg opacity={p}>
      <path d={`M ${x - 70} ${y + 400} L ${x + 70} ${y + 400} L ${x + 14} ${y} L ${x - 14} ${y} Z`} fill="#3a4258" stroke={OUT} strokeWidth={4} />
      <line x1={lx} y1={ly} x2={rx} y2={ry} stroke={colors.gold} strokeWidth={14} strokeLinecap="round" />
      <circle cx={x} cy={y} r={18} fill={colors.gold} stroke={OUT} strokeWidth={4} />
      {pan(lx, ly, "concrete")}
      {pan(rx, ry, "steel")}
      <Tx x={lx} y={ly + 220} size={32} color={colors.gold}>
        CONCRETE
      </Tx>
      <Tx x={rx} y={ry + 220} size={32} color="#7fb6e0">
        STEEL
      </Tx>
    </Svg>
  );
};

const Shot134: React.FC = () => {
  const f = useCurrentFrame();
  const heaviest = at(134, "S164:heaviest");
  const tilt = interpolate(f, [at(134, "S164:concrete") - 4, heaviest + 6], [0, -10], { ...C, easing: (t) => 1 - (1 - t) * (1 - t) * (1 + 1.6 * t * 0) });
  return (
    <Navy>
      <Strip n={2} />
      <Balance tilt={tilt} p={ramp(f, 0, 10)} y={480} />
      <Box x={960} y={262} text="CONCRETE: HEAVIEST WAY TO BUILD TALL" p={ramp(f, heaviest - 2, heaviest + 10)} size={32} color={colors.gold} border={colors.gold} />
    </Navy>
  );
};

/** Card: the concrete tower (heavy). */
const TowerCard: React.FC<{ x: number; y: number; p: number; check: number; s?: number }> = ({ x, y, p, check, s = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", scale: String(s), opacity: p }}>
    <div style={{ width: 560, height: 420, background: PAPER, border: "2px solid #b8ab84", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", position: "relative" }}>
      <div style={{ ...mono, fontSize: 26, letterSpacing: 4, color: "#5a4a30", padding: "18px 26px" }}>CONCRETE TOWER</div>
      <svg width={560} height={330} style={{ position: "absolute", left: 0, top: 70 }}>
        <rect x={210} y={20} width={140} height={270} fill={colors.concrete} stroke={OUT} strokeWidth={4} />
        {Array.from({ length: 9 }, (_, i) => (
          <line key={i} x1={210} x2={350} y1={48 + i * 28} y2={48 + i * 28} stroke="#8a8474" strokeWidth={3} />
        ))}
        {[160, 400].map((ax) => (
          <g key={ax}>
            <line x1={ax} y1={150} x2={ax} y2={250} stroke={colors.redBright} strokeWidth={8} />
            <path d={`M ${ax - 16} 245 L ${ax + 16} 245 L ${ax} 275 Z`} fill={colors.redBright} />
          </g>
        ))}
        <text x={280} y={320} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={26} fill={colors.redBright} letterSpacing={3}>
          HEAVY
        </text>
      </svg>
      <CheckBadge p={check} />
    </div>
  </div>
);

/** Card: piles stopping in sand, with a price tag. */
const PilesCard: React.FC<{ x: number; y: number; p: number; check: number; tag: number; s?: number }> = ({ x, y, p, check, tag, s = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", scale: String(s), opacity: p }}>
    <div style={{ width: 560, height: 420, background: PAPER, border: "2px solid #b8ab84", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", position: "relative", overflow: "hidden" }}>
      <div style={{ ...mono, fontSize: 26, letterSpacing: 4, color: "#5a4a30", padding: "18px 26px" }}>PILES IN SAND</div>
      <svg width={560} height={350} style={{ position: "absolute", left: 0, top: 70 }}>
        <rect x={0} y={40} width={560} height={60} fill={colors.bayMud} />
        <rect x={0} y={100} width={560} height={110} fill={colors.sand} />
        <rect x={0} y={210} width={560} height={140} fill={colors.clay} />
        <text x={20} y={160} textAnchor="start" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={20} fill={OUT}>SAND</text>
        <text x={20} y={280} textAnchor="start" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={20} fill={INK}>CLAY</text>
        <rect x={120} y={22} width={260} height={20} fill="#b8b2a4" stroke={OUT} strokeWidth={3} />
        {[150, 200, 250, 300, 350].map((px) => (
          <rect key={px} x={px - 6} y={42} width={12} height={140} fill={colors.pile} stroke={OUT} strokeWidth={2} />
        ))}
      </svg>
      <div style={{ position: "absolute", left: 360, top: 70, rotate: "8deg", opacity: tag, scale: String(0.8 + 0.2 * tag), background: colors.gold, border: `3px solid ${OUT}`, padding: "6px 18px", ...mono, fontSize: 28, color: OUT, letterSpacing: 3 }}>$ CHEAPER</div>
      <CheckBadge p={check} />
    </div>
  </div>
);

const CheckBadge: React.FC<{ p: number }> = ({ p }) =>
  p <= 0 ? null : (
    <svg width={110} height={110} style={{ position: "absolute", right: -10, bottom: -10, opacity: cl(p * 3) }}>
      <circle cx={55} cy={55} r={44} fill="rgba(0,0,0,0.75)" stroke={colors.ok} strokeWidth={6} />
      <path d="M 33 57 L 49 73 L 79 39" fill="none" stroke={colors.ok} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - cl(p * 1.4)} />
    </svg>
  );

const Shot135: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(135, 0);
  const sand = at(135, "S165:sand");
  const cheaper = at(135, "S165:cheaper");
  return (
    <Navy>
      <Strip n={2} />
      <TowerCard x={560} y={520} p={ramp(f, 0, 10)} check={ramp(f, b, b + 14)} />
      <PilesCard x={1360} y={520} p={ramp(f, at(135, "S165:piles") - 10, at(135, "S165:piles") + 4)} tag={ramp(f, cheaper - 2, cheaper + 8)} check={ramp(f, b + 6, b + 20)} />
      <Box x={1360} y={800} text="PILES IN SAND: CHEAPER" p={ramp(f, sand, sand + 10) * (1 - ramp(f, b - 6, b))} size={30} color={colors.gold} border={colors.gold} />
      <Box x={960} y={800} text="EACH REASONABLE" p={ramp(f, b, b + 10)} size={36} color={colors.ok} border={colors.ok} />
    </Navy>
  );
};

const Shot136: React.FC = () => {
  const f = useCurrentFrame();
  const together = ramp(f, 0, 30);
  const most = at(136, "S167:most");
  const least = at(136, "S167:least");
  const clay = ramp(f, 10, 30);
  const warn = ramp(f, least - 4, least + 16);
  const s = lerp(1, 0.72, together);
  return (
    <Navy>
      <Strip n={2} />
      <Svg>
        <rect x={160} y={700} width={1600} height={150} fill={colors.clay} opacity={clay} stroke={warn > 0 ? colors.redBright : "none"} strokeWidth={6} />
        <Tx x={200} y={790} size={30} anchor="start" opacity={clay}>
          CLAY · THE LEAST CERTAIN GROUND
        </Tx>
      </Svg>
      <TowerCard x={lerp(560, 760, together)} y={lerp(520, 470, together)} p={1} check={1 - together} s={s} />
      <PilesCard x={lerp(1360, 1160, together)} y={lerp(520, 470, together)} p={1} check={1 - together} tag={1} s={s} />
      <Svg>
        <rect x={500} y={300} width={920} height={340} fill="none" stroke={colors.redBright} strokeWidth={8} strokeDasharray="26 14" pathLength={1} opacity={warn} />
        {warn > 0.1 ? (
          <g transform={`translate(960 ${700 - 40 * warn})`} opacity={warn}>
            <path d="M 0 -50 L 52 40 L -52 40 Z" fill={colors.gold} stroke={OUT} strokeWidth={5} />
            <Tx x={0} y={30} size={56} color={OUT}>
              !
            </Tx>
          </g>
        ) : null}
      </Svg>
      <Box x={600} y={260} text="MOST WEIGHT" p={ramp(f, most - 2, most + 10)} size={34} color={colors.gold} border={colors.gold} />
      <Box x={1310} y={260} text="LEAST CERTAIN GROUND" p={ramp(f, least - 2, least + 10)} size={34} color="#ff8a7a" border={colors.redBright} />
    </Navy>
  );
};

const Shot137: React.FC = () => <LineFill n={3} shot={137} s={168} />;

const Shot138: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(138, 0);
  const b2 = beatAt(138, 1);
  const y0 = 660;
  const X = (yr: number) => 420 + ((yr - 2008) / 9) * 1200;
  const line = ramp(f, 0, 20);
  const gap = ramp(f, b2 + 6, b2 + 40);
  const items = [
    { yr: 2009, dx: -210, at: at(138, "S170:Crack") - 4, label: "CRACK GAUGES", icon: "gauge" },
    { yr: 2009, dx: 210, at: b1 - 4, label: "LETTER TO THE CITY", icon: "letter" },
    { yr: 2016, dx: 0, at: b2 - 4, label: "PUBLIC FINDS OUT", icon: "news" },
  ];
  return (
    <Navy>
      <Strip n={3} />
      <Svg>
        <rect x={X(2009)} y={y0 - 30} width={(X(2016) - X(2009)) * gap} height={60} fill="rgba(212,162,58,0.25)" />
        <Tx x={(X(2009) + X(2016)) / 2} y={y0 + 100} size={32} color={colors.gold} opacity={gap}>
          ~7 YEARS
        </Tx>
        <line x1={X(2008)} x2={X(2008) + (X(2017) - X(2008)) * line} y1={y0} y2={y0} stroke={INK} strokeWidth={5} />
        {Array.from({ length: 10 }, (_, i) => (
          <g key={i} opacity={line}>
            <line x1={X(2008 + i)} x2={X(2008 + i)} y1={y0 - 12} y2={y0 + 12} stroke={INK} strokeWidth={3} />
            {i % 2 === 0 || i === 1 ? (
              <Tx x={X(2008 + i)} y={y0 + 50} size={24} opacity={0.8}>
                {2008 + i}
              </Tx>
            ) : null}
          </g>
        ))}
        {items.map((it, i) => {
          const q = ramp(f, it.at, it.at + 14);
          const cx = X(it.yr) + it.dx;
          const cy = 400;
          return (
            <g key={i} opacity={q} transform={`translate(0 ${(1 - q) * 30})`}>
              <line x1={X(it.yr)} y1={y0} x2={cx} y2={cy + 120} stroke={colors.gold} strokeWidth={3} />
              <circle cx={X(it.yr)} cy={y0} r={12} fill={i === 2 ? colors.redBright : colors.gold} stroke={OUT} strokeWidth={3} />
              <rect x={cx - 190} y={cy - 130} width={380} height={250} fill={PAPER} stroke={OUT} strokeWidth={4} />
              {it.icon === "gauge" ? (
                <g transform={`translate(${cx} ${cy - 50}) scale(1.25)`}>
                  <path d="M -110 -10 L -40 -4 L -10 -30 L 30 6 L 110 -8" fill="none" stroke={OUT} strokeWidth={4} />
                  <rect x={-50} y={-34} width={44} height={44} fill="rgba(127,182,224,0.6)" stroke={OUT} strokeWidth={3} />
                  <rect x={6} y={-34} width={44} height={44} fill="rgba(127,182,224,0.6)" stroke={OUT} strokeWidth={3} />
                  <line x1={-28} x2={28} y1={-12} y2={-12} stroke={colors.redBright} strokeWidth={3} />
                  <line x1={-28} x2={-28} y1={-24} y2={0} stroke={colors.redBright} strokeWidth={3} />
                  <line x1={28} x2={28} y1={-24} y2={0} stroke={colors.redBright} strokeWidth={3} />
                </g>
              ) : it.icon === "letter" ? (
                <g transform={`translate(${cx} ${cy - 50}) scale(1.25)`}>
                  <rect x={-80} y={-50} width={160} height={100} fill="#efe6cf" stroke={OUT} strokeWidth={4} />
                  <path d="M -80 -50 L 0 10 L 80 -50" fill="none" stroke={OUT} strokeWidth={3} />
                  <rect x={46} y={-44} width={26} height={30} fill="#c94a3a" />
                </g>
              ) : (
                <g transform={`translate(${cx} ${cy - 50}) scale(1.25)`}>
                  <rect x={-110} y={-60} width={220} height={120} fill="#f4f1e8" stroke={OUT} strokeWidth={3} />
                  <text x={0} y={-22} textAnchor="middle" fontFamily="EB Garamond" fontWeight={700} fontSize={22} fill={OUT}>
                    TOWER SINKING
                  </text>
                  {[0, 1, 2].map((r) => (
                    <rect key={r} x={-96} y={-6 + r * 18} width={r === 2 ? 120 : 192} height={8} fill="#c9c2b0" />
                  ))}
                </g>
              )}
              <Tx x={cx} y={cy + 52} size={34} color={i === 2 ? colors.redBright : "#8a5a10"}>
                {String(it.yr)}
              </Tx>
              <Tx x={cx} y={cy + 94} size={22} color={colors.ink}>
                {it.label}
              </Tx>
            </g>
          );
        })}
      </Svg>
    </Navy>
  );
};

const Shot139: React.FC = () => {
  const f = useCurrentFrame();
  const age = at(139, "S173:age");
  const cheaper = at(139, "S173:cheaper");
  const cost = interpolate(f, [cheaper - 4, age + 30], [1, 9], C);
  return (
    <Navy>
      <Strip n={3} />
      <Big text={<span>BAD NEWS DOESN'T<br />GET CHEAPER</span>} serif y={420} size={100} p={ramp(f, 2, 16)} />
      <Svg>
        <g transform="translate(960 720)" opacity={ramp(f, cheaper - 6, cheaper + 6)}>
          {Array.from({ length: 9 }, (_, i) => (
            <rect key={i} x={-270 + i * 60} y={-20 - (i + 1) * 10} width={44} height={(i + 1) * 10 + 20} fill={i < cost ? colors.redBright : "rgba(255,255,255,0.12)"} stroke={OUT} strokeWidth={2} />
          ))}
          <Tx x={300} y={0} size={28} anchor="start" color="#ff8a7a">
            COST
          </Tx>
          <Tx x={-270} y={40} size={22} anchor="start" opacity={0.8}>
            TIME →
          </Tx>
        </g>
      </Svg>
    </Navy>
  );
};

const Shot140: React.FC = () => <LineFill n={4} shot={140} s={174} />;

const Shot141: React.FC = () => {
  const f = useCurrentFrame();
  const seven = at(141, "S176:seven");
  const before = at(141, "S176:before");
  const away = at(141, "S176:away");
  return (
    <Navy>
      <Strip n={4} />
      <LeanBar y={460} p={interpolate(f, [0, seven], [0.6, 1], C)} repairP={ramp(f, seven - 2, seven + 12)} backP={ramp(f, away - 4, away + 12)} />
      <Box x={960} y={790} text="+7 IN BEFORE IT TOOK ANY AWAY" p={ramp(f, before - 4, before + 10)} size={34} color={colors.orange} border={colors.orange} />
    </Navy>
  );
};

const Shot142: React.FC = () => {
  const f = useCurrentFrame();
  const construction = at(142, "S177:construction");
  const everything = at(142, "S177:everything");
  const grow = ramp(f, construction - 10, construction + 20);
  const rows = [
    { t: "DESIGN", a: 0, b: 0.25 },
    { t: "PERMITS", a: 0.15, b: 0.3 },
    { t: "DRILLING", a: 0.3, b: 0.5 },
    { t: "PAUSE · REVIEW", a: 0.5, b: 0.62, c: colors.redBright },
    { t: "REDESIGN", a: 0.58, b: 0.72 },
    { t: "JACKING", a: 0.74, b: 0.86 },
    { t: "MONITORING", a: 0.84, b: 1 },
  ];
  const gx = 830;
  const gw = 1000;
  const ty = lerp(470, 300, grow);
  const tx = lerp(960, 300, grow);
  const ts = lerp(1.2, 0.7, grow);
  return (
    <Navy>
      <div style={{ position: "absolute", left: tx, top: ty, translate: "-50% -50%", scale: String(ts), rotate: `${lerp(-2, -4, grow)}deg`, opacity: ramp(f, 0, 10) }}>
        <div style={{ width: 560, background: "#f6f1df", border: "2px solid #b8ab84", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", fontFamily: fonts.mono, color: colors.ink }}>
          <div style={{ background: "#e5b84c", padding: "8px 22px", fontWeight: 600, fontSize: 24, letterSpacing: 3 }}>REPAIR TICKET</div>
          <div style={{ padding: "18px 22px 22px", fontWeight: 600, fontSize: 40 }}>FIX THE FOUNDATION</div>
        </div>
      </div>
      <Svg opacity={grow}>
        <rect x={gx - 260} y={250} width={gw + 300} height={rows.length * 66 + 80} fill="rgba(5,9,22,0.85)" stroke="rgba(233,241,251,0.3)" strokeWidth={2.5} />
        <Tx x={gx - 230} y={296} size={28} anchor="start" color={colors.gold}>
          PROJECT SCHEDULE
        </Tx>
        {rows.map((r, i) => {
          const q = ramp(f, construction - 6 + i * 4, construction + 14 + i * 4);
          const y = 340 + i * 66;
          return (
            <g key={i} opacity={q}>
              <Tx x={gx - 230} y={y + 30} size={22} anchor="start">
                {r.t}
              </Tx>
              <rect x={gx + r.a * gw} y={y + 8} width={(r.b - r.a) * gw * q} height={32} fill={r.c ?? colors.newPile} stroke={OUT} strokeWidth={2} />
            </g>
          );
        })}
      </Svg>
      <Box x={1200} y={170} text="A FIX IS A CONSTRUCTION PROJECT" p={ramp(f, construction, construction + 10)} size={32} color={colors.gold} border={colors.gold} />
      <Box x={1450} y={850 - 30} text="…WITH EVERYTHING THAT COMES WITH ONE" p={ramp(f, everything, everything + 10)} size={22} />
    </Navy>
  );
};

const Shot143: React.FC = () => {
  const f = useCurrentFrame();
  const len = shotLen(143);
  const b1 = beatAt(143, 0);
  const b2 = beatAt(143, 1);
  const cam = camAt(CAM.streetDusk, CAM.streetDuskEnd, len, f);
  const tilt = interpolate(f, [b1 - 6, b1 + 24], [0, 2.5], C);
  const promise = at(143, "S178:promise");
  return (
    <AbsoluteFill>
      <MillenniumScene mood="dusk" camera={cam}>
        <Tower tilt={tilt} />
        <MidRise />
      </MillenniumScene>
      <TiltTag p={ramp(f, b1 - 4, b1 + 8)} />
      <Box x={120} y={200} anchor="left" text="6-IN PROMISE" p={ramp(f, promise - 10, promise + 4)} size={46} color={colors.gold} border={colors.gold} />
      <Box x={120} y={310} anchor="left" text="30-IN LEAN" p={ramp(f, b1, b1 + 12)} size={46} color="#ff8a7a" border={colors.redBright} />
      <Box x={120} y={420} anchor="left" text="FINALLY STOPPED GOING DOWN" p={ramp(f, b2 + 4, b2 + 18)} size={46} color={colors.ok} border={colors.ok} />
    </AbsoluteFill>
  );
};

// =====================================================================
// Thanks for watching (144–145)
// =====================================================================

const Shot144: React.FC = () => {
  const f = useCurrentFrame();
  return <MtLikeSubscribe g={f} clicks={[at(144, "S181:like"), at(144, "S181:subscribe"), at(144, "S182:helps")]} title="WORTH YOUR TIME?" />;
};

const Shot145: React.FC = () => {
  const f = useCurrentFrame();
  const end = shotLen(145);
  const thanks = at(145, "S186");
  const out = Math.min(thanks + 36, end - 600 - 42);
  const cam = camAt({ position: [-1700, 220, -330], target: [0, 640, 0], fov: 34 }, { position: [-1500, 230, -300], target: [0, 650, 0], fov: 34 }, end, f);
  return (
    <AbsoluteFill style={{ opacity: ramp(f, 0, 14) }}>
      <MtEndCard f={f} at={[at(145, "S183"), at(145, "S184"), at(145, "S185")]} thanks={thanks} out={out} end={end}>
        <MillenniumScene mood="night" camera={cam}>
          <Tower lit={1} />
          <MidRise />
        </MillenniumScene>
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(3,5,12,0.82) 0%, rgba(3,5,12,0.6) 38%, rgba(3,5,12,0) 62%)", opacity: 1 - ramp(f, out, out + 40) * 0.6 }} />
      </MtEndCard>
    </AbsoluteFill>
  );
};

/** Shots for this chapter group, by storyboard number. */
export const CHE: Record<number, React.FC> = {
  106: Shot106,
  107: Shot107,
  108: Shot108,
  109: Shot109,
  110: Shot110,
  111: Shot111,
  112: Shot112,
  113: Shot113,
  114: Shot114,
  115: Shot115,
  116: Shot116,
  117: Shot117,
  118: Shot118,
  119: Shot119,
  120: Shot120,
  121: Shot121,
  122: Shot122,
  123: Shot123,
  124: Shot124,
  125: Shot125,
  126: Shot126,
  127: Shot127,
  128: Shot128,
  129: Shot129,
  130: Shot130,
  131: Shot131,
  132: Shot132,
  133: Shot133,
  134: Shot134,
  135: Shot135,
  136: Shot136,
  137: Shot137,
  138: Shot138,
  139: Shot139,
  140: Shot140,
  141: Shot141,
  142: Shot142,
  143: Shot143,
  144: Shot144,
  145: Shot145,
};
