import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { shotByNumber } from "../data";
import { COMMENT_END_FROM } from "../remind";
import { colors } from "../theme";
import { Constellation, DAY, Earth, SpaceCanvas, spinFor, Stars } from "../three/Orbit";
import type { V3 } from "../three/Orbit";
import { camAt, Port, PORT_CAMS } from "../three/Port";
import { at, beatAt, ramp, shotLen } from "./common";
import {
  Airliner,
  Beacon,
  C,
  CalStrip,
  CellTower,
  CheckBox,
  CommentCard,
  DayBar,
  DishSite,
  Dusk,
  EarthDisk,
  Flow,
  GeoMap,
  HBar,
  INK,
  LikeSubscribe,
  Mast,
  mono,
  Navy,
  OK,
  OUT,
  Pager,
  Phone,
  Pin,
  PlaneIcon,
  proj,
  Rack,
  REAL,
  RealBg,
  RealFrame,
  RealTag,
  Receiver,
  RED,
  Sat2D,
  SCN,
  serif,
  SIG,
  SigArcs,
  Sticker,
  Svg,
  TractorIcon,
  USMap,
  usXY,
  WARN,
} from "./kit";
import type { MapView } from "./kit";

/*
 * Part G: shots 161–189. Fixes 2 to 5 of "Five fixes" (161–174; neutral shots on navy, REAL tags where the
 * storyboard says REAL), "The same week, with the fixes" (175–184: the day counter carries the REPLAY tag) and
 * "Thanks for watching" (185–189: the calm constellation, the threads, like and subscribe, the comment card and
 * 20 s of quiet end-screen space). No people, no logos, no brand names.
 */

const MONO = "IBM Plex Mono";
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
/** 0 → 1 → 0 around frame c (half-width w). */
const bump = (f: number, c: number, w: number) => clamp01(1 - Math.abs(f - c) / w);
const bez = (p0: number, p1: number, p2: number, p3: number, t: number) => (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3;

/**
 * A shot's label: a dark tag with gold type, top right (or centered on `x` with `center`). `more` is a second half
 * that unrolls at frame `b` (for labels whose end is spoken later); `sub` is a small line under it.
 */
const Lab: React.FC<{ a?: number; text: string; more?: string; b?: number; y?: number; size?: number; color?: string; center?: boolean; x?: number; sub?: string; subA?: number }> = ({ a = 4, text, more, b = 0, y = 60, size = 38, color = colors.gold, center, x = 960, sub, subA }) => {
  const f = useCurrentFrame();
  const p = ramp(f, a, a + 10);
  if (p < 0.002) return null;
  const mp = more ? ramp(f, b, b + 12) : 0;
  const pos: React.CSSProperties = center ? { left: x, translate: `-50% ${(1 - p) * -16}px` } : { right: 70, translate: `${(1 - p) * 30}px 0` };
  return (
    <div style={{ position: "absolute", top: y, opacity: p, textAlign: center ? "center" : "right", ...pos }}>
      <div style={{ ...mono, display: "inline-flex", fontSize: size, letterSpacing: 3, color, background: "rgba(3,8,20,0.9)", border: `3px solid ${color}`, padding: "8px 22px", boxShadow: "8px 10px 0 rgba(0,0,0,0.45)", whiteSpace: "nowrap" }}>
        <span>{text}</span>
        {more ? <span style={{ display: "block", overflow: "hidden", whiteSpace: "pre", maxWidth: mp * (more.length * (size * 0.6 + 3) + 4), opacity: Math.min(1, mp * 2.5) }}>{more}</span> : null}
      </div>
      {sub ? <div style={{ ...mono, fontSize: 28, letterSpacing: 3, color: INK, marginTop: 12, whiteSpace: "nowrap", textShadow: "0 2px 6px #000", opacity: ramp(f, subA ?? a, (subA ?? a) + 10) }}>{sub}</div> : null}
    </div>
  );
};

// =====================================================================
// The checklist card: THE FIXES
// =====================================================================

const FIX_ROWS = ["CHECK THE UPLOAD", "DON'T TRUST ONE VOICE", "BUY THE CLOCK", "A BACKUP THAT ISN'T A SATELLITE", "KEEP THE OLD STUFF"];
const CARD_W = 860;
const CARD_H = 580;

/**
 * SVG: the five-row checklist. Rows before `done` are ticked; row `done` is the one being ticked now (`tick` 0..1)
 * and named (`hi` 0..1 lights it); later rows are dim. `glow(i)` flashes a row.
 */
const FixCard: React.FC<{ done: number; tick?: number; hi?: number; x?: number; y?: number; p?: number; glow?: (i: number) => number }> = ({ done, tick = 0, hi = 0, x = 70, y = 190, p = 1, glow }) => (
  <g opacity={p} transform={`translate(${x} ${y + (1 - p) * 20})`} fontFamily={MONO} fontWeight={600}>
    <rect x={12} y={14} width={CARD_W} height={CARD_H} fill="rgba(0,0,0,0.45)" />
    <rect width={CARD_W} height={CARD_H} fill="#0b1329" stroke={colors.gold} strokeWidth={4} />
    <text x={40} y={68} fontSize={44} letterSpacing={8} fill={colors.gold}>
      THE FIXES
    </text>
    <line x1={40} x2={CARD_W - 40} y1={94} y2={94} stroke={colors.gold} strokeWidth={3} />
    {FIX_ROWS.map((t, i) => {
      const m = i < done ? 1 : i === done ? tick : 0;
      const cur = Math.max(i === done ? hi : 0, glow ? glow(i) : 0);
      const ry = 152 + i * 92;
      return (
        <g key={i} opacity={i <= done ? 1 : 0.45}>
          {cur > 0.01 ? <rect x={20} y={ry - 40} width={CARD_W - 40} height={80} fill={colors.gold} fillOpacity={0.2 * cur} stroke={colors.gold} strokeOpacity={cur} strokeWidth={3} /> : null}
          <CheckBox x={66} y={ry} kind="check" mark={m} s={0.9} />
          <text x={114} y={ry + 13} fontSize={38} fill={colors.gold}>
            {i + 1}
          </text>
          <text x={156} y={ry + 11} fontSize={32} letterSpacing={2} fill={cur > 0.5 ? "#ffffff" : INK}>
            {t}
          </text>
        </g>
      );
    })}
  </g>
);

// =====================================================================
// Fix 2: don't trust one voice
// =====================================================================

/** The four systems as drawn on pins and lines. GPS is blue (the video's signal color). */
const SYS: { name: string; c: string }[] = [
  { name: "GPS", c: SIG },
  { name: "GLONASS", c: REAL },
  { name: "GALILEO", c: "#f4efe2" },
  { name: "BEIDOU", c: "#c9a0ff" },
];

/** 161: row 2 ticks; a receiver hearing four systems. */
const Shot161: React.FC = () => {
  const f = useCurrentFrame();
  const name = at(161, "S242:Don't");
  const RX = 1420;
  const RY = 690;
  return (
    <Navy>
      <Svg>
        <FixCard done={1} tick={ramp(f, 2, 14)} hi={ramp(f, name - 4, name + 8)} p={ramp(f, -8, 2)} />
        {SYS.map((s, i) => {
          const sx = 1090 + i * 220;
          const ex = RX - 120 + i * 50;
          const p = ramp(f, 4 + i * 4, 14 + i * 4);
          const dr = ramp(f, 14 + i * 5, 32 + i * 5);
          return (
            <g key={i} opacity={p}>
              <text x={sx} y={232} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={28} letterSpacing={3} fill={s.c}>
                {s.name}
              </text>
              <Sat2D x={sx} y={290} s={0.5} />
              <path d={`M ${sx} 326 C ${sx} 460 ${ex} 450 ${ex} 584`} fill="none" stroke={s.c} strokeWidth={5} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - dr} opacity={0.75} />
              {dr > 0.99
                ? [0, 1].map((k) => {
                    const u = (((f * 0.024 + i * 0.27 + k / 2) % 1) + 1) % 1;
                    return <circle key={k} cx={bez(sx, sx, ex, ex, u)} cy={bez(326, 460, 450, 584, u)} r={9} fill={s.c} />;
                  })
                : null}
            </g>
          );
        })}
        <Receiver x={RX} y={RY} s={1.5} mode="ok" p={ramp(f, 0, 10)} />
      </Svg>
    </Navy>
  );
};

/**
 * SVG: the four-pin diagram. A map panel with three pins that agree and one (GPS) far away. `pin(i)` drops pin i;
 * `agree` rings the three; `cross` strikes the outlier out; `note` is a word under the struck pin.
 */
