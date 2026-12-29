import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { rng } from "../../orbit/three/Space";
import { colors, fonts } from "../theme";
import { Port, PORT_CAMS } from "../three/Port";
import { at, beatAt, ramp, shotLen } from "./common";
import { CalStrip, Cap, CapR, CellTower, ClockFace, Cover, DayBar, GeoMap, HBar, INK, Lower, mono, Navy, OFF, OK, OUT, Pager, Pin, PlantIcon, Rack, REAL, RealBg, RealFrame, RealTag, RED, Sat2D, serif, SIG, SigArcs, Svg, T, TowerIcon, WARN } from "./kit";

/*
 * Part E: shots 100–131. "Day 2: what time is it?" (100–115) and "Days 3 and 4: what doesn't break" (116–131;
 * 131 ends in a 2 s music-only hold). SCENARIO shots carry the DayBar (day 2, then 3, then 4 at the port);
 * REAL shots carry the gold tag. No people, no company names, plain type for the reports.
 */

const MONO = "IBM Plex Mono";
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const lin = (f: number, a: number, b: number) => clamp01((f - a) / (b - a));
/** A second hand that steps once every `per` frames (snaps over 4 frames). */
const tick = (f: number, per = 15) => {
  const k = Math.floor(f / per);
  return k + ramp(f - k * per, 0, 4);
};
const mix = (a: string, b: string, t: number) => {
  const pa = parseInt(a.slice(1), 16);
  const pb = parseInt(b.slice(1), 16);
  const ch = (sh: number) => Math.round(((pa >> sh) & 255) + (((pb >> sh) & 255) - ((pa >> sh) & 255)) * clamp01(t));
  return `rgb(${ch(16)},${ch(8)},${ch(0)})`;
};
const HL = (hi: number): React.CSSProperties => ({ backgroundImage: "linear-gradient(rgba(242,194,48,0.78), rgba(242,194,48,0.78))", backgroundRepeat: "no-repeat", backgroundSize: `${hi * 100}% 100%`, boxDecorationBreak: "clone", WebkitBoxDecorationBreak: "clone", padding: "2px 8px" });
/** Scales its children about a point (slow push-ins; enlarging the kit's covers). */
const Scaled: React.FC<{ s: number; cx?: number; cy?: number; children: React.ReactNode }> = ({ s, cx = 960, cy = 500, children }) => <AbsoluteFill style={{ transform: `scale(${s})`, transformOrigin: `${cx}px ${cy}px` }}>{children}</AbsoluteFill>;
const STARS = (() => {
  const r = rng(1700);
  return Array.from({ length: 90 }, () => [r() * 1920, r() * 520, 0.8 + r() * 1.5, r() * 6] as const);
})();
const Stars2D: React.FC<{ f: number; o?: number }> = ({ f, o = 1 }) => (
  <>
    {STARS.map(([x, y, r, ph], i) => (
      <circle key={i} cx={x} cy={y} r={r} fill="#fff" opacity={o * (0.45 + 0.3 * Math.sin(f / 11 + ph))} />
    ))}
  </>
);

// =====================================================================
// 100 · Wednesday: the real problem is time
// =====================================================================

const Shot100: React.FC = () => {
  const f = useCurrentFrame();
  const big = 1 - ramp(f, 22, 44);
  const aSwap = at(100, "S152:nothing");
  const pinP = ramp(f, 40, 54);
  const sw = ramp(f, aSwap, aSwap + 22);
  return (
    <Navy>
      <Svg>
        {/* a map tile with a pin: yesterday's problem */}
        <g opacity={pinP * (1 - sw)} transform={`translate(960 520) scale(${1 - 0.25 * sw})`}>
          <rect x={-300} y={-200} width={600} height={400} rx={18} fill="#e8e4d6" stroke={INK} strokeWidth={6} />
          <path d="M -300 60 C -160 20 -40 110 300 40 L 300 130 C -20 200 -150 110 -300 150 Z" fill="#9fc9ea" />
          <rect x={-270} y={-170} width={150} height={110} fill="#d5d0bd" />
          <rect x={60} y={-170} width={210} height={150} fill="#cfe0b8" />
          <path d="M -30 -200 V 200 M -300 -30 H 300" stroke="#ffffff" strokeWidth={30} fill="none" />
          <path d="M -30 -200 V 200" stroke="#f2c230" strokeWidth={5} strokeDasharray="16 14" fill="none" />
        </g>
        <g transform={`translate(960 ${560 - 14 * Math.abs(Math.sin(f / 9)) * (1 - sw)}) scale(${5.2 * pinP * (1 - sw)})`}>
          <path d="M 0 0 L -13 -30 A 16 16 0 1 1 13 -30 Z" fill={RED} stroke={OUT} strokeWidth={2.4} strokeLinejoin="round" />
          <circle cx={0} cy={-36} r={6} fill={OUT} />
        </g>
        {sw > 0.01 ? <ClockFace x={960} y={500} r={220} s={0.3 + 0.7 * sw} p={sw} t={tick(f - aSwap) + 7} hm={0.03 + f * 0.00004} /> : null}
      </Svg>
      <CapR text={sw > 0.5 ? "THE REAL PROBLEM: TIME" : "THE REAL PROBLEM"} a={at(100, "S151:real")} />
      <Lower text="NOT WHERE. WHEN." a={at(100, "S152:maps")} y={770} size={46} />
      <DayBar day={2} a={0} big={big} />
    </Navy>
  );
};

// =====================================================================
// 101, 102 · towers agree on the time; phones take turns
// =====================================================================

const TX101 = [400, 960, 1520];

const Shot101: React.FC = () => {
  const f = useCurrentFrame();
  const tk = tick(f);
  const u = f - Math.floor(f / 15) * 15;
  const flash = 1 - ramp(u, 0, 10);
  const link = ramp(f, at(101, "S153:agree"), at(101, "S153:agree") + 18);
  const up = ramp(f, 0, 12);
  return (
    <Navy>
      <Svg>
        {TX101.map((x, i) => (
          <g key={x} opacity={ramp(f, i * 4, i * 4 + 10)}>
            <CellTower x={x} y={810 + (1 - up) * 20} s={0.85} t={tk} waves={0.5 + 0.3 * flash} />
            <path d={`M ${x + 101} 745 L ${x + 160} 628`} stroke={INK} strokeWidth={3} strokeDasharray="6 8" opacity={0.5} />
            <circle cx={x + 190} cy={560} r={84 + 10 * (1 - flash)} fill="none" stroke={colors.gold} strokeWidth={4} opacity={0.5 * flash * link} />
            <ClockFace x={x + 190} y={560} r={74} t={tk} />
          </g>
        ))}
        {[0, 1].map((i) => {
          const x0 = TX101[i] + 190 + 86;
          const x1 = TX101[i + 1] + 190 - 86;
          return (
            <g key={i} opacity={link}>
              <path d={`M ${x0} 560 H ${lerp(x0, x1, link)}`} stroke={OK} strokeWidth={5} strokeDasharray="14 12" strokeDashoffset={-f * 1.2} />
              <g transform={`translate(${(x0 + x1) / 2} 500) scale(${0.9 + 0.15 * flash})`} stroke={OK} strokeWidth={8} strokeLinecap="round">
                <path d="M -20 -9 H 20 M -20 9 H 20" />
              </g>
            </g>
          );
        })}
      </Svg>
      <CapR text="TOWERS AGREE ON THE TIME" a={at(101, "S153:agree")} />
      <CapR text="TO ABOUT 1 MILLIONTH OF A SECOND" a={at(101, "S153:about")} y={150} size={34} color={INK} />
      <DayBar day={2} />
    </Navy>
  );
};

const PH_COL = [SIG, colors.gold, OK, "#e08ad0"];
const PH_X = [600, 840, 1080, 1320];

const Shot102: React.FC = () => {
  const f = useCurrentFrame();
  const tk = tick(f + shotLen(101));
  const X0 = 470;
  const X1 = 1450;
  const SW = 122.5;
  const now = f / 11;
  const cur = Math.floor(now);
  const inSlot = now - cur;
  const stripP = ramp(f, 0, 12);
  const never = ramp(f, at(102, "S154:without"), at(102, "S154:without") + 10);
  return (
    <Navy>
      <Svg>
        <defs>
          <clipPath id="e102">
            <rect x={X0} y={330} width={X1 - X0} height={100} />
          </clipPath>
        </defs>
        <CellTower x={260} y={810} s={0.8} t={tk} waves={0.7} />
        <CellTower x={1660} y={810} s={0.8} t={tk} waves={0.7} />
        <g opacity={stripP}>
          <T x={X0} y={306} anchor="start" size={30}>TIME SLOTS</T>
          <T x={X1} y={306} anchor="end" size={30} color={colors.gold}>NOW</T>
          <rect x={X0} y={330} width={X1 - X0} height={100} fill="#0b1226" stroke={INK} strokeWidth={4} />
          <g clipPath="url(#e102)">
            {Array.from({ length: 12 }, (_, j) => {
              const k = cur - j;
              if (k < 0) return null;
              const x = X1 - (now - k) * SW;
              const w = (k === cur ? Math.min(inSlot, 0.84) : 0.84) * SW;
              return <rect key={k} x={x} y={342} width={w} height={76} rx={6} fill={PH_COL[k % 4]} />;
            })}
            {Array.from({ length: 10 }, (_, j) => {
              const x = X1 - (inSlot + j) * SW;
              return <path key={j} d={`M ${x} 330 V 430`} stroke={INK} strokeWidth={2} opacity={0.5} />;
            })}
          </g>
          <path d={`M ${X1} 318 V 442`} stroke={colors.gold} strokeWidth={6} />
        </g>
        {PH_X.map((x, i) => {
          const on = cur % 4 === i && inSlot < 0.84 ? 1 : 0;
          const p = ramp(f, 6 + i * 4, 16 + i * 4);
          return (
            <g key={i} opacity={p}>
              {on ? (
                <>
                  <path d={`M ${x} 596 C ${x} 520 ${X1 - 30} 520 ${X1 - 6} 440`} fill="none" stroke={PH_COL[i]} strokeWidth={5} strokeDasharray="10 10" strokeDashoffset={-f * 3} />
                  {[1, 2].map((k) => (
                    <path key={k} d={`M ${x - 20 - k * 16} ${588 - k * 4} A ${26 + k * 18} ${26 + k * 18} 0 0 1 ${x + 20 + k * 16} ${588 - k * 4}`} fill="none" stroke={PH_COL[i]} strokeWidth={5} opacity={1 - k * 0.3} />
                  ))}
                </>
              ) : null}
              <rect x={x - 42} y={610} width={84} height={156} rx={14} fill="#0b0f1a" stroke={INK} strokeWidth={5} />
              <rect x={x - 32} y={626} width={64} height={116} rx={6} fill={PH_COL[i]} opacity={on ? 1 : 0.28} />
              <rect x={x - 12} y={750} width={24} height={6} rx={3} fill={INK} opacity={0.6} />
            </g>
          );
        })}
        <g opacity={never}>
          <path d="M 800 496 l 12 12 l 22 -26" fill="none" stroke={OK} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" />
          <T x={850} y={508} anchor="start" size={32} color={OK}>NEVER OVERLAPPING</T>
        </g>
      </Svg>
      <CapR text="TAKING TURNS ON THE AIRWAVES" a={at(102, "S154:share")} />
      <DayBar day={2} />
    </Navy>
  );
};

// =====================================================================
// 103, 104 · the time comes from a GPS antenna; holdover
// =====================================================================

