import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { Beam, COLORADO, Constellation, DAY, Dish, Earth, GLONASS, GPS, GpsSat, satCount, satPos, SignalRings, SpaceCanvas, spinFor, Stars, surface, wideCam } from "../three/Orbit";
import type { Layout, V3 } from "../three/Orbit";
import { colors, fonts } from "../theme";
import { at, beatAt, ramp, shotLen } from "./common";
import { CapR, ClockFace, Console, DayBar, DishSite, Dusk, ErrorGraph, Flow, INK, mono, Navy, OK, OUT, REAL, RealBg, RealFrame, RealTag, RED, SIG, Svg, WARN } from "./kit";

/*
 * Part B: shots 26–47, "Day 0: the upload nobody caught".
 * 26–30 SCENARIO (day 0): the old satellite retired, the ground software trips, the error graph, the uploads going out.
 * 31–40 REAL · 2016: the U.S. GPS timing anomaly (36 is the neutral meeting-room joke; 40 hands back to the scenario on its beat).
 * 41–47 REAL · 2014: Russia's GLONASS (three gold rings, so it does not read as GPS).
 * No people: empty chairs, a desk phone. Quotes are word for word from research.md.
 */

const MONO = "IBM Plex Mono";
const SERIF = "EB Garamond";
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const GOLD_RING = "#e8c15a";
/** Background of the REAL 3D shots: warm dark instead of the scenario's blue space. */
const REAL_SPACE = "radial-gradient(ellipse at 50% 45%, #2b2417 0%, #0c0a07 72%)";

type Cam = { position: V3; target: V3; fov: number };
/** Screen position (video px) of a 3D point for a camera. */
const projPx = (cam: Cam, p: V3): [number, number] => {
  const c = new THREE.PerspectiveCamera(cam.fov, 16 / 9, 0.1, 4000);
  c.position.set(...cam.position);
  c.lookAt(...cam.target);
  c.updateMatrixWorld(true);
  const v = new THREE.Vector3(...p).project(c);
  return [(v.x + 1) * 960, (1 - v.y) * 540];
};
const unit = (v: V3): V3 => {
  const n = Math.hypot(...v) || 1;
  return [v[0] / n, v[1] / n, v[2] / n];
};
const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
/** Satellites of a layout ordered by how far they sit toward `dir` at time t. */
const towards = (L: Layout, t: number, dir: V3) => {
  const d = unit(dir);
  return Array.from({ length: satCount(L) }, (_, i) => i).sort((a, b) => dot(unit(satPos(b, t, L)), d) - dot(unit(satPos(a, t, L)), d));
};

/** Small rings leaving a satellite toward the Earth (its "ping") in the wide view. */
const Ping: React.FC<{ from: V3; t: number; o: number; color?: string }> = ({ from, t, o, color = colors.sig }) => {
  const dir = unit([-from[0], -from[1], -from[2]]);
  const q = useMemo(() => new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), new THREE.Vector3(...dir)), [dir[0], dir[1], dir[2]]); // eslint-disable-line react-hooks/exhaustive-deps
  if (o < 0.01) return null;
  return (
    <group>
      {[0, 1, 2, 3].map((k) => {
        const u = (((t * 0.5 + k / 4) % 1) + 1) % 1;
        const d = 1.6 + u * 9;
        return (
          <mesh key={k} position={[from[0] + dir[0] * d, from[1] + dir[1] * d, from[2] + dir[2] * d]} quaternion={q}>
            <torusGeometry args={[0.5 + u * 2.4, 0.09, 6, 40]} />
            <meshBasicMaterial color={color} transparent opacity={(1 - u) * 0.9 * o} />
          </mesh>
        );
      })}
    </group>
  );
};

/** A small HTML tag pinned to a screen point (for labels on 3D objects). */
const Pinned: React.FC<{ x: number; y: number; text: string; p: number; color?: string; fill?: boolean; size?: number; anchor?: "left" | "right" }> = ({ x, y, text, p, color = INK, fill, size = 30, anchor = "left" }) =>
  p < 0.01 ? null : (
    <div style={{ position: "absolute", left: x, top: y, translate: `${anchor === "right" ? "-100%" : "0"} -50%`, opacity: p, scale: String(1.25 - 0.25 * p), transformOrigin: anchor === "right" ? "right center" : "left center", ...mono, fontSize: size, letterSpacing: 3, whiteSpace: "nowrap", color: fill ? "#fff" : color, background: fill ? color : "rgba(3,8,20,0.88)", border: `3px solid ${color}`, padding: "4px 14px" }}>{text}</div>
  );

/** The big gold REAL card (chapter-style): "REAL" and a date block that opens at frame b. */
const BigReal: React.FC<{ a: number; b: number; date: string; y?: number; size?: number }> = ({ a, b, date, y = 450, size = 112 }) => {
  const f = useCurrentFrame();
  const p = ramp(f, a, a + 10);
  const q = ramp(f, b, b + 12);
  if (p < 0.002) return null;
  const ls = 6;
  const dateW = date.length * (size * 0.6 + ls) + 76;
  return (
    <div style={{ position: "absolute", left: 960, top: y + (1 - p) * -60 + Math.sin(f / 26) * 3, translate: "-50% -50%", opacity: p, display: "flex", alignItems: "stretch", boxShadow: "14px 16px 0 rgba(0,0,0,0.5)", whiteSpace: "nowrap" }}>
      <div style={{ ...mono, fontSize: size, letterSpacing: 10, lineHeight: 1.2, background: colors.ink, color: REAL, padding: "10px 34px 10px 44px", border: `6px solid ${REAL}` }}>REAL</div>
      <div style={{ width: dateW * q, overflow: "hidden", background: REAL, borderTop: `6px solid ${REAL}`, borderBottom: `6px solid ${REAL}` }}>
        <div style={{ ...mono, fontSize: size, letterSpacing: ls, lineHeight: 1.2, color: colors.ink, padding: "10px 38px", width: dateW, boxSizing: "border-box", opacity: ramp(f, b + 3, b + 12) }}>{date}</div>
      </div>
    </div>
  );
};