const FourPins: React.FC<{ id: string; x: number; y: number; w: number; h: number; pin: (i: number) => number; agree: number; cross: number; f: number; note?: string; doubt?: number }> = ({ id, x, y, w, h, pin, agree, cross, f, note, doubt = 1 }) => {
  const cx = x + w * 0.42;
  const cy = y + h * 0.62;
  const ox = x + w * 0.8 + Math.sin(f / 11) * 12 * (1 - cross);
  const oy = y + h * 0.36 + Math.cos(f / 14) * 9 * (1 - cross);
  const off = [
    [-40, 10],
    [34, -18],
    [4, 44],
  ];
  return (
    <g fontFamily={MONO} fontWeight={600}>
      <clipPath id={id}>
        <rect x={x} y={y} width={w} height={h} rx={14} />
      </clipPath>
      <rect x={x} y={y} width={w} height={h} rx={14} fill="#0c1530" stroke={INK} strokeWidth={5} />
      <g clipPath={`url(#${id})`} stroke="rgba(233,241,251,0.1)" strokeWidth={20} fill="none">
        {Array.from({ length: 8 }, (_, i) => (
          <line key={i} x1={x + 90 + i * 200} x2={x + 90 + i * 200} y1={y} y2={y + h} />
        ))}
        {Array.from({ length: 5 }, (_, i) => (
          <line key={i} x1={x} x2={x + w} y1={y + 110 + i * 160} y2={y + 110 + i * 160} />
        ))}
        <path d={`M ${x} ${y + h * 0.9} L ${x + w} ${y + h * 0.2}`} strokeWidth={28} />
      </g>
      <text x={x + 28} y={y + 46} fontSize={26} letterSpacing={3} fill={INK} opacity={0.8}>
        WHERE EACH SYSTEM SAYS YOU ARE
      </text>
      <line x1={cx + 120} y1={cy - 50} x2={ox - 34} y2={oy - 30} stroke={WARN} strokeWidth={4} strokeDasharray="12 10" opacity={pin(0) * doubt * 0.85 * (1 - 0.6 * cross)} />
      {agree > 0.01 ? (
        <g opacity={agree}>
          <circle cx={cx} cy={cy - 30} r={112 + 14 * (1 - agree)} fill="rgba(60,207,110,0.12)" stroke={OK} strokeWidth={5} />
          <text x={cx} y={cy + 132} textAnchor="middle" fontSize={34} letterSpacing={4} fill={OK}>
            3 AGREE
          </text>
        </g>
      ) : null}
      {[1, 2, 3].map((i) => (
        <g key={i}>
          <g transform={`translate(${cx + off[i - 1][0]} ${cy + off[i - 1][1]}) scale(1.5)`}>
            <Pin x={0} y={0} color={SYS[i].c} p={pin(i)} />
          </g>
          <g opacity={pin(i)}>
            <rect x={cx - 164} y={cy - 104 + (i - 1) * 44} width={18} height={18} fill={SYS[i].c} />
            <text x={cx - 178} y={cy - 86 + (i - 1) * 44} textAnchor="end" fontSize={28} letterSpacing={3} fill={INK}>
              {SYS[i].name}
            </text>
          </g>
        </g>
      ))}
      <g transform={`translate(${ox} ${oy}) scale(1.5)`}>
        <Pin x={0} y={0} color={cross > 0.5 ? WARN : SYS[0].c} p={pin(0)} text="GPS" size={24} dx={30} />
      </g>
      {cross > 0.01 ? (
        <g stroke={RED} strokeWidth={11} strokeLinecap="round" fill="none">
          <path d={`M ${ox - 46} ${oy - 96} L ${ox + 46} ${oy - 4}`} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - Math.min(1, cross * 2)} />
          <path d={`M ${ox + 46} ${oy - 96} L ${ox - 46} ${oy - 4}`} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - Math.max(0, cross * 2 - 1)} />
        </g>
      ) : null}
      {note ? (
        <text x={ox} y={oy + 62} textAnchor="middle" fontSize={30} letterSpacing={4} fill="#ff8a7a" opacity={ramp(cross, 0.6, 1)}>
          {note}
        </text>
      ) : null}
    </g>
  );
};

/** 162: four position pins: three agree, one sits far away and is crossed out. */
const Shot162: React.FC = () => {
  const f = useCurrentFrame();
  const four = at(162, "S243:four");
  const notice = at(162, "S243:notice");
  const ly = at(162, "S243:lying");
  return (
    <Navy>
      <Svg opacity={ramp(f, 0, 8)}>
        <text x={270} y={380} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={28} letterSpacing={4} fill={INK}>
          RECEIVER
        </text>
        <Receiver x={270} y={540} s={1.3} mode="ok" />
        <path d="M 414 540 H 520" stroke={INK} strokeWidth={5} strokeDasharray="10 10" strokeDashoffset={-f * 0.8} />
        <FourPins id="g162" x={520} y={210} w={1300} h={640} f={f} pin={(i) => ramp(f, four + i * 5, four + 8 + i * 5)} agree={ramp(f, notice - 2, notice + 10)} cross={ramp(f, ly - 2, ly + 10)} doubt={ramp(f, notice + 6, notice + 16)} />
      </Svg>
      <Lab text="FOUR SYSTEMS" a={four - 6} more=": THE LIAR STANDS OUT" b={ly - 8} />
    </Navy>
  );
};

const SYS5 = ["GPS", "GLONASS", "GALILEO", "BEIDOU", "QZSS"];

/** 163: the phone listens to five systems; a lot of critical equipment listens to one. */
const Shot163: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(163, 0);
  const phone = at(163, "S244:phone");
  const five = at(163, "S244:five");
  const crit = at(163, "S245:critical");
  const lis = at(163, "S245:listens");
  const one = at(163, "S245:one");
  const lit = (i: number) => ramp(f, five - 24 + i * 5, five - 18 + i * 5);
  const eq = ramp(f, b, b + 10);
  const rows = (x: number, on: (i: number) => number, show: number, hot = 0) => (
    <g opacity={show} fontFamily={MONO} fontWeight={600} fontSize={32} letterSpacing={3}>
      {SYS5.map((s, i) => {
        const o = on(i);
        const yy = 372 + i * 84;
        return (
          <g key={s}>
            <rect x={x} y={yy - 22} width={84} height={44} rx={5} fill={OK} opacity={o} />
            <rect x={x} y={yy - 22} width={84} height={44} rx={5} fill="none" stroke={o > 0.5 ? OK : "#4a5570"} strokeWidth={4} strokeDasharray={o > 0.5 ? undefined : "9 8"} />
            {i === 0 && hot > 0.01 ? <rect x={x - 10} y={yy - 32} width={104} height={64} rx={8} fill="none" stroke={OK} strokeWidth={4} opacity={hot} /> : null}
            <text x={x + 108} y={yy + 11} fill={INK} opacity={0.35 + 0.65 * o}>
              {s}
            </text>
          </g>
        );
      })}
    </g>
  );
  return (
    <Navy>
      <Svg>
        <Phone x={380} y={580} s={0.82} id="g163" bars={SYS5.map((_, i) => lit(i))} halo={32 + 5 * Math.sin(f / 9)} p={ramp(f, 0, 8)} />
        {rows(600, lit, ramp(f, 2, 12))}
        <line x1={960} x2={960} y1={250} y2={830} stroke="rgba(233,241,251,0.25)" strokeWidth={4} strokeDasharray="6 14" opacity={eq} />
        <Rack x={1190} y={830} s={0.95} state="ok" p={eq} />
        {rows(1400, (i) => (i === 0 ? ramp(f, lis - 2, lis + 8) : 0), ramp(f, b + 6, b + 16), bump(f, one + 8, 12))}
      </Svg>
      <Lab center x={540} y={130} size={36} text="YOUR PHONE" a={phone - 4} more=": FIVE" b={five - 4} />
      <Lab center x={1400} y={130} size={36} text="CRITICAL EQUIPMENT" a={crit - 6} more=": OFTEN ONE" b={one - 6} />
    </Navy>
  );
};

// =====================================================================
// Fix 3: buy the clock
// =====================================================================

/** 164: row 3 ticks; the tower's cheap clock is swapped for a better one. */
const Shot164: React.FC = () => {
  const f = useCurrentFrame();
  const buy = at(164, "S247:Buy");
  const TX = 1250;
  const TY = 850;
  const TS = 1.05;
  const cx = TX + 119 * TS;
  const cy = TY - 76 * TS;
  const fly = ramp(f, buy - 10, buy + 6);
  const good = f >= buy + 6;
  const fl = ramp(f, buy + 6, buy + 22);
  return (
    <Navy>
      <Svg>
        <FixCard done={2} tick={ramp(f, 2, 14)} hi={ramp(f, buy - 4, buy + 8)} />
        <line x1={1000} x2={1860} y1={TY} y2={TY} stroke={INK} strokeWidth={5} opacity={0.5} />
        <CellTower x={TX} y={TY} s={TS} t={Math.floor(f / 6)} good={good} waves={1} />
        {/* the old clock leaves, the better module flies in */}
        {fly > 0.01 && !good ? (
          <>
            <circle cx={lerp(1740, cx, fly)} cy={lerp(430, cy, fly)} r={50 * TS} fill="#0b1226" stroke={colors.gold} strokeWidth={9} opacity={Math.min(1, fly * 3)} />
            <path d={`M ${lerp(1740, cx, fly)} ${lerp(430, cy, fly)} l 0 -34`} stroke={colors.gold} strokeWidth={5} strokeLinecap="round" opacity={Math.min(1, fly * 3)} />
          </>
        ) : null}
        {fl > 0.01 && fl < 1 ? <circle cx={cx} cy={cy} r={56 + 70 * fl} fill="none" stroke={colors.gold} strokeWidth={7} opacity={1 - fl} /> : null}
        <text x={cx + 110} y={cy + 10} fontFamily={MONO} fontWeight={600} fontSize={30} letterSpacing={3} fill={good ? colors.gold : INK} opacity={good ? ramp(f, buy + 6, buy + 14) : 1 - ramp(f, buy - 3, buy + 3)}>
          {good ? "BETTER CLOCK" : "CHEAP CLOCK"}
        </text>
      </Svg>
    </Navy>
  );
};

