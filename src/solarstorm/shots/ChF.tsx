import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { toScreen } from "../../gimli/three/World";
import { shotByNumber } from "../data";
import { COMMENT_END_FROM } from "../remind";
import { colors } from "../theme";
import { camAt, HeavyHaul, Town, Transformer, Yard } from "../three/Ground";
import type { CameraSpec } from "../three/Ground";
import { add, AuroraRing, Cloud, CoronagraphSat, Earth, MonitorSat, mul, norm, OrbitDots, SpaceCanvas, spinFor, Stars, Sun, flareSite } from "../three/Space";
import type { V3 } from "../three/Space";
import { at, beatAt, ramp, shotLen } from "./common";
import { AC, Binder, C, Cap, CloudIcon, CommentCard, Compass, Console, Cover, Envelope, GeoMap, GIC, GridLine, INK, LikeSubscribe, Line, llPath, mixView, mono, Navy, OK, OUT, PCard, Pin, PlaneIcon, proj, QUEBEC, RadioIcon, REAL, RealBg, RealFrame, RealTag, RED, Row, ScenarioClock, serif, Sticker, Svg, TagAt, USMap, usXY, VIEWS, WarnBar, XfmrCut } from "./kit";
import type { MapView } from "./kit";

/*
 * Part F: shots 114–137. "Four fixes" (114–123), "The same night, replayed" (124–132; the scenario clock carries
 * the REPLAY tag), "Thanks for watching" (133–137: the Sun, the quiet console, like and subscribe, the comment card,
 * and 21 s of plain end-screen space). No people, no logos; REAL shots carry the gold tag and frame.
 */

const MONO = "IBM Plex Mono";
const SERIF = "EB Garamond";
const outCubic = Easing.out(Easing.cubic);

/** Text that unrolls sideways (for a tag whose second half is spoken later). */
const Rev: React.FC<{ p: number; w?: number; children: React.ReactNode }> = ({ p, w = 900, children }) => <span style={{ display: "block", overflow: "hidden", whiteSpace: "nowrap", maxWidth: p * w, opacity: Math.min(1, p * 2.5) }}>{children}</span>;

/**
 * The heading of a fix: a gold number and its name. With `title` (the frame its name is spoken) it enters big at the
 * center, then docks top-right; without it, it sits docked (the following shots of the same fix).
 */
const FixHead: React.FC<{ n: number; text: string; title?: number }> = ({ n, text, title }) => {
  const f = useCurrentFrame();
  const dock = title === undefined ? 1 : ramp(f, title + 26, title + 42);
  const inP = title === undefined ? 1 : ramp(f, 0, 8);
  const tP = title === undefined ? 1 : ramp(f, title - 2, title + 9);
  return (
    <div style={{ position: "absolute", left: 960 + 890 * dock, top: 250 - 190 * dock, translate: `${-50 - 50 * dock}% 0`, scale: String((1.9 - 0.9 * dock) * (0.9 + 0.1 * inP)), transformOrigin: "center top", opacity: inP, display: "flex", alignItems: "stretch", boxShadow: "8px 10px 0 rgba(0,0,0,0.45)", whiteSpace: "nowrap" }}>
      <div style={{ ...mono, fontSize: 46, background: colors.gold, color: colors.ink, padding: "8px 22px", border: `3px solid ${colors.gold}` }}>{n}</div>
      <div style={{ ...mono, fontSize: 40, letterSpacing: 4, background: "rgba(3,8,20,0.9)", color: INK, border: `3px solid ${colors.gold}`, borderLeft: "none", display: "flex", alignItems: "center" }}>
        <Rev p={tP} w={720}>
          <span style={{ padding: "0 24px" }}>{text}</span>
        </Rev>
      </div>
    </div>
  );
};

/** A green check drawn in an SVG. */
const Chk: React.FC<{ x: number; y: number; p: number; s?: number }> = ({ x, y, p, s = 1 }) => (
  <path d="M -16 2 L -4 14 L 20 -16" transform={`translate(${x} ${y}) scale(${s})`} fill="none" stroke={OK} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} opacity={p > 0.01 ? 1 : 0} />
);

// =====================================================================
// Four fixes
// =====================================================================

/** 114: the good news: this disaster sends a calendar invite. */
const Shot114: React.FC = () => {
  const f = useCurrentFrame();
  const open = at(114, "S173:disasters");
  const cal = at(114, "S173:calendar");
  const inv = at(114, "S173:invite");
  const o = ramp(f, open - 6, open + 8);
  const btn = (text: string, bg: string, fg: string, p: number, dim = 0) => (
    <div style={{ ...mono, fontSize: 38, letterSpacing: 4, padding: "10px 44px", background: bg, color: fg, border: `4px solid ${OUT}`, opacity: p * (1 - 0.6 * dim), translate: `0 ${(1 - p) * 14}px` }}>{text}</div>
  );
  return (
    <Navy>
      <Svg opacity={(1 - o) * ramp(f, 2, 12)}>
        <Envelope x={960} y={430 + 8 * Math.sin(f / 9)} s={2.6 + 0.5 * o} />
      </Svg>
      <PCard x={960} y={430 + 4 * Math.sin(f / 22)} w={900} p={o} rot={-1} pad="30px 50px 36px">
        <div style={{ ...mono, fontSize: 28, letterSpacing: 10, color: "#5a4a30", opacity: ramp(f, cal - 3, cal + 8) }}>INVITATION</div>
        <div style={{ ...serif, fontSize: 96, letterSpacing: 3, lineHeight: 1.15 }}>SOLAR STORM</div>
        <div style={{ ...mono, fontSize: 44, letterSpacing: 3, marginTop: 6, opacity: ramp(f, cal + 4, cal + 14) }}>TOMORROW · 4:00 a.m.</div>
        <div style={{ display: "flex", justifyContent: "center", gap: 40, marginTop: 30 }}>
          {btn("ACCEPT", OK, colors.ink, ramp(f, inv, inv + 9))}
          {btn("DECLINE", "#d9d2bf", colors.ink, ramp(f, inv + 4, inv + 13), ramp(f, inv + 16, inv + 26))}
        </div>
      </PCard>
      <Cap text="A DISASTER WITH A CALENDAR INVITE" a={inv + 2} y={64} />
    </Navy>
  );
};

