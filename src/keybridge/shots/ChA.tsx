import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { ParchmentCard, useEnter } from "../../grid/ui";
import { toScreen } from "../../gimli/three/World";
import { Dali, HarborScene, camAt, onDali, orbit } from "../three/Harbor";
import { colors, fonts } from "../theme";
import { at, beatAt, PhotoPrint, ramp, shotLen, Tag, TopTag, Typewriter } from "./common";
import { BridgeElevation, DataTag, Draw, HarborMap, MAP, MapPin, Navy, NoSign, PinLabel, PostMortem, ShipSide, StatBox, Svg, T, WorkLights } from "./kb";

/*
 * Chapter group A: shots 1–26 ("Hook", "What we're doing", "A bridge for 1977"), with the title card (13).
 */

const INKC = "#e9f1fb";
const OUTC = "#14161c";
const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Fade a whole shot in from black over n frames (shots that follow a different look). */
const FadeIn: React.FC<{ n?: number; children: React.ReactNode }> = ({ n = 10, children }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ opacity: interpolate(f, [0, n], [0, 1], C) }}>{children}</AbsoluteFill>;
};

/** Slow zoom of a 2D layer around a point. */
const Zoom: React.FC<{ s: number; ox?: number; oy?: number; children: React.ReactNode }> = ({ s, ox = 960, oy = 540, children }) => (
  <AbsoluteFill style={{ transform: `scale(${s})`, transformOrigin: `${ox}px ${oy}px` }}>{children}</AbsoluteFill>
);

/** Something that fades out over [a, b]. */
const Out: React.FC<{ a: number; b: number; children: React.ReactNode }> = ({ a, b, children }) => {
  const f = useCurrentFrame();
  const o = 1 - ramp(f, a, b);
  return o > 0 ? <AbsoluteFill style={{ opacity: o }}>{children}</AbsoluteFill> : null;
};

/** A dashed line that draws on with p (the kit's dashed Draw only fades). */
const DashDraw: React.FC<{ id: string; d: string; p: number; color: string; w?: number; dash?: string; opacity?: number }> = ({ id, d, p, color, w = 7, dash = "16 12", opacity = 1 }) => (
  <g opacity={opacity}>
    <mask id={id} maskUnits="userSpaceOnUse" x={0} y={0} width={1920} height={1080}>
      <path d={d} stroke="#fff" strokeWidth={w + 10} fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} strokeLinecap="round" />
    </mask>
    <path d={d} stroke={color} strokeWidth={w} fill="none" strokeDasharray={dash} mask={`url(#${id})`} strokeLinecap="round" />
  </g>
);

/** Date typed top-left (shot 1). */
const DateType: React.FC<{ text: string; from?: number }> = ({ text, from = 4 }) => {
  const p = useEnter(from - 2);
  return (
    <div style={{ position: "absolute", top: 80, left: 80, opacity: p, background: "rgba(0,0,0,0.72)", border: "1px solid rgba(255,255,255,0.25)", padding: "12px 26px", color: colors.white }}>
      <Typewriter text={text} from={from} perChar={2} style={{ fontSize: 44, letterSpacing: 4 }} />
    </div>
  );
};

// =====================================================================
// Hook
// =====================================================================

/** 1: night, the lit bridge far off on the horizon; slow push-in; the date types on. */
const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-300, 22, -1900], target: [0, 48, 0], fov: 30 }, { position: [-270, 21, -1720], target: [0, 48, 0], fov: 29 }, shotLen(1), f);
  return (
    <FadeIn n={14}>
      <HarborScene mood="night" camera={cam} bridgeProps={{ dolphins: 0, fender: 0 }} />
      <DateType text="MARCH 26, 2024" from={4} />
    </FadeIn>
  );
};

/** 2: the harbor map; the bridge across the river mouth; clock tag. */
const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(2);
  return (
    <FadeIn n={8}>
      <Zoom s={1 + 0.06 * ramp(f, 0, L)} ox={1300} oy={640}>
        <HarborMap bridge={ramp(f, 12, 40)} channel={ramp(f, 30, 70)} tunnel1={0}>
          <MapPin at={MAP.bridgeMid} text="KEY BRIDGE" p={ramp(f, 30, 42)} dx={230} dy={-110} />
        </HarborMap>
      </Zoom>
      <DataTag text="BALTIMORE · 01:25" from={at(2, "S2:twentyfive")} />
    </FadeIn>
  );
};

/** 3: Dali heads down the channel toward the lit bridge; at the beat every light on the ship snaps off. */
const Shot3: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(3);
  const off = beatAt(3, 0);
  const lit = f < off ? 1 : 0; // the blackout is a snap
  const z = interpolate(f, [0, L], [-1330, -1150]);
  const cam = camAt({ position: [-430, 70, -1900], target: [-110, 30, -720], fov: 34 }, { position: [-390, 64, -1730], target: [-100, 30, -660], fov: 33 }, L, f);
  return (
    <AbsoluteFill>
      <HarborScene mood="night" camera={cam} bridgeProps={{ dolphins: 0, fender: 0 }}>
        <Dali position={[-95, 0, z]} heading={-Math.PI / 2} lit={lit} nav={lit} />
      </HarborScene>
      <Out a={off - 14} b={off - 2}>
        <div style={{ position: "absolute", top: 90, width: "100%", display: "flex", flexDirection: "column", alignItems: "center", gap: 18 }}>
          <Tag from={at(3, "S3:thousand")} size={48} color={colors.gold}>
            ~1,000 FT
          </Tag>
          <Tag from={at(3, "S3:fortyseven")} size={44}>
            TOWARD A 47-YEAR-OLD BRIDGE
          </Tag>
        </div>
      </Out>
    </AbsoluteFill>
  );
};

/** 4: elevation line drawing; clock 01:25 → 01:29; then the spans it held go to dashed outlines. */
const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  const draw = ramp(f, 0, 30);
  const q = ramp(f, at(4, "S5:bridge") - 4, at(4, "S5:bridge") + 16);
  const m = Math.round(interpolate(f, [4, 26], [25, 29], C));
  return (
    <FadeIn n={8}>
      <Navy>
        <AbsoluteFill style={{ top: -60 }}>
          {/* after: the spans it held as dashed outlines */}
          <BridgeElevation draw={draw} spans={{ sw: "dashed", main: "dashed", ne: "dashed" }} swPier="dashed" />
          {/* before: the same spans solid, fading out on top */}
          {q < 1 ? <BridgeElevation draw={draw} approaches={false} water={false} opacity={1 - q} /> : null}
        </AbsoluteFill>
        <DataTag text={`01:${m}`} sub="A.M." from={2} />
        <TopTag from={4} size={50}>
          4 MINUTES LATER
        </TopTag>
      </Navy>
    </FadeIn>
  );
};