/** 165: 1 DAY becomes 1 MONTH. */
const Shot165: React.FC = () => {
  const f = useCurrentFrame();
  const turns = at(165, "S248:turns");
  const d1 = at(165, "S248:one-day");
  const into = at(165, "S248:into");
  const m1 = at(165, "S248:one-month");
  const lost = ramp(f, turns - 6, turns + 4);
  const BX = 760;
  const BW = 800;
  const grow = ramp(f, m1 - 2, m1 + 26);
  return (
    <Navy>
      <Svg>
        <line x1={90} x2={620} y1={840} y2={840} stroke={INK} strokeWidth={5} opacity={0.5} />
        <CellTower x={300} y={840} s={0.92} t={Math.floor(f / 6)} good gps={1 - lost} waves={1} />
        <text x={470} y={640} fontFamily={MONO} fontWeight={600} fontSize={28} letterSpacing={3} fill="#9aa3b8" opacity={lost}>
          NO GPS
        </text>
        <text x={BX} y={300} fontFamily={MONO} fontWeight={600} fontSize={30} letterSpacing={3} fill={INK} opacity={ramp(f, 6, 18)}>
          HOW LONG THE TOWER'S CLOCK HOLDS
        </text>
        <HBar x={BX} y={410} w={BW} frac={(1 / 30) * ramp(f, d1 - 4, d1 + 8)} label="CHEAP CLOCK" value="1 DAY" color={WARN} p={ramp(f, 12, 24)} valueP={ramp(f, d1, d1 + 8)} h={70} size={34} />
        <HBar x={BX} y={610} w={BW} frac={grow} label="BETTER CLOCK" value={grow > 0.97 ? "1 MONTH" : `${Math.max(1, Math.round(grow * 30))} DAYS`} color={colors.gold} p={ramp(f, 18, 30)} valueP={ramp(f, m1 - 2, m1 + 6)} h={70} size={34} />
        <g opacity={ramp(f, 18, 30)} stroke={INK} strokeWidth={3}>
          {Array.from({ length: 31 }, (_, i) => (
            <line key={i} x1={BX + (BW * i) / 30} x2={BX + (BW * i) / 30} y1={690} y2={i % 5 === 0 ? 712 : 702} opacity={0.6} />
          ))}
        </g>
        <text x={BX} y={748} fontFamily={MONO} fontWeight={600} fontSize={26} letterSpacing={3} fill={INK} opacity={0.7 * ramp(f, 18, 30)}>
          DAYS WITHOUT GPS
        </text>
      </Svg>
      <Lab center y={90} size={34} text="A ONE-DAY PROBLEM" a={d1 - 4} more=" BECOMES A ONE-MONTH PROBLEM" b={into - 2} />
    </Navy>
  );
};

// =====================================================================
// Fix 4: a backup that isn't a satellite
// =====================================================================

/** 166: row 4 ticks; a tall radio mast on the ground with long waves. */
const Shot166: React.FC = () => {
  const f = useCurrentFrame();
  const build = at(166, "S250:Build");
  const isnt = at(166, "S250:isn't");
  const wv = ramp(f, build - 8, build + 6);
  return (
    <Navy>
      <Svg>
        <clipPath id="g166">
          <rect x={965} y={0} width={955} height={880} />
        </clipPath>
        <g clipPath="url(#g166)">
          <line x1={965} x2={1920} y1={760} y2={760} stroke={INK} strokeWidth={5} opacity={0.5} />
          <Mast x={1400} y={760} s={1} waves={wv} t={f / 9} p={ramp(f, 0, 10)} />
          {[1110, 1720].map((x, i) => (
            <Receiver key={x} x={x} y={722} s={0.42} mode="ok" label={false} p={ramp(f, build + 14 + i * 8, build + 24 + i * 8)} />
          ))}
        </g>
        <g opacity={ramp(f, isnt - 16, isnt - 6)}>
          <Sat2D x={1730} y={270} s={0.55} state={2} flag={0} />
          <g stroke={RED} strokeWidth={10} strokeLinecap="round">
            <path d="M 1680 220 L 1780 320" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, isnt, isnt + 6)} />
            <path d="M 1780 220 L 1680 320" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, isnt + 5, isnt + 11)} />
          </g>
        </g>
        <FixCard done={3} tick={ramp(f, 2, 14)} hi={ramp(f, build - 4, build + 8)} />
      </Svg>
    </Navy>
  );
};

/** Loran-C stations in the lower 48 (approximate positions), west to east. */
const LORAN: [number, number][] = [
  [-122.5, 38.8],
  [-119.7, 47.1],
  [-118.8, 39.6],
  [-114.8, 35.3],
  [-110.0, 48.7],
  [-106.9, 32.1],
  [-105.6, 44.0],
  [-102.5, 36.5],
  [-97.8, 26.5],
  [-94.6, 48.6],
  [-90.8, 30.7],
  [-87.5, 39.9],
  [-85.2, 31.0],
  [-80.1, 27.0],
  [-77.9, 34.1],
  [-76.8, 42.7],
  [-70.0, 41.3],
  [-68.0, 46.8],
];

/** The US map with the chain of masts. `show(i)` brings mast i in; `on(i)` 1 = transmitting, 0 = dark. */
const LoranMap: React.FC<{ f: number; show: (i: number) => number; on: (i: number) => number }> = ({ f, show, on }) => (
  <USMap bg="transparent" land="#44564c" neighbors={false} s={0.86} dy={58}>
    {LORAN.map(([lo, la], i) => {
      const [x, y] = usXY(lo, la);
      const s = show(i);
      const o = on(i);
      const ink = o > 0.5 ? INK : "#7b8294";
      return (
        <g key={i} opacity={s} transform={`translate(${x} ${y - (1 - s) * 24})`}>
          {o > 0.02
            ? [0, 1].map((k) => {
                const u = (((f * 0.02 + k / 2 + i * 0.13) % 1) + 1) % 1;
                return <ellipse key={k} cx={0} cy={-2} rx={16 + u * 62} ry={6 + u * 20} fill="none" stroke={REAL} strokeWidth={3.5} opacity={(1 - u) * 0.9 * o} />;
              })
            : null}
          <path d="M 0 -62 L -22 0 M 0 -62 L 22 0" stroke={ink} strokeWidth={2.5} fill="none" />
          <path d="M 0 0 V -68" stroke={OUT} strokeWidth={10} strokeLinecap="round" />
          <path d="M 0 0 V -68" stroke={ink} strokeWidth={5} strokeLinecap="round" />
          <circle cx={0} cy={-74} r={7} fill={o > 0.5 ? RED : "#39415a"} stroke={OUT} strokeWidth={2} />
        </g>
      );
    })}
  </USMap>
);

const ApproxNote: React.FC = () => <div style={{ position: "absolute", left: 110, top: 822, ...mono, fontSize: 26, letterSpacing: 3, color: INK, opacity: 0.55 }}>STATION POSITIONS APPROXIMATE</div>;

/** 167: America had one: Loran, a chain of radio towers on the ground. */
const Shot167: React.FC = () => {
  const f = useCurrentFrame();
  const lor = at(167, "S252:Loran");
  const chain = at(167, "S252:chain");
  return (
    <RealBg>
      <LoranMap f={f} show={(i) => ramp(f, 4 + i * 2.2, 13 + i * 2.2)} on={() => 1} />
      <ApproxNote />
      <RealFrame />
      <RealTag year="U.S." text="AMERICA HAD ONE" />
      <Lab text="LORAN" size={60} a={lor - 3} sub="A CHAIN OF RADIO TOWERS ON THE GROUND" subA={chain - 4} />
    </RealBg>
  );
};

/** 168: the masts switch off one by one. */
const Shot168: React.FC = () => {
  const f = useCurrentFrame();
  const sw = at(168, "S253:switched");
  const feb = at(168, "S253:February");
  const p = ramp(f, feb - 3, feb + 8);
  return (
    <RealBg>
      <LoranMap f={f + shotLen(167)} show={() => 1} on={(i) => 1 - ramp(f, sw + i * 3.4, sw + i * 3.4 + 5)} />
      <ApproxNote />
      <RealFrame p={1} />
      <RealTag year="2010" text="THE COAST GUARD SWITCHES IT OFF" a={0} />
      <Lab text="LORAN" size={60} a={-20} sub="A CHAIN OF RADIO TOWERS ON THE GROUND" />
      <div style={{ position: "absolute", left: 960, top: 470, translate: "-50% -50%", rotate: "-3deg", scale: String(1.3 - 0.3 * p), opacity: p, ...mono, fontSize: 60, letterSpacing: 5, color: "#fff", background: RED, border: `4px solid ${OUT}`, boxShadow: "10px 12px 0 rgba(0,0,0,0.45)", padding: "8px 34px", whiteSpace: "nowrap" }}>OFF · FEBRUARY 8, 2010</div>
    </RealBg>
  );
};

const bar = (i: number, p = 1) => <div key={i} style={{ height: 14, margin: "18px 0", background: "rgba(26,26,26,0.2)", width: `${(74 + ((i * 37) % 24)) * p}%` }} />;
const HI = "linear-gradient(rgba(242,194,48,0.8), rgba(242,194,48,0.8))";
const LAW_NAME = "NATIONAL TIMING RESILIENCE AND SECURITY ACT OF 2018";