/** The picture a coronagraph takes: the Sun hidden behind a disk, the cloud leaving past it. grow 0..1. */
const CoronaPhoto: React.FC<{ x: number; y: number; size: number; grow: number; p: number; flash: number; frame: number }> = ({ x, y, size, grow, p, flash, frame }) => {
  const h = size / 2;
  const a = (-32 * Math.PI) / 180;
  const d = 74 + grow * 96;
  return (
    <g transform={`translate(${x} ${y})`} opacity={p}>
      <defs>
        <clipPath id="f115-photo">
          <rect x={-h} y={-h} width={size} height={size} />
        </clipPath>
      </defs>
      <rect x={-h} y={-h} width={size} height={size} fill="#060912" />
      <g clipPath="url(#f115-photo)">
        {Array.from({ length: 14 }, (_, i) => {
          const b = (i / 14) * Math.PI * 2 + 0.2;
          const len = h * (0.7 + 0.25 * Math.sin(i * 2.3 + frame / 40));
          return <line key={i} x1={Math.cos(b) * 60} y1={Math.sin(b) * 60} x2={Math.cos(b) * len} y2={Math.sin(b) * len} stroke="#b9c8e6" strokeWidth={i % 3 === 0 ? 9 : 5} opacity={0.16} strokeLinecap="round" />;
        })}
        {grow > 0.01 ? (
          <g transform={`rotate(${(a * 180) / Math.PI}) translate(${d} 0)`}>
            <ellipse rx={44 + grow * 74} ry={36 + grow * 60} fill="rgba(242,194,48,0.2)" stroke={GIC} strokeWidth={6} />
            <ellipse rx={22 + grow * 44} ry={18 + grow * 36} fill="none" stroke="#fff1b8" strokeWidth={3.5} />
          </g>
        ) : null}
        <circle r={62} fill="#0b0f1c" stroke="#44537a" strokeWidth={4} />
        <circle r={26} fill="none" stroke="#e9f1fb" strokeWidth={2.5} strokeDasharray="5 6" />
        <rect x={-h} y={-h} width={size} height={size} fill="#fff" opacity={flash} />
      </g>
      <rect x={-h} y={-h} width={size} height={size} fill="none" stroke={INK} strokeWidth={5} />
      {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([sx, sy], i) => (
        <path key={i} d={`M ${sx * (h - 16)} ${sy * (h - 46)} L ${sx * (h - 16)} ${sy * (h - 16)} L ${sx * (h - 46)} ${sy * (h - 16)}`} fill="none" stroke={INK} strokeWidth={4} opacity={0.7} />
      ))}
    </g>
  );
};

const SUN115: V3 = [-14, 0, 0];
const SAT115: V3 = [11, -0.6, 12];

/** 115: fix 1, watch the Sun: a new camera photographs every cloud as it leaves. */
const Shot115: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(115);
  const t = f / 30;
  const camW = at(115, "S176:camera");
  const photo = at(115, "S176:photographs");
  const cam = camAt({ position: [0, 3, 40], target: [8, 1, 0], fov: 40 }, { position: [1.6, 3.2, 38.5], target: [8, 1, 0], fov: 40 }, L, f);
  const dir = norm([1, 0.34, 0.3]);
  const u = interpolate(f, [photo - 40, L + 40], [0, 1], C);
  const shots = [photo, photo + 24, photo + 48];
  const k = shots.filter((s) => f >= s).length;
  const flash = Math.max(0, ...shots.map((s) => (f >= s ? 1 - ramp(f, s, s + 7) : 0)));
  const [sx, sy] = toScreen(cam, SAT115);
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={cam} sun={[-1, 0.1, 0.25]} bg="#05070f">
        <Stars />
        <Sun position={SUN115} t={t} spin={-0.5 + f * 0.0006} />
        <Cloud position={add(SUN115, mul(dir, 8.5 + 15 * u))} lookDir={dir} scale={2.6 + 6.5 * u} opacity={ramp(f, photo - 40, photo - 16)} t={t} />
        <CoronagraphSat position={SAT115} lookDir={norm([SUN115[0] - SAT115[0], SUN115[1] - SAT115[1], SUN115[2] - SAT115[2]])} scale={1.25} />
      </SpaceCanvas>
      <Svg>
        <CoronaPhoto x={1560} y={420} size={400} grow={[0, 0.25, 0.6, 1][k]} p={ramp(f, photo - 8, photo + 2)} flash={flash} frame={f} />
        <path d={`M ${sx + 90} ${sy - 80} L 1360 560`} stroke={INK} strokeWidth={4} strokeDasharray="10 10" opacity={0.6 * ramp(f, photo - 4, photo + 6)} />
      </Svg>
      <TagAt a={camW - 4} x={sx - 190} y={sy - 190} anchor="center" text="A NEW CAMERA" size={40} color={INK} />
      <FixHead n={1} text="WATCH THE SUN" title={at(115, "S175:Watch")} />
    </AbsoluteFill>
  );
};

const SAT116: V3 = [-4, 0.9, 0];
const EARTH116: V3 = [22, 2.2, -30];

/** 116: a new spacecraft a million miles out, holding station at the lookout point; in service since 2026. */
const Shot116: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(116);
  const sc = at(116, "S176:spacecraft");
  const mil = at(116, "S176:million");
  const real = at(116, "S177:went");
  const cam = camAt({ position: [0, 2, 16], target: [1, 0, 0], fov: 40 }, { position: [1.3, 2.3, 15.2], target: [1, 0, 0], fov: 40 }, L, f);
  const [sx, sy] = toScreen(cam, SAT116);
  const [ex, ey] = toScreen(cam, EARTH116);
  const lp = ramp(f, mil - 2, mil + 22);
  const x0 = sx + 210;
  const y0 = sy - 20;
  const x1 = ex - 84;
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={cam} sun={[-1, 0.2, 0.45]} bg="#05070f">
        <Stars />
        <MonitorSat position={SAT116} rotation={[0.32, 0.5 + f * 0.0035, 0.16]} scale={1.1} hi={ramp(f, real, real + 14)} />
        <group position={EARTH116} scale={0.2}>
          <Earth spin={spinFor(-60) + f * 0.002} sun={[-1, 0.2, 0.45]} lights={0} />
        </group>
      </SpaceCanvas>
      <Svg>
        <path d={`M ${x0} ${y0} L ${x0 + (x1 - x0) * lp} ${y0 + (ey - y0) * lp}`} stroke={INK} strokeWidth={4} strokeDasharray="14 12" strokeDashoffset={-f * 0.6} opacity={0.75} />
        <text x={ex} y={ey + 104} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={28} fill={INK} letterSpacing={4} opacity={0.85 * ramp(f, mil + 18, mil + 28)}>
          EARTH
        </text>
      </Svg>
      <TagAt a={sc - 3} x={sx} y={sy + 140} anchor="center" text="A NEW SPACECRAFT" size={42} color={INK} />
      <TagAt a={mil} x={(x0 + x1) / 2 + 20} y={(y0 + ey) / 2 - 104} anchor="center" text="A MILLION MILES OUT" size={38} />
      <RealTag year="IN SERVICE SINCE 2026" a={real} x={sx} y={sy + 252} anchor="center" size={38} />
      <RealFrame a={real} />
      <FixHead n={1} text="WATCH THE SUN" />
    </AbsoluteFill>
  );
};