/** The tower close-up shared by 103 and 104. g = frames since shot 103 began; q = frames since GPS went quiet (negative = still on). */
const TowerClose: React.FC<{ g: number; q: number }> = ({ g, q }) => {
  const tk = tick(g);
  const on = q < 0;
  const u = g - Math.floor(g / 15) * 15;
  const flash = on ? 1 - ramp(u, 0, 10) : 0;
  const drift = q < 42 ? 0 : 4.6 * Math.pow((q - 42) / 113, 1.3);
  const bub = ramp(g, at(103, "S155:that"), at(103, "S155:that") + 14);
  const lab = ramp(g, at(103, "S155:GPS"), at(103, "S155:GPS") + 10);
  const own = ramp(q, 48, 60);
  const drf = ramp(q, 100, 112);
  const BX = 1510;
  const BY = 540;
  const BR = 190;
  const ang = (t: number) => (t / 60) * Math.PI * 2;
  const hand = (t: number, r: number) => `${BX + Math.sin(ang(t)) * r} ${BY - Math.cos(ang(t)) * r}`;
  return (
    <Svg>
      <Sat2D x={930} y={215} s={0.75} state={on ? 0 : 2} flag={ramp(q, 0, 12)} />
      <SigArcs x={930} y={258} t={g / 22} reach={290} p={1 - ramp(q, -4, 8)} />
      <CellTower x={690} y={850} s={1.5} t={tk} gps={on ? 1 : 0} drift={drift} />
      {/* the lead from the puck into the clock */}
      <path d="M 930 627 V 668 L 916 686" fill="none" stroke={on ? SIG : OFF} strokeWidth={7} strokeLinecap="round" strokeDasharray={on ? "12 10" : undefined} strokeDashoffset={-g * 1.5} />
      <g opacity={lab}>
        <path d="M 956 580 H 1060" stroke={on ? SIG : OFF} strokeWidth={4} />
        <T x={1072} y={590} anchor="start" size={30} color={on ? SIG : OFF}>GPS ANTENNA</T>
      </g>
      {/* the clock, enlarged */}
      <g opacity={bub}>
        <path d={`M 868 661 L ${BX - 60} ${BY - BR + 8} M 868 811 L ${BX - 60} ${BY + BR - 8}`} stroke={INK} strokeWidth={3} strokeDasharray="8 10" opacity={0.4} />
        <circle cx={BX} cy={BY} r={BR + 14 + 12 * (1 - flash)} fill="none" stroke={SIG} strokeWidth={5} opacity={0.6 * flash} />
        <ClockFace x={BX} y={BY} r={BR} t={tk + drift} hot={drift > 0.4 ? 1 : 0} />
        {drift > 0.05 ? (
          <>
            <path d={`M ${BX} ${BY} L ${hand(tk, BR * 0.7)} A ${BR * 0.7} ${BR * 0.7} 0 0 1 ${hand(tk + drift, BR * 0.7)} Z`} fill={WARN} opacity={0.4} />
            <path d={`M ${BX} ${BY} L ${hand(tk, BR * 0.78)}`} stroke={INK} strokeWidth={5} strokeDasharray="10 8" opacity={0.85} />
          </>
        ) : null}
        <T x={BX} y={300} size={30}>THE TOWER'S CLOCK</T>
        <T x={BX} y={790} size={32} color={SIG} opacity={1 - ramp(q, 0, 10)}>SET BY GPS</T>
        <T x={BX} y={790} size={32} color={WARN} opacity={own}>ON ITS OWN CLOCK</T>
        <T x={BX} y={836} size={28} color={INK} opacity={drf}>SLOWLY DRIFTING FROM THE TRUE TIME</T>
      </g>
    </Svg>
  );
};

const Shot103: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <TowerClose g={f} q={-1} />
      <CapR text="THE TIME COMES FROM A GPS ANTENNA" a={at(103, "S155:from")} size={36} />
      <DayBar day={2} />
    </Navy>
  );
};

const Shot104: React.FC = () => {
  const f = useCurrentFrame();
  const quiet = at(104, "S156:goes");
  const hold = at(104, "S157:holdover");
  return (
    <Navy>
      <TowerClose g={shotLen(103) + f} q={f - quiet} />
      <CapR text="THE TIME COMES FROM A GPS ANTENNA" a={-20} size={36} out={quiet - 6} />
      <CapR text={f >= hold ? "COASTING: HOLDOVER" : "COASTING"} a={at(104, "S156:coasts")} color={WARN} />
      <DayBar day={2} />
    </Navy>
  );
};

// =====================================================================
// 105 · a good clock: weeks; a cheap one: about a day
// =====================================================================

const Shot105: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(105, 0);
  const X = 560;
  const W = 1040;
  const good = 0.8 * ramp(f, at(105, "S158:coast"), at(105, "S158:weeks") + 14) + 0.03 * lin(f, 60, 167);
  const p2 = ramp(f, b, b + 12);
  const cheapA = at(105, "S160:cheap");
  const cheap = (1 / 28) * ramp(f, cheapA, cheapA + 10);
  const tk = tick(f);
  const ax = ramp(f, 14, 30);
  return (
    <Navy>
      <Svg>
        {/* the good clock: a heavy rack unit */}
        <g opacity={ramp(f, 0, 10)}>
          <rect x={150} y={282} width={330} height={168} rx={10} fill="#18233f" stroke={INK} strokeWidth={6} />
          <rect x={150} y={282} width={26} height={168} fill="#0f1830" stroke={INK} strokeWidth={4} />
          <rect x={454} y={282} width={26} height={168} fill="#0f1830" stroke={INK} strokeWidth={4} />
          <ClockFace x={252} y={366} r={54} t={tk} color={colors.gold} />
          <T x={382} y={360} size={28} color={colors.gold}>ATOMIC</T>
          <circle cx={350} cy={404} r={8} fill={OK} />
          <rect x={372} y={396} width={64} height={16} fill="#0b1226" stroke={INK} strokeWidth={2} />
        </g>
        <HBar x={X} y={332} w={W} h={72} size={36} frac={good} label="A GOOD CLOCK" value="WEEKS" color={colors.gold} p={ramp(f, 2, 12)} valueP={ramp(f, at(105, "S158:weeks"), at(105, "S158:weeks") + 8)} />
        {/* the cheap one: a tiny crystal can */}
        <g opacity={p2}>
          <g transform={`translate(315 ${648 + (1 - p2) * 14})`} stroke={INK} strokeWidth={5} strokeLinecap="round">
            <path d="M -22 22 V 58 M 22 22 V 58" />
            <rect x={-46} y={-24} width={92} height={48} rx={22} fill="#aeb8c8" stroke={OUT} />
            <path d="M -28 -8 H 12" stroke="#e9eef5" strokeWidth={4} />
          </g>
          <T x={315} y={748} size={26}>CRYSTAL</T>
        </g>
        <HBar x={X} y={612} w={W} h={72} size={36} frac={cheap} label="MOST TOWERS: A CHEAP ONE" value="ABOUT A DAY" color={WARN} p={p2} valueP={ramp(f, cheapA, cheapA + 8)} />
        {/* the time axis under both */}
        <g opacity={ax}>
          <path d={`M ${X} 760 H ${X + W}`} stroke={INK} strokeWidth={4} />
          {[0, 7, 14, 21, 28].map((d, i) => (
            <g key={d}>
              <path d={`M ${X + (W * d) / 28} 748 V 772`} stroke={INK} strokeWidth={4} />
              <T x={X + (W * d) / 28} y={812} size={28} anchor={i === 0 ? "start" : i === 4 ? "end" : "middle"}>
                {d === 0 ? "GPS LOST" : `WEEK ${d / 7}`}
              </T>
            </g>
          ))}
          <path d={`M ${X + W / 28} 420 V 600`} stroke={WARN} strokeWidth={3} strokeDasharray="8 8" opacity={p2 * 0.7} />
        </g>
      </Svg>
      <Cap text="HOLDOVER: HOW LONG A CLOCK CAN COAST" a={4} size={38} />
    </Navy>
  );
};

// =====================================================================
// 106 · REAL 2019 · the study
// =====================================================================

const STUDY = "Economic Benefits of the Global Positioning System (GPS)";