/** 169: the 2018 law and its two-year deadline. */
const Shot169: React.FC = () => {
  const f = useCurrentFrame();
  const law = at(169, "S254:law");
  const gb = at(169, "S254:ground-based");
  const within = at(169, "S254:within");
  const p = ramp(f, 0, 12);
  const wipe = ramp(f, 8, 40);
  const hi = ramp(f, within - 2, within + 22);
  const dl = ramp(f, within - 2, within + 26);
  const X0 = 200;
  const X1 = 1240;
  return (
    <RealBg>
      <div style={{ position: "absolute", left: 150, top: 168, width: 1140, opacity: p, translate: `0 ${(1 - p) * 30}px`, rotate: "-0.6deg", background: colors.parchment, color: colors.ink, padding: "26px 50px 22px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84", boxSizing: "border-box" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
          <div style={{ ...serif, fontSize: 50 }}>49 U.S.C. § 312</div>
          <div style={{ ...mono, fontSize: 26, letterSpacing: 4, color: "#5a4a30", opacity: ramp(f, law - 4, law + 6) }}>LAW · 2018</div>
        </div>
        <div style={{ ...mono, fontSize: 26, letterSpacing: 2, color: "#5a4a30", borderBottom: "3px solid #1a1a1a", paddingBottom: 10 }}>{LAW_NAME}</div>
        <div style={{ display: "flex", alignItems: "center", gap: 16, marginTop: 14 }}>
          <span style={{ ...mono, fontSize: 28 }}>(a)</span>
          <span style={{ ...serif, fontStyle: "italic", fontSize: 36, whiteSpace: "nowrap" }}>Subject to the availability of appropriations,</span>
          <div style={{ flex: 1, height: 14, background: "rgba(26,26,26,0.2)", transformOrigin: "left", transform: `scaleX(${wipe})` }} />
        </div>
        {[0, 1].map((i) => bar(i, wipe))}
        <div style={{ ...serif, fontStyle: "italic", fontSize: 38, lineHeight: 1.22, margin: "6px 0" }}>
          <span style={{ backgroundImage: HI, backgroundRepeat: "no-repeat", backgroundSize: `${hi * 100}% 100%`, boxDecorationBreak: "clone", WebkitBoxDecorationBreak: "clone", padding: "2px 6px" }}>“shall be in operation by not later than 2 years after the date of enactment”</span>
        </div>
        {[3, 4].map((i) => bar(i, wipe))}
      </div>
      <Svg>
        {/* what it orders: a mast that does not exist yet */}
        <g opacity={ramp(f, gb - 6, gb + 6)}>
          <Mast x={1590} y={640} s={0.7} on={0} p={0.55} />
          <rect x={1400} y={250} width={380} height={400} fill="none" stroke={REAL} strokeWidth={4} strokeDasharray="14 12" strokeDashoffset={-f * 0.5} rx={10} />
          <g fontFamily={MONO} fontWeight={600} fontSize={28} letterSpacing={3} fill={REAL} textAnchor="middle">
            <text x={1590} y={700}>ORDERED: A NEW</text>
            <text x={1590} y={738}>GROUND-BASED BACKUP</text>
          </g>
        </g>
        {/* the deadline bar */}
        <g opacity={ramp(f, law + 4, law + 16)} fontFamily={MONO} fontWeight={600} letterSpacing={3}>
          <rect x={X0} y={770} width={X1 - X0} height={36} fill="#0f1830" stroke={INK} strokeWidth={4} />
          <rect x={X0} y={770} width={(X1 - X0) * dl} height={36} fill={REAL} />
          <text x={X0} y={850} fontSize={30} fill={INK}>
            2018
          </text>
          <text x={X1} y={850} fontSize={30} fill={REAL} textAnchor="end">
            DEADLINE: 2020
          </text>
          <text x={(X0 + X1) / 2} y={850} fontSize={30} fill={INK} textAnchor="middle">
            WITHIN 2 YEARS
          </text>
          <path d={`M ${X1} 756 V 820`} stroke={REAL} strokeWidth={7} />
        </g>
      </Svg>
      <RealFrame />
      <RealTag year="2018" text="LAW: A GROUND-BASED BACKUP WITHIN 2 YEARS" />
    </RealBg>
  );
};

const SIX = ["Subject", "to", "the", "availability", "of", "appropriations"];

/** 170: close on the page's first line; the six words light one by one. */
const Shot170: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(170);
  const six = at(170, "S255:six");
  const cues = SIX.map((w) => at(170, `S256:${w}`));
  const zoom = 0.92 + 0.08 * ramp(f, 0, 44) + 0.02 * ramp(f, 44, L);
  const word = (i: number) => {
    const h = ramp(f, cues[i] - 2, cues[i] + 7);
    return (
      <span key={i} style={{ backgroundImage: HI, backgroundRepeat: "no-repeat", backgroundSize: `${h * 100}% 100%`, padding: "0 12px", marginRight: 6, opacity: 0.5 + 0.5 * h }}>
        {SIX[i]}
      </span>
    );
  };
  return (
    <Navy>
      <AbsoluteFill style={{ transform: `scale(${zoom})`, transformOrigin: "50% 45%" }}>
        <div style={{ position: "absolute", left: 130, top: 210, width: 1660, opacity: ramp(f, 0, 8), rotate: "-0.6deg", background: colors.parchment, color: colors.ink, padding: "30px 60px 34px", boxShadow: "18px 20px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84", boxSizing: "border-box" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", borderBottom: "3px solid #1a1a1a", paddingBottom: 12 }}>
            <div style={{ ...serif, fontSize: 46 }}>49 U.S.C. § 312 (a)</div>
            <div style={{ display: "flex", gap: 12, opacity: ramp(f, six - 3, six + 7) }}>
              {SIX.map((_, i) => (
                <div key={i} style={{ width: 44, height: 44, border: "4px solid #1a1a1a", boxSizing: "border-box", background: f >= cues[i] ? "#1a1a1a" : "transparent", color: colors.parchment, ...mono, fontSize: 28, textAlign: "center", lineHeight: "36px" }}>{i + 1}</div>
              ))}
            </div>
          </div>
          <div style={{ ...serif, fontStyle: "italic", fontSize: 112, lineHeight: 1.3, marginTop: 20, whiteSpace: "nowrap" }}>
            <div>{[0, 1, 2, 3].map(word)}</div>
            <div style={{ display: "flex", alignItems: "center" }}>
              {[4, 5].map(word)}
              <div style={{ flex: 1, height: 22, marginLeft: 26, background: "rgba(26,26,26,0.2)" }} />
            </div>
          </div>
          {[0, 1].map((i) => (
            <div key={i} style={{ height: 22, margin: "26px 0 0", background: "rgba(26,26,26,0.2)", width: `${92 - i * 22}%` }} />
          ))}
        </div>
        <div style={{ position: "absolute", left: 0, width: 1920, top: 800, textAlign: "center", ...mono, fontSize: 30, letterSpacing: 3, color: INK, opacity: 0.9 * ramp(f, 10, 22) }}>49 U.S.C. § 312 · {LAW_NAME}</div>
      </AbsoluteFill>
    </Navy>
  );
};

/** 171: the deadline bar runs on to 2026; the site is an empty field with survey stakes. */
const Shot171: React.FC = () => {
  const f = useCurrentFrame();
  const built = at(171, "S257:built");
  const X0 = 300;
  const X1 = 1620;
  const yx = (y: number) => X0 + ((y - 2018) / 8) * (X1 - X0);
  const run = ramp(f, 0, 24, 0, 1, Easing.out(Easing.cubic));
  const G = 770;
  return (
    <Navy>
      <Svg>
        <g fontFamily={MONO} fontWeight={600} letterSpacing={3}>
          <rect x={X0} y={250} width={X1 - X0} height={40} fill="#0f1830" stroke={INK} strokeWidth={4} />
          <rect x={X0} y={250} width={yx(2020) - X0} height={40} fill={REAL} />
          <rect x={yx(2020)} y={250} width={(X1 - yx(2020)) * run} height={40} fill={RED} />
          {[2018, 2020, 2022, 2024, 2026].map((y) => (
            <g key={y}>
              <line x1={yx(y)} x2={yx(y)} y1={290} y2={306} stroke={INK} strokeWidth={4} />
              <text x={yx(y)} y={342} textAnchor="middle" fontSize={30} fill={y === 2020 ? REAL : INK}>
                {y}
              </text>
            </g>
          ))}
          <path d={`M ${yx(2020)} 190 V 296`} stroke={REAL} strokeWidth={7} />
          <text x={yx(2020) + 16} y={222} fontSize={30} fill={REAL}>
            DEADLINE
          </text>
        </g>
        {/* the empty field */}
        <rect x={0} y={G} width={1920} height={1080 - G} fill="#1b2a2a" />
        <line x1={0} x2={1920} y1={G} y2={G} stroke="#5f7a66" strokeWidth={5} />
        {Array.from({ length: 34 }, (_, i) => (
          <path key={i} d={`M ${30 + i * 57} ${G} l -6 -${12 + ((i * 7) % 9)} M ${30 + i * 57} ${G} l 7 -${10 + ((i * 5) % 8)}`} stroke="#5f7a66" strokeWidth={3} fill="none" />
        ))}
        <Mast x={960} y={G} s={0.6} on={0} p={0.3} />
        {[640, 850, 1070, 1280].map((x, i) => (
          <g key={x}>
            <rect x={x - 6} y={G - 78} width={12} height={84} fill="#c9a36a" stroke={OUT} strokeWidth={3} />
            <path d={`M ${x + 6} ${G - 72} q 22 ${6 * Math.sin(f / 5 + i)} 44 ${4 + 8 * Math.sin(f / 4 + i * 2)} l -4 16 q -20 ${-6 * Math.sin(f / 5 + i)} -40 -6 Z`} fill="#f2812e" stroke={OUT} strokeWidth={3} strokeLinejoin="round" />
          </g>
        ))}
        <path d="M 640 782 L 850 782 M 1070 782 L 1280 782" stroke="#c9a36a" strokeWidth={3} strokeDasharray="10 10" />
      </Svg>
      <Sticker x={960} y={540} text="NOT BUILT" p={ramp(f, built - 4, built + 5)} size={96} rot={-5} color="#f2a531" />
    </Navy>
  );
};

const UKV: MapView = { lon: -7.4, lat: 54.75, scale: 64 };

/** 172: Britain, November 2025: £71 million for its own. */
const Shot172: React.FC = () => {
  const f = useCurrentFrame();
  const put = at(172, "S258:put");
  const n71 = at(172, "S258:seventy-one");
  const own = at(172, "S258:own");
  const view: MapView = { ...UKV, lon: UKV.lon + f * 0.0012 };
  const wv = ramp(f, n71 + 10, n71 + 24);
  const amount = Math.round(71 * ramp(f, n71 - 2, n71 + 20, 0, 1, Easing.out(Easing.cubic)));
  const pp = ramp(f, put - 8, put + 2);
  return (
    <RealBg>
      <GeoMap view={view} land="#3a4a44" sea="#14223c" fills={{ "United Kingdom": "#66795a" }}>
        {(v) => {
          const [mx, my] = proj(v, -2.1, 53.3);
          return <Mast x={mx} y={my} s={0.44} waves={wv} t={f / 9} p={ramp(f, 6, 16)} />;
        }}
      </GeoMap>
      <div style={{ position: "absolute", left: 96, top: 300, width: 830, opacity: pp, translate: `${(1 - pp) * -30}px 0`, background: "rgba(3,8,20,0.86)", border: `3px solid ${REAL}`, boxShadow: "10px 12px 0 rgba(0,0,0,0.45)", padding: "26px 40px 30px", boxSizing: "border-box" }}>
        <div style={{ ...mono, fontSize: 32, letterSpacing: 4, color: INK }}>BRITAIN PUT IN</div>
        <div style={{ ...serif, fontSize: 114, lineHeight: 1.15, color: REAL, whiteSpace: "nowrap", opacity: ramp(f, n71 - 3, n71 + 5) }}>£{amount} MILLION</div>
        <div style={{ ...mono, fontSize: 31, letterSpacing: 3, color: INK, marginTop: 8, whiteSpace: "nowrap", opacity: ramp(f, own - 12, own) }}>FOR ITS OWN GROUND-BASED BACKUP</div>
      </div>
      <RealFrame />
      <RealTag year="NOV 2025" text="U.K." />
    </RealBg>
  );
};

// =====================================================================
// Fix 5: keep the old stuff
// =====================================================================

/** 173: row 5 ticks; the radio beacon hut. */
const Shot173: React.FC = () => {
  const f = useCurrentFrame();
  const keep = at(173, "S260:Keep");
  return (
    <Navy>
      <Svg>
        <line x1={1000} x2={1860} y1={770} y2={770} stroke={INK} strokeWidth={5} opacity={0.5} />
        <Beacon x={1420} y={770} s={1.5} waves={ramp(f, keep - 8, keep + 4)} t={f / 10} p={ramp(f, 0, 10)} />
        <Airliner x={1080 + f * 9} y={300 - f * 0.5} s={0.42} rot={-3} p={ramp(f, 4, 14)} />
        <FixCard done={4} tick={ramp(f, 2, 14)} hi={ramp(f, keep - 4, keep + 8)} />
      </Svg>
    </Navy>
  );
};

const BV: MapView = { lon: 23.9, lat: 59.2, scale: 190 };

/** 174: Estonia, June 2024: flights back with a radio beacon; it took about a month. */
const Shot174: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(174, 0);
  const back = at(174, "S261:flights");
  const radio = at(174, "S261:radio");
  const month = at(174, "S262:about");
  const view: MapView = { ...BV, lon: BV.lon + f * 0.0002 };
  const solid = ramp(f, back, back + 20);
  const cal = ramp(f, b - 4, b + 6);
  const bp = ramp(f, radio - 6, radio + 6);
  return (
    <RealBg>
      <GeoMap view={view} land="#3a4a44" sea="#14223c" fills={{ Estonia: "#66795a" }}>
        {(v) => {
          const H = proj(v, 24.95, 60.2);
          const T = proj(v, 26.72, 58.38);
          const E = proj(v, 25.4, 58.72);
          const ang = (Math.atan2(T[1] - H[1], T[0] - H[0]) * 180) / Math.PI + 90;
          const u = (((f - back - 20) * 0.012) % 1 + 1) % 1;
          return (
            <g>
              <text x={E[0]} y={E[1]} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={34} letterSpacing={10} fill={INK} opacity={0.55}>
                ESTONIA
              </text>
              <line x1={H[0]} y1={H[1]} x2={T[0]} y2={T[1]} stroke="#8a93a6" strokeWidth={6} strokeDasharray="6 16" strokeLinecap="round" opacity={1 - solid} />
              <line x1={H[0]} y1={H[1]} x2={lerp(H[0], T[0], solid)} y2={lerp(H[1], T[1], solid)} stroke={OUT} strokeWidth={13} strokeLinecap="round" opacity={solid > 0.01 ? 1 : 0} />
              <line x1={H[0]} y1={H[1]} x2={lerp(H[0], T[0], solid)} y2={lerp(H[1], T[1], solid)} stroke={REAL} strokeWidth={6} strokeLinecap="round" opacity={solid > 0.01 ? 1 : 0} />
              {solid > 0.99 ? <PlaneIcon x={lerp(H[0], T[0], u)} y={lerp(H[1], T[1], u)} s={0.8} rot={ang} p={Math.min(1, u * 8, (1 - u) * 8)} /> : null}
              <Pin x={H[0]} y={H[1]} text="HELSINKI" anchor="end" dx={-24} p={ramp(f, 2, 12)} color={INK} />
              <Pin x={T[0]} y={T[1]} text="TARTU" p={ramp(f, 6, 16)} size={38} />
            </g>
          );
        }}
      </GeoMap>
      <Svg>
        <rect x={100} y={290} width={660} height={540} rx={10} fill="rgba(3,8,20,0.88)" stroke={REAL} strokeWidth={4} opacity={ramp(f, 0, 10)} />
        {/* the airport: a runway, and the beacon that arrives */}
        <g opacity={ramp(f, 2, 12) * (1 - cal)} fontFamily={MONO} fontWeight={600} letterSpacing={3}>
          <text x={134} y={346} fontSize={32} fill={INK}>
            TARTU AIRPORT
          </text>
          <text x={134} y={388} fontSize={28} fill={solid > 0.5 ? OK : "#ff8a7a"}>
            {solid > 0.5 ? "FLIGHTS BACK" : "FLIGHTS SUSPENDED"}
          </text>
          <path d="M 190 790 L 430 790 L 372 430 L 320 430 Z" fill="#4a5262" stroke={OUT} strokeWidth={5} strokeLinejoin="round" />
          <path d="M 310 770 L 346 440" stroke="#f4efe2" strokeWidth={6} strokeDasharray="34 26" />
          {solid > 0.99 ? <PlaneIcon x={lerp(349, 318, clamp01(u174(f, back)))} y={lerp(410, 700, clamp01(u174(f, back)))} s={0.5 + 0.5 * clamp01(u174(f, back))} rot={186} p={Math.min(1, u174(f, back) * 6, (1 - u174(f, back)) * 6)} /> : null}
          <clipPath id="g174">
            <rect x={104} y={294} width={652} height={532} />
          </clipPath>
          <g clipPath="url(#g174)">
            <Beacon x={590} y={690 - (1 - bp) * 40} s={0.62} waves={ramp(f, radio + 8, radio + 20)} t={f / 10} p={bp} />
          </g>
          <g opacity={ramp(f, radio + 4, radio + 14)} textAnchor="middle" fill={REAL}>
            <text x={590} y={744} fontSize={28}>
              RADIO BEACON
            </text>
            <text x={590} y={782} fontSize={26}>
              FROM JUNE 1
            </text>
          </g>
        </g>
        {/* the calendar */}
        <g opacity={cal} fontFamily={MONO} fontWeight={600} letterSpacing={3}>
          <text x={430} y={350} textAnchor="middle" fontSize={30} fill={INK}>
            FLIGHTS SUSPENDED · 2024
          </text>
          <CalStrip x={430} y={520} w={230} days={[{ top: "APRIL", n: "29", color: "#8b2a22" }, { top: "JUNE", n: "1", color: "#2f6f47" }]} />
          <path d="M 250 680 H 610 M 250 666 V 694 M 610 666 V 694" stroke={REAL} strokeWidth={5} fill="none" />
          <text x={430} y={756} textAnchor="middle" fontSize={50} fill={REAL} opacity={ramp(f, month - 3, month + 7)}>
            ABOUT A MONTH
          </text>
        </g>
      </Svg>
      <RealFrame />
      <RealTag year="JUNE 2024" text="ESTONIA: FLIGHTS BACK WITH A RADIO BEACON" size={40} />
    </RealBg>
  );
};
/** Approach progress of the little plane in the airport inset (repeats). */
const u174 = (f: number, back: number) => ((((f - back - 20) * 0.014) % 1) + 1) % 1;

// =====================================================================
// The same week, with the fixes (REPLAY)
// =====================================================================

/** 175: the day counter rewinds to DAY 0 and gets its REPLAY tag; the five fixes sit ticked at the side. */
const Shot175: React.FC = () => {
  const f = useCurrentFrame();
  const run = at(175, "S263:run");
  const again = at(175, "S263:again");
  const w = at(175, "S263:with");
  const all = at(175, "S263:all");
  const day = interpolate(f, [run, again + 10], [7, 0], { ...C, easing: Easing.inOut(Easing.cubic) });
  const big = 0.42 * ramp(f, 0, 8) * (1 - ramp(f, 68, 90));
  const rp = ramp(f, again - 2, again + 8);
  return (
    <Navy>
      <DayBar day={day} a={-20} big={big} />
      <AbsoluteFill style={{ opacity: rp }}>
        <DayBar day={day} a={-20} big={big} replay />
      </AbsoluteFill>
      <Svg>
        <FixCard x={990} y={210} done={5} p={ramp(f, 0, 10)} glow={(i) => bump(f, all + 4 + i * 4, 9)} />
      </Svg>
      <Lab text="ALL FIVE FIXES IN PLACE" a={w - 4} />
    </Navy>
  );
};

const FY = 440;

/** A small table card (rows of numbers as bars) for the comparison under the CHECK box. */
const MiniTable: React.FC<{ x: number; y: number; title: string; bad?: boolean; p: number }> = ({ x, y, title, bad, p }) => (
  <g opacity={p} transform={`translate(${x} ${y + (1 - p) * 14})`} fontFamily={MONO} fontWeight={600}>
    <text x={0} y={-92} textAnchor="middle" fontSize={28} letterSpacing={3} fill={bad ? WARN : SIG}>
      {title}
    </text>
    <rect x={-110} y={-76} width={220} height={152} fill="#071022" stroke={bad ? WARN : SIG} strokeWidth={4} />
    {[0, 1, 2, 3].map((i) => (
      <g key={i}>
        <rect x={-92} y={-58 + i * 32} width={56} height={16} fill={INK} opacity={0.5} />
        <rect x={92 - (i === 1 ? 120 : 92 - i * 8)} y={-58 + i * 32} width={i === 1 ? 120 : 92 - i * 8} height={16} fill={bad && (i === 1 || i === 2) ? WARN : INK} opacity={0.9} />
      </g>
    ))}
  </g>
);

/**
 * The replay's flow diagram (the kit's Flow with the CHECK box in place). Until the verdict (`held`), the amber
 * stays on the SOFTWARE → CHECK arrow only and the CHECK box shows a lens; with `held` the kit draws the red X,
 * the gray UPLOAD and the dim dish.
 */
const FlowR: React.FC<{ frame: number; p?: number; strike: number; jolt: number; amber: number; held: number; scan?: number }> = ({ frame, p = 1, strike, jolt, amber, held, scan = 0 }) => {
  const lx = 1150 + scan * 22 * Math.sin(frame / 5);
  return (
    <g>
      <Flow frame={frame} p={p} strike={strike} jolt={jolt} bad={held > 0.5 ? 1 : 0} check={1} held={held} y={FY} />
      {held < 0.5 ? (
        <g opacity={p}>
          {amber > 0.01 ? (
            <g opacity={amber} stroke={WARN} strokeWidth={6} fill="none" strokeLinecap="round" strokeLinejoin="round">
              <path d={`M 940 ${FY} H 1014`} />
              <path d={`M 996 ${FY - 14} L 1016 ${FY} L 996 ${FY + 14}`} />
              <rect x={946 + (((frame * 1.6) % 50) + 50) % 50} y={FY - 9} width={18} height={18} fill={WARN} stroke="none" />
            </g>
          ) : null}
          <rect x={1150 - 84} y={FY - 74} width={168} height={148} fill="#0f1830" />
          <g stroke={amber > 0.5 ? WARN : OK} strokeWidth={10} fill="none" strokeLinecap="round">
            <circle cx={lx - 8} cy={FY - 8} r={36 + 3 * Math.sin(frame / 7)} />
            <path d={`M ${lx + 20} ${FY + 20} L ${lx + 48} ${FY + 48}`} />
          </g>
        </g>
      ) : null}
    </g>
  );
};

/** 176: Monday, 4:30 p.m. again; the same mistake in the flow diagram. */
const Shot176: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(176);
  const b = beatAt(176, 0);
  const ret = at(176, "S265:retired");
  const trips = at(176, "S266:trips");
  const bad = at(176, "S267:bad");
  const out = at(176, "S267:come");
  const dk = ramp(f, b - 6, b + 8);
  return (
    <Dusk>
      <AbsoluteFill style={{ transform: `scale(${1 + 0.06 * ramp(f, 0, L)})`, transformOrigin: "55% 80%" }}>
        <Svg>
          <DishSite x={1040} y={850} s={1.05} lit={1} />
        </Svg>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "#070b18", opacity: 0.95 * dk }} />
      <Svg>
        <FlowR frame={f} p={ramp(f, b, b + 12)} strike={ramp(f, ret - 14, ret + 4)} jolt={ramp(f, trips - 6, trips + 16)} amber={ramp(f, bad - 2, bad + 8)} held={0} />
        <path d={`M 980 ${FY + 14} V 596 H 990 V 616`} fill="none" stroke={WARN} strokeWidth={4} strokeDasharray="10 9" opacity={ramp(f, out - 4, out + 6)} />
        <MiniTable x={990} y={740} title="TODAY" bad p={ramp(f, out - 6, out + 6)} />
      </Svg>
      <DayBar day={0} replay note="4:30 p.m." />
      <Lab text="THE SAME MISTAKE" a={b + 2} />
    </Dusk>
  );
};