/** 5: six work lights dim one by one. Quiet. */
const Shot5: React.FC = () => {
  const f = useCurrentFrame();
  const t0 = 40;
  const lit = Array.from({ length: 6 }, (_, i) => 1 - ramp(f, t0 + i * 14, t0 + i * 14 + 18));
  return (
    <FadeIn n={12}>
      <Navy>
        <WorkLights lit={lit} frame={f} y={500} p={ramp(f, 2, 20)} />
        <TopTag from={at(5, "S6:six") + 6} size={50}>
          6 MEN OF THE ROAD CREW
        </TopTag>
      </Navy>
    </FadeIn>
  );
};

// =====================================================================
// What we're doing
// =====================================================================

/** 6: daylight fly-past of Dali; DALI pinned at the stern. */
const Shot6: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(6);
  const cam = camAt({ position: [-30, 34, 150], target: [-130, 24, 0], fov: 42 }, { position: [-215, 30, 135], target: [-175, 22, 0], fov: 42 }, L, f);
  const stern = toScreen(cam, onDali([0, 0, 0], 0, [-150, 26, 0]));
  return (
    <FadeIn n={8}>
      <HarborScene mood="day" bridge={false} camera={cam}>
        <Dali position={[0, 0, 0]} heading={0} />
      </HarborScene>
      <PinLabel at={stern} text="DALI" p={ramp(f, at(6, "S7:dali") - 12, at(6, "S7:dali"))} dx={-60} dy={-140} size={46} />
    </FadeIn>
  );
};

/** 7: the bridge in a 2014 Navy photo, as a wide print with a slow zoom. */
const Shot7: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(7);
  const s = 1 + 0.05 * ramp(f, 0, L, 0, 1, (t) => t);
  return (
    <FadeIn n={8}>
      <Navy>
        <AbsoluteFill style={{ transform: `scale(${s})`, transformOrigin: "960px 520px" }}>
          <PhotoPrint src="keybridge/photos/bridge-2014.jpg" x={960} y={520} w={1640} h={451} credit="U.S. NAVY PHOTO, 2014 · PUBLIC DOMAIN" rot={-0.6} />
        </AbsoluteFill>
        <div style={{ position: "absolute", top: 110, width: "100%", display: "flex", justifyContent: "center" }}>
          <ParchmentCard from={at(7, "S8:francis") - 4} style={{ padding: "12px 34px" }}>
            <div style={{ ...mono, fontSize: 40, letterSpacing: 4, color: colors.ink, whiteSpace: "nowrap" }}>FRANCIS SCOTT KEY BRIDGE · 1977</div>
          </ParchmentCard>
        </div>
      </Navy>
    </FadeIn>
  );
};

/** Case folder (shot 8). */
const Folder: React.FC<{ p: number; pages: number }> = ({ p, pages }) => (
  <div style={{ position: "absolute", left: 960, top: 455, translate: "-50% -50%", opacity: p, scale: String(0.94 + 0.06 * p) }}>
    {/* pages stacking out of the folder */}
    {Array.from({ length: 5 }, (_, i) => {
      const q = Math.max(0, Math.min(1, pages * 5 - i));
      return (
        <div key={i} style={{ position: "absolute", left: 40 + i * 8, top: -20 - q * (6 + i * 5), width: 720, height: 340, background: "#f4f1e8", border: "1px solid #b8ab84", opacity: q, rotate: `${(i % 2 ? 1 : -1) * (1 + i * 0.6)}deg`, boxShadow: "4px 4px 0 rgba(0,0,0,0.25)" }}>
          {Array.from({ length: 6 }, (_, k) => (
            <div key={k} style={{ margin: "26px 34px 0", height: 8, width: `${60 + ((k * 37 + i * 13) % 35)}%`, background: "rgba(26,26,26,0.25)" }} />
          ))}
        </div>
      );
    })}
    <div style={{ position: "relative", width: 840, height: 400, background: "#c9a965", border: "3px solid #7a6334", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)" }}>
      <div style={{ position: "absolute", top: -34, left: 0, width: 240, height: 40, background: "#c9a965", border: "3px solid #7a6334", borderBottom: "none" }} />
      <div style={{ position: "absolute", left: 60, top: 90, ...mono, fontSize: 30, letterSpacing: 4, color: "#3a2c12" }}>MARINE ACCIDENT INVESTIGATION</div>
      <div style={{ position: "absolute", left: 60, top: 150, fontFamily: fonts.serif, fontWeight: 700, fontSize: 70, color: colors.ink }}>DALI / KEY BRIDGE</div>
      <div style={{ position: "absolute", left: 60, top: 260, ...mono, fontSize: 28, letterSpacing: 3, color: "#3a2c12" }}>BALTIMORE, MARYLAND</div>
      <div style={{ position: "absolute", left: 60, top: 300, ...mono, fontSize: 28, letterSpacing: 3, color: "#3a2c12" }}>MARCH 26, 2024</div>
    </div>
  </div>
);

/** 8: case folder; a calendar strip runs 20 months; pages stack. */
const Shot8: React.FC = () => {
  const f = useCurrentFrame();
  const t0 = at(8, "S9:twenty") - 6;
  const months = Math.round(interpolate(f, [t0, t0 + 60], [0, 20], C));
  const x0 = 360;
  const w = 1200 / 20;
  return (
    <FadeIn n={8}>
      <Navy>
        <Folder p={ramp(f, 0, 14)} pages={ramp(f, t0, t0 + 70)} />
        <Svg>
          {Array.from({ length: 20 }, (_, i) => {
            const on = i < months;
            return <rect key={i} x={x0 + i * w + 3} y={730} width={w - 6} height={44} fill={on ? colors.gold : "rgba(233,241,251,0.08)"} stroke={on ? OUTC : "rgba(233,241,251,0.3)"} strokeWidth={2} opacity={ramp(f, 6, 18)} />;
          })}
          <T x={x0} y={815} size={24} anchor="start" opacity={ramp(f, 6, 18)}>
            MARCH 2024
          </T>
          <T x={x0 + 1200} y={815} size={24} anchor="end" opacity={ramp(f, t0 + 50, t0 + 62)}>
            NOVEMBER 2025
          </T>
          <T x={960} y={712} size={30} color={colors.gold} opacity={ramp(f, t0, t0 + 10)}>
            {`${months} MONTH${months === 1 ? "" : "S"}`}
          </T>
        </Svg>
        <TopTag from={t0 + 56} size={46} top={90}>
          20 MONTHS OF INVESTIGATION
        </TopTag>
      </Navy>
    </FadeIn>
  );
};

const WIRE = "M 110 600 C 420 610 620 430 900 470 S 1380 640 1640 520 L 1700 500";

/** One thin control wire (shots 9 and 10). */
const Wire: React.FC<{ p: number }> = ({ p }) => (
  <g>
    <Draw d={WIRE} p={p} color={OUTC} w={30} />
    <Draw d={WIRE} p={p} color={colors.gold} w={18} />
    <Draw d={WIRE} p={p} color="#f6d27a" w={4} opacity={0.8} />
    {/* bare copper tip and a ferrule at the end */}
    <g opacity={ramp(p, 0.92, 1)}>
      <rect x={1700} y={488} width={60} height={24} fill="#c9c9c9" stroke={OUTC} strokeWidth={4} transform="rotate(-18 1700 500)" />
      <rect x={1760} y={492} width={46} height={10} fill="#d98a4a" stroke={OUTC} strokeWidth={3} transform="rotate(-18 1700 500)" />
    </g>
  </g>
);

/** 9: macro line drawing of one thin control wire. */
const Shot9: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <FadeIn n={8}>
      <Navy>
        <Svg>
          <Wire p={ramp(f, 4, 50)} />
        </Svg>
        <TopTag from={at(9, "S10:wire") - 4} size={56} color={colors.gold}>
          ONE WIRE
        </TopTag>
      </Navy>
    </FadeIn>
  );
};