const Shot106: React.FC = () => {
  const f = useCurrentFrame();
  const q = ramp(f, at(106, "S161:we"), at(106, "S161:we") + 12);
  return (
    <RealBg>
      <Scaled s={1.2 + f * 0.0004} cx={640} cy={510}>
        <Cover x={640} y={510} w={470} h={540} top="FINAL REPORT · JUNE 2019" title={STUDY} sub={"RTI INTERNATIONAL\nFOR THE NATIONAL INSTITUTE OF\nSTANDARDS AND TECHNOLOGY"} p={ramp(f, 0, 10)} rot={-2 + f * 0.006} />
      </Scaled>
      <div style={{ position: "absolute", left: 1400, top: 500, translate: `-50% ${-50 + (1 - q) * 8}%`, opacity: q, rotate: "1.2deg", width: 640, background: colors.parchment, color: colors.ink, border: "2px solid #b8ab84", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", padding: "30px 40px", boxSizing: "border-box" }}>
        <div style={{ ...mono, fontSize: 28, letterSpacing: 4, color: "#5a4a30" }}>ONE OF ITS QUESTIONS</div>
        <div style={{ ...serif, fontSize: 60, lineHeight: 1.08, marginTop: 12 }}>What would a 30-day GPS outage do?</div>
      </div>
      <RealFrame />
      <RealTag year="2019" text="STUDY FOR THE U.S. STANDARDS INSTITUTE" />
    </RealBg>
  );
};

// =====================================================================
// 107–109 · the study's 30 days
// =====================================================================

const TLX = (d: number) => 175 + (d - 1) * 54;
const BW = 46;
const BH = 70;
const EMPTY = "#0f1830";
type DayLook = { c: string; k: number; o?: number };
const Days: React.FC<{ from?: number; to?: number; y: number; look: (d: number) => DayLook }> = ({ from = 1, to = 30, y, look }) => (
  <g fontFamily={MONO} fontWeight={600} fontSize={26} textAnchor="middle">
    {Array.from({ length: to - from + 1 }, (_, i) => {
      const d = from + i;
      const L = look(d);
      const o = L.o ?? 1;
      if (o < 0.01) return null;
      return (
        <g key={d} opacity={o}>
          <rect x={TLX(d) - BW / 2} y={y - BH / 2} width={BW} height={BH} rx={5} fill={mix(EMPTY, L.c, L.k)} stroke={L.k > 0.6 ? L.c : INK} strokeWidth={3} />
          <text x={TLX(d)} y={y + 9} fill={L.k > 0.6 ? "#06101f" : INK}>
            {d}
          </text>
        </g>
      );
    })}
  </g>
);
/** Days 1–30 as they stand in shot 108 at frame g (g large = the end of 108). */
const look108 = (g: number) => (d: number): DayLook =>
  d === 1 ? { c: OK, k: 1 } : d <= 6 ? { c: WARN, k: ramp(g, 8 + (d - 2) * 9, 16 + (d - 2) * 9) } : { c: WARN, k: 0.3 * ramp(g, 60 + (d - 7) * 2, 70 + (d - 7) * 2) };

const Shot107: React.FC = () => {
  const f = useCurrentFrame();
  const c = ramp(f, at(107, "S162:nothing"), at(107, "S162:nothing") + 10);
  return (
    <Navy>
      <Svg>
        <T x={152} y={262} anchor="start" size={30} opacity={ramp(f, 2, 12)}>DAYS WITHOUT GPS</T>
        <Days y={330} look={(d) => ({ c: OK, k: d === 1 ? ramp(f, at(107, "S162:day"), at(107, "S162:day") + 10) : 0, o: ramp(f, d * 0.5, d * 0.5 + 6) })} />
        <g opacity={c}>
          <path d={`M ${TLX(1)} 374 V 440`} stroke={OK} strokeWidth={4} />
          <T x={152} y={492} anchor="start" size={46} color={OK}>DAY 1: NOTHING HAPPENS</T>
          <CellTower x={330} y={850} s={0.42} t={tick(f)} gps={0} waves={0.8} />
          <CellTower x={560} y={850} s={0.42} t={tick(f)} gps={0} waves={0.8} />
          <T x={700} y={760} anchor="start" size={30}>CLOCKS STILL CLOSE ENOUGH</T>
        </g>
      </Svg>
      <Cap text="THE STUDY'S 30-DAY OUTAGE" a={2} size={40} />
    </Navy>
  );
};

/** The two insets of shot 108 (g = frames since 108 began). */
const Insets108: React.FC<{ g: number; o?: number }> = ({ g, o = 1 }) => {
  const mv = at(108, "S163:move");
  const px = lerp(450, 810, lin(g, at(108, "S163:calls"), at(108, "S163:next") + 14));
  const dropA = at(108, "S163:next");
  const dropped = g >= dropA + 6;
  const tryB = g >= mv + 8 && !dropped;
  const pL = ramp(g, at(108, "S163:calls") - 14, at(108, "S163:calls"));
  const dA = at(108, "S163:data");
  const pR = ramp(g, dA - 10, dA + 2);
  const sl = at(108, "S163:slows");
  const prog = 0.5 * lin(g, dA, sl) + 0.07 * lin(g, sl, sl + 60);
  const slow = ramp(g, sl, sl + 8);
  return (
    <g opacity={o}>
      <g opacity={pL}>
        <CellTower x={330} y={810} s={0.55} t={tick(g)} gps={0} drift={0.2} waves={0.6} />
        <CellTower x={930} y={810} s={0.55} t={tick(g)} gps={0} drift={4} waves={0.6} />
        {!dropped ? <path d={`M ${px} 712 L 330 545`} stroke={SIG} strokeWidth={5} opacity={px < 660 ? 1 : 0.5} /> : null}
        {tryB ? <path d={`M ${px} 712 L 930 545`} stroke={WARN} strokeWidth={5} strokeDasharray="10 10" opacity={0.5 + 0.5 * Math.sin(g * 0.9)} /> : null}
        {dropped ? (
          <g opacity={ramp(g, dropA + 6, dropA + 12)}>
            <path d={`M ${px} 712 L ${lerp(px, 930, 0.4)} ${lerp(712, 545, 0.4)}`} stroke={RED} strokeWidth={5} strokeDasharray="10 10" />
            <path d={`M ${lerp(px, 930, 0.5) - 16} ${lerp(712, 545, 0.5) - 16} l 32 32 m 0 -32 l -32 32`} stroke={RED} strokeWidth={8} strokeLinecap="round" />
          </g>
        ) : null}
        <rect x={px - 32} y={700} width={64} height={110} rx={11} fill="#0b0f1a" stroke={INK} strokeWidth={5} />
        <rect x={px - 23} y={712} width={46} height={78} rx={5} fill={dropped ? RED : OK} opacity={0.9} />
        <T x={630} y={862} size={34} color={WARN}>DROPPED HANDOFFS</T>
      </g>
      <g opacity={pR}>
        <path d="M 1150 560 V 620 M 1126 598 L 1150 624 L 1174 598 M 1116 640 H 1184" fill="none" stroke={INK} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" />
        <T x={1210} y={612} anchor="start" size={32}>DOWNLOAD</T>
        <rect x={1110} y={676} width={620} height={64} rx={8} fill="#0b1226" stroke={INK} strokeWidth={4} />
        <rect x={1116} y={682} width={608 * prog} height={52} rx={5} fill={mix(SIG, WARN, slow)} />
        {[0, 1, 2].map((k) => (
          <path key={k} d={`M ${1560 + k * 34} 588 l 16 16 l -16 16`} fill="none" stroke={mix(SIG, WARN, slow)} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" opacity={slow > 0.5 ? (k === 0 ? 0.4 + 0.5 * Math.sin(g / 5) ** 2 : 0.12) : 0.35 + 0.65 * Math.sin(g / 3 - k) ** 2} />
        ))}
        <T x={1470} y={862} size={34} color={WARN}>SLOW DATA</T>
      </g>
    </g>
  );
};

const Shot108: React.FC = () => {
  const f = useCurrentFrame();
  const o = 1 - ramp(f, 0, 8);
  return (
    <Navy>
      <Svg>
        <T x={152} y={262} anchor="start" size={30}>DAYS WITHOUT GPS</T>
        <Days y={330} look={look108(f)} />
        <g opacity={o}>
          <path d={`M ${TLX(1)} 374 V 440`} stroke={OK} strokeWidth={4} />
          <T x={152} y={492} anchor="start" size={46} color={OK}>DAY 1: NOTHING HAPPENS</T>
          <CellTower x={330} y={850} s={0.42} t={tick(f + shotLen(107))} gps={0} waves={0.8} />
          <CellTower x={560} y={850} s={0.42} t={tick(f + shotLen(107))} gps={0} waves={0.8} />
          <T x={700} y={760} anchor="start" size={30}>CLOCKS STILL CLOSE ENOUGH</T>
        </g>
        <g opacity={ramp(f, 10, 20)}>
          <path d={`M ${TLX(2)} 374 V 420 H ${TLX(2) + 30}`} fill="none" stroke={WARN} strokeWidth={4} />
          <T x={TLX(2) + 44} y={432} anchor="start" size={38} color={WARN}>FROM DAY 2</T>
        </g>
        <Insets108 g={f} />
      </Svg>
      <Cap text="THE STUDY'S 30-DAY OUTAGE" a={-20} size={40} />
    </Navy>
  );
};

const Shot109: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(109, 0);
  const b2 = beatAt(109, 1);
  const base = lerp(330, 500, ramp(f, 4, 30));
  const sp = ramp(f, at(109, "S164:experts"), at(109, "S164:experts") + 28);
  const up = base - 140 * sp;
  const lo = base + 140 * sp;
  const fail = at(109, "S165:two");
  const end = look108(999);
  const pulse = 0.5 + 0.5 * Math.sin(f / 7);
  return (
    <Navy>
      <Svg>
        <T x={152} y={base - 68} anchor="start" size={30} opacity={1 - sp}>DAYS WITHOUT GPS</T>
        <g opacity={1 - ramp(f, 0, 8)}>
          <path d={`M ${TLX(2)} 374 V 420 H ${TLX(2) + 30}`} fill="none" stroke={WARN} strokeWidth={4} />
          <T x={TLX(2) + 44} y={432} anchor="start" size={38} color={WARN}>FROM DAY 2</T>
        </g>
        <Insets108 g={shotLen(108) + f} o={1 - ramp(f, 0, 8)} />
        {/* the fork */}
        <g opacity={sp} fill="none" stroke={WARN} strokeWidth={5} strokeLinejoin="round">
          <path d={`M ${TLX(6) + 8} ${base - BH / 2} V ${up} H ${TLX(7) - BW / 2}`} />
          <path d={`M ${TLX(6) + 8} ${base + BH / 2} V ${lo} H ${TLX(7) - BW / 2}`} />
        </g>
        <Days from={1} to={6} y={base} look={end} />
        {/* lower branch: something still works after a month */}
        <Days from={7} y={lo} look={(d) => ({ c: WARN, k: 0.3 + 0.7 * ramp(f, b2 + 3 + (d - 7) * 2.8, b2 + 11 + (d - 7) * 2.8) })} />
        {/* upper branch: total failure in about two weeks */}
        <Days
          from={7}
          y={up}
          look={(d) =>
            d < 14
              ? { c: WARN, k: 0.3 + 0.7 * ramp(f, b1 + 6 + (d - 7) * 9, b1 + 14 + (d - 7) * 9) }
              : d === 14
                ? { c: f >= fail ? RED : WARN, k: 0.3 + 0.7 * ramp(f, fail, fail + 8) }
                : { c: WARN, k: 0.3, o: 1 - ramp(f, b1 + 20, b1 + 44) }
          }
        />
        {f >= fail ? <rect x={TLX(14) - BW / 2 - 7} y={up - BH / 2 - 7} width={BW + 14} height={BH + 14} rx={9} fill="none" stroke={RED} strokeWidth={4} opacity={0.35 + 0.5 * pulse} /> : null}
        <g opacity={ramp(f, at(109, "S165:fail"), at(109, "S165:fail") + 10)}>
          <T x={TLX(15) - 4} y={up + 12} anchor="start" size={34} color={RED}>ONE: TOTAL FAILURE IN ABOUT 2 WEEKS</T>
        </g>
        <g opacity={ramp(f, at(109, "S166:something"), at(109, "S166:something") + 10)}>
          <T x={TLX(30) + BW / 2} y={lo - 58} anchor="end" size={34} color={WARN}>OTHERS: STILL SOMETHING AFTER A MONTH</T>
        </g>
        {f >= b2 + 80 ? <rect x={TLX(30) - BW / 2 - 7} y={lo - BH / 2 - 7} width={BW + 14} height={BH + 14} rx={9} fill="none" stroke={WARN} strokeWidth={4} opacity={0.35 + 0.5 * pulse} /> : null}
        <g opacity={sp * 0.9}>
          <T x={152} y={790} anchor="start" size={30}>SAME STUDY · SAME QUESTION · DIFFERENT ANSWERS</T>
        </g>
      </Svg>
      <Cap text="THE STUDY'S 30-DAY OUTAGE" a={-20} size={40} out={at(109, "S164:experts") - 8} />
      <Cap text="THEN THE EXPERTS SPLIT" a={at(109, "S164:experts")} />
    </Navy>
  );
};

// =====================================================================
// 110 · REAL 2019 · the line from the study
// =====================================================================

const Shot110: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 10);
  const hi = lin(f, at(110, "S167:line"), at(110, "S168:knows"));
  const bar = (i: number) => <div key={i} style={{ height: 13, margin: "17px 0", background: "rgba(26,26,26,0.2)", width: `${72 + ((i * 37) % 26)}%` }} />;
  return (
    <RealBg>
      <Scaled s={1 + f * 0.0003} cy={480}>
        <div style={{ position: "absolute", left: 960, top: 490, width: 1360, translate: `-50% ${-50 + (1 - p) * 5}%`, rotate: "-0.7deg", opacity: p, background: colors.parchment, color: colors.ink, padding: "34px 56px 30px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84", boxSizing: "border-box" }}>
          <div style={{ ...serif, fontSize: 42, lineHeight: 1.05, borderBottom: "3px solid #1a1a1a", paddingBottom: 10 }}>{STUDY}</div>
          <div style={{ marginTop: 14 }}>{[0, 1].map(bar)}</div>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontStyle: "italic", fontSize: 62, lineHeight: 1.2, margin: "12px 0" }}>
            <span style={HL(hi)}>“such a catastrophic failure has never happened before, making the outcome unpredictable”</span>
          </div>
          <div>{[5, 6].map(bar)}</div>
          <div style={{ ...mono, fontSize: 28, letterSpacing: 2, color: "#5a4a30", marginTop: 16, textAlign: "right" }}>RTI INTERNATIONAL FOR NIST, JUNE 2019, P. 4-15</div>
        </div>
      </Scaled>
      <RealFrame />
      <RealTag year="2019" text="THE SAME STUDY" />
    </RealBg>
  );
};

// =====================================================================
// 111–114 · REAL January 2016, again
// =====================================================================

const Shot111: React.FC = () => {
  const f = useCurrentFrame();
  const ag = at(111, "S169:again");
  const pop = ramp(f, ag, ag + 8);
  const sats = ramp(f, 8, 30);
  return (
    <RealBg>
      <RealFrame />
      <RealTag year="JANUARY 2016" x={960} y={250} anchor="center" size={84} a={at(111, "S169:is") - 6} />
      <div style={{ position: "absolute", left: 960, top: 420, translate: "-50% 0", opacity: pop, scale: String(1.3 - 0.3 * pop), ...mono, fontSize: 84, letterSpacing: 14, color: REAL, textShadow: "6px 8px 0 rgba(0,0,0,0.5)" }}>AGAIN</div>
      <Svg>
        {Array.from({ length: 15 }, (_, i) => {
          const o = ramp(f, 8 + i * 1.4, 18 + i * 1.4);
          return <Sat2D key={i} x={260 + i * 100} y={650 + 26 * Math.sin(i * 0.45 + 0.6) + 5 * Math.sin(f / 16 + i)} s={0.36} state={1} p={o} />;
        })}
        <T x={960} y={780} size={34} color={WARN} opacity={sats}>15 SATELLITES · 13 MICROSECONDS OFF</T>
      </Svg>
    </RealBg>
  );
};