/** 177: the CHECK compares the upload with yesterday's, sees it doesn't fit and holds it. Somebody gets paged. */
const Shot177: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(177, 0);
  const chk = at(177, "S268:checker");
  const cmp = at(177, "S268:compares");
  const yes = at(177, "S268:yesterday's");
  const dont = at(177, "S268:don't");
  const ref = at(177, "S268:refuses");
  const send = at(177, "S268:send");
  const paged = at(177, "S269:paged");
  const held = f >= ref ? 1 : 0;
  const ne = ramp(f, dont - 2, dont + 8);
  const ip = ramp(f, b - 2, b + 8);
  const buzz = clamp01(Math.min((f - (paged - 8)) / 4, (paged + 16 - f) / 5));
  const fl = bump(f, ref + 4, 12);
  return (
    <Dusk>
      <AbsoluteFill style={{ background: "#070b18", opacity: 0.95 }} />
      <Svg>
        <FlowR frame={f + shotLen(176)} strike={1} jolt={1} amber={1} held={held} scan={ramp(f, cmp - 6, cmp + 4)} />
        {/* the CHECK box takes the stage */}
        <rect x={1150 - 134} y={FY - 114} width={268} height={228} rx={18} fill="none" stroke={held ? RED : OK} strokeWidth={5} opacity={Math.max(bump(f, chk + 6, 12), fl)} />
        <path d={`M 980 ${FY + 14} V 596 H 990 V 616`} fill="none" stroke={WARN} strokeWidth={4} strokeDasharray="10 9" />
        <path d={`M 1150 ${FY + 100} V 596 H 1310 V 616`} fill="none" stroke={SIG} strokeWidth={4} strokeDasharray="10 9" opacity={ramp(f, yes - 8, yes + 2)} />
        <MiniTable x={990} y={740} title="TODAY" bad p={1} />
        <MiniTable x={1310} y={740} title="YESTERDAY" p={ramp(f, yes - 8, yes + 4)} />
        <g opacity={ne} fontFamily={MONO} fontWeight={600} fill="#ff6b5a" textAnchor="middle">
          <text x={1150} y={766} fontSize={84} transform={`translate(0 ${(1 - ne) * 10})`}>
            ≠
          </text>
        </g>
        {/* the pager, in a corner */}
        <g opacity={ip} transform={`translate(0 ${(1 - ip) * 20})`}>
          <clipPath id="g177">
            <rect x={110} y={610} width={600} height={252} rx={10} />
          </clipPath>
          <rect x={110} y={610} width={600} height={252} rx={10} fill="#0b1020" stroke={INK} strokeWidth={4} />
          <g clipPath="url(#g177)">
            <Pager x={410} y={744} s={0.74} buzz={buzz} frame={f} />
          </g>
          <text x={410} y={652} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={30} letterSpacing={3} fill={INK}>
            SOMEBODY GETS PAGED
          </text>
        </g>
      </Svg>
      <Sticker x={1660} y={612} text="NOT SENT" p={ramp(f, send - 6, send + 3)} size={56} color="#f2a531" />
      <DayBar day={0} replay note="4:30 p.m." />
      <Lab text="CHECK: DOESN'T FIT" a={dont - 4} more=" · NOT SENT" b={ref} />
    </Dusk>
  );
};