// The three-line list of shots 10–11 (drawn in SVG so the wire can shrink into row 1).
const LIST = { x: 330, w: 1260, rowH: 92, icon: 445, text: 530 };
const rowY = (top: number, i: number) => top + 160 + i * LIST.rowH;
/** Wire transform: full size → the icon box of row 1. */
const wireTo = (t: number, top: number) => {
  const s = 1 + (0.05 - 1) * t;
  const cx = 905 + (LIST.icon - 905) * t;
  const cy = 520 + (rowY(top, 0) - 520) * t;
  return `translate(${cx - s * 905} ${cy - s * 520}) scale(${s})`;
};

const PierIcon: React.FC<{ x: number; y: number }> = ({ x, y }) => (
  <g transform={`translate(${x} ${y})`} fill="none" stroke={OUTC} strokeWidth={4} strokeLinejoin="round">
    <path d="M -34 -22 L 34 -22 M -34 -14 L 34 -14" />
    <rect x={-8} y={-14} width={16} height={36} fill="#b8b2a4" />
    <path d="M -36 24 L 36 24" strokeDasharray="6 5" />
  </g>
);
const ShipsIcon: React.FC<{ x: number; y: number }> = ({ x, y }) => (
  <g transform={`translate(${x} ${y})`} fill="#c9a965" stroke={OUTC} strokeWidth={3} strokeLinejoin="round">
    <path d="M -38 16 L -24 16 L -22 8 L -40 8 Z" />
    <path d="M -16 18 L 6 18 L 9 4 L -19 4 Z" />
    <path d="M 12 20 L 40 20 L 44 -2 L 8 -2 Z" />
  </g>
);

const ThreeLines: React.FC<{ top: number; p: number; wireT: number; row2: number; row3: number }> = ({ top, p, wireT, row2, row3 }) => {
  const rows = [
    { text: "ONE WIRE", q: 1 },
    { text: "A BRIDGE ONE SHIP CAN KNOCK DOWN", q: row2 },
    { text: "40 YEARS · NOBODY CHECKS", q: row3 },
  ];
  return (
    <Svg>
      <g opacity={p}>
        <rect x={LIST.x + 16} y={top + 18} width={LIST.w} height={160 + 3 * LIST.rowH} fill="rgba(0,0,0,0.45)" />
        <rect x={LIST.x} y={top} width={LIST.w} height={160 + 3 * LIST.rowH} fill={colors.parchment} stroke="#b8ab84" strokeWidth={2} />
        <T x={LIST.x + 50} y={top + 78} size={56} color={colors.ink} anchor="start" serif weight={700}>
          WHAT IT TAKES
        </T>
        <line x1={LIST.x + 50} y1={top + 100} x2={LIST.x + LIST.w - 50} y2={top + 100} stroke={colors.ink} strokeWidth={3} />
        {rows.map((r, i) => (
          <g key={i}>
            <rect x={LIST.icon - 34} y={rowY(top, i) - 34} width={68} height={68} fill="#f4efe0" stroke={OUTC} strokeWidth={4} />
            <T x={LIST.text} y={rowY(top, i) + 15} size={42} color={colors.ink} anchor="start" opacity={i === 0 ? 1 : r.q}>
              {r.text}
            </T>
            {i > 0 && r.q < 1 ? <line x1={LIST.text} y1={rowY(top, i) + 20} x2={LIST.text + 600} y2={rowY(top, i) + 20} stroke="rgba(26,26,26,0.3)" strokeWidth={3} opacity={1 - r.q} /> : null}
          </g>
        ))}
        <g opacity={row2}>
          <PierIcon x={LIST.icon} y={rowY(top, 1)} />
        </g>
        <g opacity={row3}>
          <ShipsIcon x={LIST.icon} y={rowY(top, 2)} />
        </g>
      </g>
      <g transform={wireTo(wireT, top)}>
        <Wire p={1} />
      </g>
    </Svg>
  );
};

/** 10: the wire shrinks to one item on a three-line list. */
const Shot10: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <ThreeLines top={300} p={ramp(f, 6, 22)} wireT={ramp(f, 2, 26)} row2={0} row3={0} />
      <TopTag from={at(10, "S11:never") - 4} size={50}>
        NEVER THE WHOLE STORY
      </TopTag>
    </Navy>
  );
};

/** 11: line 2 (a bridge one ship can knock down); at the beat line 3 and ships growing 1977 → 2024. */
const Shot11: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(11, 0);
  const top = interpolate(ramp(f, b - 16, b + 6), [0, 1], [300, 110]);
  const ships = [
    { year: "1977", len: 150, kind: "1970s" as const },
    { year: "1990", len: 210, kind: "mid" as const },
    { year: "2000", len: 270, kind: "mid" as const },
    { year: "2010", len: 340, kind: "dali" as const },
    { year: "2024", len: 420, kind: "dali" as const },
  ];
  const gap = 60;
  const total = ships.reduce((s, x) => s + x.len, 0) + gap * (ships.length - 1);
  let cx = 960 - total / 2;
  return (
    <Navy>
      <ThreeLines top={top} p={1} wireT={1} row2={ramp(f, at(11, "S12:bridge") - 4, at(11, "S12:bridge") + 8)} row3={ramp(f, at(11, "S12:forty") - 4, at(11, "S12:forty") + 8)} />
      <Svg>
        {ships.map((s, i) => {
          const x = cx + s.len / 2;
          cx += s.len + gap;
          const q = ramp(f, b + 4 + i * 12, b + 16 + i * 12);
          return <ShipSide key={i} x={x} y={790} len={s.len} kind={s.kind} p={q} label={s.year} />;
        })}
      </Svg>
    </Navy>
  );
};

