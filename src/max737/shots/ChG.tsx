import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import world110 from "world-atlas/countries-110m.json";
import { camAt, StorageRows, World } from "../three/scenes";
import { colors } from "../theme";
import { at, beatAt, ramp, shotLen } from "./common";
import { DateType, TagAt } from "./ChA";
import { Box, EUROPE, FadeIn, GeoMap, GRAY, INKC, mono, Navy, OUTC, Paper, PilotCap, PlaneSide, serif, Svg, Timer, VIEWS } from "./kit";

/*
 * Chapter group G: shots 110–124: the grounding (China first, the FAA among the last), 387 MAXes
 * parked for 20 months, the findings, the CEO (no name, no face), the 2021 settlement ($2.5B:
 * $1.77B airlines, $243.6M fine, $500M families), the 2024 door plug, and the court case as the
 * record has it (plea rejected, new deal, dismissed Nov 2025, appeal denied 2026).
 */

const RED = "#9b2f2f";
const ALL = (world110 as unknown as { objects: { countries: { geometries: { properties: { name: string } }[] } } }).objects.countries.geometries.map((g) => g.properties.name);
const LAST = ["United States of America", "Canada"];

/** Countries red by frame: China at c, the rest staggered from e, the US and Canada at u. */
const groundFills = (f: number, c: number, e: number, u: number) => {
  const out: Record<string, string> = {};
  ALL.forEach((n, i) => {
    if (n === "China") {
      if (f >= c) out[n] = RED;
    } else if (LAST.includes(n)) {
      if (f >= u) out[n] = RED;
    } else {
      const eu = EUROPE.includes(n);
      const t = e + (eu ? (i % 7) * 2 : 14 + ((i * 13) % 30));
      if (f >= t) out[n] = RED;
    }
  });
  return out;
};

/** 110: China first; beat: Europe, then almost everyone. */
const Shot110: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(110, 0);
  return (
    <AbsoluteFill>
      <GeoMap view={VIEWS.world} world fills={groundFills(f, 20, b, 1e9)} />
      <TagAt a={18} text="MARCH 11, 2019 · CHINA GROUNDS THE MAX" />
      <TagAt a={b} text="THEN EUROPE · THEN ALMOST EVERYONE" y={180} color={INKC} />
    </AbsoluteFill>
  );
};

/** 111: the US turns red last. */
const Shot111: React.FC = () => {
  const f = useCurrentFrame();
  const u = at(111, "S154:march");
  return (
    <AbsoluteFill>
      <GeoMap view={VIEWS.world} world fills={groundFills(f, -100, -100, u)} />
      <TagAt a={u} text="MARCH 13 · FAA, ONE OF THE LAST" />
    </AbsoluteFill>
  );
};

/** 112: rows of parked MAXes, engine covers on; slow aerial drift; beat: 20 months. */
const Shot112: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(112, 0);
  const L = shotLen(112);
  const cam = camAt({ position: [-150, 95, 200], target: [0, 0, 0], fov: 34 }, { position: [-110, 85, 215], target: [10, 0, 0], fov: 34 }, L, f);
  const m = Math.max(1, Math.round(20 * ramp(f, b, L - 10)));
  return (
    <FadeIn n={8}>
      <World mood="desert" ground="apron" camera={cam} frame={f}>
        <StorageRows rows={3} cols={6} />
      </World>
      <TagAt a={8} text="387 MAXes · ALL ON THE GROUND" />
      {f >= b - 6 ? <Timer x={1620} y={230} text={`${m} MO`} label="GROUNDED" color={colors.gold} p={ramp(f, b - 6, b)} size={84} /> : null}
      <TagAt a={b} text="20 MONTHS" y={180} color={INKC} />
    </FadeIn>
  );
};