/** 117: fix 2, have the plan: storm procedures and a once-a-century storm study, both required. */
const Shot117: React.FC = () => {
  const f = useCurrentFrame();
  const req = at(117, "S180:required");
  const proc = at(117, "S180:storm");
  const study = at(117, "S180:study");
  const cent = at(117, "S180:once-a-century");
  const bp = ramp(f, proc - 4, proc + 10);
  const cp = ramp(f, study - 2, study + 12);
  return (
    <AbsoluteFill>
      <Console frame={f} />
      <Binder x={650} y={392 + 3 * Math.sin(f / 26)} s={0.78} label={"STORM\nPROCEDURE"} p={bp} open={0.1 * ramp(f, proc + 10, proc + 40)} />
      <div style={{ position: "absolute", left: 960, top: 392, translate: "-50% -50%", ...mono, fontSize: 110, color: INK, opacity: cp }}>+</div>
      <Cover x={1262} y={392 - 3 * Math.sin(f / 26)} w={430} h={330} rot={1.5} top="STUDY" title={"100-YEAR STORM\nvs\nOUR SYSTEM"} p={cp} yearP={0} />
      <Sticker x={960} y={182} text="REQUIRED" p={ramp(f, req - 2, req + 8)} rot={-3} size={50} />
      <Svg>
        <rect x={1047} y={227} width={430} height={330} fill="#ffe9a8" opacity={0.14 * ramp(f, cent, cent + 8) * (1 - ramp(f, cent + 26, cent + 44))} transform="rotate(1.5 1262 392)" />
      </Svg>
      <FixHead n={2} text="HAVE THE PLAN" title={at(117, "S179:Have")} />
    </AbsoluteFill>
  );
};

/** 118: fix 3, block the current: a box on the neutral lead; the gold current stops at it, the blue AC is untouched. */
const Shot118: React.FC = () => {
  const f = useCurrentFrame();
  const dev = at(118, "S183:device");
  const stops = at(118, "S183:stops");
  const blk = ramp(f, stops, stops + 12);
  const trouble = ramp(f, 16, 110) * (1 - ramp(f, stops + 6, stops + 40));
  const X = 800;
  const Y = 400;
  const S = 0.72;
  const by = Y + 282 * S;
  return (
    <Navy>
      <XfmrCut frame={f} x={X} y={Y} s={S} gic={ramp(f, 2, 20)} heat={0.55 * trouble} wave={0.45 * trouble} blocker={blk} />
      <Svg>
        <rect x={X - 70 * S} y={Y + 250 * S} width={140 * S} height={64 * S} rx={6} fill="rgba(23,50,74,0.6)" stroke={OK} strokeWidth={4} strokeDasharray="10 8" opacity={ramp(f, dev - 2, dev + 10) * (1 - blk)} />
        <g opacity={ramp(f, dev + 2, dev + 14)}>
          <path d={`M ${X + 62} ${by} L ${X + 150} ${by}`} stroke={OK} strokeWidth={4} />
          <text x={X + 166} y={by - 8} fontFamily={MONO} fontWeight={600} fontSize={34} fill={INK} letterSpacing={3}>
            A BLOCKER ON THE
          </text>
          <text x={X + 166} y={by + 32} fontFamily={MONO} fontWeight={600} fontSize={34} fill={INK} letterSpacing={3}>
            GROUND CONNECTION
          </text>
        </g>
        <Chk x={X - 100} y={by} p={ramp(f, stops + 14, stops + 26)} s={1.3} />
      </Svg>
      <FixHead n={3} text="BLOCK THE CURRENT" title={at(118, "S182:Block")} />
    </Navy>
  );
};

/** 119: one blocker in Wisconsin, 2015; for years the only one in the country. */
const Shot119: React.FC = () => {
  const f = useCurrentFrame();
  const wis = at(119, "S184:Wisconsin");
  const y15 = at(119, "S184:2015");
  const b = beatAt(119, 0);
  const only = at(119, "S185:only");
  const [px, py] = usXY(-89.7, 45.4);
  const pp = ramp(f, wis - 2, wis + 9);
  const ring = (f % 50) / 50;
  const years = ["2015", "2016", "2017", "2018", "2019"];
  return (
    <AbsoluteFill>
      <USMap s={0.92} dy={-10}>
        <circle cx={px} cy={py} r={14 + 60 * ring} fill="none" stroke={REAL} strokeWidth={5} opacity={pp * (1 - ring) * 0.9} />
        <Pin x={px} y={py} text="WISCONSIN" sub={f >= y15 - 2 ? "1 BLOCKER, 2015" : undefined} p={pp} size={34} />
      </USMap>
      <Svg>
        {years.map((y, i) => {
          const a = b + 4 + i * 7;
          const p = ramp(f, a, a + 8);
          const x = 250 + i * 150;
          return (
            <g key={y} opacity={p} transform={`translate(0 ${(1 - p) * 12})`}>
              <rect x={x - 64} y={664} width={128} height={56} rx={6} fill={i === 0 ? REAL : "#f4efe2"} stroke={OUT} strokeWidth={4} />
              <text x={x} y={704} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={34} fill={colors.ink} letterSpacing={2}>
                {y}
              </text>
            </g>
          );
        })}
      </Svg>
      <TagAt a={only - 4} x={186} y={580} text="FOR YEARS, THE ONLY ONE" size={40} color={INK} />
      <RealTag year="2015" text="WISCONSIN" a={y15 - 4} />
      <RealFrame a={0} />
      <FixHead n={3} text="BLOCK THE CURRENT" />
    </AbsoluteFill>
  );
};

/** The road-move stopwatch: days, hours, minutes. */
const SpareClock: React.FC<{ x: number; y: number; s?: number; mins: number; p?: number; done?: number; anchor?: "center" | "right" }> = ({ x, y, s = 1, mins, p = 1, done = 0, anchor = "center" }) => {
  const d = Math.floor(mins / 1440);
  const h = Math.floor((mins % 1440) / 60);
  const m = Math.floor(mins % 60);
  const col = done > 0.5 ? OK : colors.gold;
  const cell = (v: string, unit: string) => (
    <div style={{ textAlign: "center", minWidth: 190 }}>
      <div style={{ ...mono, fontSize: 92, color: "#fff", lineHeight: 1 }}>{v}</div>
      <div style={{ ...mono, fontSize: 28, letterSpacing: 5, color: col, marginTop: 6 }}>{unit}</div>
    </div>
  );
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: anchor === "center" ? "-50% 0" : "-100% 0", scale: String(s), transformOrigin: anchor === "center" ? "center top" : "right top", opacity: p, display: "flex", alignItems: "center", gap: 6, background: "rgba(3,8,20,0.9)", border: `4px solid ${col}`, padding: "16px 22px 14px", boxShadow: "8px 10px 0 rgba(0,0,0,0.45)" }}>
      <svg width={96} height={110} viewBox="-48 -62 96 110" style={{ marginRight: 8 }}>
        <rect x={-9} y={-60} width={18} height={14} rx={3} fill={INK} />
        <circle r={40} fill="#0c1326" stroke={INK} strokeWidth={6} />
        <line x1={0} y1={0} x2={0} y2={-28} stroke={col} strokeWidth={6} strokeLinecap="round" transform={`rotate(${done > 0.5 ? 60 : mins * 0.9})`} />
        <circle r={5} fill={col} />
      </svg>
      {cell(String(d), "DAYS")}
      {cell(String(h).padStart(2, "0"), "HOURS")}
      {cell(String(m).padStart(2, "0"), "MINUTES")}
    </div>
  );
};