/** 12: the post-mortem form; a pen writes PROJECT: KEY BRIDGE; at the beat it underlines the title. */
const Shot12: React.FC = () => {
  const f = useCurrentFrame();
  const w0 = at(12, "S13:postmortem");
  const write = ramp(f, w0, w0 + 26, 0, 1, (t) => t);
  const b = beatAt(12, 0);
  const under = ramp(f, b, b + 16);
  // pen tip: along the PROJECT value while writing, then along the title underline
  const penIn = ramp(f, w0 - 12, w0);
  const writing = f < b - 4;
  const back = ramp(f, b - 4, b);
  const tip: [number, number] = writing ? [822 + write * 250, 410] : [interpolate(back, [0, 1], [1072, 378]) + under * 764, interpolate(back, [0, 1], [410, 352])];
  const penOut = 1 - ramp(f, b + 20, b + 30);
  return (
    <FadeIn n={8}>
      <Navy>
        <PostMortem
          p={ramp(f, 0, 16)}
          y={470}
          underline={under}
          fields={[{ label: "PROJECT", value: "KEY BRIDGE", p: write * 0.36 }, { label: "ROOT CAUSE" }, { label: "CONTRIBUTING FACTORS" }, { label: "LESSONS" }]}
        />
        <Svg opacity={penIn * penOut}>
          <g transform={`translate(${tip[0]} ${tip[1]}) rotate(-35)`}>
            <path d="M 0 0 L 10 -18 L 18 -10 Z" fill={OUTC} />
            <rect x={10} y={-26} width={180} height={22} rx={6} fill="#1d3a8a" stroke={OUTC} strokeWidth={3} transform="rotate(-45 10 -15)" />
          </g>
        </Svg>
      </Navy>
    </FadeIn>
  );
};

/** 13: title card over a slow 3D shot of the bridge at night (music only). */
const Shot13: React.FC = () => {
  const f = useCurrentFrame();
  const cam = orbit([0, 40, 0], 1250, 110, -2.05, -1.9, shotLen(13), f, 34);
  return (
    <FadeIn n={10}>
      <HarborScene mood="night" camera={cam} bridgeProps={{ dolphins: 0, fender: 0 }} />
      <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 100 }}>
        <ParchmentCard from={2} style={{ padding: "28px 70px", textAlign: "center" }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 74, color: colors.ink, letterSpacing: 3, lineHeight: 1.08 }}>
            THE DAY A CARGO SHIP BROUGHT DOWN
            <br />A MAJOR AMERICAN BRIDGE
          </div>
        </ParchmentCard>
      </AbsoluteFill>
    </FadeIn>
  );
};

// =====================================================================
// A bridge for 1977
// =====================================================================

const SEPIA = { line: "#e8d9b0", accent: "#f0c070" };

/** 14: 1960s map (sepia); the harbor tunnel; at the beat a dashed planned tunnel draws across the outer harbor. */
const Shot14: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(14, 0);
  return (
    <FadeIn n={10}>
      <HarborMap sepia tunnel1={ramp(f, 14, 44)}>
        <MapPin at={MAP.tunnel1[1] as [number, number]} text="HARBOR TUNNEL · 1957" p={ramp(f, 40, 52)} color={SEPIA.accent} dx={-40} dy={-150} size={26} />
        <DashDraw id="plan14" d={MAP.bridge} p={ramp(f, at(14, "S16:tunnel") - 6, at(14, "S16:tunnel") + 24)} color={SEPIA.accent} />
        <MapPin at={MAP.bridgeMid} text="PLAN: A TUNNEL" p={ramp(f, b, b + 12)} color={SEPIA.accent} dx={250} dy={-120} size={28} />
      </HarborMap>
      <TopTag from={at(14, "S15:nineteensixties")} size={46}>
        1960s · A SECOND CROSSING
      </TopTag>
    </FadeIn>
  );
};

/** 15: bid card (budget vs bids overshooting); the planned tunnel is erased, a bridge line draws in its place. */
const Shot15: React.FC = () => {
  const f = useCurrentFrame();
  const over = at(15, "S17:over");
  const br = at(15, "S17:bridge");
  const bids = interpolate(f, [at(15, "S17:bids"), over + 6], [0, 720], { ...C, easing: (t) => 1 - (1 - t) ** 3 });
  const card = ramp(f, 0, 12);
  return (
    <AbsoluteFill>
      <HarborMap sepia tunnel1={1} bridge={ramp(f, br - 4, br + 24)}>
        <MapPin at={MAP.tunnel1[1] as [number, number]} text="HARBOR TUNNEL · 1957" p={1 - ramp(f, 0, 10)} color={SEPIA.accent} dx={-40} dy={-150} size={26} />
        <DashDraw id="plan15" d={MAP.bridge} p={1} color={SEPIA.accent} opacity={1 - ramp(f, br - 24, br - 6)} />
        <g opacity={ramp(f, br - 24, br - 14) * (1 - ramp(f, br - 2, br + 8))}>
          <path d="M 1395 640 L 1455 700 M 1455 640 L 1395 700" stroke={colors.redBright} strokeWidth={10} strokeLinecap="round" />
        </g>
        <MapPin at={MAP.bridgeMid} text="A BRIDGE" p={ramp(f, br + 16, br + 28)} color={SEPIA.accent} dx={230} dy={-120} size={30} />
        {/* bid card */}
        <g opacity={card}>
          <rect x={136} y={236} width={700} height={290} fill="rgba(0,0,0,0.45)" />
          <rect x={120} y={220} width={700} height={290} fill={colors.parchment} stroke="#b8ab84" strokeWidth={2} />
          <T x={160} y={282} size={40} color={colors.ink} anchor="start" serif weight={700}>
            HARBOR TUNNEL · BIDS
          </T>
          <T x={160} y={378} size={28} color="#5a4a30" anchor="start">
            BUDGET
          </T>
          <rect x={340} y={346} width={280} height={44} fill={colors.gold} stroke={OUTC} strokeWidth={3} />
          <T x={160} y={458} size={28} color="#5a4a30" anchor="start">
            BIDS
          </T>
          {bids > 0 ? <rect x={340} y={426} width={bids} height={44} fill={colors.redBright} stroke={OUTC} strokeWidth={3} /> : null}
          <line x1={620} y1={330} x2={620} y2={490} stroke={OUTC} strokeWidth={3} strokeDasharray="6 6" />
        </g>
      </HarborMap>
      <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center", gap: 18 }}>
        <Tag from={over - 4} size={46}>
          BIDS OVER BUDGET
        </Tag>
        <Tag from={br} size={46} color={colors.gold}>
          → A BRIDGE
        </Tag>
      </div>
    </AbsoluteFill>
  );
};