/** The findings list, rows appear by p. */
const Findings: React.FC<{ p: number[]; f: number }> = ({ p, f }) => {
  const rows = ["A HAZARD RATED TOO LOW", "PAPERWORK DIDN'T FOLLOW THE DESIGN", "CHECKING LEFT TO BOEING", "PILOTS KEPT IN THE DARK"];
  return (
    <>
      <div style={{ position: "absolute", left: 960, top: 600, translate: "-50% -50%", width: 1400, background: "#0b1120", border: "3px solid #3a4560", padding: "26px 44px", boxShadow: "14px 16px 0 rgba(0,0,0,0.5)", opacity: ramp(f, 0, 8) }}>
        <div style={{ ...mono, fontSize: 30, letterSpacing: 5, color: "#8a93ad", marginBottom: 10 }}>INVESTIGATIONS · FINDINGS</div>
        {rows.map((r, i) => (
          <div key={r} style={{ display: "flex", alignItems: "center", gap: 30, height: 120, borderTop: "1px solid #24304a", opacity: 0.18 + 0.82 * p[i] }}>
            <span style={{ ...serif, fontSize: 64, color: colors.redBright, width: 50 }}>{i + 1}</span>
            <span style={{ width: 180 }} />
            <span style={{ ...mono, fontSize: 46, color: INKC, letterSpacing: 2 }}>{p[i] > 0.01 ? r : "· · ·"}</span>
          </div>
        ))}
      </div>
      <Svg>
        {/* row icons, centered at x≈450 */}
        <g opacity={p[0]} transform="translate(430 452)">
          {["#5c8f6a", "#c9a23a", colors.orange, colors.redBright].map((c, i) => (
            <rect key={c} x={-80 + i * 42} y={-22} width={36} height={44} rx={4} fill={i === 1 ? c : "none"} stroke={c} strokeWidth={4} />
          ))}
        </g>
        <g opacity={p[1]} transform="translate(430 573)">
          <rect x={-80} y={-34} width={60} height={70} fill={colors.parchment} />
          <rect x={20} y={-34} width={60} height={70} fill={colors.parchment} />
          <text x={0} y={16} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={44} fill={colors.redBright}>≠</text>
        </g>
        <g opacity={p[2]} transform="translate(430 694)">
          <rect x={-90} y={-26} width={70} height={52} rx={6} fill="none" stroke={INKC} strokeWidth={4} />
          <path d="M -14 0 L 14 0" stroke={colors.gold} strokeWidth={5} />
          <path d="M 8 -8 L 18 0 L 8 8" fill="none" stroke={colors.gold} strokeWidth={5} />
          <rect x={22} y={-26} width={70} height={52} rx={6} fill="none" stroke={colors.gold} strokeWidth={4} />
          <rect x={44} y={-14} width={26} height={28} fill={colors.redBright} />
        </g>
        <g opacity={p[3]}>
          <PilotCap x={430} y={826} s={0.55} shadow={1} />
        </g>
      </Svg>
    </>
  );
};

/** 113: findings; beat: finding 1. */
const Shot113: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(113, 0);
  return (
    <Navy>
      <Findings f={f} p={[ramp(f, b, b + 8), 0, 0, 0]} />
      <TagAt a={4} text="WHAT THE INVESTIGATIONS FOUND" />
    </Navy>
  );
};

/** 114: finding 2; beat: finding 3. */
const Shot114: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(114, 0);
  return (
    <Navy>
      <Findings f={20} p={[1, ramp(f, 2, 10), ramp(f, b, b + 8), 0]} />
      <TagAt a={-20} text="WHAT THE INVESTIGATIONS FOUND" />
    </Navy>
  );
};

/** 115: finding 4. */
const Shot115: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Findings f={20} p={[1, 1, 1, ramp(f, 2, 10)]} />
      <TagAt a={-20} text="WHAT THE INVESTIGATIONS FOUND" />
    </Navy>
  );
};

/** 116: an org chart; the top box goes gray. No name, no face. */
const Shot116: React.FC = () => {
  const f = useCurrentFrame();
  const g = ramp(f, 30, 40);
  return (
    <Navy>
      <Svg>
        <g opacity={ramp(f, 2, 10)}>
          <path d="M 960 430 L 960 520 M 560 520 L 1360 520 M 560 520 L 560 580 M 960 520 L 960 580 M 1360 520 L 1360 580" stroke={GRAY} strokeWidth={5} fill="none" />
          <Box x={960} y={370} w={340} h={120} text="CEO" color={g > 0.5 ? GRAY : colors.gold} fill={g > 0.5 ? "#0c1222" : "#121a33"} size={56} />
          {[560, 960, 1360].map((x) => (
            <Box key={x} x={x} y={640} w={260} h={100} text="" color={GRAY} />
          ))}
          <line x1={780} y1={320} x2={1140} y2={420} stroke={colors.redBright} strokeWidth={10} strokeLinecap="round" opacity={g} />
        </g>
      </Svg>
      <DateType text="DEC 2019" from={4} />
      <TagAt a={30} text="CEO FIRED" y={180} red />
    </Navy>
  );
};

/** A court building line drawing. */
const Court: React.FC<{ x?: number; y?: number; s?: number; p?: number }> = ({ x = 960, y = 560, s = 1, p = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p} fill="none" stroke={INKC} strokeWidth={5} strokeLinejoin="round">
    <path d="M -300 -120 L 0 -230 L 300 -120 Z" />
    <line x1={-320} y1={-110} x2={320} y2={-110} />
    {[-240, -120, 0, 120, 240].map((cx) => (
      <rect key={cx} x={cx - 24} y={-100} width={48} height={240} />
    ))}
    <line x1={-340} y1={150} x2={340} y2={150} />
    <line x1={-360} y1={180} x2={360} y2={180} />
  </g>
);