const UK_SITES: [number, number][] = [
  [-0.12, 51.5], [-1.9, 52.48], [-2.24, 53.48], [-1.55, 53.8], [-4.25, 55.86], [-3.19, 55.95], [-2.59, 51.45], [-3.18, 51.48], [-1.61, 54.98], [-2.98, 53.41], [-1.47, 53.38], [-1.15, 52.95],
  [-1.4, 50.9], [-4.14, 50.37], [1.3, 52.63], [-2.1, 57.15], [-4.22, 57.48], [-5.93, 54.6], [-2.97, 56.46], [-2.93, 54.9], [-1.08, 53.96], [-0.34, 53.74], [-1.13, 52.64], [0.12, 52.2],
  [-1.26, 51.75], [-0.14, 50.82], [-3.53, 50.72], [-3.94, 51.62], [-2.18, 53.0], [-2.7, 53.76], [-1.23, 54.57], [-0.54, 53.23], [1.15, 52.06], [1.08, 51.28], [-0.97, 51.45], [-1.88, 50.72],
  [-5.05, 50.26], [-4.08, 52.41], [-4.13, 53.23], [-3.43, 56.4], [-3.94, 56.12], [-5.1, 56.82], [-3.6, 55.07], [-7.3, 55.0], [-2.8, 54.05], [-0.24, 52.57], [-2.24, 51.86], [-1.51, 52.41],
];
const UK_VIEW = { lon: -3.0, lat: 54.75, scale: 66 };
const UK_SX = 0.6;
const SITE_T = (() => {
  const r = rng(112);
  return UK_SITES.map(() => r());
})();
const LAMP_T = (() => {
  const r = rng(1120);
  return Array.from({ length: 24 * 12 }, () => [r(), r() * 6] as const);
})();

const Shot112: React.FC = () => {
  const f = useCurrentFrame();
  const a0 = at(112, "S170:set");
  const WX = 100;
  const WY = 180;
  const WW = 640;
  const WH = 670;
  const lampOn = (r: number) => (r > 0.86 ? 0 : ramp(f, a0 + r * 75, a0 + r * 75 + 5));
  return (
    <RealBg>
      {/* the wall map */}
      <div style={{ position: "absolute", left: WX, top: WY, width: WW, height: WH, overflow: "hidden", border: "6px solid #3d4a6b", boxSizing: "border-box", background: "#070d1c", opacity: ramp(f, 0, 8) }}>
        <div style={{ position: "absolute", left: WW / 2 - 960 - 6, top: WH / 2 - 540 - 6, width: 1920, height: 1080, transform: `scaleX(${UK_SX})`, transformOrigin: "960px 540px" }}>
          <GeoMap view={UK_VIEW} night fills={{ "United Kingdom": "#2f4270" }} />
        </div>
      </div>
      <Svg>
        {UK_SITES.map(([lo, la], i) => {
          const x = WX + WW / 2 + (lo - UK_VIEW.lon) * UK_VIEW.scale * UK_SX;
          const y = WY + WH / 2 - (la - UK_VIEW.lat) * UK_VIEW.scale;
          const al = ramp(f, a0 + SITE_T[i] * 70, a0 + SITE_T[i] * 70 + 5);
          return (
            <g key={i} opacity={ramp(f, 2 + i * 0.4, 10 + i * 0.4)}>
              {al > 0.5 ? <circle cx={x} cy={y} r={13 + 2 * Math.sin(f / 9 + i)} fill="none" stroke={WARN} strokeWidth={3} opacity={0.6} /> : null}
              <circle cx={x} cy={y} r={7} fill={mix(SIG, WARN, al)} stroke={OUT} strokeWidth={2} />
            </g>
          );
        })}
        {/* the alarm board */}
        <g opacity={ramp(f, 4, 14)}>
          <rect x={800} y={180} width={1030} height={670} rx={8} fill="#0b0f1a" stroke="#3d4a6b" strokeWidth={6} />
          <T x={826} y={238} anchor="start" size={34}>TIMING ALARMS</T>
          {LAMP_T.map(([r, ph], i) => {
            const k = lampOn(r);
            return <rect key={i} x={826 + (i % 24) * 41} y={270 + Math.floor(i / 24) * 46} width={33} height={32} rx={4} fill={mix("#1b2338", WARN, k * (0.86 + 0.14 * Math.sin(f / 13 + ph)))} />;
          })}
        </g>
      </Svg>
      <RealFrame />
      <RealTag year="2016" text="ONE BRITISH PHONE COMPANY" />
      <CapR text="HUNDREDS OF ALARMS" a={at(112, "S170:hundreds")} />
    </RealBg>
  );
};

const Shot113: React.FC = () => {
  const f = useCurrentFrame();
  const tk = tick(f);
  const p = ramp(f, 0, 10);
  const net = ramp(f, at(113, "S171:carried") - 8, at(113, "S171:carried") + 12);
  const glow = 0.75 + 0.25 * Math.sin(f / 8);
  const TXS = [990, 1180, 1370, 1560, 1750];
  return (
    <RealBg>
      <Svg>
        <g opacity={p}>
          <Rack x={500} y={830} s={1.35} />
          <rect x={500 - 124} y={830 - 240} width={248} height={97} rx={12} fill={OK} opacity={0.22 * glow} />
          <rect x={500 - 111} y={830 - 232} width={222} height={81} rx={6} fill="#123d24" stroke={OK} strokeWidth={5} />
          <ClockFace x={440} y={830 - 191} r={28} t={tk} color={OK} ticks={false} />
          <circle cx={560} cy={830 - 191} r={11} fill={OK} opacity={glow} />
          <T x={650} y={560} anchor="start" size={32} color={OK}>BACKUP CLOCK</T>
        </g>
        <g opacity={net}>
          <path d={`M 611 ${830 - 191} H 760 V 840 H 1750`} fill="none" stroke="#1f5a36" strokeWidth={8} strokeLinejoin="round" />
          <path d={`M 611 ${830 - 191} H 760 V 840 H 1750`} fill="none" stroke={OK} strokeWidth={5} strokeDasharray="18 22" strokeDashoffset={-f * 4} strokeLinejoin="round" />
          {TXS.map((x) => (
            <g key={x}>
              <path d={`M ${x} 840 V 800`} stroke={OK} strokeWidth={5} />
              <CellTower x={x} y={800} s={0.42} t={tk} gps={0} waves={0.7} />
            </g>
          ))}
        </g>
      </Svg>
      <RealFrame />
      <RealTag year="2016" text="ONE BRITISH PHONE COMPANY" a={-20} />
      <CapR text="BACKUP CLOCKS CARRIED THE NETWORK" a={2} size={36} />
    </RealBg>
  );
};

const Shot114: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(114, 0);
  const X = 260;
  const W = 1200;
  const aG = at(114, "S172:gone");
  const short = (13.75 / 96) * ramp(f, aG, at(114, "S172:fourteen") + 10);
  const p2 = ramp(f, b, b + 10);
  const long = lin(f, b + 10, at(114, "S173:days") + 4);
  return (
    <RealBg>
      <Scaled s={1 + f * 0.00025} cy={520}>
        <Svg>
          <HBar x={X} y={330} w={W} h={76} size={38} frac={short} label="BAD DATA ON THE AIR" value="UNDER 14 HOURS" color={WARN} p={ramp(f, 2, 12)} valueP={ramp(f, at(114, "S172:under"), at(114, "S172:under") + 8)} />
          <HBar x={X} y={560} w={W} h={76} size={38} frac={long} label="CLEARING THE ALARMS" value="4 DAYS" color={REAL} p={p2} valueP={ramp(f, at(114, "S173:four"), at(114, "S173:four") + 8)} />
          {long > 0.01 && long < 1 ? <rect x={X + W * long - 6} y={560} width={6} height={76} fill="#fff" opacity={0.8} /> : null}
          <g opacity={ramp(f, 8, 20)}>
            <path d={`M ${X} 720 H ${X + W}`} stroke={INK} strokeWidth={4} />
            {[0, 1, 2, 3, 4].map((d) => (
              <g key={d}>
                <path d={`M ${X + (W * d) / 4} 706 V 734`} stroke={INK} strokeWidth={4} />
                <path d={`M ${X + (W * d) / 4} 420 V 700`} stroke={INK} strokeWidth={2} strokeDasharray="4 10" opacity={0.3} />
                <T x={X + (W * d) / 4} y={778} size={30}>
                  {d === 0 ? "0" : `DAY ${d}`}
                </T>
              </g>
            ))}
          </g>
        </Svg>
      </Scaled>
      <RealFrame />
      <RealTag year="2016" text="ONE BRITISH PHONE COMPANY" a={-20} />
    </RealBg>
  );
};

// =====================================================================
// 115 · the pager
// =====================================================================

const Shot115: React.FC = () => {
  const f = useCurrentFrame();
  const u = (f - 12) % 46;
  const buzz = f < 12 ? 0 : ramp(u, 0, 3) * (1 - ramp(u, 26, 30));
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, #131c38 0%, #05080f 80%)" }}>
      <Scaled s={1 + f * 0.0007} cy={480}>
        <Svg>
          {/* a window with the moon */}
          <rect x={1300} y={150} width={330} height={300} fill="#0d1836" stroke="#2a3556" strokeWidth={10} />
          <path d="M 1465 150 V 450 M 1300 300 H 1630" stroke="#2a3556" strokeWidth={8} />
          <circle cx={1540} cy={225} r={34} fill="#e9e4c8" />
          <circle cx={1554} cy={216} r={30} fill="#0d1836" />
          <path d="M 1300 450 L 1100 900 H 1500 L 1630 450 Z" fill="#9fc0ff" opacity={0.05} />
          <ellipse cx={960} cy={500} rx={300 + 60 * buzz} ry={150 + 30 * buzz} fill="#b7f0a0" opacity={0.08 * buzz} />
          <Pager x={960} y={470} s={1.45} buzz={buzz} frame={f} />
        </Svg>
      </Scaled>
    </AbsoluteFill>
  );
};

// =====================================================================
// 116 · DAY 3 · surprise No. 2
// =====================================================================

const TICK_ROWS = (() => {
  const r = rng(124);
  return Array.from({ length: 5 }, () => Array.from({ length: 14 }, () => ({ v: 12 + r() * 240, d: (r() - 0.42) * 2.4 })));
})();

const GuessPanel: React.FC<{ x: number; f: number; kind: "grid" | "market"; chk: number; warn: number; p: number }> = ({ x, f, kind, chk, warn, p }) => {
  const col = chk > 0.5 ? OK : WARN;
  return (
    <g opacity={p} transform={`translate(0 ${(1 - p) * 20})`}>
      <rect x={x - 270} y={290} width={540} height={400} rx={16} fill="#0f1830" stroke={col} strokeWidth={6} strokeDasharray={chk > 0.5 ? undefined : "18 12"} />
      {kind === "grid" ? (
        <>
          <PlantIcon x={x - 60} y={560} s={2.1} frame={f} />
          <TowerIcon x={x + 150} y={624} h={210} color="#9fb0c8" />
          <path d={`M ${x + 20} 470 Q ${x + 70} 500 ${x + 110} 472 M ${x + 190} 472 Q ${x + 230} 500 ${x + 266} 480`} fill="none" stroke="#9fb0c8" strokeWidth={4} />
        </>
      ) : (
        <>
          <rect x={x - 220} y={340} width={440} height={290} rx={8} fill="#060b18" stroke={INK} strokeWidth={5} />
          <path d={`M ${x - 200} 560 ${Array.from({ length: 14 }, (_, i) => `L ${x - 200 + i * 30} ${560 - i * 9 - 34 * Math.sin(i * 1.7) - 6 * Math.sin(f / 9 + i)}`).join(" ")}`} fill="none" stroke={OK} strokeWidth={6} strokeLinejoin="round" strokeLinecap="round" />
          {[0, 1, 2].map((k) => (
            <rect key={k} x={x - 196 + k * 138} y={590} width={110} height={22} fill={INK} opacity={0.25 + 0.2 * Math.sin(f / 6 + k * 2) ** 2} />
          ))}
        </>
      )}
      <T x={x} y={750} size={38}>{kind === "grid" ? "POWER GRID" : "STOCK MARKET"}</T>
      <g opacity={warn}>
        <rect x={x - 150} y={262} width={300} height={54} fill="#0f1830" />
        <T x={x} y={302} size={32} color={WARN}>THE PREDICTION</T>
      </g>
      {chk > 0.01 ? (
        <g transform={`translate(${x + 250} 300) scale(${1.4 - 0.4 * chk})`} opacity={Math.min(1, chk * 2)}>
          <circle r={58} fill="#0d2b1a" stroke={OK} strokeWidth={8} />
          <path d="M -28 2 L -8 24 L 30 -22" fill="none" stroke={OK} strokeWidth={13} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - chk} />
        </g>
      ) : null}
    </g>
  );
};