/** A tiny satellite for the 2D rings (pointing outward along `rot` degrees). */
const Mini2D: React.FC<{ x: number; y: number; rot: number; bad: number; s?: number; pop?: number }> = ({ x, y, rot, bad, s = 1, pop = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s * (1 + 0.45 * pop)})`} stroke={OUT} strokeWidth={3} strokeLinejoin="round">
    <rect x={-29} y={-7} width={18} height={14} fill={bad > 0.5 ? "#7a5a22" : "#2f6fd6"} />
    <rect x={11} y={-7} width={18} height={14} fill={bad > 0.5 ? "#7a5a22" : "#2f6fd6"} />
    <rect x={-10} y={-12} width={20} height={24} rx={3} fill={bad > 0.5 ? WARN : "#f2f5fa"} />
  </g>
);

/** A clock whose amber wedge sweeps `hours` hours (of 12) by q; the gold hand runs as the minute hand. */
const HoursClock: React.FC<{ x: number; y: number; r: number; hours: number; q: number; color?: string }> = ({ x, y, r, hours, q, color = WARN }) => {
  const ang = (hours / 12) * Math.PI * 2 * q;
  const ex = x + Math.sin(ang) * r * 0.7;
  const ey = y - Math.cos(ang) * r * 0.7;
  return (
    <g>
      <ClockFace x={x} y={y} r={r} hm={(hours / 12) * q} t={((hours * q) % 1) * 60} />
      {q > 0.005 ? <path d={`M ${x} ${y} L ${x} ${y - r * 0.7} A ${r * 0.7} ${r * 0.7} 0 ${ang > Math.PI ? 1 : 0} 1 ${ex.toFixed(1)} ${ey.toFixed(1)} Z`} fill={color} opacity={0.3} /> : null}
    </g>
  );
};

// =====================================================================
// 26 · DAY 0 · MONDAY
// =====================================================================

const S26: React.FC = () => {
  const f = useCurrentFrame();
  const monday = at(26, "S40");
  const big = 1 - ramp(f, 39, 54);
  return (
    <Dusk>
      <Svg>
        <g transform={`translate(${-f * 0.5} 0)`}>
          <DishSite x={1320} y={872} beam={0.75 * ramp(f, monday - 4, monday + 22)} lit={0.7 + 0.3 * Math.sin(f / 9)} />
        </g>
      </Svg>
      <DayBar day={0} a={2} big={big} />
    </Dusk>
  );
};

// =====================================================================
// 27, 30, 31 · the scenario's constellation, wide
// =====================================================================

const SPIN0 = spinFor(-100);
/** The old satellite: one that sits toward the camera's right at the start of shot 27. */
const OLD = towards(GPS, 1.5, [0.8, 0.45, 0.55])[0];
const gpsCam = (g: number): Cam => wideCam(0.2 + g * 0.0006, 92 - g * 0.012, 25);

const S27: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const retire = at(27, "S41:retire");
  const gone = ramp(f, retire, retire + 24);
  const cam = gpsCam(f);
  const spin = SPIN0 + f * 0.0003;
  const pos = satPos(OLD, t);
  const [px, py] = projPx(cam, pos);
  const find = ramp(f, 2, 14);
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={cam} sun={DAY}>
        <Stars />
        <Earth spin={spin} sun={DAY}>
          <Dish on={0.3} scale={2} />
        </Earth>
        <Constellation t={t} old={OLD} hi={(i) => (i === OLD ? find * (1 - 0.7 * gone) : 0)} show={(i) => (i === OLD ? 1 - 0.62 * gone : 1)} />
        <Ping from={pos} t={t} o={1 - gone} />
      </SpaceCanvas>
      <Svg>
        <circle cx={px} cy={py} r={lerp(90, 52, find)} fill="none" stroke={gone > 0.5 ? RED : colors.gold} strokeWidth={4} strokeDasharray="10 8" opacity={find * (0.9 - 0.3 * gone)} />
      </Svg>
      <Pinned x={px + 66} y={py - 44} text="IN SERVICE THE LONGEST" p={find * (1 - ramp(f, retire - 4, retire + 2))} />
      <Pinned x={px + 66} y={py - 44} text="RETIRED" p={ramp(f, retire + 2, retire + 10)} color={RED} fill size={36} />
      <DayBar day={0} />
      <CapR text="AN OLD SATELLITE IS RETIRED" a={8} />
    </AbsoluteFill>
  );
};

/** g of shot 30's first frame on the constellation's clock (which started with shot 27). */
const G30 = shotLen(27) + shotLen(28) + shotLen(29);
/** Upload order: the satellites highest over Colorado. */
const UP_ORDER = towards(GPS, (G30 + 80) / 30, surface(COLORADO, SPIN0 + (G30 + 80) * 0.0003, 1)).filter((i) => i !== OLD).slice(0, 6);
const upTimes = () => {
  const h0 = at(30, "S47:satellite");
  const h1 = at(30, "S47:next");
  const hits = [h0, h1, h1 + 26, h1 + 58, h1 + 92, h1 + 126];
  const starts = [6, h0 + 5, h1 + 5, h1 + 31, h1 + 63, h1 + 97];
  return { hits, starts };
};

/** The uploads going out, satellite by satellite. g = frames since shot 30 began (shot 31 continues it, dimmed). */
const UploadScene: React.FC<{ g: number }> = ({ g }) => {
  const { hits, starts } = upTimes();
  const G = G30 + g;
  const t = G / 30;
  const spin = SPIN0 + G * 0.0003;
  const from = surface(COLORADO, spin);
  const k = Math.max(0, starts.filter((s) => s <= g).length - 1);
  const st = (i: number) => {
    const j = UP_ORDER.indexOf(i);
    return j < 0 ? 0 : ramp(g, hits[j], hits[j] + 6);
  };
  const hi = (i: number) => {
    const j = UP_ORDER.indexOf(i);
    return j < 0 ? 0 : ramp(g, hits[j] - 2, hits[j] + 3) * (1 - ramp(g, hits[j] + 6, hits[j] + 22));
  };
  return (
    <SpaceCanvas camera={gpsCam(G)} sun={DAY}>
      <Stars />
      <Earth spin={spin} sun={DAY}>
        <Dish on={1} scale={2} />
      </Earth>
      <Constellation t={t} old={OLD} state={st} hi={hi} show={(i) => (i === OLD ? 0.38 : 1)} />
      <Beam from={from} to={satPos(UP_ORDER[k], t)} p={ramp(g, starts[k], Math.min(starts[k] + 22, hits[k] - 4))} o={k + 1 < starts.length ? 1 - ramp(g, starts[k + 1] - 5, starts[k + 1]) : 1} t={t * 1.6} bad={1} />
    </SpaceCanvas>
  );
};

const S30: React.FC = () => {
  const f = useCurrentFrame();
  const { hits } = upTimes();
  const n = hits.filter((h) => h <= f).length;
  return (
    <AbsoluteFill>
      <UploadScene g={f} />
      <DayBar day={0} />
      <CapR text="UPLOADS GO OUT ON SCHEDULE" a={6} />
      <CapR text={`SATELLITES UPLOADED: ${n}`} a={hits[0] - 6} y={150} size={34} color={WARN} />
    </AbsoluteFill>
  );
};

/** 31 · REAL · JANUARY 2016 over the dimmed orbit view. */
const S31: React.FC = () => {
  const f = useCurrentFrame();
  const here = at(31, "S48:here's");
  const dim = ramp(f, 0, 26);
  return (
    <AbsoluteFill>
      <UploadScene g={shotLen(30) + f} />
      <DayBar day={0} o={1 - ramp(f, 0, 10)} />
      <AbsoluteFill style={{ background: `rgba(24,18,8,${0.74 * dim})` }} />
      <RealFrame p={ramp(f, here - 8, here + 4)} />
      <BigReal a={here - 6} b={at(31, "S48:January") - 4} date="JANUARY 2016" />
    </AbsoluteFill>
  );
};

// =====================================================================
// 28 · the ground software trips
// =====================================================================

const S28: React.FC = () => {
  const f = useCurrentFrame();
  const trips = at(28, "S43:trips");
  const nums = at(28, "S43:numbers");
  const wrong = at(28, "S43:wrong");
  const y = 540;
  const bad = ramp(f, nums, nums + 8);
  return (
    <Navy>
      <Svg>
        <Flow p={ramp(f, 0, 10)} strike={ramp(f, 8, 26)} jolt={ramp(f, trips, trips + 26)} bad={bad} sent={f < wrong ? 0 : ((f - wrong) / 30) % 1} frame={f} y={y} />
        <g fontFamily={MONO} fontWeight={600} fontSize={30} letterSpacing={3} textAnchor="middle">
          <text x={330} y={y + 176} fill={RED} opacity={ramp(f, 20, 30)}>
            SAT 03: RETIRED
          </text>
          <text x={860} y={y + 152} fill={WARN} opacity={ramp(f, trips + 10, trips + 20)}>
            TRIPS OVER THE CHANGE
          </text>
          <text x={1420} y={y + 152} fill={WARN} opacity={bad}>
            NEXT BATCH: WRONG
          </text>
        </g>
        {/* the batch of numbers leaving the software box */}
        {f >= nums - 12 && f < nums + 30
          ? [0, 1, 2].map((k) => {
              const u = clamp01((f - (nums - 12) - k * 6) / 22);
              return u > 0 && u < 1 ? <rect key={k} x={lerp(1030, 1280, u) - 14} y={y - 46 + k * 34} width={28} height={16} fill={WARN} opacity={Math.sin(u * Math.PI)} /> : null;
            })
          : null}
      </Svg>
      <DayBar day={0} />
      <CapR text="THE GROUND SOFTWARE TRIPS" a={trips - 2} />
    </Navy>
  );
};

// =====================================================================
// 29 · starts small, grows
// =====================================================================

const S29: React.FC = () => {
  const f = useCurrentFrame();
  const small = at(29, "S45:starts");
  const grows = at(29, "S45:grows");
  const p = 0.04 + 0.26 * ramp(f, 4, small) + 0.2 * ramp(f, small, grows) + 0.5 * ramp(f, grows - 4, shotLen(29) + 6);
  const x0 = 360;
  const y0 = 790;
  return (
    <Navy>
      <Svg>
        <ErrorGraph p={p} x0={x0} y0={y0} h={450} labels={false} />
        <g fontFamily={MONO} fontWeight={600} letterSpacing={3}>
          <text x={x0 - 20} y={y0 - 450 - 44} fontSize={30} fill={INK}>
            ERROR
          </text>
          <text x={1590} y={y0 + 46} textAnchor="end" fontSize={30} fill={INK}>
            TIME
          </text>
          <text x={1560} y={y0 - 450 * 0.22 + 38} textAnchor="end" fontSize={28} fill={p > 0.532 ? RED : INK}>
            WHAT A RECEIVER CAN ABSORB
          </text>
        </g>
        <g fontFamily={MONO} fontWeight={600} fontSize={32} letterSpacing={3}>
          <text x={x0 + 60} y={y0 - 46} fill={SIG} opacity={ramp(f, at(29, "S44:Not") + 6, at(29, "S44:Not") + 16) * (1 - ramp(f, grows - 8, grows + 4))}>
            NOT WILDLY WRONG
          </text>
        </g>
      </Svg>
      <DayBar day={0} />
      <CapR text="STARTS SMALL · GROWS" a={small - 4} />
    </Navy>
  );
};

// =====================================================================
// 32 · REAL 2016 · the oldest satellite, close up
// =====================================================================

const S32: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const retired = at(32, "S49:retired");
  const quiet = ramp(f, retired, retired + 50);
  const rot: V3 = [0.2, 0.55 + t * 0.05, 0.1];
  const cam: Cam = { position: [9.5 - f * 0.012, 3.4 + f * 0.004, 16.5 - f * 0.014], target: [0.4, -1.9, 0], fov: 38 };
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={cam} sun={DAY} bg={REAL_SPACE}>
        <Stars />
        <GpsSat rotation={rot} worn={1} t={t} />
        <SignalRings rotation={rot} t={t} o={1 - quiet} />
      </SpaceCanvas>
      <RealFrame />
      <RealTag year="2016" text="THE OLDEST GPS SATELLITE IS RETIRED" />
      <Pinned x={1180} y={640} text="SIGNAL: OFF" p={ramp(f, retired + 40, retired + 50)} color={colors.off} size={34} />
      <CapR text="25 YEARS OLD" sub="LAUNCHED 1990" a={at(32, "S50:twenty-five") - 2} size={46} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 33 · REAL 2016 · the same diagram
// =====================================================================

const S33: React.FC = () => {
  const f = useCurrentFrame();
  const mis = at(33, "S51:mishandled");
  const badAt = at(33, "S51:bad");
  const going = at(33, "S51:going");
  const y = 430;
  const bad = ramp(f, badAt, badAt + 8);
  const qp = ramp(f, mis + 14, mis + 26);
  return (
    <RealBg>
      <Svg>
        <Flow p={ramp(f, 0, 10)} strike={ramp(f, 6, 24)} jolt={ramp(f, mis, mis + 26)} bad={bad} sent={f < going ? 0 : ((f - going) / 28) % 1} frame={f} y={y} />
        <g fontFamily={MONO} fontWeight={600} fontSize={30} letterSpacing={3} textAnchor="middle">
          <text x={330} y={y + 176} fill={INK} opacity={ramp(f, 18, 28)}>
            OLDEST: RETIRED
          </text>
          <text x={1420} y={y + 152} fill={WARN} opacity={bad}>
            BAD TIMING DATA
          </text>
        </g>
      </Svg>
      <div style={{ position: "absolute", left: 960, top: 742, translate: `-50% ${-50 + (1 - qp) * 12}%`, opacity: qp, rotate: "-0.5deg", background: colors.parchment, color: colors.ink, border: "2px solid #b8ab84", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", padding: "16px 44px 14px", textAlign: "center", whiteSpace: "nowrap" }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontStyle: "italic", fontSize: 50, lineHeight: 1.2 }}>
          <span style={{ backgroundImage: "linear-gradient(rgba(242,194,48,0.78), rgba(242,194,48,0.78))", backgroundRepeat: "no-repeat", backgroundSize: `${ramp(f, mis + 26, mis + 60) * 100}% 100%`, padding: "0 8px" }}>“an issue in the Global Positioning System ground software”</span>
        </div>
        <div style={{ ...mono, fontSize: 26, letterSpacing: 3, color: "#5a4a30", marginTop: 8 }}>U.S. AIR FORCE STATEMENT, JANUARY 2016</div>
      </div>
      <RealFrame />
      <RealTag year="2016" text="THE GROUND SOFTWARE" a={-20} />
    </RealBg>
  );
};

// =====================================================================
// 34 · REAL 2016 · 15 satellites, 8 hours
// =====================================================================

const ORDER31 = Array.from({ length: 31 }, (_, i) => (i * 7 + 3) % 31);

const S34: React.FC = () => {
  const f = useCurrentFrame();
  const q = ramp(f, 4, at(34, "S52:hours") + 6, 0, 1, (x) => x);
  const n = Math.min(15, Math.floor(q * 15.999));
  const cx = 620;
  const cy = 548;
  const r = 262;
  return (
    <RealBg>
      <Svg>
        <circle cx={cx} cy={cy} r={r} fill="none" stroke={SIG} strokeWidth={3} opacity={0.35} />
        {Array.from({ length: 31 }, (_, i) => {
          const a = (i / 31) * Math.PI * 2 + f * 0.0012;
          const rank = ORDER31.indexOf(i);
          const tHit = (rank + 0.5) / 15.999;
          const bad = rank < 15 && q >= tHit ? 1 : 0;
          const pop = rank < 15 ? clamp01(1 - Math.abs(q - tHit) * 30) : 0;
          return <Mini2D key={i} x={cx + Math.sin(a) * r} y={cy - Math.cos(a) * r} rot={(a * 180) / Math.PI} bad={bad} pop={pop} s={ramp(f, i * 0.4, 8 + i * 0.4)} />;
        })}
        <g fontFamily={MONO} fontWeight={600} textAnchor="middle" letterSpacing={3}>
          <text x={cx} y={cy + 40} fontSize={170} fill={WARN}>
            {n}
          </text>
          <text x={cx} y={cy + 96} fontSize={34} fill={INK}>
            SATELLITES
          </text>
        </g>
        <HoursClock x={1390} y={440} r={170} hours={8} q={q} />
        <g fontFamily={MONO} fontWeight={600} textAnchor="middle" letterSpacing={4}>
          <text x={1390} y={726} fontSize={78} fill={WARN}>
            {`${Math.round(q * 8)} HOURS`}
          </text>
          <text x={1390} y={784} fontSize={30} fill={INK} opacity={0.85}>
            OF ROUTINE UPLOADS
          </text>
        </g>
      </Svg>
      <RealFrame />
      <RealTag year="2016" text="15 SATELLITES · 8 HOURS" a={-20} />
    </RealBg>
  );
};

// =====================================================================
// 35 · REAL 2016 · 13 microseconds
// =====================================================================

const S35: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(35, 0);
  const th = at(35, "S53:thirteen");
  const num = Math.round(13 * ramp(f, th - 4, th + 10, 0, 1, (x) => x));
  const micro = ramp(f, at(35, "S53:microseconds") - 2, at(35, "S53:microseconds") + 8);
  const open = ramp(f, b - 6, b + 6);
  const DEC = "0.000013";
  const typed = Math.floor(ramp(f, b, b + 22, 0, DEC.length + 0.99, (x) => x));
  const label = ramp(f, at(35, "S54:millionths") - 2, at(35, "S54:millionths") + 8);
  const glow = 0.5 + 0.5 * Math.sin(f / 7);
  return (
    <RealBg>
      <div style={{ position: "absolute", left: 960, top: 500, translate: "-50% -50%", scale: String(ramp(f, 0, 10, 0.94, 1) + f * 0.00018), opacity: ramp(f, 0, 8), width: 1240, background: "#071022", border: `5px solid ${WARN}`, boxShadow: `14px 16px 0 rgba(0,0,0,0.5), 0 0 ${30 + 30 * glow}px rgba(242,165,49,${0.18 + 0.14 * glow})`, padding: "26px 50px 30px", boxSizing: "border-box", textAlign: "center", ...mono, color: INK }}>
        <div style={{ fontSize: 40, letterSpacing: 10, borderBottom: `3px solid ${WARN}`, paddingBottom: 10 }}>THE ERROR</div>
        <div style={{ display: "flex", justifyContent: "center", alignItems: "baseline", gap: 34, lineHeight: 1.15 }}>
          <span style={{ fontSize: 236, color: WARN, letterSpacing: 2, minWidth: 300, textAlign: "right" }}>{num}</span>
          <span style={{ fontSize: 84, letterSpacing: 4, opacity: micro, translate: `${(1 - micro) * 30}px 0` }}>MICROSECONDS</span>
        </div>
        <div style={{ height: 206 * open, overflow: "hidden" }}>
          <div style={{ borderTop: "3px solid rgba(233,241,251,0.3)", marginTop: 4, paddingTop: 10 }}>
            <div style={{ fontSize: 104, letterSpacing: 6, lineHeight: 1.15, whiteSpace: "pre" }}>
              {DEC.split("").map((ch, i) => (
                <span key={i} style={{ opacity: i < typed ? 1 : 0, color: i >= 6 ? WARN : "rgba(233,241,251,0.6)" }}>
                  {ch}
                </span>
              ))}
              <span style={{ opacity: typed > DEC.length - 1 ? 1 : 0, fontSize: 70 }}> s</span>
            </div>
            <div style={{ fontSize: 42, letterSpacing: 6, opacity: label, color: INK }}>13 MILLIONTHS OF A SECOND</div>
          </div>
        </div>
      </div>
      <RealFrame />
      <RealTag year="2016" text="THE ERROR" a={-20} />
    </RealBg>
  );
};

// =====================================================================
// 36 · the meeting room (neutral: no tag)
// =====================================================================

const Cup: React.FC<{ x: number; y: number; s?: number; f: number; k: number }> = ({ x, y, s = 1, f, k }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <ellipse cx={0} cy={4} rx={44} ry={10} fill="#3d2f20" opacity={0.6} />
    <path d="M -24 -46 L 24 -46 L 20 0 L -20 0 Z" fill={colors.parchment} stroke={OUT} strokeWidth={5} strokeLinejoin="round" />
    <path d="M 23 -36 Q 46 -34 44 -20 Q 42 -8 21 -10" fill="none" stroke={OUT} strokeWidth={5} />
    <ellipse cx={0} cy={-46} rx={24} ry={5} fill="#3a2414" stroke={OUT} strokeWidth={4} />
    {[0, 1].map((j) => {
      const u = (((f / 50 + j / 2 + k * 0.37) % 1) + 1) % 1;
      return <path key={j} d={`M ${-8 + j * 16} ${-58 - u * 46} q ${-8 + 7 * Math.sin(f / 9 + k + j)} -14 0 -26 q 8 -12 -2 -24`} fill="none" stroke="rgba(233,241,251,0.55)" strokeWidth={4} strokeLinecap="round" opacity={Math.sin(u * Math.PI) * 0.8} />;
    })}
  </g>
);

const S36: React.FC = () => {
  const f = useCurrentFrame();
  const z = 1 + f * 0.0006;
  // the second hand tries to tick and falls back
  const tick = 41 + 0.45 * Math.pow(Math.max(0, Math.sin((f / 30) * Math.PI * 2)), 6);
  // "...could have been an email": one envelope drops onto the table
  const mail = at(36, "S55:email") - 3;
  const mp = ramp(f, mail, mail + 9);
  return (
    <AbsoluteFill style={{ background: "#141b30" }}>
      <Svg>
        <g transform={`translate(960 420) scale(${z}) translate(-960 -420)`}>
          <rect x={-40} y={-40} width={2000} height={760} fill="#1c2540" />
          <rect x={-40} y={700} width={2000} height={420} fill="#111727" />
          <path d="M -40 700 H 1960" stroke="#2f3b5e" strokeWidth={8} />
          {/* a window with the blinds down */}
          <rect x={130} y={170} width={470} height={360} fill="#243152" stroke={OUT} strokeWidth={6} />
          {Array.from({ length: 11 }, (_, i) => (
            <rect key={i} x={140} y={182 + i * 31} width={450} height={20} fill="#aab7cf" opacity={0.5 + 0.08 * Math.sin(i * 1.7)} />
          ))}
          <path d="M 560 170 V 470" stroke="#d9dee8" strokeWidth={3} />
          {/* a whiteboard with an agenda nobody finished */}
          <rect x={1180} y={210} width={560} height={330} fill="#e9eef5" stroke={OUT} strokeWidth={6} />
          {[0, 1, 2, 3, 4].map((i) => (
            <g key={i}>
              <rect x={1220} y={252 + i * 54} width={26} height={26} fill="none" stroke="#2b3d5c" strokeWidth={5} />
              <rect x={1266} y={258 + i * 54} width={[330, 250, 380, 210, 300][i]} height={14} fill="#2b3d5c" opacity={0.55} />
              {i === 0 ? <path d="M 1224 264 l 8 10 l 14 -18" fill="none" stroke={RED} strokeWidth={6} strokeLinecap="round" /> : null}
            </g>
          ))}
          <rect x={1400} y={540} width={120} height={14} fill="#8a919a" stroke={OUT} strokeWidth={4} />
          {/* the wall clock */}
          <circle cx={890} cy={300} r={138} fill="#0b0f1a" />
          <ClockFace x={890} y={300} r={124} t={tick} hm={0.29} color="#14161c" face="#f4efe2" />
          {/* far-side chairs, empty */}
          {[330, 610, 890, 1170, 1450].map((x) => (
            <g key={x} stroke={OUT} strokeWidth={6} strokeLinejoin="round">
              <rect x={x - 80} y={540} width={160} height={190} rx={26} fill="#27304a" />
              <rect x={x - 62} y={560} width={124} height={60} rx={14} fill="#313c5c" stroke="none" />
            </g>
          ))}
          {/* the table */}
          <path d="M 200 716 L 1720 716 L 1900 850 L 20 850 Z" fill="#6b5238" stroke={OUT} strokeWidth={6} strokeLinejoin="round" />
          <path d="M 20 850 L 1900 850 L 1900 884 L 20 884 Z" fill="#4a3927" stroke={OUT} strokeWidth={6} strokeLinejoin="round" />
          <path d="M 420 740 L 1500 740" stroke="#7d6245" strokeWidth={5} opacity={0.6} />
          {/* papers, pens */}
          {[[470, 786, -8], [960, 800, 4], [1430, 782, 9]].map(([x, y, r], i) => (
            <g key={i} transform={`translate(${x} ${y}) rotate(${r}) skewX(-24)`} stroke={OUT} strokeWidth={4}>
              <rect x={-80} y={-26} width={160} height={52} fill="#f4efe2" />
              <path d="M -60 -10 H 40 M -60 6 H 56" stroke="#8a8371" strokeWidth={4} />
            </g>
          ))}
          {mp > 0 ? (
            <g transform={`translate(960 ${792 - (1 - mp) * 150}) rotate(${-5 + (1 - mp) * 14}) scale(${0.9 + 0.1 * mp})`} opacity={Math.min(1, mp * 3)}>
              <ellipse cx={0} cy={50} rx={112} ry={12} fill="#3d2f20" opacity={0.5 * mp} />
              <rect x={-104} y={-64} width={208} height={128} rx={8} fill="#f4efe2" stroke={OUT} strokeWidth={6} />
              <path d="M -104 -58 L 0 14 L 104 -58" fill="none" stroke={OUT} strokeWidth={6} strokeLinejoin="round" />
              <circle cx={104} cy={-64} r={26} fill={RED} stroke={OUT} strokeWidth={5} />
              <text x={104} y={-52} textAnchor="middle" fontSize={34} fontFamily={MONO} fontWeight={700} fill="#fff">1</text>
            </g>
          ) : null}
          <Cup x={640} y={800} f={f} k={0} />
          <Cup x={1180} y={780} s={0.92} f={f} k={1} />
          <Cup x={1620} y={822} s={1.05} f={f} k={2} />
          <Cup x={300} y={826} s={1.05} f={f} k={3} />
          {/* near-side chair backs */}
          {[520, 960, 1400].map((x) => (
            <rect key={x} x={x - 130} y={930} width={260} height={220} rx={40} fill="#1d2538" stroke={OUT} strokeWidth={6} />
          ))}
        </g>
      </Svg>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 46% 30%, rgba(255,226,170,0.10) 0%, rgba(0,0,0,0) 45%, rgba(3,6,14,0.5) 100%)" }} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 37 · REAL 2016 · the promise: 40 nanoseconds; 325 times past it
// =====================================================================

const S37: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(37, 0);
  const x0 = 170;
  const W = 1580;
  const z = ramp(f, b, b + 66);
  const range = Math.exp(lerp(Math.log(60), Math.log(13600), z));
  const X = (v: number) => x0 + (v / range) * W;
  const within = at(37, "S56:within");
  const forty = at(37, "S56:forty");
  const gP = ramp(f, within, forty + 12);
  const redP = ramp(f, b + 2, b + 68);
  const redV = Math.exp(lerp(Math.log(40), Math.log(13000), redP));
  const times = Math.round(redV / 40);
  const axisY = 716;
  const draw = ramp(f, 0, 16);
  return (
    <RealBg>
      <Svg>
        <g fontFamily={MONO} fontWeight={600} letterSpacing={2}>
          {/* grid: every 10, 100, 1000 billionths */}
          {[10, 100, 1000].map((step) => {
            const sp = (step / range) * W;
            const lo = clamp01((sp - 9) / 26) * draw;
            const to = clamp01((sp - 92) / 22) * draw;
            if (lo < 0.01) return null;
            const n = Math.min(170, Math.floor((range * 1.0) / step));
            return (
              <g key={step}>
                {Array.from({ length: n + 1 }, (_, k) => {
                  const v = k * step;
                  if (step < 1000 && k % 10 === 0 && (step * 10) / range * W > 35 && k > 0) return null;
                  const x = X(v);
                  if (x > x0 + W + 2) return null;
                  return (
                    <g key={k}>
                      <path d={`M ${x} 372 V ${axisY + 12}`} stroke={INK} strokeWidth={2} opacity={0.16 * lo} />
                      {to > 0.01 && (k > 0 || step === 10) && (sp > 150 || k % 2 === 0) ? (
                        <text x={x} y={axisY + 46} textAnchor="middle" fontSize={26} fill={INK} opacity={0.8 * to}>
                          {v.toLocaleString("en-US")}
                        </text>
                      ) : null}
                    </g>
                  );
                })}
              </g>
            );
          })}
          <path d={`M ${x0} ${axisY} H ${x0 + W * draw}`} stroke={INK} strokeWidth={5} strokeLinecap="round" />
          <text x={x0 + W} y={axisY + 92} textAnchor="end" fontSize={28} fill={INK} opacity={0.75 * draw} letterSpacing={4}>
            BILLIONTHS OF A SECOND
          </text>
          {/* the promise */}
          <rect x={x0} y={408} width={W} height={70} fill="#0f1830" stroke={INK} strokeWidth={3} opacity={0.45 * draw} />
          <rect x={x0} y={408} width={Math.max(gP > 0 ? 6 : 0, X(40 * gP) - x0)} height={70} fill={OK} />
          <text x={x0 + 26} y={390} fontSize={36} fill={OK} letterSpacing={3} opacity={ramp(f, forty - 4, forty + 8)}>
            PROMISED: 40 BILLIONTHS OF A SECOND
          </text>
          {/* the limit line */}
          <path d={`M ${X(40)} 330 V ${axisY}`} stroke={INK} strokeWidth={4} strokeDasharray="12 10" opacity={ramp(f, forty + 10, forty + 20)} />
          <text x={X(40) + 14} y={346} fontSize={30} fill={INK} letterSpacing={4} opacity={ramp(f, forty + 12, forty + 22) * (1 - ramp(f, b + 20, b + 40))}>
            THE LIMIT
          </text>
          {/* what happened */}
          {f >= b ? (
            <g>
              <rect x={x0} y={584} width={W} height={70} fill="#0f1830" stroke={INK} strokeWidth={3} opacity={0.45 * ramp(f, b, b + 8)} />
              <rect x={x0} y={584} width={X(redV) - x0} height={70} fill={RED} opacity={ramp(f, b, b + 6)} />
              <text x={x0 + 26} y={566} fontSize={36} fill="#ff8a7a" letterSpacing={3} opacity={ramp(f, b + 4, b + 14)}>
                JANUARY 2016: OFF BY 13 MICROSECONDS
              </text>
              <text x={X(redV) - 20} y={638} textAnchor="end" fontSize={54} fill="#fff" letterSpacing={3} opacity={ramp(f, b + 8, b + 16)}>
                {`${times.toLocaleString("en-US")} × THE LIMIT`}
              </text>
            </g>
          ) : null}
        </g>
      </Svg>
      <RealFrame />
      <RealTag year="2016" text="THE PROMISE: 40 NANOSECONDS" a={-20} />
      <CapR text="325 TIMES PAST THE LIMIT" red a={at(37, "S57:times") - 4} size={44} />
    </RealBg>
  );
};

// =====================================================================
// 38 · REAL 2016 · the operators didn't catch it
// =====================================================================

const S38: React.FC = () => {
  const f = useCurrentFrame();
  const ring = at(38, "S58:didn't");
  const on = f >= ring ? 0.5 + 0.5 * Math.sin((f - ring) * 0.9) : 0;
  const rp = ramp(f, ring, ring + 6);
  return (
    <AbsoluteFill>
      <Console frame={f} cup>
        <g fontFamily={MONO} fontWeight={600} letterSpacing={4}>
          <text x={960} y={292} textAnchor="middle" fontSize={44} fill={OK}>
            STATUS: NORMAL
          </text>
          {Array.from({ length: 30 }, (_, i) => {
            const c = i % 10;
            const r = Math.floor(i / 10);
            return <rect key={i} x={472 + c * 100} y={336 + r * 66} width={76} height={42} rx={5} fill={OK} opacity={0.62 + 0.3 * Math.sin(f / 11 + i * 1.3)} />;
          })}
        </g>
        {/* the desk phone (drawn over the desk) */}
      </Console>
      <Svg>
        <g transform={`translate(1310 792) rotate(${rp * Math.sin(f * 2.2) * 1.2})`} stroke={OUT} strokeWidth={5} strokeLinejoin="round">
          <path d="M -110 46 L -96 -18 H 96 L 110 46 Z" fill="#1d2333" />
          <rect x={-128} y={-44} width={256} height={34} rx={17} fill="#2a3044" />
          <rect x={-128} y={-50} width={56} height={46} rx={14} fill="#2a3044" />
          <rect x={72} y={-50} width={56} height={46} rx={14} fill="#2a3044" />
          {[0, 1, 2].map((i) => [0, 1, 2].map((j) => <rect key={`${i}${j}`} x={-58 + j * 26} y={0 + i * 13} width={16} height={7} fill="#4a5570" stroke="none" />))}
          <circle cx={62} cy={16} r={15} fill={on > 0.5 ? RED : "#4a2320"} />
        </g>
        {rp > 0.01
          ? [0, 1].map((k) => (
              <g key={k} fill="none" stroke={RED} strokeWidth={6} strokeLinecap="round" opacity={rp * on * (1 - k * 0.35)}>
                <path d={`M ${1160 - k * 30} ${716 - k * 8} q ${-22 - k * 6} 30 0 ${60 + k * 16}`} />
                <path d={`M ${1460 + k * 30} ${716 - k * 8} q ${22 + k * 6} 30 0 ${60 + k * 16}`} />
              </g>
            ))
          : null}
      </Svg>
      <AbsoluteFill style={{ background: "rgba(232,193,90,0.07)" }} />
      <RealFrame />
      <RealTag year="2016" text="THE CONTROL ROOM" a={-20} />
      <CapR text="THE OPERATORS DIDN'T CATCH IT" a={at(38, "S58:operators") + 6} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 39 · REAL 2016 · the technical review
// =====================================================================

const DocBar: React.FC<{ w: number }> = ({ w }) => <div style={{ height: 14, margin: "18px 0", background: "rgba(26,26,26,0.2)", width: `${w}%` }} />;

const S39: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 10);
  const hi = ramp(f, at(39, "S59:unaware") - 2, at(39, "S59:calling") + 4, 0, 1, (x) => x);
  return (
    <RealBg>
      <div style={{ position: "absolute", left: 960, top: 506, width: 1300, translate: `-50% ${-50 + (1 - p) * 5}%`, rotate: "-0.7deg", scale: String(1 + f * 0.00022), opacity: p, background: colors.parchment, color: colors.ink, padding: "32px 56px 30px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84", boxSizing: "border-box" }}>
        <div style={{ borderBottom: "3px solid #1a1a1a", paddingBottom: 10 }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 38, lineHeight: 1.1 }}>GPS Receiver Impact from the UTC Offset (UTCO) Anomaly of 25-26 January 2016</div>
          <div style={{ ...mono, fontSize: 26, letterSpacing: 3, color: "#5a4a30", marginTop: 8 }}>KOVACH, MENDICKI, POWERS, RENFRO · ION GNSS+ 2016</div>
        </div>
        <DocBar w={88} />
        <DocBar w={74} />
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontStyle: "italic", fontSize: 60, lineHeight: 1.2, margin: "14px 0" }}>
          <span style={{ backgroundImage: "linear-gradient(rgba(242,194,48,0.8), rgba(242,194,48,0.8))", backgroundRepeat: "no-repeat", backgroundSize: `${hi * 100}% 100%`, boxDecorationBreak: "clone", WebkitBoxDecorationBreak: "clone", padding: "2px 8px" }}>“…the operators were unaware of the problem until external user reports arrived…”</span>
        </div>
        <DocBar w={92} />
        <DocBar w={61} />
      </div>
      <RealFrame />
      <RealTag year="2016" text="THE TECHNICAL REVIEW" a={-20} />
    </RealBg>
  );
};

// =====================================================================
// 40 · 2016: positions right, time wrong. Ours: the other kind.
// =====================================================================

const S40: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(40, 0);
  const sw = ramp(f, b - 4, b + 10);
  const posP = ramp(f, at(40, "S60:positions") - 6, at(40, "S60:positions") + 6);
  const rightP = ramp(f, at(40, "S60:right") - 2, at(40, "S60:right") + 8);
  const timeP = ramp(f, at(40, "S61:time") - 8, at(40, "S61:time") + 4);
  const offP = ramp(f, at(40, "S61:off") - 2, at(40, "S61:off") + 6);
  const slide = ramp(f, b + 4, b + 110, 0, 1, (x) => 1 - Math.pow(1 - x, 2));
  const frame = ramp(f, 2, 14);
  const wrong = sw > 0.5;
  const leftCol = wrong ? WARN : OK;
  const tx = 470;
  const ty = 590;
  const px = tx + 330 * slide;
  const py = ty - 96 * slide + Math.sin(f / 6) * 3 * sw;
  return (
    <AbsoluteFill>
      <Navy />
      <AbsoluteFill style={{ opacity: 1 - sw }}>
        <RealBg />
      </AbsoluteFill>
      <Svg>
        <defs>
          <clipPath id="b40map">
            <rect x={190} y={262} width={700} height={420} rx={10} />
          </clipPath>
        </defs>
        {/* left: the position */}
        <g opacity={frame}>
          <rect x={180} y={252} width={720} height={560} rx={14} fill="#0f1830" stroke={posP > 0.5 ? leftCol : INK} strokeWidth={5} />
          <g clipPath="url(#b40map)" opacity={0.35 + 0.65 * posP}>
            <rect x={190} y={262} width={700} height={420} fill="#17233f" />
            {[
              [220, 290, 190, 120],
              [470, 290, 160, 120],
              [690, 290, 190, 120],
              [220, 470, 190, 190],
              [690, 470, 190, 100],
            ].map(([x, y, w, h], i) => (
              <rect key={i} x={x} y={y} width={w} height={h} fill={i === 3 ? "#1f3a33" : "#22304f"} />
            ))}
            <path d="M 190 440 H 890 M 440 262 V 682 M 660 262 V 682" stroke="#3a4a72" strokeWidth={26} fill="none" />
            <path d="M 190 440 H 890" stroke="#f2c230" strokeWidth={3} strokeDasharray="14 12" opacity={0.6} />
            <path d="M 470 610 C 560 600 610 640 700 590 S 840 600 890 570" stroke="#2c5a8a" strokeWidth={30} fill="none" opacity={0.8} />
          </g>
          {/* where it really is */}
          <circle cx={tx} cy={ty} r={20 + 3 * Math.sin(f / 8)} fill="none" stroke={OK} strokeWidth={5} strokeDasharray={wrong ? "8 7" : undefined} opacity={posP} />
          {sw > 0.02 ? <path d={`M ${tx} ${ty} L ${px} ${py}`} stroke={WARN} strokeWidth={5} strokeDasharray="12 10" opacity={sw} /> : null}
          <g transform={`translate(${px} ${py}) scale(${posP})`} opacity={posP}>
            <path d="M 0 0 L -36 -84 A 46 46 0 1 1 36 -84 Z" fill={leftCol} stroke={OUT} strokeWidth={6} strokeLinejoin="round" />
            <circle cx={0} cy={-102} r={17} fill={OUT} />
          </g>
          <g opacity={rightP * (1 - sw)} transform="translate(800 340)">
            <circle r={44} fill="#0f1830" stroke={OK} strokeWidth={6} />
            <path d="M -20 2 L -6 18 L 22 -16" fill="none" stroke={OK} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" />
          </g>
          <text x={540} y={768} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={50} letterSpacing={5} fill={INK} opacity={posP}>
            POSITIONS{" "}
            <tspan fill={leftCol} opacity={wrong ? sw : rightP}>
              {wrong ? "WRONG" : "RIGHT"}
            </tspan>
          </text>
        </g>
        {/* right: the time */}
        <g opacity={frame * (1 - 0.72 * sw)}>
          <rect x={1020} y={252} width={720} height={560} rx={14} fill="#0f1830" stroke={offP > 0.5 ? WARN : INK} strokeWidth={5} />
          <g opacity={0.35 + 0.65 * timeP}>
            <ClockFace x={1380} y={470} r={170} t={f / 30 + 7 + 13 * offP} hm={0.36} color={offP > 0.5 ? WARN : INK} hot={offP} />
          </g>
          <text x={1380} y={768} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={50} letterSpacing={5} fill={INK} opacity={timeP}>
            TIME{" "}
            <tspan fill={WARN} opacity={offP}>
              WRONG
            </tspan>
          </text>
        </g>
      </Svg>
      <RealFrame p={1 - sw} />
      <RealTag year="2016" text="THE TIMING ANOMALY" a={-20} out={b - 10} />
      <DayBar day={0} a={b + 2} />
      <CapR text="OURS: THE OTHER KIND" a={b + 2} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 41 · REAL · APRIL 2014
// =====================================================================

const S41: React.FC = () => {
  const f = useCurrentFrame();
  const april = at(41, "S64:April");
  return (
    <RealBg>
      <Svg>
        {/* three rings, turning slowly: the other system */}
        <g transform="translate(960 470)" fill="none" stroke={GOLD_RING} strokeWidth={4} opacity={0.3 * ramp(f, 0, 20)}>
          {[0, 1, 2].map((k) => (
            <g key={k} transform={`rotate(${k * 60 + f * 0.12})`}>
              <ellipse rx={470} ry={150} />
              {Array.from({ length: 8 }, (_, i) => {
                const a = (i / 8) * Math.PI * 2 + f * 0.008 + k;
                return <rect key={i} x={Math.cos(a) * 470 - 9} y={Math.sin(a) * 150 - 9} width={18} height={18} fill={GOLD_RING} stroke="none" />;
              })}
            </g>
          ))}
        </g>
      </Svg>
      <RealFrame />
      <BigReal a={4} b={april - 4} date="APRIL 2014" y={470} />
    </RealBg>
  );
};

// =====================================================================
// 42, 43, 44 · REAL 2014 · GLONASS
// =====================================================================

const GLO_SPIN = spinFor(92);
const gloCam = (g: number): Cam => wideCam(0.18 + g * 0.0007, 94 - g * 0.014, 27);
/** The satellite that carries the "where it is / where it says it is" labels in shot 44. */
const G44 = shotLen(42) + shotLen(43);
const GLO_MARK = towards(GLONASS, (G44 + 70) / 30, [1, 0.3, 0.1])[0];
const GHOST_BY = 0.24;

const GloScene: React.FC<{ g: number; show?: (i: number) => number; rings?: number; amber?: number; flash?: number; ghost?: number }> = ({ g, show, rings = 0.6, amber = 0, flash = 0, ghost = 0 }) => {
  const t = g / 30;
  return (
    <SpaceCanvas camera={gloCam(g)} sun={DAY} bg={REAL_SPACE}>
      <Stars />
      <Earth spin={GLO_SPIN + g * 0.0003} sun={DAY} />
      <Constellation t={t} layout={GLONASS} ringColor={GOLD_RING} rings={rings} state={() => amber} hi={() => flash} show={show} ghost={ghost} ghostBy={GHOST_BY} size={1.9} />
    </SpaceCanvas>
  );
};

const S42: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <GloScene g={f} rings={0.6 * ramp(f, 0, 16)} show={(i) => ramp(f, 3 + i * 1.3, 11 + i * 1.3)} />
      <RealFrame />
      <RealTag year="2014" text="RUSSIA'S SYSTEM: GLONASS" a={2} />
    </AbsoluteFill>
  );
};

const S43: React.FC = () => {
  const f = useCurrentFrame();
  const badAt = at(43, "S66:bad");
  const amber = ramp(f, badAt, badAt + 4);
  const flash = ramp(f, badAt, badAt + 3) * (1 - ramp(f, badAt + 5, badAt + 26));
  return (
    <AbsoluteFill>
      <GloScene g={shotLen(42) + f} amber={amber} flash={flash} />
      <AbsoluteFill style={{ background: `rgba(242,165,49,${0.16 * flash})` }} />
      <RealFrame />
      <RealTag year="2014" text="RUSSIA'S SYSTEM: GLONASS" a={-20} />
      <CapR text="EVERY SATELLITE · THE SAME MOMENT" a={badAt + 4} color={WARN} y={150} />
    </AbsoluteFill>
  );
};

const S44: React.FC = () => {
  const f = useCurrentFrame();
  const g = G44 + f;
  const ann = at(44, "S67:announced");
  const ghost = ramp(f, ann - 2, ann + 36) * (0.95 + 0.05 * Math.sin(f / 12));
  const cam = gloCam(g);
  const real = projPx(cam, satPos(GLO_MARK, g / 30, GLONASS));
  const said = projPx(cam, satPos(GLO_MARK, g / 30, GLONASS, GHOST_BY * ghost));
  const lp = ramp(f, ann + 30, ann + 40);
  const left = said[0] < real[0];
  return (
    <AbsoluteFill>
      <GloScene g={g} amber={1} ghost={ghost} />
      <Pinned x={real[0] + (left ? 34 : -34)} y={real[1]} text="WHERE IT IS" p={lp} anchor={left ? "left" : "right"} />
      <Pinned x={said[0] + (left ? -34 : 34)} y={said[1]} text="WHERE IT SAYS IT IS" p={lp} color={WARN} anchor={left ? "right" : "left"} />
      <div style={{ position: "absolute", right: 74, top: 142, ...mono, fontSize: 26, letterSpacing: 6, color: INK, opacity: 0.6 * ramp(f, ann + 10, ann + 24), textShadow: "0 2px 6px #000" }}>NOT TO SCALE</div>
      <RealFrame />
      <RealTag year="2014" text="RUSSIA'S SYSTEM: GLONASS" a={-20} />
      <CapR text="WRONG BY UP TO 120 MILES" a={at(44, "S67:hundred") - 6} color={WARN} size={44} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 45 · REAL 2014 · about 10 hours
// =====================================================================

const S45: React.FC = () => {
  const f = useCurrentFrame();
  const end = at(45, "S68:hours") + 2;
  const q = ramp(f, 2, end, 0, 1, (x) => x);
  const cx = 610;
  const cy = 540;
  const back = ramp(f, end + 14, end + 18);
  return (
    <RealBg>
      <Svg>
        <g transform={`translate(${cx} ${cy})`} fill="none" stroke={GOLD_RING} strokeWidth={3} opacity={0.6}>
          {[0, 1, 2].map((k) => (
            <ellipse key={k} rx={270} ry={100} transform={`rotate(${k * 60 + 30})`} />
          ))}
        </g>
        {Array.from({ length: 24 }, (_, i) => {
          const k = Math.floor(i / 8);
          const a = ((i % 8) / 8) * Math.PI * 2 + k * 0.5 + f * 0.004;
          const th = ((k * 60 + 30) * Math.PI) / 180;
          const ex = Math.cos(a) * 270;
          const ey = Math.sin(a) * 100;
          const ok = ramp(f, end + 1 + i * 0.5, end + 4 + i * 0.5);
          return <Mini2D key={i} x={cx + ex * Math.cos(th) - ey * Math.sin(th)} y={cy + ex * Math.sin(th) + ey * Math.cos(th)} rot={k * 60 + 30} bad={1 - ok} pop={ok * (1 - ramp(f, end + 4 + i * 0.5, end + 10 + i * 0.5))} s={1.05} />;
        })}
        <circle cx={cx} cy={cy} r={56} fill="#2a66b0" stroke={OUT} strokeWidth={5} />
        <path d={`M ${cx - 30} ${cy - 22} q 18 -14 34 -2 q 6 16 -10 24 q -18 2 -24 -22 Z M ${cx + 4} ${cy + 8} q 16 -4 20 12 q -8 16 -18 10 Z`} fill="#4f9a55" />
        <g transform={`translate(${cx + 290} ${cy - 230})`} opacity={back}>
          <circle r={50} fill="#0f1830" stroke={OK} strokeWidth={6} />
          <path d="M -22 2 L -7 20 L 25 -18" fill="none" stroke={OK} strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" />
        </g>
        <HoursClock x={1390} y={440} r={170} hours={10} q={q} />
        <g fontFamily={MONO} fontWeight={600} textAnchor="middle" letterSpacing={4}>
          <text x={1390} y={726} fontSize={78} fill={WARN}>
            {`${Math.round(q * 10)} HOURS`}
          </text>
          <text x={1390} y={784} fontSize={30} fill={INK} opacity={0.85}>
            EVERY SATELLITE WRONG
          </text>
        </g>
      </Svg>
      <RealFrame />
      <RealTag year="2014" text="ABOUT 10 HOURS" a={-20} />
    </RealBg>
  );
};

// =====================================================================
// 46 · REAL 2014 · no official explanation
// =====================================================================

const S46: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 9);
  return (
    <RealBg>
      <div style={{ position: "absolute", left: 960, top: 510, width: 900, height: 620, translate: `-50% ${-50 + (1 - p) * 5}%`, rotate: "0.8deg", scale: String(1 + f * 0.0006), opacity: p, background: colors.parchment, color: colors.ink, padding: "36px 60px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84", boxSizing: "border-box" }}>
        <div style={{ ...mono, fontSize: 36, letterSpacing: 10, borderBottom: "4px solid #1a1a1a", paddingBottom: 12, display: "flex", justifyContent: "space-between" }}>
          <span>STATEMENT</span>
          <span style={{ opacity: 0.5 }}>APRIL 2014</span>
        </div>
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <div key={i} style={{ height: 56, borderBottom: "2px solid rgba(26,26,26,0.22)", width: `${ramp(f, 4 + i * 4, 16 + i * 4) * 100}%`, position: "relative" }}>{i === 0 ? <div style={{ position: "absolute", left: 4, bottom: 8, width: 4, height: 38, background: colors.ink, opacity: Math.floor(f / 8) % 2 === 0 ? 0.85 : 0 }} /> : null}</div>
        ))}
        <div style={{ position: "absolute", left: 60, right: 60, bottom: 44, display: "flex", alignItems: "flex-end", gap: 20 }}>
          <span style={{ ...mono, fontSize: 28, letterSpacing: 4, color: "#5a4a30" }}>SIGNED</span>
          <div style={{ flex: 1, borderBottom: "4px solid #1a1a1a", height: 30, opacity: 0.8 }} />
        </div>
      </div>
      <RealFrame />
      <RealTag year="2014" text="RUSSIA'S SYSTEM: GLONASS" a={-20} />
      <CapR text="NO OFFICIAL EXPLANATION" a={at(46, "S69:never") - 2} />
    </RealBg>
  );
};

// =====================================================================
// 47 · REAL 2014 · the briefing slide
// =====================================================================

const S47: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 9);
  const line = ramp(f, at(47, "S70:best") - 8, at(47, "S70:best") + 4);
  const hi = ramp(f, at(47, "S70:software") - 2, at(47, "S70:update") + 10, 0, 1, (x) => x);
  return (
    <RealBg>
      <div style={{ position: "absolute", left: 960, top: 520, width: 1360, height: 590, translate: `-50% ${-50 + (1 - p) * 5}%`, rotate: "-0.5deg", scale: String(1 + f * 0.0003), opacity: p, background: "#f1eee4", color: colors.ink, boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", border: `5px solid ${OUT}`, boxSizing: "border-box", overflow: "hidden" }}>
        <div style={{ height: 84, background: "#2b3d5c", display: "flex", alignItems: "center", padding: "0 44px", gap: 20 }}>
          <div style={{ height: 22, width: 420, background: "rgba(255,255,255,0.75)" }} />
          <div style={{ height: 22, width: 180, background: "rgba(255,255,255,0.35)" }} />
        </div>
        <div style={{ padding: "26px 54px" }}>
          {[78, 64].map((w, i) => (
            <div key={i} style={{ display: "flex", alignItems: "center", gap: 20, margin: "16px 0" }}>
              <div style={{ width: 16, height: 16, background: "#2b3d5c" }} />
              <div style={{ height: 16, width: `${w}%`, background: "rgba(26,26,26,0.2)" }} />
            </div>
          ))}
          <div style={{ display: "flex", alignItems: "baseline", gap: 20, margin: "30px 0 26px", opacity: line, translate: `${(1 - line) * 24}px 0` }}>
            <div style={{ width: 18, height: 18, background: RED, flexShrink: 0, translate: "0 -12px" }} />
            <div style={{ fontFamily: SERIF, fontWeight: 700, fontStyle: "italic", fontSize: 68, lineHeight: 1.16 }}>
              “probably caused by{" "}
              <span style={{ backgroundImage: "linear-gradient(rgba(242,194,48,0.85), rgba(242,194,48,0.85))", backgroundRepeat: "no-repeat", backgroundSize: `${hi * 100}% 100%`, padding: "0 6px" }}>a software update</span>”
            </div>
          </div>
          {[70].map((w, i) => (
            <div key={i} style={{ display: "flex", alignItems: "center", gap: 20, margin: "16px 0" }}>
              <div style={{ width: 16, height: 16, background: "#2b3d5c" }} />
              <div style={{ height: 16, width: `${w}%`, background: "rgba(26,26,26,0.2)" }} />
            </div>
          ))}
        </div>
        <div style={{ position: "absolute", left: 54, right: 54, bottom: 22, borderTop: "3px solid rgba(26,26,26,0.35)", paddingTop: 10, ...mono, fontSize: 26, letterSpacing: 3, color: "#5a4a30" }}>IGS BRIEFING TO THE U.S. PNT ADVISORY BOARD · JUNE 2014</div>
      </div>
      <RealFrame />
      <RealTag year="2014" text="THE OUTSIDE EXPERTS' BEST GUESS" a={-20} />
    </RealBg>
  );
};

export const SHOTS_B: Record<number, React.FC> = {
  26: S26,
  27: S27,
  28: S28,
  29: S29,
  30: S30,
  31: S31,
  32: S32,
  33: S33,
  34: S34,
  35: S35,
  36: S36,
  37: S37,
  38: S38,
  39: S39,
  40: S40,
  41: S41,
  42: S42,
  43: S43,
  44: S44,
  45: S45,
  46: S46,
  47: S47,
};