/** 16: pros card with one line. */
const Shot16: React.FC = () => {
  const f = useCurrentFrame();
  const one = at(16, "S18:one");
  return (
    <FadeIn n={8}>
      <Navy>
        <div style={{ position: "absolute", left: 960, top: 470, translate: "-50% -50%", width: 1000, opacity: ramp(f, 0, 12), background: colors.parchment, color: colors.ink, padding: "30px 56px 40px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84", rotate: "-0.8deg" }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 64, borderBottom: "3px solid #1a1a1a", paddingBottom: 8, marginBottom: 18 }}>A BRIDGE: PROS</div>
          {[1, 2, 3].map((i) => (
            <div key={i} style={{ display: "flex", alignItems: "center", gap: 24, ...mono, fontSize: 44, lineHeight: 1.7, opacity: i === 1 ? 1 : 0.3 }}>
              <span>{i}.</span>
              {i === 1 ? <span style={{ color: "#1d3a8a", opacity: ramp(f, one, one + 10) }}>ONE ADVANTAGE</span> : <span style={{ flex: 1, borderBottom: "3px solid rgba(26,26,26,0.5)", height: 30 }} />}
            </div>
          ))}
        </div>
      </Navy>
    </FadeIn>
  );
};

/** Hazmat placard (diamond with a flame). */
const Hazmat: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-100} y={-100} width={200} height={200} transform="rotate(45)" fill="#e0662a" stroke={OUTC} strokeWidth={8} />
    <rect x={-86} y={-86} width={172} height={172} transform="rotate(45)" fill="none" stroke={OUTC} strokeWidth={3} />
    <path d="M 0 -78 C 26 -44 34 -26 22 -4 C 38 -12 40 -30 38 -38 C 56 -10 50 22 24 34 L -24 34 C -52 18 -50 -18 -30 -36 C -30 -18 -24 -8 -16 -4 C -26 -30 -12 -54 0 -78 Z" fill={OUTC} />
    <T x={0} y={80} size={26} color={OUTC} weight={700}>
      3
    </T>
  </g>
);

/** Tanker truck seen from above, pointing +x. */
const Tanker: React.FC<{ x: number; y: number; rot: number; s?: number }> = ({ x, y, rot, s = 1 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <rect x={-50} y={-15} width={70} height={30} rx={14} fill="#d8dde4" stroke={OUTC} strokeWidth={4} />
    <rect x={24} y={-13} width={24} height={26} rx={4} fill={colors.gold} stroke={OUTC} strokeWidth={4} />
    <rect x={-22} y={-8} width={16} height={16} transform="rotate(45 -14 0)" fill="#e0662a" stroke={OUTC} strokeWidth={2} />
  </g>
);

/** 17: tunnel sign with a crossed-out hazmat placard; at the beat a tanker drives across the new bridge. */
const Shot17: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(17, 0);
  const x = ramp(f, at(17, "S19:hazardous") - 4, at(17, "S19:hazardous") + 10);
  const no = ramp(f, at(17, "S19:allowed") - 4, at(17, "S19:allowed") + 10);
  const mapIn = ramp(f, b - 14, b + 4);
  const drive = ramp(f, b + 6, shotLen(17) - 4, 0, 1, (t) => t);
  const tx = MAP.neEnd[0] + (MAP.swEnd[0] - MAP.neEnd[0]) * drive;
  const ty = MAP.neEnd[1] + (MAP.swEnd[1] - MAP.neEnd[1]) * drive;
  const rot = (Math.atan2(MAP.swEnd[1] - MAP.neEnd[1], MAP.swEnd[0] - MAP.neEnd[0]) * 180) / Math.PI;
  return (
    <FadeIn n={8}>
      {mapIn < 1 ? (
        <Navy>
          <Svg>
            {/* tunnel portal */}
            <g opacity={ramp(f, 0, 12)}>
              <path d="M 300 820 L 300 560 A 260 240 0 0 1 820 560 L 820 820" fill="#1a2238" stroke={INKC} strokeWidth={6} />
              <path d="M 380 820 L 380 580 A 180 170 0 0 1 740 580 L 740 820 Z" fill="#05070d" stroke={INKC} strokeWidth={4} />
              <line x1={200} y1={820} x2={920} y2={820} stroke={INKC} strokeWidth={4} />
              <rect x={330} y={250} width={460} height={130} rx={12} fill="#1f6b3a" stroke="#ffffff" strokeWidth={6} />
              <T x={560} y={330} size={46} color="#ffffff" weight={700}>
                HARBOR TUNNEL
              </T>
              <line x1={400} y1={380} x2={400} y2={410} stroke={INKC} strokeWidth={6} />
              <line x1={720} y1={380} x2={720} y2={410} stroke={INKC} strokeWidth={6} />
            </g>
            <g opacity={x}>
              <Hazmat x={1340} y={540} s={1.1} />
            </g>
            <NoSign x={1340} y={540} r={190} p={no} />
          </Svg>
          <Out a={b - 16} b={b - 6}>
            <TopTag from={at(17, "S19:allowed")} size={44}>
              NO HAZMAT IN THE HARBOR TUNNELS
            </TopTag>
          </Out>
        </Navy>
      ) : null}
      {mapIn > 0 ? (
        <AbsoluteFill style={{ opacity: mapIn }}>
          <HarborMap bridge={1} tunnel1={1} tunnel2={1}>
            <NoSign x={MAP.tunnel1[1][0] + 50} y={MAP.tunnel1[1][1]} r={26} p={1} />
            <NoSign x={MAP.tunnel2[1][0] - 50} y={MAP.tunnel2[1][1]} r={26} p={1} />
            {drive > 0 ? <Tanker x={tx} y={ty} rot={rot} s={1.2} /> : null}
          </HarborMap>
          <TopTag from={at(17, "S20:bridge")} size={46} color={colors.gold}>
            THE BRIDGE COULD TAKE THEM
          </TopTag>
        </AbsoluteFill>
      ) : null}
    </FadeIn>
  );
};