/** Three emergency transformers on road trailers. X = where the first trailer stands. */
const Convoy: React.FC<{ X: number; live?: number }> = ({ X, live = 0 }) => (
  <>
    {[0, 1, 2].map((i) => (
      <HeavyHaul key={i} position={[X - i * 25, 0, 8]} len={12} axles={3}>
        <Transformer small live={live} />
      </HeavyHaul>
    ))}
  </>
);

/** 120: fix 4, keep spares: 2012, a set of emergency transformers moved by road. */
const Shot120: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(120);
  const y12 = at(120, "S188:2012");
  const emer = at(120, "S188:emergency");
  const moved = at(120, "S188:moved");
  const cam = camAt({ position: [36, 11, 48], target: [2, 4, 4], fov: 36 }, { position: [31, 10, 44], target: [0, 4, 4], fov: 36 }, L, f);
  const X = interpolate(f, [0, L + 20], [-64, 10], { ...C, easing: outCubic });
  return (
    <AbsoluteFill>
      <Yard pad={false} camera={cam}>
        <Convoy X={X} />
      </Yard>
      <SpareClock x={1850} y={150} s={0.62} anchor="right" mins={interpolate(f, [moved, L], [0, 7200], C)} p={ramp(f, moved - 4, moved + 8)} />
      <RealTag year="2012" text={<Rev p={ramp(f, emer - 2, emer + 12)}>EMERGENCY TRANSFORMERS BY ROAD</Rev>} a={y12 - 3} />
      <RealFrame a={y12 - 3} />
      <FixHead n={4} text="KEEP SPARES" title={at(120, "S187:Keep")} />
    </AbsoluteFill>
  );
};

/** 121: the stopwatch stops at five days, ten hours and ten minutes; the units are running. */
const Shot121: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(121);
  const hrs = at(121, "S188:hours");
  const min = at(121, "S188:minutes");
  const done = min + 12;
  const h = Math.round(interpolate(f, [4, hrs + 2], [0, 10], C));
  const m = f < min - 8 ? (f * 7) % 60 : Math.round(interpolate(f, [min - 8, min + 6], [((min - 8) * 7) % 60, 70], C)) % 60;
  const cam = camAt({ position: [24, 8, 36], target: [-8, 4.5, 6], fov: 36 }, { position: [22, 7.6, 34], target: [-8, 4.5, 6], fov: 36 }, L, f);
  return (
    <AbsoluteFill>
      <Yard pad={false} camera={cam}>
        <Convoy X={10} live={f >= done ? 1 : 0} />
      </Yard>
      <SpareClock x={1180} y={170} s={1.18} mins={5 * 1440 + h * 60 + m} done={f >= done ? 1 : 0} />
      <RealTag year="2012" text="EMERGENCY TRANSFORMERS BY ROAD" a={-20} />
      <RealFrame a={-20} />
      <FixHead n={4} text="KEEP SPARES" />
    </AbsoluteFill>
  );
};

/** 122: five days against two years. */
const Shot122: React.FC = () => {
  const f = useCurrentFrame();
  const two = at(122, "S189:two");
  return (
    <Navy>
      <Svg>
        <WarnBar x={300} y={290} w={1180} frac={5.42 / 730} label="EMERGENCY SPARES, BY ROAD" value="5 DAYS" color={OK} p={ramp(f, 0, 8)} />
        <WarnBar x={300} y={500} w={1180} frac={ramp(f, two - 8, two + 22)} label="WAIT FOR A NEW ONE" value="2 YEARS" color={RED} p={ramp(f, 4, 12)} valueP={ramp(f, two + 16, two + 24)} />
      </Svg>
      <Cap text="COMPARED WITH 2 YEARS" a={two - 4} y={64} />
      <FixHead n={4} text="KEEP SPARES" />
    </Navy>
  );
};

const QC_LINES: [number, number][][] = [
  [[-77.7, 53.8], [-76.6, 50.6], [-74.9, 47.6], [-73.6, 45.5]],
  [[-64.0, 53.5], [-68.7, 50.6], [-71.2, 46.8], [-73.6, 45.5]],
];
const QC_TOWNS: [number, number, number][] = [[-73.6, 45.5, 1.5], [-71.2, 46.8, 1.2], [-72.5, 46.35, 0.8], [-71.9, 45.4, 0.8], [-71.1, 48.4, 0.8], [-75.7, 45.45, 0.9], [-68.5, 48.45, 0.6], [-66.4, 50.2, 0.6], [-79.0, 48.2, 0.6]];

/** 123: Québec rebuilt its protection after 1989 (series compensation on the long lines); in May 2024 the lights stayed on. */
const Shot123: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(123);
  const aft = at(123, "S191:After");
  const reb = at(123, "S191:rebuilt");
  const b = beatAt(123, 0);
  const lights = at(123, "S192:lights");
  const view: MapView = mixView(VIEWS.quebec, { lon: -71.6, lat: 52.0, scale: 47 }, f / L);
  const au = ramp(f, b + 6, b + 40);
  const on = ramp(f, lights - 4, lights + 14);
  const band = (yy: number, amp: number, ph: number) => {
    const pts = Array.from({ length: 33 }, (_, i) => `${i ? "L" : "M"}${i * 60} ${(yy + amp * Math.sin(i * 0.55 + ph + f / 28) + 0.5 * amp * Math.sin(i * 1.3 - f / 19)).toFixed(1)}`);
    return pts.join(" ");
  };
  return (
    <RealBg>
      <GeoMap view={view} fills={{ Canada: "#2c3b5e" }} clips={["Canada"]}>
        {(vw) => (
          <>
            <defs>
              <filter id="f123-blur" x="-10%" y="-60%" width="120%" height="220%">
                <feGaussianBlur stdDeviation="16" />
              </filter>
            </defs>
            <g clipPath="url(#ss-clip-Canada)">
              <path d={llPath(vw, QUEBEC, true)} fill={`rgba(232,193,90,${0.22 + 0.16 * on})`} stroke={REAL} strokeWidth={6} />
            </g>
            {QC_LINES.map((ln, i) => (
              <path key={i} d={llPath(vw, ln)} fill="none" stroke={INK} strokeWidth={5} strokeLinejoin="round" opacity={0.9 * ramp(f, 2, 14)} />
            ))}
            {QC_LINES.flatMap((ln, i) =>
              [0, 1, 2].map((s) => {
                const [a0, a1] = [proj(vw, ln[s][0], ln[s][1]), proj(vw, ln[s + 1][0], ln[s + 1][1])];
                const cx = (a0[0] + a1[0]) / 2;
                const cy = (a0[1] + a1[1]) / 2;
                const ang = (Math.atan2(a1[1] - a0[1], a1[0] - a0[0]) * 180) / Math.PI;
                const st = reb + (s * 2 + i) * 5;
                const p = ramp(f, st, st + 9);
                return (
                  <g key={`${i}${s}`} transform={`translate(${cx} ${cy}) rotate(${ang}) scale(${1.6 - 0.6 * p})`} opacity={p}>
                    <rect x={-9} y={-6} width={18} height={12} fill="#33456a" />
                    <path d="M -9 -20 L -9 20 M 9 -20 L 9 20" stroke={OK} strokeWidth={7} strokeLinecap="round" />
                  </g>
                );
              }),
            )}
            {QC_TOWNS.map(([lo, la, w], i) => {
              const [x, y] = proj(vw, lo, la);
              const tw = 0.85 + 0.15 * Math.sin(f / 7 + i * 2.1);
              return (
                <g key={i} opacity={ramp(f, 4 + i * 2, 16 + i * 2)}>
                  <circle cx={x} cy={y} r={(16 + 14 * on) * w} fill="#ffc46b" opacity={0.25 * tw} />
                  <circle cx={x} cy={y} r={6.5 * w} fill="#ffe1a8" stroke={OUT} strokeWidth={2} />
                </g>
              );
            })}
            <Pin x={proj(vw, -73.6, 45.5)[0]} y={proj(vw, -73.6, 45.5)[1]} text="MONTRÉAL" p={ramp(f, 4, 14)} />
            <Pin x={proj(vw, -77.7, 53.8)[0]} y={proj(vw, -77.7, 53.8)[1]} text="JAMES BAY" p={ramp(f, 8, 18)} />
            {au > 0.01 ? (
              <g opacity={au} filter="url(#f123-blur)" fill="none" strokeLinecap="round">
                <path d={band(150, 26, 0)} stroke={colors.auroraR} strokeWidth={70} opacity={0.5} />
                <path d={band(215, 30, 0.6)} stroke={colors.auroraG} strokeWidth={90} opacity={0.62} />
                <path d={band(300, 24, 1.9)} stroke={colors.auroraG} strokeWidth={44} opacity={0.4} />
              </g>
            ) : null}
          </>
        )}
      </GeoMap>
      <RealTag year="AFTER 1989" text={<Rev p={ramp(f, reb - 2, reb + 14)}>QUÉBEC REBUILT ITS PROTECTION</Rev>} a={aft - 3} out={b - 10} />
      <RealTag year="MAY 2024" text={<Rev p={ramp(f, lights, lights + 12)}>LIGHTS ON</Rev>} a={b} />
      <RealFrame a={0} />
    </RealBg>
  );
};