const Shot116: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(116, 0);
  const chk = (i: number) => ramp(f, b + 6 + i * 10, b + 20 + i * 10);
  const warn = 1 - ramp(f, b, b + 8);
  return (
    <Navy>
      <Svg>
        <GuessPanel x={540} f={f} kind="grid" chk={chk(0)} warn={warn} p={ramp(f, 8, 20)} />
        <GuessPanel x={1380} f={f} kind="market" chk={chk(1)} warn={warn} p={ramp(f, 14, 26)} />
      </Svg>
      <Lower text="THE TWO PREDICTED DISASTERS NEVER ARRIVE" a={at(116, "S176:never")} y={800} size={40} color={OK} />
      <Cap text="SURPRISE No. 2" a={at(116, "S175:second")} size={52} />
      <DayBar day={lerp(2, 3, ramp(f, 8, 18))} a={2} />
    </Navy>
  );
};

// =====================================================================
// 117, 123 · the town at night; 122 · the line and the crew
// =====================================================================

const BLDG = (() => {
  const r = rng(117);
  let x = -80;
  const out: { x: number; w: number; h: number; roof: boolean; win: number[] }[] = [];
  while (x < 2300) {
    const w = 110 + Math.floor(r() * 4) * 34;
    const h = 120 + Math.floor(r() * 5) * 44;
    const cols = Math.floor((w - 24) / 34);
    const rows = Math.floor((h - 30) / 44);
    out.push({ x, w, h, roof: r() < 0.45 && h < 220, win: Array.from({ length: cols * rows }, () => r()) });
    x += w + 8 + r() * 30;
  }
  return out;
})();
const hillY = (wx: number) => 600 + 34 * Math.sin(wx / 310 + 1) + 20 * Math.sin(wx / 140);
const LINE_X = [-220, 200, 620, 1040, 1460, 1880, 2300];
const TOWER_H = 250;
const wire = (xa: number, ya: number, xb: number, yb: number, sag = 46) => `M ${xa} ${ya} Q ${(xa + xb) / 2} ${(ya + yb) / 2 + sag} ${xb} ${yb}`;

/** A utility truck, side view, heading right; no visible driver. Base (wheels' bottom) at x,y; about 270 long at s=1. */
const UtilTruck: React.FC<{ x: number; y: number; s?: number; f: number }> = ({ x, y, s = 1, f }) => (
  <g transform={`translate(${x} ${y + Math.sin(f / 3) * 1.2}) scale(${s})`} stroke={OUT} strokeWidth={5} strokeLinejoin="round" strokeLinecap="round">
    <path d="M -96 -92 L -40 -128 L 6 -128" fill="none" stroke="#d9d6cc" strokeWidth={10} />
    <rect x={-10} y={-146} width={40} height={30} rx={4} fill="#d9d6cc" />
    <rect x={-134} y={-92} width={150} height={54} fill="#d9a02b" />
    <path d="M 16 -116 H 74 L 112 -78 H 134 V -38 H 16 Z" fill="#e9eef5" />
    <path d="M 30 -104 H 68 L 96 -76 H 30 Z" fill="#0c1326" />
    <rect x={-134} y={-42} width={268} height={12} fill="#39435f" />
    <circle cx={-84} cy={-24} r={24} fill="#14161c" />
    <circle cx={-84} cy={-24} r={9} fill="#8a919a" />
    <circle cx={78} cy={-24} r={24} fill="#14161c" />
    <circle cx={78} cy={-24} r={9} fill="#8a919a" />
    <circle cx={46} cy={-124} r={8} fill={WARN} stroke="none" opacity={0.75 + 0.25 * Math.sin(f / 6)} />
  </g>
);

/** The transmission line on the hills (world x minus pan). `brk` 0..1 breaks the span between towers 3 and 4. */
const PowerLine: React.FC<{ pan: number; brk?: number; color?: string; f: number }> = ({ pan, brk = 0, color = "#7f8fae", f }) => (
  <g>
    {LINE_X.slice(0, -1).map((wx, i) => {
      const xb = LINE_X[i + 1];
      const ya = hillY(wx) - TOWER_H * 0.72;
      const yb = hillY(xb) - TOWER_H * 0.72;
      const broken = i === 3 && brk > 0.01;
      return [-40, 40].map((d) =>
        broken ? (
          <g key={`${i}${d}`}>
            <path d={`M ${wx + d - pan} ${ya} Q ${wx + d + 60 - pan} ${ya + 150 * brk} ${wx + d + 120 + 30 * Math.sin(f / 14) - pan} ${lerp(ya + 46, hillY(wx + 150) - 8, brk)}`} fill="none" stroke={color} strokeWidth={4} />
            <path d={`M ${xb + d - pan} ${yb} Q ${xb + d - 50 - pan} ${yb + 150 * brk} ${xb + d - 110 - 20 * Math.sin(f / 17) - pan} ${lerp(yb + 46, hillY(xb - 130) - 8, brk)}`} fill="none" stroke={color} strokeWidth={4} />
          </g>
        ) : (
          <path key={`${i}${d}`} d={wire(wx + d - pan, ya, xb + d - pan, yb)} fill="none" stroke={color} strokeWidth={4} />
        ),
      );
    })}
    {LINE_X.map((wx) => (
      <TowerIcon key={wx} x={wx - pan} y={hillY(wx) + 6} h={TOWER_H} color={color} />
    ))}
  </g>
);
const Hills: React.FC<{ pan: number; fill?: string }> = ({ pan, fill = "#0a1024" }) => <path d={`M 0 1080 ${Array.from({ length: 49 }, (_, i) => `L ${i * 40} ${hillY(i * 40 + pan).toFixed(1)}`).join(" ")} L 1920 1080 Z`} fill={fill} />;

/** The lit town in side view, a transmission line on the hills behind. `truck` = a far truck's world x on the hill road (undefined = none). */
const NightTown: React.FC<{ f: number; truck?: number }> = ({ f, truck }) => {
  const pan = f * 0.35;
  const pan2 = f * 0.7;
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #060a18 0%, #0e1838 62%, #1a2750 100%)" }}>
      <Svg>
        <Stars2D f={f} />
        <g transform="translate(0 -90)">
        <Hills pan={pan} />
        <PowerLine pan={pan} f={f} />
        {truck !== undefined ? (
          <g>
            <path d={`M ${truck + 30 - pan} ${hillY(truck) - 44} L ${truck + 150 - pan} ${hillY(truck) - 190 + 20 * Math.sin(f / 13)} L ${truck + 230 - pan} ${hillY(truck) - 150 + 20 * Math.sin(f / 13)} Z`} fill="#ffe9a8" opacity={0.3} />
            <UtilTruck x={truck - pan} y={hillY(truck) + 4} s={0.42} f={f} />
          </g>
        ) : null}
        </g>
        {/* the town */}
        {BLDG.map((b, i) => {
          const x = b.x - pan2;
          if (x > 1940 || x + b.w < -20) return null;
          const cols = Math.floor((b.w - 24) / 34);
          return (
            <g key={i}>
              {b.roof ? <path d={`M ${x - 8} ${820 - b.h} L ${x + b.w / 2} ${820 - b.h - 60} L ${x + b.w + 8} ${820 - b.h} Z`} fill="#1d2848" stroke={OUT} strokeWidth={4} strokeLinejoin="round" /> : null}
              <rect x={x} y={820 - b.h} width={b.w} height={b.h} fill={i % 2 ? "#18223f" : "#1f2a4c"} stroke={OUT} strokeWidth={4} />
              {b.win.map((r, k) => {
                const lit = r < 0.72 ? 1 : 0;
                const tw = r > 0.6 && r < 0.72 ? (Math.sin(f / 26 + k * 3 + i) > -0.6 ? 1 : 0) : 1;
                return <rect key={k} x={x + 14 + (k % cols) * 34} y={820 - b.h + 18 + Math.floor(k / cols) * 44} width={20} height={26} fill={lit * tw ? colors.window : "#0c1326"} opacity={lit * tw ? 0.82 + 0.18 * Math.sin(f / 19 + k) : 1} />;
              })}
            </g>
          );
        })}
        <rect x={0} y={820} width={1920} height={260} fill="#070b16" />
        <path d="M 0 820 H 1920" stroke="#27304a" strokeWidth={5} />
        {Array.from({ length: 7 }, (_, i) => {
          const x = i * 340 + 120 - (pan2 % 340);
          return (
            <g key={i}>
              <path d={`M ${x} 820 V 700 H ${x + 30}`} fill="none" stroke="#39435f" strokeWidth={6} />
              <circle cx={x + 32} cy={706} r={9} fill="#ffe9a8" />
              <path d={`M ${x + 32} 706 L ${x - 30} 820 H ${x + 100} Z`} fill="#ffe9a8" opacity={0.09} />
            </g>
          );
        })}
      </Svg>
    </AbsoluteFill>
  );
};

const Shot117: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <NightTown f={f} />
      <CapR text="THE POWER GRID STAYS ON" a={at(117, "S177:power")} color={OK} />
      <DayBar day={3} />
    </AbsoluteFill>
  );
};

const Shot123: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <NightTown f={f + 400} truck={1000 + f * 1.3} />
      <CapR text="LIGHTS ON" a={at(123, "S183:lights")} color={OK} />
      <CapR text="REPAIRS SLOWER" a={at(123, "S184:repairs")} y={150} color={WARN} />
      <DayBar day={3} />
    </AbsoluteFill>
  );
};