/** 117: the court; $2.5 billion; two employees misled the regulator. */
const Shot117: React.FC = () => {
  const f = useCurrentFrame();
  const m = at(117, "S163:misled");
  const d = at(117, "S163:billion");
  return (
    <Navy>
      <Svg>
        <Court x={520} y={600} s={0.9} p={ramp(f, 2, 12)} />
      </Svg>
      <div style={{ position: "absolute", left: 1340, top: 430, translate: "-50% -50%", opacity: ramp(f, m - 6, m + 4), ...mono, fontSize: 38, color: INKC, background: "rgba(0,0,0,0.6)", border: "2px solid rgba(255,255,255,0.3)", padding: "18px 30px", textAlign: "center", lineHeight: 1.35 }}>
        ADMITTED: TWO EMPLOYEES
        <br />
        MISLED THE REGULATOR
      </div>
      <div style={{ position: "absolute", left: 1340, top: 700, translate: "-50% -50%", opacity: ramp(f, d - 6, d + 4), scale: String(0.9 + 0.1 * ramp(f, d - 6, d + 4)), background: colors.parchment, color: colors.ink, padding: "26px 60px", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", textAlign: "center" }}>
        <div style={{ ...serif, fontSize: 120, lineHeight: 1 }}>$2.5 billion</div>
        <div style={{ ...mono, fontSize: 26, letterSpacing: 3, marginTop: 8 }}>TO SETTLE A CRIMINAL FRAUD CHARGE</div>
      </div>
      <TagAt a={4} text="2021 · CRIMINAL FRAUD CHARGE SETTLED · $2.5B" />
    </Navy>
  );
};

/** 118: the $2.5B as a pie; beat: the families' slice. */
const Shot118: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(118, 0);
  const parts = [
    { v: 1.77, label: "$1.77B AIRLINES", color: colors.gold, hi: 0 },
    { v: 0.2436, label: "$0.24B FINE", color: GRAY, hi: 0 },
    { v: 0.5, label: "$500M FAMILIES", color: colors.mcas, hi: 1 },
  ];
  const tot = parts.reduce((s, q) => s + q.v, 0);
  const grow = ramp(f, 2, 30);
  let a0 = -Math.PI / 2;
  const [cx, cy, r] = [760, 600, 300];
  return (
    <Navy>
      <Svg>
        {parts.map((q, i) => {
          const a1 = a0 + (q.v / tot) * Math.PI * 2 * grow;
          const mid = (a0 + a1) / 2;
          const pop = q.hi ? 30 * ramp(f, b, b + 10) : 0;
          const ox = Math.cos(mid) * pop;
          const oy = Math.sin(mid) * pop;
          const large = a1 - a0 > Math.PI ? 1 : 0;
          const d = `M ${cx + ox} ${cy + oy} L ${cx + ox + Math.cos(a0) * r} ${cy + oy + Math.sin(a0) * r} A ${r} ${r} 0 ${large} 1 ${cx + ox + Math.cos(a1) * r} ${cy + oy + Math.sin(a1) * r} Z`;
          const lab = (
            <text key={`t${i}`} x={1180} y={420 + i * 120} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={i === 2 ? 56 : 48} fill={q.color} opacity={i === 2 ? ramp(f, b, b + 8) : ramp(f, 20, 30)}>
              ■ {q.label}
            </text>
          );
          a0 = a1;
          return (
            <g key={i}>
              <path d={d} fill={q.color} stroke={OUTC} strokeWidth={4} opacity={q.hi ? 0.5 + 0.5 * ramp(f, b, b + 8) : 1} />
              {lab}
            </g>
          );
        })}
      </Svg>
      <TagAt a={6} text="MOST → AIRLINES" />
      <TagAt a={b} text="$500M → THE FAMILIES" y={180} color={colors.mcas} />
    </Navy>
  );
};

/** 119: 2024; a door plug on a different MAX (a MAX 9). */
const Shot119: React.FC = () => {
  const f = useCurrentFrame();
  const o = at(119, "S166:oregon");
  return (
    <Navy>
      <Svg>
        <g transform="translate(0 70)">
          <PlaneSide x={960} y={600} s={1.4} p={ramp(f, 2, 12)} />
        <g opacity={ramp(f, 20, 30)}>
          <rect x={700} y={540} width={34} height={46} rx={6} fill="none" stroke={colors.redBright} strokeWidth={6} />
          <path d="M 717 530 L 717 420 L 640 420" fill="none" stroke={colors.redBright} strokeWidth={4} />
          <text x={630} y={408} textAnchor="end" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={36} fill="#ff8a7a">DOOR PLUG</text>
        </g>
        </g>
        <text x={1500} y={330} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34} fill={INKC} letterSpacing={4} opacity={ramp(f, 10, 20)}>
          737 MAX 9 · NOT MCAS
        </text>
      </Svg>
      <DateType text="JANUARY 2024" from={4} />
      <TagAt a={20} text="DOOR PLUG · A DIFFERENT MAX" y={180} color={INKC} />
      <TagAt a={o} text="OVER OREGON" y={280} color={INKC} />
    </Navy>
  );
};