// =====================================================================
// The same night, replayed
// =====================================================================

/** The scenario clock with the REPLAY tag. */
const RClock: React.FC<{ time: string; tplus?: string; a?: number }> = ({ time, tplus, a = -20 }) => <ScenarioClock time={time} tplus={tplus} a={a} replay />;
/** Clock text for a number of minutes after the flare (10:04 a.m.). */
const clockText = (mins: number) => {
  const tot = (10 * 60 + 4 + Math.round(mins)) % 1440;
  const h = Math.floor(tot / 60);
  return `${((h + 11) % 12) + 1}:${String(tot % 60).padStart(2, "0")} ${h < 12 ? "a.m." : "p.m."}`;
};
const tplusText = (mins: number) => `T+${Math.floor(Math.round(mins) / 60)}:${String(Math.round(mins) % 60).padStart(2, "0")}`;

const FIXES = ["1 · WATCH THE SUN", "2 · HAVE THE PLAN", "3 · BLOCK THE CURRENT", "4 · KEEP SPARES"];

/** 124: the clock rewinds to 10:04; REPLAY joins the SCENARIO tag; the four fixes are checked. */
const Shot124: React.FC = () => {
  const f = useCurrentFrame();
  const run = at(124, "S193:run");
  const again = at(124, "S193:again");
  const w = at(124, "S193:with");
  const mins = interpolate(f, [run, again + 12], [1107, 0], { ...C, easing: Easing.inOut(Easing.cubic) });
  const s = 1 + 0.7 * (1 - ramp(f, 74, 97));
  return (
    <Navy>
      <AbsoluteFill style={{ transform: `scale(${s})`, transformOrigin: "70px 60px" }}>
        <ScenarioClock time={clockText(mins)} tplus={tplusText(mins)} a={-20} />
        <AbsoluteFill style={{ opacity: ramp(f, again - 2, again + 8) }}>
          <ScenarioClock time={clockText(mins)} tplus={tplusText(mins)} a={-20} replay />
        </AbsoluteFill>
      </AbsoluteFill>
      <Svg>
        <text x={1004} y={236} fontFamily={MONO} fontWeight={600} fontSize={42} fill={colors.gold} letterSpacing={6} opacity={ramp(f, w - 4, w + 6)}>
          WITH THE FIXES
        </text>
        {FIXES.map((t, i) => (
          <Row key={t} x={1032} y={330 + i * 96} text={t} kind="check" size={42} p={ramp(f, w + 2 + i * 5, w + 11 + i * 5)} mark={ramp(f, w + 12 + i * 5, w + 24 + i * 5)} />
        ))}
      </Svg>
    </Navy>
  );
};

/** 125: ten in the morning, the flare again; radios drop out, flights reroute. */
const Shot125: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(125);
  const flare = at(125, "S194:flare");
  const b = beatAt(125, 0);
  const drop = at(125, "S195:drop");
  const fl = at(125, "S196:Flights");
  const rr = at(125, "S196:reroute");
  const cam = camAt({ position: [10, 2, 40], target: [10, 0, 0], fov: 40 }, { position: [10.8, 2.2, 38.6], target: [10, 0, 0], fov: 40 }, L, f);
  const spin = 0.1 + f * 0.0005;
  const flash = ramp(f, flare - 10, flare + 2) * (1 - 0.7 * ramp(f, flare + 18, flare + 64));
  const [fx, fy] = toScreen(cam, flareSite(10, spin));
  const mp = ramp(f, fl - 5, fl + 6);
  const t = interpolate(f, [fl, L + 30], [0, 1], C);
  const K = 580 / 1920;
  const q = (a: [number, number], c: [number, number], bb: [number, number], u: number): [number, number] => [(1 - u) * (1 - u) * a[0] + 2 * u * (1 - u) * c[0] + u * u * bb[0], (1 - u) * (1 - u) * a[1] + 2 * u * (1 - u) * c[1] + u * u * bb[1]];
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={cam} sun={[0, 0, 1]} bg="#05070f">
        <Stars />
        <Sun flash={flash} t={f / 30} spin={spin} />
      </SpaceCanvas>
      <TagAt a={flare - 3} x={fx + 60} y={fy - 150} text="THE FLARE" size={44} />
      <div style={{ position: "absolute", left: 1230, top: 196, width: 580, height: 150, background: "rgba(3,8,20,0.88)", border: `4px solid ${INK}`, boxSizing: "border-box", opacity: ramp(f, b - 4, b + 6) }}>
        <svg width={160} height={142} viewBox="-80 -80 160 142" style={{ position: "absolute", left: 6, top: 0 }}>
          <RadioIcon x={0} y={12} s={1.25} off={ramp(f, drop, drop + 12)} color={ramp(f, drop, drop + 12) > 0.5 ? "#8a93a8" : INK} />
        </svg>
        <div style={{ position: "absolute", left: 170, top: 48, ...mono, fontSize: 36, letterSpacing: 3, color: INK, opacity: ramp(f, drop - 2, drop + 8) }}>RADIOS DROP OUT</div>
      </div>
      <div style={{ position: "absolute", left: 1230, top: 380, width: 580, height: 310, overflow: "hidden", border: `4px solid ${INK}`, boxSizing: "border-box", opacity: mp }}>
        <div style={{ position: "absolute", left: 0, top: -10, width: 1920, height: 1080, transform: `scale(${K})`, transformOrigin: "0 0" }}>
          <GeoMap view={VIEWS.atlantic}>
            {(v) => {
              const A = proj(v, -74, 40.7);
              const B = proj(v, -0.5, 51.5);
              const N = proj(v, -40, 70);
              const S2 = proj(v, -36, 30);
              const P = q(A, S2, B, t);
              const P2 = q(A, S2, B, Math.min(1, t + 0.01));
              const rot = (Math.atan2(P2[1] - P[1], P2[0] - P[0]) * 180) / Math.PI + 90;
              return (
                <>
                  <path d={`M ${A} Q ${N} ${B}`} fill="none" stroke="#9fb0c8" strokeWidth={12} strokeDasharray="30 26" opacity={0.9 - 0.5 * ramp(f, rr - 4, rr + 10)} />
                  <path d={`M ${A} Q ${S2} ${B}`} fill="none" stroke={GIC} strokeWidth={14} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, rr - 6, rr + 16)} />
                  <circle cx={A[0]} cy={A[1]} r={20} fill={INK} stroke={OUT} strokeWidth={6} />
                  <circle cx={B[0]} cy={B[1]} r={20} fill={INK} stroke={OUT} strokeWidth={6} />
                  <PlaneIcon x={P[0]} y={P[1]} s={2.3} rot={rot} />
                </>
              );
            }}
          </GeoMap>
        </div>
        <div style={{ position: "absolute", left: 12, top: 10, ...mono, fontSize: 32, letterSpacing: 3, color: INK, background: "rgba(3,8,20,0.85)", padding: "4px 14px", opacity: ramp(f, rr - 2, rr + 8) }}>FLIGHTS REROUTE</div>
      </div>
      <RClock time="10:04 a.m." tplus="T+0:00" />
    </AbsoluteFill>
  );
};