const Shot122: React.FC = () => {
  const f = useCurrentFrame();
  const pan = f * 0.5;
  const fails = at(122, "S182:fails");
  const brk = ramp(f, fails, fails + 16);
  const spark = f >= fails && f < fails + 14 ? 1 - (f - fails) / 14 : 0;
  const pinA = at(122, "S182:pinpoints");
  const stops = at(122, "S182:stops");
  const pinP = f < stops ? ramp(f, pinA, pinA + 8) : f < stops + 18 ? (Math.floor((f - stops) / 3) % 2 ? 0.15 : 0.85) : 0;
  const lost = ramp(f, stops + 18, stops + 26);
  const crew = at(122, "S182:crew");
  const tx = lerp(-220, 720, lin(f, crew - 14, 182));
  const bx = 1250 - pan;
  const by = hillY(1250) - 60;
  const sweep = Math.sin(f / 11);
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #060a18 0%, #0e1838 62%, #1a2750 100%)" }}>
      <Svg>
        <Stars2D f={f} />
        <Hills pan={pan} />
        <PowerLine pan={pan} brk={brk} f={f} color="#9fb0c8" />
        {spark > 0 ? (
          <g transform={`translate(${bx} ${by - 110})`} opacity={spark}>
            <circle r={26 + 30 * (1 - spark)} fill="#fff6c8" opacity={0.5} />
            <path d="M -30 0 L -8 -6 L -14 -30 L 4 -8 L 26 -22 L 12 2 L 32 18 L 6 12 L -4 34 L -8 10 Z" fill="#fff" />
          </g>
        ) : null}
        {/* foreground: the service road */}
        <path d="M 0 800 Q 960 770 1920 800 V 1080 H 0 Z" fill="#070b16" />
        <path d="M 0 800 Q 960 770 1920 800" fill="none" stroke="#27304a" strokeWidth={5} />
        {f >= crew - 14 ? (
          <g>
            <path d={`M ${tx + 60} 660 L ${tx + 330 + 90 * sweep} ${400 + 30 * sweep} L ${tx + 520 + 90 * sweep} ${470 + 30 * sweep} Z`} fill="#ffd76a" opacity={0.3} />
            <path d={`M ${tx + 130} 742 L ${tx + 420} 790 L ${tx + 420} 800 L ${tx + 130} 770 Z`} fill="#ffe9a8" opacity={0.25} />
            <UtilTruck x={tx} y={796} s={1.05} f={f} />
          </g>
        ) : null}
        {/* the locator's pin */}
        <Pin x={bx} y={by - 130} text="FAULT LOCATED" p={pinP} color={OK} size={34} dx={0} dy={-56} anchor="middle" />
        <g opacity={lost}>
          <circle cx={bx} cy={by - 166} r={34} fill="none" stroke={OFF} strokeWidth={5} strokeDasharray="10 10" />
          <text x={bx} y={by - 150} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={46} fill={OFF}>
            ?
          </text>
        </g>
      </Svg>
      <CapR text="FAULT LOCATOR OFF" a={stops + 4} color={WARN} />
      <CapR text="A CREW GOES LOOKING" a={crew} y={150} color={INK} />
      <DayBar day={3} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 118, 119 · REAL 2020 · two departments, one sentence
// =====================================================================

const Shot118: React.FC = () => {
  const f = useCurrentFrame();
  const a1 = at(118, "S178:Energy");
  const a2 = at(118, "S178:Homeland");
  const yr = ramp(f, at(118, "S178:2020"), at(118, "S178:2020") + 8);
  const pl = at(118, "S178:plain");
  return (
    <RealBg>
      <Scaled s={1.2} cx={960} cy={480}>
        <Cover x={690} y={480} w={430} h={510} top="UNITED STATES" title={"Department\nof Energy"} sub={"ON GPS TIMING AND\nTHE POWER GRID"} p={ramp(f, a1 - 14, a1 - 2)} rot={-2.5 + 1.5 * ramp(f, pl, pl + 14)} year="2020" yearP={yr} />
        <Cover x={1230} y={480} w={430} h={510} top="UNITED STATES" title={"Department\nof Homeland\nSecurity"} sub={"REPORT TO CONGRESS\nON GPS BACKUPS"} p={ramp(f, a2 - 8, a2 + 4)} rot={2 - 1.5 * ramp(f, pl, pl + 14)} color="#3d2f4a" year="2020" yearP={yr} />
      </Scaled>
      <Lower text="THE SAME ANSWER, IN PLAIN WORDS" a={pl} y={822} size={38} color={REAL} />
      <RealFrame />
      <RealTag year="2020" text="DEPARTMENT OF ENERGY · HOMELAND SECURITY" />
    </RealBg>
  );
};

const Shot119: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 9);
  const hi = lin(f, at(119, "S179:grid"), at(119, "S179:operate") + 6);
  return (
    <RealBg>
      <Scaled s={1 + f * 0.0005} cy={480}>
        <div style={{ position: "absolute", left: 960, top: 490, width: 1380, translate: `-50% ${-50 + (1 - p) * 5}%`, rotate: "-0.6deg", opacity: p, background: colors.parchment, color: colors.ink, padding: "36px 60px 32px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84", boxSizing: "border-box" }}>
          <div style={{ ...mono, fontSize: 28, letterSpacing: 3, color: "#5a4a30", borderBottom: "3px solid #1a1a1a", paddingBottom: 12 }}>DEPARTMENT OF HOMELAND SECURITY · REPORT TO CONGRESS</div>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontStyle: "italic", fontSize: 76, lineHeight: 1.2, margin: "26px 0 18px" }}>
            <span style={{ opacity: 0.55 }}>“Should GPS signals become unavailable, </span>
            <span style={HL(hi)}>the electric grid will continue to operate.”</span>
          </div>
          <div style={{ ...mono, fontSize: 32, letterSpacing: 3, color: "#5a4a30", textAlign: "right" }}>DHS, 2020</div>
        </div>
      </Scaled>
      <RealFrame />
      <RealTag year="2020" text="DEPARTMENT OF ENERGY · HOMELAND SECURITY" a={-20} />
    </RealBg>
  );
};

// =====================================================================
// 120 · a generator doesn't need a satellite; 121 · the instruments
// =====================================================================

const Shot120: React.FC = () => {
  const f = useCurrentFrame();
  const rot = f * 0.2;
  const CX = 640;
  const CY = 540;
  const wave = (x0: number, x1: number) =>
    Array.from({ length: 81 }, (_, i) => {
      const x = x0 + ((x1 - x0) * i) / 80;
      return `${i ? "L" : "M"} ${x.toFixed(1)} ${(CY - 86 * Math.sin((x - x0) / 62 - rot) * Math.min(1, (x - x0) / 60)).toFixed(1)}`;
    }).join(" ");
  const sat = ramp(f, at(120, "S180:satellite") - 6, at(120, "S180:satellite") + 6);
  return (
    <Navy>
      <Svg>
        {/* the generator, end on: stator and a spinning rotor */}
        <path d={`M ${CX - 250} ${CY + 250} H ${CX + 250} L ${CX + 290} ${CY + 300} H ${CX - 290} Z`} fill="#18233f" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
        <circle cx={CX} cy={CY} r={262} fill="#18233f" stroke={INK} strokeWidth={7} />
        {Array.from({ length: 12 }, (_, i) => {
          const a = (i / 12) * Math.PI * 2;
          const hot = 0.5 + 0.5 * Math.sin(rot - a);
          return <rect key={i} x={-28} y={-236} width={56} height={54} rx={8} fill={mix("#7a4a22", "#f2a04a", hot)} stroke={OUT} strokeWidth={4} transform={`translate(${CX} ${CY}) rotate(${i * 30})`} />;
        })}
        <circle cx={CX} cy={CY} r={172} fill="#0b1226" stroke={INK} strokeWidth={5} />
        <g transform={`translate(${CX} ${CY}) rotate(${(rot * 180) / Math.PI})`} stroke={OUT} strokeWidth={5} strokeLinejoin="round">
          <path d="M -44 -150 H 44 L 60 -40 H -60 Z" fill={RED} />
          <path d="M -44 150 H 44 L 60 40 H -60 Z" fill={SIG} />
          <rect x={-150} y={-44} width={300} height={88} rx={12} fill="#8a919a" />
          <circle r={38} fill="#d9d6cc" />
          <path d="M 0 -38 V 0" stroke={OUT} />
        </g>
        {/* the output */}
        <path d={`M ${CX + 262} ${CY} H ${CX + 330}`} stroke={INK} strokeWidth={7} />
        <path d={wave(CX + 330, 1840)} fill="none" stroke={SIG} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" />
        <T x={1400} y={720} size={30}>STEADY POWER OUT</T>
        {/* the satellite it does not need */}
        <g opacity={sat}>
          <Sat2D x={1480} y={250 + 6 * Math.sin(f / 15)} s={0.8} state={2} />
          <path d={`M 1440 310 L 920 420`} stroke={OFF} strokeWidth={4} strokeDasharray="12 14" opacity={0.6} />
          <T x={1180} y={424} size={28} color={OFF}>NO LINK NEEDED</T>
        </g>
      </Svg>
      <CapR text="A GENERATOR DOESN'T NEED A SATELLITE" a={at(120, "S180:need")} size={36} />
      <DayBar day={3} a={3} />
    </Navy>
  );
};

const GAUGES = [
  { x: 500, y: 470, label: "VOLTAGE", dark: -1 },
  { x: 960, y: 470, label: "FREQUENCY", dark: -1 },
  { x: 1420, y: 470, label: "LOAD", dark: -1 },
  { x: 500, y: 708, label: "WIDE-AREA VIEW", dark: 0 },
  { x: 960, y: 708, label: "FAULT LOCATOR", dark: 1 },
  { x: 1420, y: 708, label: "EVENT RECORDER", dark: 2 },
];

const Shot121: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(121, "S181:loses");
  return (
    <Navy>
      <Svg>
        {/* the control room's window: the town is still lit */}
        <rect x={640} y={196} width={800} height={110} fill="#0a1020" stroke="#3d4a6b" strokeWidth={6} />
        {Array.from({ length: 11 }, (_, i) => (
          <g key={i}>
            <rect x={660 + i * 70} y={306 - 44 - ((i * 37) % 3) * 16} width={56} height={44 + ((i * 37) % 3) * 16} fill="#18223f" />
            <rect x={670 + i * 70} y={274} width={12} height={14} fill={colors.window} opacity={0.8 + 0.2 * Math.sin(f / 15 + i)} />
            <rect x={694 + i * 70} y={274} width={12} height={14} fill={colors.window} opacity={i % 4 === 1 ? 0.2 : 0.9} />
          </g>
        ))}
        <T x={1464} y={262} anchor="start" size={28} color={colors.window}>LIGHTS: ON</T>
        {/* the panel */}
        <rect x={250} y={340} width={1420} height={516} rx={14} fill="#18233f" stroke={INK} strokeWidth={6} />
        {GAUGES.map((g, i) => {
          const d = g.dark < 0 ? 0 : ramp(f, a + g.dark * 12, a + g.dark * 12 + 8);
          const ang = lerp(-50 + i * 14 + 14 * Math.sin(f / 9 + i * 2) + 5 * Math.sin(f / 4 + i), -118, d);
          const c = d > 0.5 ? OFF : INK;
          return (
            <g key={i}>
              <circle cx={g.x} cy={g.y} r={84} fill={mix("#e9e4d0", "#10172b", d)} stroke={c} strokeWidth={6} />
              {Array.from({ length: 9 }, (_, k) => (
                <path key={k} d={`M ${g.x} ${g.y - 70} V ${g.y - 56}`} stroke={d > 0.5 ? "#2a3350" : OUT} strokeWidth={4} transform={`rotate(${-100 + k * 25} ${g.x} ${g.y})`} />
              ))}
              <path d={`M ${g.x} ${g.y} V ${g.y - 62}`} stroke={d > 0.5 ? "#39415a" : RED} strokeWidth={6} strokeLinecap="round" transform={`rotate(${ang} ${g.x} ${g.y})`} />
              <circle cx={g.x} cy={g.y} r={9} fill={d > 0.5 ? "#39415a" : OUT} />
              <T x={g.x} y={g.y + 122} size={28} color={c}>{g.label}</T>
              <circle cx={g.x + 118} cy={g.y - 66} r={10} fill={d > 0.5 ? "#39415a" : OK} />
            </g>
          );
        })}
      </Svg>
      <CapR text="IT LOSES ITS BEST INSTRUMENTS" a={at(121, "S181:loses")} color={WARN} />
      <DayBar day={3} />
    </Navy>
  );
};

// =====================================================================
// 124–126 · the market keeps trading
// =====================================================================

const Shot124: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <defs>
          <clipPath id="e124">
            <rect x={206} y={316} width={1508} height={508} />
          </clipPath>
        </defs>
        <rect x={200} y={230} width={1520} height={600} rx={10} fill="#060b18" stroke="#3d4a6b" strokeWidth={6} />
        <circle cx={250} cy={274} r={12} fill={OK} opacity={0.7 + 0.3 * Math.sin(f / 6)} />
        <T x={280} y={286} anchor="start" size={32} color={OK}>MARKET OPEN</T>
        <path d="M 206 314 H 1714" stroke="#3d4a6b" strokeWidth={4} />
        <g clipPath="url(#e124)" fontFamily={MONO} fontWeight={600} fontSize={46} letterSpacing={2}>
          {TICK_ROWS.map((row, r) => {
            const sp = 3.2 + r * 1.1;
            const pitch = 400;
            const total = row.length * pitch;
            return row.map((e, k) => {
              const x = ((((k * pitch - f * sp * (r % 2 ? 1 : 1.25) - r * 130) % total) + total) % total) - 200;
              if (x > 1760) return null;
              const y = 390 + r * 98;
              const upc = e.d >= 0;
              const v = e.v + 0.01 * Math.floor(f / 9 + k) * (upc ? 1 : -1);
              return (
                <g key={`${r}${k}`}>
                  <path d={upc ? `M ${x} ${y - 4} l 16 -26 l 16 26 Z` : `M ${x} ${y - 30} l 16 26 l 16 -26 Z`} fill={upc ? OK : RED} />
                  <text x={x + 46} y={y} fill={INK}>
                    {v.toFixed(2)}
                  </text>
                  <text x={x + 240} y={y} fill={upc ? OK : RED} fontSize={34}>
                    {(upc ? "+" : "") + e.d.toFixed(2)}
                  </text>
                </g>
              );
            });
          })}
        </g>
      </Svg>
      <CapR text="THE STOCK MARKET KEEPS TRADING" a={at(124, "S185:stock")} color={OK} size={38} />
      <DayBar day={3} />
    </Navy>
  );
};