/** Wide camera on the Earth and its rings, aimed a little low so the scene sits in the top of the frame. */
const orbitCam = (a: number, d = 104) => ({ position: [Math.sin(a) * d, 24, Math.cos(a) * d] as V3, target: [0, -5, 0] as V3, fov: 38 });
/** Constellation motion time: one clock for all the 3D shots of this part, so the rings turn the same way. */
const tOf = (n: number, f: number) => (shotByNumber(n).from - shotByNumber(178).from + f) / 30;
/** The order in which the satellites change state (looks scattered, not ring by ring). */
const ord = (i: number) => (i * 7) % 30;

/** 178: say it slips through anyway: the satellites turn amber. */
const Shot178: React.FC = () => {
  const f = useCurrentFrame();
  const say = at(178, "S270:say");
  const slips = at(178, "S270:slips");
  const t = tOf(178, f);
  return (
    <AbsoluteFill style={{ background: "#05070f" }}>
      <SpaceCanvas camera={orbitCam(0.3 + t * 0.03)} sun={DAY} bg="#05070f">
        <Stars />
        <Earth spin={spinFor(-100) + t * 0.01} sun={DAY} />
        <Constellation t={t} state={(i) => ramp(f, slips + ord(i) * 0.9, slips + ord(i) * 0.9 + 8)} />
      </SpaceCanvas>
      <DayBar day={0} replay />
      <Lab text="SAY IT SLIPS THROUGH" a={say - 3} color={WARN} />
    </AbsoluteFill>
  );
};

/** 179: Tuesday: receivers see one system disagree with three others and stop listening to it. */
const Shot179: React.FC = () => {
  const f = useCurrentFrame();
  const one = at(179, "S271:one");
  const three = at(179, "S271:three");
  const stop = at(179, "S271:stop");
  const cross = ramp(f, stop - 2, stop + 10);
  return (
    <Navy>
      <Svg>
        <FourPins id="g179" x={90} y={262} w={860} h={590} f={f} pin={(i) => ramp(f, 4 + i * 4, 12 + i * 4)} agree={ramp(f, three - 2, three + 10)} cross={cross} doubt={ramp(f, one - 4, one + 6)} note="IGNORED" />
        {Array.from({ length: 9 }, (_, k) => {
          const x = 1130 + (k % 3) * 270;
          const y = 350 + Math.floor(k / 3) * 196;
          const sw = stop + 6 + ((k * 4) % 9) * 2.4;
          const pop = bump(f, sw + 3, 6);
          return <Receiver key={k} x={x} y={y} s={0.98 + 0.06 * pop} mode={f >= sw ? "ignored" : "ok"} p={ramp(f, 6 + k * 2, 16 + k * 2)} />;
        })}
      </Svg>
      <DayBar day={ramp(f, 2, 12)} replay />
      <Lab text="TUESDAY" a={1} size={34} more=": RECEIVERS STOP LISTENING TO IT" b={stop - 6} />
    </Navy>
  );
};