/** 126: lunch, the forecast; maintenance canceled, slack added. */
const Shot126: React.FC = () => {
  const f = useCurrentFrame();
  const fc = at(126, "S197:forecast");
  const can = at(126, "S198:cancel");
  const slack = at(126, "S198:add");
  const load = 0.8 - 0.3 * ramp(f, slack, slack + 26);
  const green = ramp(f, slack + 8, slack + 24);
  const bx = 1250;
  const by = 250;
  const bh = 250;
  return (
    <AbsoluteFill>
      <Console frame={f}>
        <g opacity={ramp(f, fc - 3, fc + 8)}>
          <CloudIcon x={880} y={182} s={0.42} />
          <text x={925} y={196} fontFamily={MONO} fontWeight={600} fontSize={38} fill={INK} letterSpacing={6}>
            FORECAST
          </text>
        </g>
      </Console>
      <Binder x={770} y={398} s={0.8} label="X" open={1} p={ramp(f, 4, 14)} lines={["STORM PROCEDURE", "1 · MAINTENANCE CANCELED", "2 · SLACK ADDED"]} lineP={(i) => (i === 0 ? 1 : i === 1 ? ramp(f, can - 2, can + 8) : ramp(f, slack - 2, slack + 8))} />
      <Svg>
        <Chk x={990} y={335} p={ramp(f, can + 10, can + 20)} s={0.7} />
        <Chk x={990} y={384} p={ramp(f, slack + 10, slack + 20)} s={0.7} />
        <g opacity={ramp(f, 6, 16)}>
          <rect x={bx} y={by} width={130} height={bh} rx={6} fill="#05080d" stroke={INK} strokeWidth={4} />
          <rect x={bx + 10} y={by + bh - 10 - (bh - 20) * load} width={110} height={(bh - 20) * load} fill={colors.amber} />
          <rect x={bx + 10} y={by + bh - 10 - (bh - 20) * load} width={110} height={(bh - 20) * load} fill={OK} opacity={green} />
          <line x1={bx - 8} x2={bx + 138} y1={by + bh - 10 - (bh - 20) * 0.9} y2={by + bh - 10 - (bh - 20) * 0.9} stroke={RED} strokeWidth={4} strokeDasharray="8 6" />
          <text x={bx + 150} y={by + bh - (bh - 20) * 0.9} fontFamily={MONO} fontWeight={600} fontSize={26} fill={RED} letterSpacing={2}>
            LIMIT
          </text>
          <text x={bx + 65} y={by + bh + 38} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={26} fill={INK} letterSpacing={3}>
            LINE LOADING
          </text>
        </g>
      </Svg>
      <RClock time="12:30 p.m." tplus="T+2:26" />
    </AbsoluteFill>
  );
};

/** 127: three forty, the compass locks south; fifteen minutes. */
const Shot127: React.FC = () => {
  const f = useCurrentFrame();
  const south = at(127, "S199:south");
  const fif = at(127, "S200:Fifteen");
  const lock = ramp(f, south - 4, south + 8);
  const deg = (40 + 28 * Math.sin(f / 2.6)) * (1 - lock) + 180 * lock + 1.2 * Math.sin(f / 3) * lock;
  return (
    <Navy>
      <Svg>
        <Compass x={800} y={440} r={205} deg={deg} pin={ramp(f, south + 8, south + 14)} hot={lock} />
        <WarnBar x={1150} y={420} w={620} frac={0.25} label="WARNING TIME" value="15 MIN" color={colors.gold} p={ramp(f, fif - 4, fif + 6)} valueP={ramp(f, fif, fif + 8)} />
      </Svg>
      <RClock time="3:40 a.m." tplus="T+17:36" />
    </Navy>
  );
};

/** 128: the long lines are already off; the blockers stop the gold current at the neutrals. */
const Shot128: React.FC = () => {
  const f = useCurrentFrame();
  const off = at(128, "S201:already");
  const blk = at(128, "S202:blockers");
  const job = at(128, "S202:job");
  const mins = 1056 + 20 * interpolate(f, [blk - 18, blk - 2], [0, 1], C);
  return (
    <Navy>
      <GridLine frame={f} open={1} blockers={1} gic={ramp(f, blk - 6, blk + 16)} ac={1}>
        <Chk x={GRID_T1 + 70} y={648} p={ramp(f, job - 4, job + 8)} />
        <Chk x={GRID_T2 + 70} y={648} p={ramp(f, job, job + 12)} />
      </GridLine>
      <TagAt a={off - 3} x={960} y={236} anchor="center" text="LONG LINES ALREADY OFF" size={40} color={INK} />
      <TagAt a={blk - 2} x={960} y={560} anchor="center" text="BLOCKERS WORKING" size={40} color={OK} />
      <RClock time={clockText(mins)} tplus={tplusText(mins)} />
    </Navy>
  );
};
const GRID_T1 = 470;
const GRID_T2 = 1450;

const TOWN_CAM: CameraSpec = { position: [6, 3.2, 46], target: [0, 16, -40], fov: 46 };