const Shot125: React.FC = () => {
  const f = useCurrentFrame();
  const inP = ramp(f, 0, 12);
  const st = at(125, "S186:stamp");
  const stamp = ramp(f, st, st + 6);
  const dig = "482917";
  const d0 = at(125, "S186:tiny");
  const shown = Math.floor(lin(f, d0 - 12, d0 + 22) * 6.001);
  const br = ramp(f, at(125, "S186:fraction"), at(125, "S186:fraction") + 10);
  const row = (k: string, v: string) => (
    <div style={{ display: "flex", justifyContent: "space-between", fontSize: 40, letterSpacing: 2, lineHeight: 1.6, borderBottom: "2px dashed rgba(26,26,26,0.3)" }}>
      <span style={{ opacity: 0.7 }}>{k}</span>
      <span>{v}</span>
    </div>
  );
  return (
    <Navy>
      <Scaled s={1 + f * 0.0003} cy={500}>
        {[2, 1].map((k) => (
          <div key={k} style={{ position: "absolute", left: 960 + k * 22, top: 510 + k * 16, width: 980, height: 560, translate: "-50% -50%", rotate: `${1 + k * 1.2}deg`, background: "#c9bd99", border: "2px solid #b8ab84", opacity: inP * 0.8 }} />
        ))}
        <div style={{ position: "absolute", left: 960 + (1 - inP) * 500, top: 510, width: 980, height: 560, translate: "-50% -50%", rotate: "-1deg", opacity: inP, background: colors.parchment, color: colors.ink, border: "2px solid #b8ab84", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", padding: "30px 50px", boxSizing: "border-box", fontFamily: fonts.mono, fontWeight: 600 }}>
          <div style={{ fontSize: 34, letterSpacing: 6, borderBottom: "3px solid #1a1a1a", paddingBottom: 10, marginBottom: 6 }}>TRADE RECORD</div>
          {row("SHARES", "100")}
          {row("PRICE", "41.27")}
          <div style={{ fontSize: 40, letterSpacing: 2, marginTop: 22, opacity: 0.7 }}>TIME</div>
          <div style={{ position: "absolute", left: 96, top: 334, opacity: stamp, scale: String(1.5 - 0.5 * stamp), rotate: "-3deg", border: "6px solid #b3261e", color: "#b3261e", padding: "4px 26px 10px", background: "rgba(220,211,184,0.9)" }}>
            <div style={{ fontSize: 76, letterSpacing: 2, whiteSpace: "nowrap" }}>
              10:15:03
              <span style={{ borderBottom: `6px solid rgba(179,38,30,${br})` }}>
                .
                {dig.split("").map((c, i) => (
                  <span key={i} style={{ opacity: i < shown ? 1 : 0.12 }}>
                    {c}
                  </span>
                ))}
              </span>
            </div>
          </div>
          <div style={{ position: "absolute", right: 60, top: 494, fontSize: 30, letterSpacing: 3, color: "#b3261e", opacity: br }}>A TINY FRACTION OF A SECOND</div>
        </div>
      </Scaled>
      <CapR text="EVERY TRADE STAMPED" sub="TO A FRACTION OF A SECOND" a={st} size={44} />
    </Navy>
  );
};

const Shot126: React.FC = () => {
  const f = useCurrentFrame();
  const tk = tick(f);
  return (
    <Navy>
      <Svg>
        {[520, 960, 1400].map((x, i) => {
          const a = at(126, "S187:bought") - 4 + i * 8;
          const m = ramp(f, a, a + 12);
          const glow = ramp(f, a + 12, a + 20) * (0.7 + 0.3 * Math.sin(f / 7 + i));
          const s = 1.3;
          const sy = 830 - 142 * s;
          return (
            <g key={x} opacity={ramp(f, i * 3, i * 3 + 10)}>
              <Rack x={x} y={830} s={s} />
              {m > 0.01 ? (
                <g transform={`translate(${x} ${sy}) scale(${1.7 - 0.7 * m})`} opacity={Math.min(1, m * 2.5)}>
                  <rect x={-126} y={-58} width={252} height={116} rx={16} fill={colors.gold} opacity={0.28 * glow} />
                  <rect x={-107} y={-39} width={214} height={78} rx={5} fill="#3a2f12" stroke={colors.gold} strokeWidth={5} />
                  <ClockFace x={-66} y={0} r={26} t={tk} color={colors.gold} ticks={false} />
                  <T x={32} y={10} size={27} color={colors.gold}>ATOMIC</T>
                </g>
              ) : null}
            </g>
          );
        })}
      </Svg>
      <CapR text="SO THEY BOUGHT ATOMIC CLOCKS" a={at(126, "S187:bought") - 6} />
    </Navy>
  );
};

// =====================================================================
// 127 · REAL 2019 · trading goes on; 128 · relax the rule
// =====================================================================

const Shot127: React.FC = () => {
  const f = useCurrentFrame();
  const q = ramp(f, 4, 14);
  const hi = lin(f, at(127, "S188:agreed"), at(127, "S188:on"));
  return (
    <RealBg>
      <Scaled s={1.2} cx={380} cy={510}>
        <Cover x={380} y={510} w={400} h={480} top="FINAL REPORT · JUNE 2019" title={STUDY} sub={"RTI INTERNATIONAL\nFOR NIST"} p={ramp(f, 0, 10)} rot={-3 + f * 0.004} />
      </Scaled>
      <div style={{ position: "absolute", left: 1240, top: 510, width: 1060, translate: `-50% ${-50 + (1 - q) * 6}%`, rotate: "0.8deg", opacity: q, background: colors.parchment, color: colors.ink, padding: "32px 50px 28px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84", boxSizing: "border-box" }}>
        <div style={{ ...mono, fontSize: 28, letterSpacing: 3, color: "#5a4a30", borderBottom: "3px solid #1a1a1a", paddingBottom: 10 }}>WHAT ITS FINANCE EXPERTS SAID</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontStyle: "italic", fontSize: 70, lineHeight: 1.2, margin: "22px 0 16px" }}>
          <span style={HL(hi)}>“trading on the markets could continue largely uninterrupted”</span>
        </div>
        <div style={{ ...mono, fontSize: 28, letterSpacing: 2, color: "#5a4a30", textAlign: "right" }}>RTI INTERNATIONAL FOR NIST, 2019, SEC. 7.5</div>
      </div>
      <RealFrame />
      <RealTag year="2019" text="THE SAME STUDY" />
    </RealBg>
  );
};

const Shot128: React.FC = () => {
  const f = useCurrentFrame();
  const dr = at(128, "S189:drifted");
  const drift = 7 * ramp(f, dr, dr + 40);
  const rl = at(128, "S189:relax");
  const strike = ramp(f, rl, rl + 10);
  const pen = ramp(f, rl + 10, rl + 26);
  const cl = at(128, "S189:close");
  const open = ramp(f, cl, cl + 10);
  const p = ramp(f, 0, 10);
  return (
    <Navy>
      {/* the rule page */}
      <div style={{ position: "absolute", left: 600, top: 520, width: 800, height: 580, translate: `-50% ${-50 + (1 - p) * 5}%`, rotate: "-1.2deg", opacity: p, background: colors.parchment, color: colors.ink, border: "2px solid #b8ab84", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", padding: "34px 50px", boxSizing: "border-box" }}>
        <div style={{ ...mono, fontSize: 30, letterSpacing: 6, color: "#5a4a30" }}>MARKET RULE</div>
        <div style={{ ...serif, fontSize: 58, lineHeight: 1.08, marginTop: 10, borderBottom: "3px solid #1a1a1a", paddingBottom: 14 }}>Clocks must match the official time</div>
        <div style={{ ...mono, fontSize: 34, letterSpacing: 3, marginTop: 40 }}>ALLOWED ERROR:</div>
        <div style={{ position: "relative", marginTop: 26, height: 150 }}>
          <div style={{ position: "absolute", left: 0, top: 40, ...mono, fontSize: 60, letterSpacing: 4 }}>
            VERY SMALL
            <div style={{ position: "absolute", left: -10, top: "52%", height: 8, width: `${strike * 106}%`, background: "#b3261e", rotate: "-2deg", transformOrigin: "left center" }} />
          </div>
          <div style={{ position: "absolute", left: 420, top: -6, fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 600, fontSize: 76, color: "#2b4a8c", rotate: "-6deg", clipPath: `inset(0 ${(1 - pen) * 100}% 0 0)`, whiteSpace: "nowrap" }}>looser</div>
          <svg width={300} height={40} style={{ position: "absolute", left: 420, top: 84, rotate: "-6deg", overflow: "visible" }}>
            <path d="M 0 10 Q 60 26 120 10 T 230 12" fill="none" stroke="#2b4a8c" strokeWidth={5} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - pen} />
          </svg>
        </div>
      </div>
      <Svg>
        <ClockFace x={880} y={330} r={52} t={tick(f) + drift} hot={drift > 0.4 ? 1 : 0} color={OUT} face="#f4efe2" p={p} />
        {/* the market bell, untouched */}
        <g opacity={ramp(f, 6, 18)}>
          <rect x={1340} y={250} width={260} height={30} rx={6} fill="#39435f" stroke={INK} strokeWidth={5} />
          <path d="M 1470 280 V 330" stroke={INK} strokeWidth={10} />
          <path d="M 1470 322 C 1560 322 1590 420 1596 520 L 1630 566 H 1310 L 1344 520 C 1350 420 1380 322 1470 322 Z" fill={colors.gold} stroke={OUT} strokeWidth={6} strokeLinejoin="round" />
          <path d="M 1400 400 C 1408 370 1426 350 1446 344" fill="none" stroke="#f6e3a8" strokeWidth={9} strokeLinecap="round" opacity={0.6 + 0.4 * Math.sin(f / 14)} />
          <circle cx={1470} cy={590} r={24} fill="#8a6a1e" stroke={OUT} strokeWidth={6} />
          <rect x={1300} y={660} width={340} height={74} rx={10} fill="#0d2b1a" stroke={OK} strokeWidth={5 + 3 * open} />
          <circle cx={1340} cy={697} r={12} fill={OK} opacity={0.7 + 0.3 * Math.sin(f / 7)} />
          <T x={1500} y={710} size={34} color={OK}>MARKET OPEN</T>
          <T x={1470} y={790} size={30} opacity={open}>THE BELL STAYS UNTOUCHED</T>
        </g>
      </Svg>
      <CapR text="RELAX THE RULE BEFORE CLOSING THE MARKET" a={at(128, "S189:regulators")} size={36} />
    </Navy>
  );
};

// =====================================================================
// 129 · the pattern
// =====================================================================

const Shot129: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(129, 0);
  const tk = tick(f);
  const A = (w: string, d = 10) => ramp(f, at(129, w), at(129, w) + d);
  const letter = ramp(f, 14, 28);
  const bought = A("S191:bought", 12);
  const right = ramp(f, b, b + 12);
  const free = A("S192:free");
  const ant = A("S192:antenna");
  const didnt = A("S192:didn't");
  return (
    <Navy>
      <Svg>
        <path d="M 960 190 V 850" stroke={INK} strokeWidth={4} strokeDasharray="6 12" opacity={0.5 * ramp(f, 20, 40)} />
        {/* left: told in writing */}
        <g opacity={letter}>
          <T x={500} y={232} size={30}>STOCK EXCHANGES</T>
          <g transform={`translate(${(1 - letter) * -30} 0) rotate(-2 320 480)`}>
            <rect x={160} y={300} width={330} height={390} fill={colors.parchment} stroke={OUT} strokeWidth={4} />
            <text x={325} y={356} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={32} fill={colors.ink} letterSpacing={3}>
              REQUIREMENT
            </text>
            <path d="M 186 374 H 464" stroke={colors.ink} strokeWidth={4} />
            {[0, 1, 2, 3, 4].map((i) => (
              <rect key={i} x={190} y={400 + i * 38} width={200 + ((i * 53) % 70)} height={14} fill="rgba(26,26,26,0.28)" />
            ))}
            <path d="M 300 640 q 20 -30 40 0 t 40 0 t 40 -6" fill="none" stroke="#2b4a8c" strokeWidth={5} strokeLinecap="round" />
          </g>
        </g>
        <T x={500} y={284} size={40} color={colors.gold} opacity={A("S191:told")}>TOLD IN WRITING</T>
        <g opacity={bought}>
          <path d="M 520 500 H 596 M 572 476 L 598 500 L 572 524" fill="none" stroke={INK} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" />
          <g transform={`translate(760 ${500 + (1 - bought) * 16})`}>
            <rect x={-140} y={-110} width={280} height={220} rx={12} fill="#3a2f12" stroke={colors.gold} strokeWidth={6} />
            <ClockFace x={0} y={-18} r={62} t={tk} color={colors.gold} />
            <T x={0} y={92} size={28} color={colors.gold}>ATOMIC CLOCK</T>
          </g>
          <path d="M 300 762 l 16 16 l 30 -36" fill="none" stroke={OK} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" />
          <T x={370} y={782} anchor="start" size={46} color={OK}>BOUGHT A CLOCK</T>
        </g>
        {/* right: got it free */}
        <g opacity={(1 - right) * 0.35 * ramp(f, 30, 50)}>
          <rect x={1100} y={300} width={640} height={400} rx={16} fill="none" stroke={INK} strokeWidth={4} strokeDasharray="14 14" />
          <text x={1420} y={540} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={130} fill={INK}>
            ?
          </text>
        </g>
        <g opacity={right}>
          <T x={1420} y={232} size={30}>MOST CELL TOWERS</T>
          <SigArcs x={1250} y={300} t={f / 22} reach={150} n={3} p={0.8} />
          <g transform="translate(1250 540)" stroke={SIG} strokeWidth={6} strokeLinejoin="round">
            <path d="M -110 0 H 110 A 110 84 0 0 0 -110 0 Z" fill={SIG} />
            <rect x={-130} y={0} width={260} height={26} rx={6} fill="#18233f" stroke={INK} />
            <path d="M 0 26 V 110" stroke={INK} />
          </g>
        </g>
        <T x={1420} y={284} size={40} color={colors.gold} opacity={free}>GOT IT FREE</T>
        <g opacity={free} transform={`rotate(${8 + 3 * Math.sin(f / 12)} 1330 520)`}>
          <path d="M 1330 520 L 1370 590" stroke={INK} strokeWidth={4} />
          <path d="M 1340 590 H 1400 L 1420 610 V 670 H 1320 V 610 Z" fill={colors.parchment} stroke={OUT} strokeWidth={4} strokeLinejoin="round" />
          <text x={1370} y={652} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={32} fill="#b3261e">
            FREE
          </text>
        </g>
        <g opacity={ant}>
          <path d="M 1560 390 h 240 v 220 h -240 Z" fill="none" stroke={OFF} strokeWidth={5} strokeDasharray="14 12" />
          <circle cx={1680} cy={482} r={62} fill="none" stroke={OFF} strokeWidth={5} strokeDasharray="10 12" />
          <T x={1680} y={592} size={28} color={OFF}>NO CLOCK</T>
        </g>
        <g opacity={didnt}>
          <path d="M 1310 742 l 36 36 m 0 -36 l -36 36" fill="none" stroke={WARN} strokeWidth={9} strokeLinecap="round" />
          <T x={1376} y={782} anchor="start" size={46} color={WARN}>DIDN'T</T>
        </g>
      </Svg>
      <Cap text="THE PATTERN" a={at(129, "S190:pattern")} size={46} />
    </Navy>
  );
};