/** 180: towers on better clocks, ticking in step, with a signal from a mast on the ground. */
const Shot180: React.FC = () => {
  const f = useCurrentFrame();
  const better = at(180, "S272:better");
  const sig = at(180, "S272:signal");
  const wv = ramp(f, sig - 4, sig + 10);
  const G = 812;
  const tick = Math.floor(f / 6);
  const tp = bump(f % 6, 0, 3);
  return (
    <Navy>
      <Svg>
        <clipPath id="g180">
          <rect x={0} y={0} width={1920} height={874} />
        </clipPath>
        <line x1={60} x2={1860} y1={G} y2={G} stroke={INK} strokeWidth={5} opacity={0.5} />
        <g clipPath="url(#g180)" opacity={wv}>
          {[0, 1, 2, 3].map((k) => {
            const u = (((f * 0.011 + k / 4) % 1) + 1) % 1;
            return <ellipse key={k} cx={300} cy={G - 8} rx={110 + u * 1560} ry={22 + u * 230} fill="none" stroke={colors.gold} strokeWidth={5} opacity={(1 - u) * 0.85} />;
          })}
        </g>
        <Mast x={300} y={G} s={0.88} p={ramp(f, 2, 14)} />
        {[790, 1190, 1590].map((x, i) => (
          <g key={x}>
            <CellTower x={x} y={G} s={0.8} t={tick} good gps={0} waves={1} p={ramp(f, i * 4, 10 + i * 4)} />
            <circle cx={x + 119 * 0.8} cy={G - 76 * 0.8} r={46 + 10 * tp} fill="none" stroke={colors.gold} strokeWidth={4} opacity={0.7 * tp * ramp(f, better - 2, better + 8)} />
          </g>
        ))}
        <text x={300} y={G + 50} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={28} letterSpacing={3} fill={colors.gold} stroke="#0b1329" strokeWidth={8} paintOrder="stroke" opacity={ramp(f, 6, 16)}>
          GROUND SIGNAL
        </text>
        <text x={1190 + 60} y={G + 50} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={28} letterSpacing={3} fill={INK} opacity={ramp(f, better, better + 10)}>
          CLOCKS IN STEP · NO GPS NEEDED
        </text>
      </Svg>
      <DayBar day={1} replay />
      <Lab text="BETTER CLOCKS" a={better - 4} more=" + A GROUND SIGNAL" b={sig - 8} />
    </Navy>
  );
};

/** 181: planes fly the old beacons; then the port at full pace. */
const Shot181: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(181);
  const b = beatAt(181, 0);
  const fly = at(181, "S273:fly");
  const never = at(181, "S274:never");
  if (f >= b) {
    const g = f - b;
    return (
      <AbsoluteFill>
        <Port camera={camAt(PORT_CAMS.wide, { position: [222, 134, -318], target: [0, 0, -14], fov: 38 }, L - b, g)} t={f / 30} ticks={1} />
        <DayBar day={1} replay />
        <Lab text="THE PORTS NEVER NOTICE" a={never - b - 10} />
      </AbsoluteFill>
    );
  }
  const e = f / b;
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #0c1430 0%, #22335c 70%, #2c3f66 100%)" }}>
      <Svg>
        {/* the airfield under cloud */}
        <rect x={0} y={800} width={1920} height={280} fill="#1b2a2a" />
        <line x1={0} x2={1920} y1={800} y2={800} stroke="#5f7a66" strokeWidth={5} />
        <rect x={860} y={786} width={1060} height={22} fill="#4a5262" stroke={OUT} strokeWidth={4} />
        <path d="M 900 797 H 1920" stroke="#f4efe2" strokeWidth={4} strokeDasharray="40 30" />
        <Beacon x={430} y={800} s={1} waves={1} t={f / 10} />
        <path d={`M 430 630 L ${lerp(640, 1500, e)} ${lerp(300, 700, e)}`} stroke={colors.gold} strokeWidth={4} strokeDasharray="10 12" strokeDashoffset={-f * 1.5} opacity={0.8} />
        <Airliner x={lerp(640, 1500, e)} y={lerp(300, 700, e)} s={0.62} rot={11} />
        {Array.from({ length: 11 }, (_, i) => (
          <ellipse key={i} cx={((i * 210 + f * 1.4) % 2300) - 180} cy={470 + ((i * 53) % 70)} rx={210 + ((i * 37) % 80)} ry={46 + ((i * 17) % 22)} fill="#aab8cc" opacity={0.3} />
        ))}
      </Svg>
      <DayBar day={1} replay />
      <Lab text="PLANES FLY THE OLD BEACONS" a={fly - 12} />
    </AbsoluteFill>
  );
};

/** 182: a few days later, GPS comes back: the satellites turn white again. */
const Shot182: React.FC = () => {
  const f = useCurrentFrame();
  const gps = at(182, "S275:GPS");
  const t = tOf(182, f);
  return (
    <AbsoluteFill style={{ background: "#05070f" }}>
      <SpaceCanvas camera={orbitCam(0.3 + t * 0.03)} sun={DAY} bg="#05070f">
        <Stars />
        <Earth spin={spinFor(-100) + t * 0.01} sun={DAY} />
        <Constellation t={t} state={(i) => 1 - ramp(f, gps - 2 + ord(i) * 0.8, gps + 6 + ord(i) * 0.8)} />
      </SpaceCanvas>
      <DayBar day={1 + 2 * ramp(f, 2, 16)} replay />
      <Lab text="A FEW DAYS LATER" a={1} more=": GPS IS BACK" b={gps - 3} />
    </AbsoluteFill>
  );
};

/** 183: the phone on a table, blue dot steady; a coffee cup beside it. */
const Shot183: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(183);
  const never = at(183, "S276:never");
  const steam = (x: number, k: number) => `M ${x} 520 q ${16 * Math.sin(f / 9 + k)} -34 0 -68 q ${-16 * Math.sin(f / 9 + k)} -34 0 -68`;
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #0c1430 0%, #1b2a55 100%)" }}>
      <AbsoluteFill style={{ transform: `scale(${1 + 0.04 * ramp(f, 0, L)})`, transformOrigin: "50% 60%" }}>
        <Svg>
          <rect x={120} y={262} width={1680} height={900} rx={26} fill="#6b5236" stroke={OUT} strokeWidth={6} />
          {[400, 540, 680, 820, 960].map((y) => (
            <line key={y} x1={124} x2={1796} y1={y} y2={y} stroke="#59432b" strokeWidth={4} />
          ))}
          <path d="M 1050 264 L 1500 264 L 1280 1080 L 760 1080 Z" fill="#ffd98a" opacity={0.1} />
          <Phone x={760} y={590} s={0.8} rot={-8} id="g183" halo={30 + 7 * Math.sin(f / 7)} />
          {/* the cup, from above */}
          <circle cx={1290} cy={600} r={156} fill="#d9d3c2" stroke={OUT} strokeWidth={6} />
          <path d="M 1380 560 q 96 -10 100 40 q -4 50 -100 40" fill="none" stroke={OUT} strokeWidth={34} strokeLinecap="round" />
          <path d="M 1380 560 q 96 -10 100 40 q -4 50 -100 40" fill="none" stroke="#f4efe2" strokeWidth={22} strokeLinecap="round" />
          <circle cx={1290} cy={600} r={108} fill="#f4efe2" stroke={OUT} strokeWidth={6} />
          <circle cx={1290} cy={600} r={88} fill="#4a2f1c" stroke={OUT} strokeWidth={4} />
          <path d="M 1236 560 q 30 -30 70 -24" fill="none" stroke="#7a5536" strokeWidth={7} strokeLinecap="round" />
          <g fill="none" stroke="rgba(244,239,226,0.4)" strokeWidth={7} strokeLinecap="round">
            <path d={steam(1262, 0)} />
            <path d={steam(1316, 2)} />
          </g>
        </Svg>
      </AbsoluteFill>
      <DayBar day={3} replay />
      <Lab text="MOST PEOPLE NEVER KNEW" a={never - 12} />
    </AbsoluteFill>
  );
};

/** 184: BORING IS THE GOAL, over a calm ring of satellites (holds 1.5 s on music). */
const Shot184: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(184);
  const is = at(184, "S277:is");
  const goal = at(184, "S277:goal");
  const CX = 960;
  const CY = 640;
  const RX = 700;
  const RY = 150;
  const sats = Array.from({ length: 9 }, (_, i) => {
    const a = (i / 9) * Math.PI * 2 + f * 0.007;
    return { x: CX + RX * Math.cos(a), y: CY + RY * Math.sin(a), front: Math.sin(a) > 0, k: 0.5 + 0.5 * Math.sin(a) };
  });
  const w = (text: string, a: number, color = colors.white) => {
    const p = ramp(f, a - 2, a + 8);
    return <span style={{ display: "inline-block", opacity: p, translate: `0 ${(1 - p) * 24}px`, color, margin: "0 18px" }}>{text}</span>;
  };
  return (
    <Navy>
      <Svg>
        <path d={`M ${CX - RX} ${CY} A ${RX} ${RY} 0 0 1 ${CX + RX} ${CY}`} fill="none" stroke={SIG} strokeWidth={3} opacity={0.35} />
        {sats.filter((s) => !s.front).map((s, i) => (
          <Sat2D key={i} x={s.x} y={s.y} s={0.36 + 0.16 * s.k} p={0.7} />
        ))}
        <EarthDisk x={CX} y={CY} s={2.7} night={false} />
        <path d={`M ${CX - RX} ${CY} A ${RX} ${RY} 0 0 0 ${CX + RX} ${CY}`} fill="none" stroke={SIG} strokeWidth={3} opacity={0.6} />
        {sats.filter((s) => s.front).map((s, i) => (
          <Sat2D key={i} x={s.x} y={s.y} s={0.44 + 0.2 * s.k} />
        ))}
      </Svg>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 232, textAlign: "center", ...serif, fontSize: 140, letterSpacing: 6, whiteSpace: "nowrap", scale: String(1 + 0.035 * ramp(f, goal, L)), textShadow: "0 6px 20px rgba(0,0,0,0.7)" }}>
        {w("BORING", 0)}
        {w("IS THE", is)}
        {w("GOAL", goal, colors.gold)}
      </div>
      <DayBar day={3} replay />
    </Navy>
  );
};

// =====================================================================
// Thanks for watching
// =====================================================================