/** 129: four o'clock: red and green from Maine to Mexico, and every window and streetlight still on. */
const Shot129: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(129);
  const sky = at(129, "S203:sky");
  const red = at(129, "S203:red");
  const cam = camAt(TOWN_CAM, { position: [4.5, 3.3, 43.5], target: [0, 16, -40], fov: 46 }, L, f);
  return (
    <AbsoluteFill>
      <Town frame={f * 2} camera={cam} lights={1} porch={1} glow={1} aurora={ramp(f, sky - 14, sky + 26)} rise={ramp(f, sky - 14, sky + 34)} red={0.85 * ramp(f, red - 10, red + 14)} />
      <TagAt a={red - 3} x={1850} y={64} anchor="right" text="RED AND GREEN FROM MAINE TO MEXICO" size={36} color={INK} />
      <RClock time="4:00 a.m." tplus="T+17:56" />
    </AbsoluteFill>
  );
};

/** 130: satellites climb, a few are lost; then a tractor parked by its barn under the glow. */
const Shot130: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(130);
  const few = at(130, "S205:few");
  const b = beatAt(130, 0);
  const park = at(130, "S206:park");
  const x = ramp(f, b - 7, b + 5);
  const camS = camAt({ position: [0, 14, 30], target: [0, 2, 0], fov: 40 }, { position: [2, 14.5, 29], target: [0, 2, 0], fov: 40 }, b, f);
  const camT = camAt({ position: [-50, 2.4, 17], target: [-65, 5, -6], fov: 40 }, { position: [-51.5, 2.4, 15.5], target: [-65, 5, -6], fov: 40 }, L - b, f - b);
  const sun: V3 = [-0.3, 0.1, -1];
  return (
    <AbsoluteFill style={{ background: "#05070f" }}>
      {x < 1 ? (
        <AbsoluteFill style={{ opacity: 1 - x }}>
          <SpaceCanvas camera={camS} sun={sun}>
            <Stars />
            <Earth spin={spinFor(-95) + f * 0.0006} sun={sun}>
              <AuroraRing lat={45} t={f / 30} red={0.8} />
            </Earth>
            <OrbitDots t={f / 30} climb={ramp(f, 12, 70)} puff={ramp(f, 12, 28) * (1 - ramp(f, 56, 86))} lost={ramp(f, few, few + 30)} />
          </SpaceCanvas>
          <TagAt a={2} x={1850} y={64} anchor="right" text="SATELLITES CLIMB" size={40} color={INK} />
          <TagAt a={few - 2} x={1850} y={150} anchor="right" text="A FEW ARE LOST" size={40} color={INK} />
        </AbsoluteFill>
      ) : null}
      {x > 0 ? (
        <AbsoluteFill style={{ opacity: x }}>
          <Town frame={f * 2} camera={camT} lights={1} porch={1} aurora={1} red={0.85} tractor={1}>
            <pointLight position={[-58, 6, 8]} intensity={220} distance={40} color="#ffd89a" />
          </Town>
          <TagAt a={park - 3} x={1850} y={64} anchor="right" text="TRACTORS PARKED FOR A DAY" size={40} color={INK} />
        </AbsoluteFill>
      ) : null}
      <RClock time="4:00 a.m." tplus="T+17:56" />
    </AbsoluteFill>
  );
};

/** A TV showing last night's aurora pictures (2D inset). */
const TvInset: React.FC<{ x: number; y: number; p: number; frame: number }> = ({ x, y, p, frame }) => (
  <g transform={`translate(${x} ${y + (1 - p) * 16})`} opacity={p}>
    <defs>
      <linearGradient id="f131-au" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#e2483b" stopOpacity={0} />
        <stop offset="0.3" stopColor="#e2483b" stopOpacity={0.75} />
        <stop offset="0.72" stopColor="#4be38a" stopOpacity={0.95} />
        <stop offset="1" stopColor="#4be38a" stopOpacity={0} />
      </linearGradient>
      <clipPath id="f131-clip">
        <rect x={-250} y={-142} width={500} height={264} rx={4} />
      </clipPath>
    </defs>
    <rect x={-20} y={150} width={40} height={30} fill="#2a2f3a" stroke={OUT} strokeWidth={4} />
    <rect x={-110} y={176} width={220} height={14} rx={5} fill="#2a2f3a" stroke={OUT} strokeWidth={4} />
    <rect x={-270} y={-162} width={540} height={318} rx={14} fill="#1c2029" stroke={OUT} strokeWidth={6} />
    <g clipPath="url(#f131-clip)">
      <rect x={-250} y={-142} width={500} height={264} fill="#070d1f" />
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <rect key={i} x={-236 + i * 80} y={-150 + (i % 2) * 14} width={64} height={210} fill="url(#f131-au)" opacity={0.75 + 0.25 * Math.sin(frame / 11 + i * 1.7)} transform={`skewX(${9 * Math.sin(frame / 24 + i)})`} />
      ))}
      <path d="M -250 70 Q -150 30 -60 62 Q 40 20 130 56 Q 200 36 250 60 L 250 122 L -250 122 Z" fill="#05080f" />
      <path d="M -150 84 L -150 58 L -128 42 L -106 58 L -106 84 Z" fill="#0b101c" />
      <rect x={-136} y={62} width={12} height={10} fill="#f4b860" />
      <rect x={-250} y={84} width={500} height={38} fill="#b23326" />
      <rect x={-236} y={96} width={150} height={14} rx={3} fill="#fff" opacity={0.92} />
      <rect x={-70} y={96} width={230} height={14} rx={3} fill="#fff" opacity={0.55} />
    </g>
    <rect x={-250} y={-142} width={500} height={264} rx={4} fill="none" stroke="#3d4a6b" strokeWidth={3} />
  </g>
);

const MORNING_SKY = "linear-gradient(180deg, #5f86b8 0%, #9fc0dc 45%, #f3d9ae 80%, #f6c98a 100%)";

/** 131: morning over the same town: lights on, and the news is the pictures. */
const Shot131: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(131);
  const news = at(131, "S207:news");
  const pics = at(131, "S207:pictures");
  const cam = camAt({ position: [6, 3.2, 44], target: [-4, 5, -20], fov: 42 }, { position: [4, 3.1, 37], target: [-5, 4.6, -20], fov: 42 }, L, f);
  return (
    <AbsoluteFill>
      <Town frame={f} mood="morning" camera={cam} lights={1} tv={1} tractor={1} />
      <Svg>
        <TvInset x={1540} y={330} p={ramp(f, news - 6, news + 6)} frame={f} />
      </Svg>
      <TagAt a={pics - 3} x={1810} y={546} anchor="right" text="THE NEWS IS THE PICTURES" size={36} color={INK} />
      <RClock time="MORNING" a={2} />
    </AbsoluteFill>
  );
};