// =====================================================================
// 130 · DAY 4 · the port
// =====================================================================

const Shot130: React.FC = () => {
  const f = useCurrentFrame();
  const c = PORT_CAMS.wide;
  return (
    <AbsoluteFill>
      <Port camera={{ ...c, position: [c.position[0] - f * 0.1, c.position[1] - f * 0.03, c.position[2] + f * 0.07] }} t={300 + f / 30} ticks={0} cranes={["slow", "slow", "slow", "slow"]} full={0.8 + 0.2 * lin(f, 6, 120)} queue={5} />
      <CapR text="THE SLOW STUFF PILES UP" a={at(130, "S193:slow")} />
      <CapR text="CONTAINERS" a={at(130, "S194:Containers")} y={150} size={34} color={INK} />
      <CapR text="DELIVERIES" a={at(130, "S195:Deliveries")} y={228} size={34} color={INK} />
      <DayBar day={lerp(3, 4, ramp(f, 8, 18))} a={2} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 131 · REAL · U.K. study, 2017 · the factory runs out on day one (2 s music-only hold at the end)
// =====================================================================

const Shot131: React.FC = () => {
  const f = useCurrentFrame();
  const out = at(131, "S196:parts");
  const N = 4;
  const CYC = (out - 14) / N;
  const done = clamp01((f - 8) / CYC / N) * N;
  const left = Math.max(0, N - Math.floor(done));
  const empty = f >= out - 6;
  // belt travel: full speed, then a crawl once the bin is empty
  const v0 = 7;
  const v1 = 0.28;
  const t0 = out - 8;
  const t1 = out + 34;
  const pos = f < t0 ? v0 * f : f < t1 ? v0 * t0 + (f - t0) * v0 - ((v0 - v1) * (f - t0) ** 2) / (2 * (t1 - t0)) : v0 * t0 + ((v0 + v1) / 2) * (t1 - t0) + (f - t1) * v1;
  const BY = 660;
  const ph = empty ? 0.5 + 0.02 * Math.sin(f / 19) : (done % 1);
  // arm tip: bin (1300, 520) <-> the belt (960, 610)
  const k = empty ? 0.5 - 0.5 * Math.cos(Math.min(1, (f - out + 6) / 24) * Math.PI) : 0.5 - 0.5 * Math.cos(ph * Math.PI * 2);
  const tipX = lerp(960, 1300, k);
  const tipY = lerp(600, 480, k) - 70 * Math.sin(k * Math.PI) + (empty ? 4 * Math.sin(f / 21) : 0);
  const elbowX = (1120 + tipX) / 2 + 30;
  const elbowY = Math.min(300, tipY - 150) + 60;
  const carrying = !empty && ph > 0.5;
  const cal = ramp(f, at(131, "S196:day") - 6, at(131, "S196:day") + 6);
  return (
    <RealBg>
      <Scaled s={1 + 0.05 * ramp(f, 120, 260)} cx={1100} cy={520}>
        <Svg>
          {/* back wall, the dock door with no truck in it */}
          <rect x={0} y={820} width={1920} height={260} fill="#191510" />
          <path d="M 0 820 H 1920" stroke="#5a4a30" strokeWidth={5} />
          <rect x={150} y={300} width={330} height={284} fill="#0a0d16" stroke="#7b705c" strokeWidth={8} />
          <path d="M 150 328 H 480 M 150 356 H 480" stroke="#7b705c" strokeWidth={5} />
          <path d="M 200 572 V 440 H 360 V 486 H 420 L 446 524 V 572 Z" fill="none" stroke={INK} strokeWidth={4} strokeDasharray="12 12" opacity={0.3 + 0.25 * Math.sin(f / 13)} />
          <T x={315} y={274} size={28}>DELIVERY DOCK</T>
          <T x={315} y={410} size={28} color={WARN} opacity={ramp(f, at(131, "S196:deliveries"), at(131, "S196:deliveries") + 10)}>NO TRUCK</T>
          {/* overhead rail and the arm (no operator) */}
          <rect x={700} y={250} width={840} height={26} fill="#4e5850" stroke={OUT} strokeWidth={4} />
          <rect x={1080} y={262} width={80} height={50} rx={6} fill="#d9a02b" stroke={OUT} strokeWidth={5} />
          {/* the parts bin */}
          <rect x={1216} y={540} width={24} height={280} fill="#4e5850" stroke={OUT} strokeWidth={4} />
          <rect x={1414} y={540} width={24} height={280} fill="#4e5850" stroke={OUT} strokeWidth={4} />
          <path d="M 1190 400 L 1212 540 H 1442 L 1464 400" fill="#232c44" stroke={empty ? WARN : INK} strokeWidth={6} strokeLinejoin="round" />
          {Array.from({ length: left - (carrying ? 1 : 0) > 0 ? left - (carrying ? 1 : 0) : 0 }, (_, i) => (
            <rect key={i} x={1232 + (i % 4) * 52} y={500 - Math.floor(i / 4) * 40} width={38} height={30} rx={4} fill={colors.gold} stroke={OUT} strokeWidth={4} />
          ))}
          <T x={1484} y={530} anchor="start" size={30} color={empty ? WARN : INK}>{empty ? "PARTS BIN: EMPTY" : "PARTS BIN"}</T>
          {/* the conveyor */}
          {Array.from({ length: 24 }, (_, i) => {
            const j = i - 10;
            // unit j is under the arm at frame 8 + j * CYC; units 1..N get the bin's last parts
            const x = 960 + pos - v0 * (8 + j * CYC);
            if (x < -120 || x > 2040) return null;
            const fitted = j <= 0 || (j <= N && f >= 8 + j * CYC);
            return (
              <g key={i}>
                <rect x={x - 76} y={BY - 76} width={152} height={76} rx={8} fill="#7f8f86" stroke={OUT} strokeWidth={5} />
                <rect x={x - 62} y={BY - 60} width={50} height={36} fill="#39435f" stroke={OUT} strokeWidth={4} />
                {fitted ? <rect x={x + 6} y={BY - 62} width={50} height={40} rx={4} fill={colors.gold} stroke={OUT} strokeWidth={4} /> : <rect x={x + 6} y={BY - 62} width={50} height={40} rx={4} fill="none" stroke={OUT} strokeWidth={4} strokeDasharray="8 8" />}
              </g>
            );
          })}
          <rect x={60} y={BY} width={1800} height={40} rx={20} fill="#27304a" stroke={OUT} strokeWidth={5} />
          {Array.from({ length: 25 }, (_, i) => {
            const x = 96 + i * 72;
            const a = (pos / 16) * (180 / Math.PI);
            return (
              <g key={i} transform={`translate(${x} ${BY + 20}) rotate(${a})`}>
                <circle r={14} fill="#8a919a" stroke={OUT} strokeWidth={4} />
                <path d="M -10 0 H 10" stroke={OUT} strokeWidth={4} />
              </g>
            );
          })}
          {[200, 700, 1200, 1700].map((x) => (
            <path key={x} d={`M ${x} ${BY + 40} V 820 M ${x - 30} 820 H ${x + 30}`} stroke="#4e5850" strokeWidth={12} />
          ))}
          {/* the arm, in front of the bin and the belt so its reach reads */}
          <path d={`M 1120 310 L ${elbowX} ${elbowY} L ${tipX} ${tipY - 30}`} fill="none" stroke={OUT} strokeWidth={34} strokeLinecap="round" strokeLinejoin="round" />
          <path d={`M 1120 310 L ${elbowX} ${elbowY} L ${tipX} ${tipY - 30}`} fill="none" stroke="#d9a02b" strokeWidth={24} strokeLinecap="round" strokeLinejoin="round" />
          <circle cx={elbowX} cy={elbowY} r={13} fill="#39435f" stroke={OUT} strokeWidth={4} />
          <path d={`M ${tipX - 22} ${tipY + 4} V ${tipY - 22} H ${tipX + 22} V ${tipY + 4}`} fill="none" stroke="#8a919a" strokeWidth={8} strokeLinejoin="round" />
          {carrying ? <rect x={tipX - 16} y={tipY - 12} width={32} height={26} rx={4} fill={colors.gold} stroke={OUT} strokeWidth={4} /> : null}
          {/* the calendar */}
          <g opacity={cal} transform={`translate(0 ${(1 - cal) * -20})`}>
            <CalStrip x={1700} y={360} w={220} days={[{ top: "DAY", n: "1", color: "#b3261e" }]} />
          </g>
        </Svg>
      </Scaled>
      <RealFrame />
      <RealTag year="2017" text="U.K. STUDY" />
      <CapR text="JUST-IN-TIME FACTORIES" a={at(131, "S196:just-in-time")} />
      <CapR text="SHORT ON DAY ONE" a={at(131, "S196:day")} y={150} color={WARN} />
    </RealBg>
  );
};

export const SHOTS_E: Record<number, React.FC> = {
  100: Shot100, 101: Shot101, 102: Shot102, 103: Shot103, 104: Shot104, 105: Shot105, 106: Shot106, 107: Shot107, 108: Shot108, 109: Shot109, 110: Shot110,
  111: Shot111, 112: Shot112, 113: Shot113, 114: Shot114, 115: Shot115, 116: Shot116, 117: Shot117, 118: Shot118, 119: Shot119, 120: Shot120, 121: Shot121,
  122: Shot122, 123: Shot123, 124: Shot124, 125: Shot125, 126: Shot126, 127: Shot127, 128: Shot128, 129: Shot129, 130: Shot130, 131: Shot131,
};