/** 185: the constellation, calm, slowly turning, all white. FREE · EVERYWHERE. */
const Shot185: React.FC = () => {
  const f = useCurrentFrame();
  const free = at(185, "S278:free");
  const every = at(185, "S279:everywhere");
  const never = at(185, "S280:never");
  const t = tOf(185, f);
  const part = (text: string, a: number) => <span style={{ opacity: ramp(f, a - 2, a + 10), margin: "0 16px" }}>{text}</span>;
  return (
    <AbsoluteFill style={{ background: "#05070f", opacity: ramp(f, 0, 6, 0.4, 1) }}>
      <SpaceCanvas camera={{ ...orbitCam(0.3 + t * 0.03, 140 - 8 * ramp(f, 0, shotLen(185))), target: [0, 5, 0] }} sun={DAY} bg="#05070f">
        <Stars />
        <Earth spin={spinFor(-100) + t * 0.01} sun={DAY} />
        <Constellation t={t} hi={(i) => 0.8 * bump(f, never - 12 + ord(i) * 1.1, 9)} />
      </SpaceCanvas>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 70, textAlign: "center", ...serif, fontSize: 100, letterSpacing: 8, color: colors.white, whiteSpace: "nowrap", textShadow: "0 4px 18px rgba(0,0,0,0.85)" }}>
        {part("FREE", free)}
        {part("·", every)}
        {part("EVERYWHERE", every)}
      </div>
    </AbsoluteFill>
  );
};

/** Small icons for the row of things that hang on GPS (base at 0,0; about 150 tall). */
const PhoneIco: React.FC = () => (
  <g stroke={INK} strokeWidth={5} fill="#16223f" strokeLinejoin="round">
    <rect x={-36} y={-140} width={72} height={140} rx={12} />
    <rect x={-26} y={-124} width={52} height={96} fill="#e8e4d6" stroke="none" />
    <circle cx={0} cy={-76} r={9} fill="#2f7df6" stroke="#ffffff" strokeWidth={3} />
    <circle cx={0} cy={-13} r={5} fill={INK} stroke="none" />
  </g>
);
const CraneIco: React.FC = () => (
  <g stroke={INK} strokeWidth={5} fill="none" strokeLinejoin="round" strokeLinecap="round">
    <path d="M -40 0 V -120 M 20 0 V -120 M -40 -60 H 20 M -40 -120 L 20 -60 M -70 -120 H 80 M -10 -120 L -10 -156 L 80 -120 M -10 -156 L -70 -120" />
    <path d="M 56 -120 V -70" strokeWidth={3} />
    <rect x={38} y={-70} width={36} height={22} fill="#a34a35" />
    <path d="M -52 0 H 32" />
  </g>
);
const LightBarIco: React.FC<{ f: number }> = ({ f }) => {
  const k = 0.5 + 0.5 * Math.sin(f / 6);
  return (
    <g stroke={INK} strokeWidth={5} strokeLinejoin="round">
      <rect x={-78} y={-44} width={156} height={44} rx={8} fill="#e9eef5" />
      <rect x={-64} y={-34} width={56} height={22} fill="#39435f" strokeWidth={3} />
      <path d="M -90 0 H 90" />
      <rect x={-44} y={-74} width={88} height={30} rx={8} fill="#16223f" />
      <rect x={-38} y={-68} width={34} height={18} rx={4} fill={RED} stroke="none" opacity={0.45 + 0.55 * k} />
      <rect x={4} y={-68} width={34} height={18} rx={4} fill={SIG} stroke="none" opacity={1 - 0.55 * k} />
    </g>
  );
};

const THINGS = ["PHONE", "TOWER", "TRACTOR", "CRANE", "AIRPLANE", "AMBULANCE"];

/** 186: a row of everyday things, each hanging by a thin thread from one satellite. */
const Shot186: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(186);
  const risky = at(186, "S281:risky");
  const nobody = at(186, "S282:Nobody");
  const always = at(186, "S283:always");
  const SX = 960;
  const SY = 250;
  const B = 740;
  const tops = [150, 170, 110, 165, 80, 84];
  const rk = bump(f, risky + 10, 16);
  const calm = ramp(f, always - 10, always + 6);
  return (
    <Navy>
      <AbsoluteFill style={{ transform: `scale(${1 + 0.03 * ramp(f, 0, L)})`, transformOrigin: "50% 30%" }}>
        <Svg>
          {THINGS.map((name, i) => {
            const x = 235 + i * 290;
            const p = ramp(f, i * 3, 9 + i * 3);
            const dr = ramp(f, 14 + i * 5, 30 + i * 5);
            const ty = B - tops[i] - 16;
            const sway = (14 * rk + 3) * Math.sin(f / 6 + i * 1.7);
            const mx = (SX + x) / 2 + sway;
            const my = (SY + 40 + ty) / 2 + 20;
            const u = (((f * 0.012 + i * 0.19) % 1) + 1) % 1;
            const q = (a: number, c: number, e: number) => (1 - u) * (1 - u) * a + 2 * (1 - u) * u * c + u * u * e;
            return (
              <g key={name}>
                <path d={`M ${SX} ${SY + 40} Q ${mx} ${my} ${x} ${ty}`} fill="none" stroke={rk > 0.3 ? WARN : INK} strokeWidth={2.5} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - dr} opacity={0.85} />
                {calm > 0.01 && dr > 0.99 ? <circle cx={q(SX, mx, x)} cy={q(SY + 40, my, ty)} r={6} fill={SIG} opacity={calm * Math.min(1, u * 6, (1 - u) * 6)} /> : null}
                <g opacity={p} transform={`translate(${x} ${B + (1 - p) * 16})`}>
                  {i === 0 ? <PhoneIco /> : null}
                  {i === 1 ? <CellTower x={-14} y={0} s={0.27} good gps={1} /> : null}
                  {i === 2 ? <TractorIcon x={-6} y={-64} s={1.7} /> : null}
                  {i === 3 ? <CraneIco /> : null}
                  {i === 4 ? <Airliner x={0} y={-36} s={0.42} /> : null}
                  {i === 5 ? <LightBarIco f={f} /> : null}
                  <text x={0} y={52} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={28} letterSpacing={3} fill={INK}>
                    {name}
                  </text>
                </g>
              </g>
            );
          })}
          <SigArcs x={SX} y={SY + 30} t={f / 30} n={3} reach={150} p={0.5 * calm} />
          <Sat2D x={SX + 5 * rk * Math.sin(f / 4)} y={SY} s={0.85} p={ramp(f, 0, 10)} />
        </Svg>
      </AbsoluteFill>
      <Lab center y={64} text="NOBODY DECIDED TO DEPEND ON IT" a={nobody - 4} />
    </Navy>
  );
};

/** 187: like and subscribe, with clicks on the narration's words. */
const Shot187: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(187);
  const sub = at(187, "S284:subscribe");
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: interpolate(f, [0, 6, d - 8, d], [0, 1, 1, 0], C) }}>
        <LikeSubscribe g={f + 14} clicks={[at(187, "S284:like") + 14, sub + 14, sub + 30]} title="WAS THIS USEFUL?" />
      </AbsoluteFill>
    </Navy>
  );
};

/** 188: the comment card, in its own hold after "please like and subscribe" (comment.mp3 is placed by GpsDownVideo). */
const Shot188: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(188);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: interpolate(f, [0, 6, d - 10, d], [0, 1, 1, 0], C) }}>
        <CommentCard g={f - (COMMENT_END_FROM - shotByNumber(188).from)} />
      </AbsoluteFill>
    </Navy>
  );
};

/** The end card's lettering (f = frame in shot 189). Also drawn over the 3D picture by the remake (../Remake.tsx). */
export const Shot189Lettering: React.FC<{ f: number }> = ({ f }) => {
  const thanks = at(189, "S285");
  const out = ramp(f, 40, 48);
  const shadow = "0 4px 18px rgba(0,0,0,0.8)";
  return (
    <div style={{ position: "absolute", left: 830, width: 1030, top: 240, textAlign: "center", opacity: 1 - out }}>
      <div style={{ ...serif, fontSize: 70, lineHeight: 1.15, color: colors.white, letterSpacing: 3, textShadow: shadow, opacity: ramp(f, 0, 8) }}>
        WHAT IF GPS WENT DOWN
        <br />
        FOR A WEEK?
      </div>
      <div style={{ ...mono, fontSize: 30, color: SCN, letterSpacing: 5, marginTop: 34, textShadow: shadow, whiteSpace: "nowrap", opacity: ramp(f, 3, 11) }}>SCENARIO · EVERY STEP HAS A REAL DATE</div>
      <div style={{ ...serif, fontSize: 56, color: colors.white, letterSpacing: 4, marginTop: 56, textShadow: shadow, opacity: ramp(f, thanks + 5, thanks + 13) }}>THANKS FOR WATCHING</div>
    </div>
  );
};

/** 189: the title and thanks for watching; then 20 s of quiet end-screen space (the Earth small and dim at the left). */
const Shot189: React.FC = () => {
  const f = useCurrentFrame();
  const end = shotLen(189);
  const pull = ramp(f, 40, 170);
  const d = 100 + 60 * pull;
  const tx = 34 + 36 * pull;
  const t = tOf(189, f);
  return (
    <AbsoluteFill style={{ background: "#05070f" }}>
      <AbsoluteFill style={{ opacity: interpolate(f, [0, 8, 44, 150, end - 80, end - 14], [0, 1, 1, 0.5, 0.5, 0], C) }}>
        <SpaceCanvas camera={{ position: [tx + 26, 24, d], target: [tx, -2, 0], fov: 38 }} sun={DAY} bg="#05070f">
          <Stars />
          <Earth spin={spinFor(-100) + t * 0.006} sun={DAY} />
          <Constellation t={t * 0.6} rings={0.4 - 0.2 * pull} />
        </SpaceCanvas>
      </AbsoluteFill>
      <Shot189Lettering f={f} />
    </AbsoluteFill>
  );
};

export const SHOTS_G: Record<number, React.FC> = {
  161: Shot161,
  162: Shot162,
  163: Shot163,
  164: Shot164,
  165: Shot165,
  166: Shot166,
  167: Shot167,
  168: Shot168,
  169: Shot169,
  170: Shot170,
  171: Shot171,
  172: Shot172,
  173: Shot173,
  174: Shot174,
  175: Shot175,
  176: Shot176,
  177: Shot177,
  178: Shot178,
  179: Shot179,
  180: Shot180,
  181: Shot181,
  182: Shot182,
  183: Shot183,
  184: Shot184,
  185: Shot185,
  186: Shot186,
  187: Shot187,
  188: Shot188,
  189: Shot189,
};