/** 120: the 2021 settlement page; BREACHED? */
const Shot120: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Paper x={960} y={620} w={900} h={640} title="2021 SETTLEMENT" sub="DEFERRED PROSECUTION AGREEMENT" lines={8} rot={-1.5} p={ramp(f, 0, 8)} stamp={{ text: "BREACHED?", p: ramp(f, 24, 30) }} />
      <TagAt a={10} text="PROSECUTORS: SETTLEMENT BROKEN" red />
    </Navy>
  );
};

/** The court-case timeline; k = how many ticks are lit. */
const CaseLine: React.FC<{ k: number[] }> = ({ k }) => {
  const ticks = [
    { x: 0.0, t: "2021", s: "SETTLEMENT", c: INKC },
    { x: 0.25, t: "2024", s: "GUILTY PLEA", c: colors.gold },
    { x: 0.42, t: "DEC 2024", s: "REJECTED", c: colors.redBright },
    { x: 0.6, t: "2025", s: "NEW DEAL", c: colors.gold },
    { x: 0.8, t: "NOV 2025", s: "DISMISSED", c: colors.redBright },
    { x: 1.0, t: "2026", s: "APPEAL DENIED", c: colors.redBright },
  ];
  const [x0, x1, y] = [220, 1700, 640];
  return (
    <Svg>
      <Court x={960} y={330} s={0.45} p={0.35} />
      <line x1={x0} y1={y} x2={x1} y2={y} stroke={GRAY} strokeWidth={6} />
      {ticks.map((t, i) => {
        const q = k[i] ?? 0;
        const x = x0 + (x1 - x0) * t.x;
        return (
          <g key={i} opacity={0.2 + 0.8 * q}>
            <circle cx={x} cy={y} r={16} fill={q > 0.5 ? t.c : "#0c1326"} stroke={t.c} strokeWidth={5} />
            <text x={x} y={y - 40} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={t.c}>{t.t}</text>
            <text x={x} y={y + 64} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={t.c} letterSpacing={1}>{t.s}</text>
          </g>
        );
      })}
    </Svg>
  );
};

/** 121: plea, rejected, new deal. */
const Shot121: React.FC = () => {
  const f = useCurrentFrame();
  const r = at(121, "S168:threw");
  const n = at(121, "S168:new");
  return (
    <Navy>
      <CaseLine k={[1, ramp(f, 2, 10), ramp(f, r, r + 8), ramp(f, n, n + 8)]} />
      <TagAt a={4} text="PLEA · REJECTED · NEW DEAL" />
    </Navy>
  );
};

/** 122: Nov 2025, dismissed. */
const Shot122: React.FC = () => {
  const f = useCurrentFrame();
  const d = at(122, "S169:dismissed");
  return (
    <Navy>
      <CaseLine k={[1, 1, 1, 1, ramp(f, d, d + 8)]} />
      <TagAt a={d} text="NOV 2025 · DISMISSED" red />
    </Navy>
  );
};

/** 123: the judge, paraphrased. */
const Shot123: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <Court x={960} y={330} s={0.45} p={0.35} />
      </Svg>
      <div style={{ position: "absolute", left: 960, top: 620, translate: "-50% -50%", width: 1360, opacity: ramp(f, 2, 12), background: colors.parchment, color: colors.ink, padding: "40px 70px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", textAlign: "center" }}>
        <div style={{ ...serif, fontSize: 64, lineHeight: 1.2 }}>Not in the public interest, in his view. But no power to stop it.</div>
        <div style={{ ...mono, fontSize: 26, letterSpacing: 4, marginTop: 20, color: "#5a4a30" }}>THE JUDGE, NOVEMBER 2025 · PARAPHRASED</div>
      </div>
      <TagAt a={4} text="THE JUDGE (PARAPHRASED)" />
    </Navy>
  );
};

/** 124: 2026, appeal denied. */
const Shot124: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(124, "S171:appeals");
  return (
    <Navy>
      <CaseLine k={[1, 1, 1, 1, 1, ramp(f, a, a + 8)]} />
      <TagAt a={a} text="2026 · APPEALS COURT: FAMILIES' BID DENIED" red />
    </Navy>
  );
};

export const CHG: Record<number, React.FC> = {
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
};