/** 18: daytime, the whole bridge from the air, slow drift; date box. */
const Shot18: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-1150, 330, -1250], target: [0, 30, 0], fov: 40 }, { position: [-1000, 310, -1330], target: [0, 30, 0], fov: 40 }, shotLen(18), f);
  return (
    <FadeIn n={10}>
      <HarborScene mood="day" camera={cam} bridgeProps={{ dolphins: 0, fender: 0 }} />
      <DataTag text="OPENED 1977" from={at(18, "S21:1977") - 4} />
    </FadeIn>
  );
};

/** 19: tracking beside the bridge at deck level; the numbers appear on their words, then a main-span dimension line. */
const Shot19: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(19);
  const cam = camAt({ position: [-980, 52, -230], target: [-420, 50, 0], fov: 40 }, { position: [-150, 70, -620], target: [0, 50, 0], fov: 42 }, L, f);
  const twelve = at(19, "S22:twelve");
  const d = ramp(f, twelve - 6, twelve + 18);
  const a = toScreen(cam, [-183, 26, -14]);
  const c = toScreen(cam, [183, 26, -14]);
  const bx = a[0] + (c[0] - a[0]) * d;
  const by = a[1] + (c[1] - a[1]) * d;
  return (
    <AbsoluteFill>
      <HarborScene mood="day" camera={cam} bridgeProps={{ dolphins: 0, fender: 0 }} />
      <Svg>
        {d > 0 ? (
          <g>
            <line x1={a[0]} y1={a[1]} x2={bx} y2={by} stroke={OUTC} strokeWidth={9} />
            <line x1={a[0]} y1={a[1]} x2={bx} y2={by} stroke={colors.gold} strokeWidth={5} />
            <line x1={a[0]} y1={a[1] - 22} x2={a[0]} y2={a[1] + 22} stroke={colors.gold} strokeWidth={5} />
            <line x1={c[0]} y1={c[1] - 22} x2={c[0]} y2={c[1] + 22} stroke={colors.gold} strokeWidth={5} opacity={ramp(d, 0.9, 1)} />
          </g>
        ) : null}
      </Svg>
      <div style={{ position: "absolute", top: 90, width: "100%", display: "flex", justifyContent: "center", gap: 16 }}>
        <Tag from={at(19, "S22:four")} size={42}>
          4 LANES
        </Tag>
        <Tag from={at(19, "S22:mile")} size={42}>
          1.6 MI
        </Tag>
        <Tag from={twelve} size={42} color={colors.gold}>
          MAIN SPAN 1,200 FT
        </Tag>
      </div>
    </AbsoluteFill>
  );
};

/** Line drawing of a flag on a pole (stars and stripes, simplified). */
const Flag: React.FC<{ x: number; y: number; p: number; color: string }> = ({ x, y, p, color }) => (
  <g transform={`translate(${x} ${y})`} fill="none" stroke={color} strokeLinecap="round">
    <Draw d="M 0 0 L 0 -190" p={ramp(p, 0, 0.4)} color={color} w={5} />
    <g opacity={ramp(p, 0.3, 0.8)}>
      <path d="M 0 -186 C 40 -200 80 -172 130 -186 L 130 -106 C 80 -92 40 -120 0 -106 Z" strokeWidth={4} fill="rgba(13,42,76,0.85)" />
      {[0, 1, 2, 3, 4].map((i) => {
        const yy = -170 + i * 16;
        return <path key={i} d={`M ${i < 3 ? 52 : 2} ${yy} C 40 ${yy - 14 + (i < 3 ? 6 : 0)} 80 ${yy + 14} 128 ${yy}`} strokeWidth={4} stroke={colors.redBright} />;
      })}
      <rect x={4} y={-182} width={46} height={36} strokeWidth={3} fill="rgba(29,58,138,0.9)" />
      {[0, 1, 2].map((r) => [0, 1, 2].map((k) => <circle key={`${r}${k}`} cx={12 + k * 14} cy={-174 + r * 11} r={2.4} fill="#fff" stroke="none" />))}
    </g>
  </g>
);

/** Small 1814 sailing ship icon. */
const OldShip: React.FC<{ x: number; y: number; color: string }> = ({ x, y, color }) => (
  <g transform={`translate(${x} ${y})`} stroke={color} strokeWidth={3} strokeLinejoin="round">
    <path d="M -34 0 L 34 0 L 24 14 L -26 14 Z" fill="rgba(0,0,0,0.6)" />
    <line x1={-8} y1={0} x2={-8} y2={-52} />
    <line x1={14} y1={0} x2={14} y2={-40} />
    <path d="M -8 -48 L 8 -30 L -8 -12 Z" fill={color} />
    <path d="M 14 -36 L 28 -22 L 14 -10 Z" fill={color} />
  </g>
);

// Bridge line at t = 0.42, and the 1814 anchorage ~100 yd upstream (map not to scale).
const B42: [number, number] = [MAP.neEnd[0] + (MAP.swEnd[0] - MAP.neEnd[0]) * 0.42, MAP.neEnd[1] + (MAP.swEnd[1] - MAP.neEnd[1]) * 0.42];
const KEYSHIP: [number, number] = [B42[0] - 150, B42[1] - 6];
const B42UP = B42[0] + (64 * 106) / 396; // bridge line x at the dimension line height

/** The Fort McHenry map of shots 20–21 at progress f (frame of shot 20). */
const FortMap: React.FC<{ f: number }> = ({ f }) => {
  const fort = ramp(f, 4, 22);
  const flag = ramp(f, at(20, "S23:starspangled") - 10, at(20, "S23:starspangled") + 30, 0, 1, (t) => t);
  const ship = ramp(f, at(20, "S23:ship") - 6, at(20, "S23:ship") + 8);
  const yd = ramp(f, at(20, "S23:hundred") - 4, at(20, "S23:hundred") + 10);
  const br = ramp(f, at(20, "S23:bridge") - 10, at(20, "S23:bridge") + 22);
  return (
    <HarborMap fort={fort} labels={1}>
      <MapPin at={MAP.fort} text="FORT McHENRY" p={ramp(f, at(20, "S23:francis"), at(20, "S23:francis") + 12)} dx={-170} dy={70} size={26} />
      <Flag x={MAP.fort[0] + 2} y={MAP.fort[1] - 40} p={flag} color={colors.gold} />
      <g opacity={ship}>
        <OldShip x={KEYSHIP[0]} y={KEYSHIP[1]} color={colors.gold} />
        <T x={KEYSHIP[0] - 40} y={KEYSHIP[1] + 50} size={24} color={colors.gold} anchor="end">
          KEY'S SHIP · 1814
        </T>
      </g>
      <DashDraw id="fortbridge" d={MAP.bridge} p={br} color={colors.gold} w={8} dash="18 14" />
      <g opacity={yd}>
        <line x1={KEYSHIP[0] + 36} y1={KEYSHIP[1] - 64} x2={B42UP} y2={B42[1] - 64} stroke={INKC} strokeWidth={3} />
        <line x1={KEYSHIP[0] + 36} y1={KEYSHIP[1] - 74} x2={KEYSHIP[0] + 36} y2={KEYSHIP[1] - 54} stroke={INKC} strokeWidth={3} />
        <line x1={B42UP} y1={B42[1] - 74} x2={B42UP} y2={B42[1] - 54} stroke={INKC} strokeWidth={3} />
        <T x={(KEYSHIP[0] + 36 + B42UP) / 2} y={KEYSHIP[1] - 84} size={24}>
          ~100 YD
        </T>
      </g>
    </HarborMap>
  );
};