/** 132: boring is the goal; hold, music only. */
const Shot132: React.FC = () => {
  const f = useCurrentFrame();
  const is = at(132, "S208:is");
  const word = (t: string, p: number) => <span style={{ opacity: p, display: "inline-block", translate: `0 ${(1 - p) * 26}px`, margin: "0 22px" }}>{t}</span>;
  return (
    <AbsoluteFill style={{ background: MORNING_SKY }}>
      <Svg>
        <defs>
          <filter id="f132-blur" x="-20%" y="-50%" width="140%" height="200%">
            <feGaussianBlur stdDeviation="14" />
          </filter>
        </defs>
        {[[200, 250, 1.1], [1150, 170, 0.8], [1560, 640, 1.3], [520, 700, 0.9]].map(([cx, cy, s], i) => (
          <g key={i} transform={`translate(${cx + f * (0.5 + i * 0.12)} ${cy}) scale(${s})`} filter="url(#f132-blur)" fill="#fff" opacity={0.55}>
            <ellipse cx={0} cy={0} rx={190} ry={34} />
            <ellipse cx={-50} cy={-26} rx={90} ry={30} />
            <ellipse cx={70} cy={-18} rx={70} ry={24} />
          </g>
        ))}
      </Svg>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 430, translate: "0 -50%", textAlign: "center", ...serif, fontSize: 148, letterSpacing: 4, color: "#12203a", whiteSpace: "nowrap", scale: String(1 + 0.03 * (f / shotLen(132))) }}>
        {word("BORING", ramp(f, 0, 8))}
        {word("IS THE GOAL", ramp(f, is - 2, is + 10))}
      </div>
      <RClock time="MORNING" />
    </AbsoluteFill>
  );
};

// =====================================================================
// Thanks for watching
// =====================================================================

/** 133: the Sun, calm, slowly turning; a new sunspot group comes around. */
const Shot133: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(133);
  const sunW = at(133, "S209:Sun");
  const cam = camAt({ position: [0, 2, 44], target: [0, 3.6, 0], fov: 40 }, { position: [0, 2, 41.5], target: [0, 3.6, 0], fov: 40 }, L, f);
  return (
    <AbsoluteFill style={{ opacity: ramp(f, 0, 8) }}>
      <SpaceCanvas camera={cam} sun={[0, 0, 1]} bg="#05070f">
        <Stars />
        <Sun t={f / 30} spin={-0.38 + f * 0.004} spots={0.55} spot2={1} />
      </SpaceCanvas>
      <Line text="THE SUN WILL DO THIS AGAIN" p={ramp(f, sunW - 2, sunW + 12)} y={170} size={84} />
    </AbsoluteFill>
  );
};

/** 134: the console at dawn: an empty chair, a quiet wall display, a coffee cup. */
const Shot134: React.FC = () => {
  const f = useCurrentFrame();
  const ppl = at(134, "S211:people");
  const nev = at(134, "S211:never");
  const calm = Array.from({ length: 61 }, (_, i) => `${i ? "L" : "M"}${400 + i * 18.6} ${(505 + 5 * Math.sin(i * 0.5 - f / 14) + 2 * Math.sin(i * 1.3 + f / 9)).toFixed(1)}`).join(" ");
  return (
    <AbsoluteFill>
      <Console frame={f} dawn={1} cup>
        <path d={calm} fill="none" stroke={AC} strokeWidth={4} opacity={0.6} />
        <line x1={400} x2={1516} y1={505} y2={505} stroke="rgba(233,241,251,0.16)" strokeWidth={3} strokeDasharray="4 12" />
        <text x={960} y={290} textAnchor="middle" fontFamily={SERIF} fontWeight={700} fontSize={62} fill={INK} letterSpacing={2} opacity={ramp(f, ppl - 4, ppl + 10)}>
          THE PEOPLE WHOSE JOB IS
        </text>
        <text x={960} y={390} textAnchor="middle" fontFamily={SERIF} fontWeight={700} fontSize={62} fill={colors.gold} letterSpacing={2} opacity={ramp(f, nev - 12, nev + 4)}>
          THAT YOU NEVER HEAR ABOUT IT
        </text>
      </Console>
    </AbsoluteFill>
  );
};

/** 135: like and subscribe, with clicks on the narration's words. */
const Shot135: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(135);
  const sub = at(135, "S212:subscribe");
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: interpolate(f, [0, 6, d - 8, d], [0, 1, 1, 0], C) }}>
        <LikeSubscribe g={f + 14} clicks={[at(135, "S212:like") + 14, sub + 14, sub + 30]} title="WAS THIS USEFUL?" />
      </AbsoluteFill>
    </Navy>
  );
};

/** 136: the comment card, in its own hold after "please like and subscribe" (comment.mp3 is placed by SolarStormVideo). */
const Shot136: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(136);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: interpolate(f, [0, 6, d - 10, d], [0, 1, 1, 0], C) }}>
        <CommentCard g={f - (COMMENT_END_FROM - shotByNumber(136).from)} />
      </AbsoluteFill>
    </Navy>
  );
};

/** The end card's lettering (f = frame in shot 137). Also drawn over the 3D picture by the remake (../Remake.tsx). */
export const Shot137Lettering: React.FC<{ f: number }> = ({ f }) => {
  const thanks = at(137, "S213");
  const out = ramp(f, thanks + 90, thanks + 130);
  const shadow = "0 4px 18px rgba(0,0,0,0.8)";
  return (
    <div style={{ position: "absolute", left: 640, width: 1210, top: 220, textAlign: "center", opacity: 1 - out }}>
      <div style={{ ...serif, fontSize: 66, lineHeight: 1.15, color: colors.white, letterSpacing: 3, textShadow: shadow, opacity: ramp(f, 4, 18) }}>
        WHAT IF A SOLAR SUPERSTORM
        <br />
        HIT TOMORROW?
      </div>
      <div style={{ ...mono, fontSize: 30, color: SCN_BLUE, letterSpacing: 5, marginTop: 34, textShadow: shadow, opacity: ramp(f, 14, 28) }}>SCENARIO: EVERY STEP HAS A REAL DATE</div>
      <div style={{ ...serif, fontSize: 54, color: colors.white, letterSpacing: 4, marginTop: 56, textShadow: shadow, opacity: ramp(f, thanks + 2, thanks + 16) }}>THANKS FOR WATCHING</div>
    </div>
  );
};

/** 137: thanks for watching; then quiet end-screen space (Earth at the left, center and right clear) while the music fades. */
const Shot137: React.FC = () => {
  const f = useCurrentFrame();
  const end = shotLen(137);
  const sun: V3 = [-0.3, 0.1, -1];
  const cam = camAt({ position: [20, 12, 46], target: [20, 1, 0], fov: 40 }, { position: [22, 12.6, 44], target: [20.6, 1, 0], fov: 40 }, end, f);
  return (
    <AbsoluteFill style={{ background: "#05070f" }}>
      <AbsoluteFill style={{ opacity: interpolate(f, [0, 12, end - 70, end - 10], [0, 1, 1, 0], C) }}>
        <SpaceCanvas camera={cam} sun={sun} bg="#05070f">
          <Stars />
          <Earth spin={spinFor(-95) + f * 0.0004} sun={sun}>
            <AuroraRing lat={64} t={f / 30} red={0.3} o={0.75} />
          </Earth>
        </SpaceCanvas>
        <Shot137Lettering f={f} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
const SCN_BLUE = "#7fb6ff";

export const SHOTS_F: Record<number, React.FC> = {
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
};