/** 20: Fort McHenry, the flag, Key's ship ~100 yd from the future bridge line. */
const Shot20: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <FadeIn n={10}>
      <Zoom s={1 + 0.05 * ramp(f, 0, shotLen(20))} ox={1080} oy={600}>
        <FortMap f={f} />
      </Zoom>
      <TopTag from={at(20, "S23:starspangled")} size={46}>
        STAR-SPANGLED BANNER · 1814
      </TopTag>
    </FadeIn>
  );
};

/** 21: a commuter-route sign beside the flag. */
const Shot21: React.FC = () => {
  const f = useCurrentFrame();
  const L20 = shotLen(20);
  const p = ramp(f, 6, 22);
  const plate = ramp(f, at(21, "S24:commuter") - 6, at(21, "S24:commuter") + 6);
  return (
    <AbsoluteFill>
      <Zoom s={1.05} ox={1080} oy={600}>
        <FortMap f={L20 + 100} />
      </Zoom>
      <AbsoluteFill style={{ background: "rgba(5,10,24,0.35)", opacity: p }} />
      <div style={{ position: "absolute", left: 1180, top: 170, opacity: p, translate: `0px ${(1 - p) * 30}px` }}>
        <div style={{ width: 560, background: "#1f6b3a", border: "6px solid #fff", borderRadius: 18, padding: "22px 30px", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", display: "flex", alignItems: "center", gap: 26 }}>
          <svg width={110} height={110} viewBox="0 0 110 110">
            <path d="M 8 14 L 102 14 L 100 62 C 96 86 76 98 55 106 C 34 98 14 86 10 62 Z" fill="#1d3a8a" stroke="#fff" strokeWidth={5} />
            <path d="M 8 14 L 102 14 L 102 34 L 8 34 Z" fill="#c0392b" stroke="#fff" strokeWidth={5} />
            <text x={55} y={80} fill="#fff" fontFamily="IBM Plex Mono" fontWeight={700} fontSize={34} textAnchor="middle">
              695
            </text>
          </svg>
          <div style={{ ...mono, color: "#fff", fontSize: 44, lineHeight: 1.15, letterSpacing: 2 }}>
            KEY BRIDGE
            <div style={{ fontSize: 28, opacity: 0.9 }}>OUTER HARBOR CROSSING</div>
          </div>
        </div>
        <div style={{ marginTop: 14, marginLeft: 150, width: 260, background: "#f2d03b", border: `5px solid ${OUTC}`, borderRadius: 10, padding: "10px 0", textAlign: "center", ...mono, fontSize: 30, color: OUTC, opacity: plate, scale: String(0.8 + 0.2 * plate) }}>
          COMMUTER ROUTE
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** 22: close on the two main piers; the camera moves in to the southwest pier at the waterline. */
const Shot22: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(22);
  const cam = camAt({ position: [-40, 34, -620], target: [0, 24, 0], fov: 40 }, { position: [-300, 14, -170], target: [-183, 14, 0], fov: 40 }, L, f);
  const two = at(22, "S25:two");
  const pins = ramp(f, two, two + 12) * (1 - ramp(f, 100, 115));
  const sw = toScreen(cam, [-183, 30, -12]);
  const ne = toScreen(cam, [183, 30, -12]);
  return (
    <FadeIn n={10}>
      <HarborScene mood="day" camera={cam} bridgeProps={{ dolphins: 0, fender: 0 }} />
      <PinLabel at={sw} text="SOUTHWEST PIER" p={pins} dy={-150} />
      <PinLabel at={ne} text="NORTHEAST PIER" p={pins} dy={-150} />
      <TopTag from={two} size={48}>
        2 MAIN PIERS
      </TopTag>
    </FadeIn>
  );
};

/** 23: the 1969 design code; a search for SHIP COLLISION returns nothing. */
const Shot23: React.FC = () => {
  const f = useCurrentFrame();
  const y69 = at(23, "S26:1969");
  const said = at(23, "S26:said");
  const nothing = at(23, "S26:nothing");
  const book = ramp(f, 0, 14);
  const hl = ramp(f, y69 - 4, y69 + 8);
  const sp = ramp(f, said - 30, said - 18);
  return (
    <FadeIn n={8}>
      <Navy>
        {/* booklet */}
        <div style={{ position: "absolute", left: 560, top: 515, translate: "-50% -50%", rotate: "-2deg", opacity: book, width: 520, height: 660, background: "#2f4a6e", border: "4px solid #1a2a40", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", color: "#f2ead2", padding: "60px 46px", boxSizing: "border-box" }}>
          <div style={{ ...mono, fontSize: 24, letterSpacing: 4, opacity: 0.8 }}>AMERICAN ASSOCIATION OF STATE HIGHWAY OFFICIALS</div>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 58, lineHeight: 1.08, marginTop: 50 }}>Standard Specifications for Highway Bridges</div>
          <div style={{ position: "absolute", left: 46, bottom: 70, ...mono, fontSize: 40, letterSpacing: 4, padding: "4px 12px", background: `rgba(240,200,60,${0.55 * hl})`, color: hl > 0.5 ? OUTC : "#f2ead2" }}>1969 EDITION</div>
        </div>
        {/* search box */}
        <div style={{ position: "absolute", left: 1000, top: 340, width: 780, opacity: sp, translate: `${(1 - sp) * 30}px 0px` }}>
          <div style={{ background: "#f4f1e8", border: `4px solid ${OUTC}`, padding: "18px 24px", display: "flex", alignItems: "center", gap: 18, boxShadow: "10px 12px 0 rgba(0,0,0,0.45)" }}>
            <svg width={44} height={44} viewBox="0 0 44 44">
              <circle cx={18} cy={18} r={12} fill="none" stroke={OUTC} strokeWidth={5} />
              <line x1={27} y1={27} x2={40} y2={40} stroke={OUTC} strokeWidth={6} strokeLinecap="round" />
            </svg>
            <Typewriter text="SHIP COLLISION" from={said - 20} perChar={1.6} style={{ fontSize: 44, color: OUTC, letterSpacing: 2 }} />
          </div>
          <div style={{ marginTop: 26, ...mono, fontSize: 40, letterSpacing: 3, color: "#ff8a7a", opacity: ramp(f, nothing, nothing + 8) }}>0 RESULTS</div>
          <div style={{ marginTop: 8, ...mono, fontSize: 26, letterSpacing: 3, color: INKC, opacity: 0.7 * ramp(f, nothing + 10, nothing + 20) }}>VESSEL IMPACT · 0 &nbsp; PIER PROTECTION · 0</div>
        </div>
        <TopTag from={nothing + 6} size={44} top={90}>
          1969 CODE: NOTHING ON SHIP STRIKES
        </TopTag>
      </Navy>
    </FadeIn>
  );
};

/** 24: around the southwest pier, four dolphins rise; at the beat the fender wraps the pier base. */
const Shot24: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(24);
  const b = beatAt(24, 0);
  const four = at(24, "S27:four");
  const cam = orbit([-183, 8, 0], 190, 48, -2.45, -1.35, L, f, 40);
  const dolphins = ramp(f, four - 10, four + 50, 0, 1, (t) => t);
  const fender = ramp(f, b - 12, b + 20);
  const dol = toScreen(cam, [-205, 6, -42]);
  const fen = toScreen(cam, [-183, 4.5, -23]);
  return (
    <FadeIn n={10}>
      <HarborScene mood="day" camera={cam} bridgeProps={{ dolphins, fender }} />
      <PinLabel at={dol} text="4 DOLPHINS" p={ramp(f, four + 6, four + 18) * (1 - ramp(f, b - 20, b - 8))} dx={-120} dy={-170} size={34} />
      <PinLabel at={fen} text="CRUSHABLE FENDER · CONCRETE + TIMBER" p={ramp(f, b + 10, b + 22)} dx={0} dy={-200} size={32} />
    </FadeIn>
  );
};

/** Pier with dolphin and fender in elevation (shot 25), waterline at y = wl. */
const PierSide: React.FC<{ x: number; wl: number; p: number }> = ({ x, wl, p }) => (
  <g opacity={p} fill="none" stroke={INKC} strokeWidth={4} strokeLinejoin="round">
    <rect x={x - 40} y={240} width={80} height={wl + 90 - 240} fill="rgba(233,241,251,0.08)" />
    <path d={`M ${x - 140} 240 L ${x + 260} 240 M ${x - 140} 210 L ${x + 260} 210`} />
    <rect x={x - 78} y={wl - 40} width={156} height={70} fill="rgba(107,86,64,0.5)" stroke={colors.gold} />
    <rect x={x - 200} y={wl - 34} width={70} height={110} rx={8} fill="rgba(184,178,164,0.3)" stroke={colors.gold} />
    <g stroke="none">
    <T x={x} y={200} size={24} color={INKC}>
      PIER
    </T>
    <T x={x + 90} y={wl - 54} size={22} color={colors.gold} anchor="start">
      FENDER
    </T>
    <T x={x - 165} y={wl - 48} size={22} color={colors.gold}>
      DOLPHIN
    </T>
    </g>
  </g>
);

/** 25: a 1970s container ship silhouette against the pier protection. */
const Shot25: React.FC = () => {
  const f = useCurrentFrame();
  const wl = 700;
  const sx = interpolate(f, [0, shotLen(25)], [700, 760], C);
  return (
    <FadeIn n={8}>
      <Navy>
        <Svg>
          <line x1={0} y1={wl} x2={1920} y2={wl} stroke={INKC} strokeWidth={3} opacity={0.5} strokeDasharray="30 18" />
          <PierSide x={1480} wl={wl} p={ramp(f, 0, 12)} />
          <ShipSide x={sx} y={wl + 40} len={620} kind="1970s" p={ramp(f, 8, 22)} label="CONTAINER SHIP · 1970s" />
        </Svg>
        <TopTag from={at(25, "S28:sized") - 2} size={48}>
          SIZED FOR 1970s SHIPS
        </TopTag>
      </Navy>
    </FadeIn>
  );
};

/** 26: container counter: 2,000–3,000. */
const Shot26: React.FC = () => {
  const f = useCurrentFrame();
  const two = at(26, "S29:two");
  const three = at(26, "S29:three");
  const n = Math.round(interpolate(f, [two - 4, three - 4], [0, 2000], { ...C, easing: (t) => 1 - (1 - t) ** 2 }) / 50) * 50;
  const range = ramp(f, three, three + 10);
  const cols = 15;
  const W = 64;
  const x0 = 960 - (cols * W) / 2;
  return (
    <FadeIn n={8}>
      <Navy>
        <StatBox x={960} y={300} p={ramp(f, 0, 14)} label="CONTAINERS PER SHIP · 1970s" value={range > 0.5 ? "2,000–3,000" : n.toLocaleString("en-US")} />
        <Svg>
          {Array.from({ length: 30 }, (_, i) => {
            const solid = i < 20;
            const q = solid ? ramp(f, two - 4 + i * 1.4, two + 2 + i * 1.4) : ramp(f, three + (i - 20) * 1.6, three + 6 + (i - 20) * 1.6);
            const c = i % cols;
            const r = Math.floor(i / cols);
            return <rect key={i} x={x0 + c * W + 4} y={520 + r * 52} width={W - 8} height={42} fill={solid ? colors.gold : "rgba(212,162,58,0.3)"} stroke={solid ? OUTC : colors.gold} strokeWidth={3} strokeDasharray={solid ? undefined : "8 6"} opacity={q} />;
          })}
          <T x={960} y={700} size={24} opacity={ramp(f, two, two + 12) * 0.8}>
            EACH BOX = 100 CONTAINERS
          </T>
        </Svg>
      </Navy>
    </FadeIn>
  );
};

/** Shots for this chapter group, by storyboard number. */
export const CHA: Record<number, React.FC> = {
  1: Shot1,
  2: Shot2,
  3: Shot3,
  4: Shot4,
  5: Shot5,
  6: Shot6,
  7: Shot7,
  8: Shot8,
  9: Shot9,
  10: Shot10,
  11: Shot11,
  12: Shot12,
  13: Shot13,
  14: Shot14,
  15: Shot15,
  16: Shot16,
  17: Shot17,
  18: Shot18,
  19: Shot19,
  20: Shot20,
  21: Shot21,
  22: Shot22,
  23: Shot23,
  24: Shot24,
  25: Shot25,
  26: Shot26,
};


