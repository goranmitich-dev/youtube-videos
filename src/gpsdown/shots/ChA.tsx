import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { rng } from "../../solarstorm/three/Space";
import { shotByNumber } from "../data";
import { colors, fonts } from "../theme";
import { Beam, COLORADO, Constellation, DAY, Dish, Earth, GpsSat, R, satCount, satPos, SignalRings, SpaceCanvas, spinFor, Stars, surface, wideCam } from "../three/Orbit";
import type { V3 } from "../three/Orbit";
import { at, beatAt, ramp, shotLen } from "./common";
import { Cap, CapR, CellTower, ClockFace, Console, DayBar, DishSite, Draw, Dusk, GeoMap, INK, Lower, mono, Navy, OFF, OK, OUT, Phone, PlantIcon, PostMortem, proj, REAL, RED, Sat2D, SCN, serif, SIG, SigArcs, sinePath, Svg, T, TowerIcon, UploadCard, VIEWS, WARN, WeekStrip, XfmrIcon } from "./kit";

/*
 * Part A: shots 1–25. The opening "Monday, 4:30 p.m.: a routine upload" (1–10; shots 1–5 are SCENARIO and carry the
 * DayBar, 6–10 are the narrator's frame and carry no tag), the title card (pause shot 11, music only) and
 * "How GPS really works" (12–25, neutral explainer shots: no DayBar, no RealTag).
 * No people: the control room is empty chairs. The numbers on the upload card are illustrative (the card says so).
 */

const MONO = "IBM Plex Mono";
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const mixV = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
/** Video time in seconds of local frame f of shot n (keeps the constellation's slow motion continuous across shots). */
const gt = (n: number, f: number) => (shotByNumber(n).from + f) / 30;

type Cam = { position: V3; target: V3; fov: number };
/** Screen position (1920×1080) of a world point for a camera: places HTML labels over the 3D canvas. */
const project = (cam: Cam, v: V3): [number, number] => {
  const c = new THREE.PerspectiveCamera(cam.fov, 16 / 9, 0.05, 4000);
  c.position.set(...cam.position);
  c.up.set(0, 1, 0);
  c.lookAt(...cam.target);
  c.updateMatrixWorld(true);
  c.updateProjectionMatrix();
  const p = new THREE.Vector3(...v).project(c);
  return [(p.x + 1) * 960, (1 - p.y) * 540];
};

/** Colorado faces the camera side (+Z). */
const SPIN = spinFor(COLORADO[0]);
const N_SAT = satCount();
const dot3 = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
/** The satellite that gets the upload in the opening: the one highest over Colorado. */
const pickSat = (t: number) => {
  const c: V3 = [0.45, 0.8, 0.4];
  let best = 0;
  let bd = -9;
  for (let i = 0; i < N_SAT; i++) {
    const d = dot3(satPos(i, t), c);
    if (d > bd) {
      bd = d;
      best = i;
    }
  }
  return best;
};
const UP_SAT = pickSat(gt(2, 60));
/** The satellite the dish talks to in the beat of shot 18 (the rings have turned since the opening). */
const TOLD_SAT = pickSat(gt(18, 180));
/** Rank of each satellite by distance from the first one (the order the amber spreads in shot 5). */
const SPREAD_RANK = (() => {
  const t = gt(5, 60);
  const o = satPos(UP_SAT, t);
  const d = Array.from({ length: N_SAT }, (_, i) => {
    const p = satPos(i, t);
    return Math.hypot(p[0] - o[0], p[1] - o[1], p[2] - o[2]);
  });
  const order = d.map((_, i) => i).sort((a, b) => d[a] - d[b]);
  const rank: number[] = [];
  order.forEach((i, k) => (rank[i] = k));
  return rank;
})();

const GROUND: V3 = surface(COLORADO, SPIN, R * 1.03);
/** The camera of the upload shots (2, and the beat of 18): k = 0 close on Colorado, k = 1 pulled back to hold the dish and its satellite. */
const upCam = (k: number, t: number, i = UP_SAT): Cam => {
  const s = satPos(i, t);
  return { position: mixV([3, 11, 33], [-6, 15, 84], k), target: mixV(GROUND, mixV(GROUND, s, 0.5), k), fov: 38 };
};

const Nts: React.FC<{ o?: number }> = ({ o = 1 }) => <div style={{ position: "absolute", right: 70, top: 836, ...mono, fontSize: 26, letterSpacing: 4, color: INK, opacity: 0.5 * o }}>NOT TO SCALE</div>;

/** A second line under a CapR tag, large enough to read. */
const Sub: React.FC<{ text: string; a: number; color?: string; y?: number }> = ({ text, a, color = INK, y = 146 }) => {
  const f = useCurrentFrame();
  return <div style={{ position: "absolute", right: 70, top: y, opacity: ramp(f, a, a + 8), ...mono, fontSize: 30, letterSpacing: 3, color, whiteSpace: "nowrap", textShadow: "0 2px 6px #000" }}>{text}</div>;
};

// =====================================================================
// 1 · dusk over the control building
// =====================================================================

const STARS1 = (() => {
  const r = rng(101);
  return Array.from({ length: 80 }, () => [r() * 1920, r() * 470, 1 + r() * 1.8, r() * 6] as const);
})();

const S1: React.FC = () => {
  const f = useCurrentFrame();
  const z = 1 + 0.05 * ramp(f, 0, shotLen(1));
  const gy = 790;
  return (
    <Dusk>
      <Svg>
        {STARS1.map(([x, y, r, ph], i) => (
          <circle key={i} cx={x} cy={y} r={r} fill="#fff" opacity={(0.25 + 0.5 * Math.sin(f / 11 + ph) ** 2) * (1 - y / 520)} />
        ))}
        {/* one satellite crossing the sky */}
        <g opacity={0.9}>
          <circle cx={1380 - f * 1.7} cy={196 - f * 0.3} r={4} fill="#fff" />
          <circle cx={1380 - f * 1.7} cy={196 - f * 0.3} r={10} fill="#fff" opacity={0.18} />
        </g>
        <g transform={`translate(960 ${gy}) scale(${z}) translate(-960 ${-gy})`}>
          {/* foothills */}
          <path d={`M ${-100 - f * 0.1} ${gy} L 60 590 L 210 650 L 400 520 L 560 630 L 720 560 L 900 660 L 1080 540 L 1250 640 L 1420 500 L 1600 620 L 1760 560 L 2020 660 L 2020 ${gy} Z`} fill="#2a2c58" transform={`translate(${-f * 0.06} 0)`} />
          <path d="M 1420 500 L 1466 552 L 1432 546 L 1404 566 L 1376 536 Z M 400 520 L 440 566 L 410 560 L 384 578 L 362 548 Z" fill="#c9b9c9" opacity={0.5} transform={`translate(${-f * 0.06} 0)`} />
          <path d={`M -100 ${gy} L -100 700 L 120 660 L 330 720 L 560 680 L 800 730 L 1100 690 L 1340 730 L 1560 670 L 1800 720 L 2020 690 L 2020 ${gy} Z`} fill="#1a1b3c" transform={`translate(${-f * 0.12} 0)`} />
          <rect x={-100} y={gy} width={2120} height={400} fill="#0b0c18" />
          <DishSite x={900} y={gy} s={1} lit={0.75 + 0.25 * Math.sin(f / 17)} />
          {/* the feed's status light */}
          <circle cx={1111} cy={495} r={20 + 6 * Math.sin(f / 5)} fill={SIG} opacity={0.22} />
          <path d={`M 500 ${gy + 46} H 760 M 880 ${gy + 46} H 1140 M 1260 ${gy + 46} H 1520`} stroke="#2a2c44" strokeWidth={6} strokeLinecap="round" />
        </g>
      </Svg>
      <DayBar day={0} a={10} note="4:30 p.m." />
      <CapR text="COLORADO" a={at(1, "S1:Colorado")} />
    </Dusk>
  );
};

// =====================================================================
// 2 · the upload climbs to one satellite
// =====================================================================

const S2: React.FC = () => {
  const f = useCurrentFrame();
  const t = gt(2, f);
  const cam = upCam(ramp(f, 0, shotLen(2) - 6), t);
  const sat = satPos(UP_SAT, t);
  const a = at(2, "S2:sends");
  const b = at(2, "S2:satellite");
  const bp = ramp(f, a, b + 4);
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={cam} sun={DAY}>
        <Stars />
        <Earth spin={SPIN} sun={DAY}>
          <Dish scale={1.7} on={ramp(f, a - 8, a + 4)} />
        </Earth>
        <Constellation t={t} rings={0.22} hi={(i) => (i === UP_SAT ? ramp(f, b, b + 12) : 0)} />
        <Beam from={GROUND} to={sat} p={bp} t={f / 30} packets={6} />
      </SpaceCanvas>
      <DayBar day={0} note="4:30 p.m." />
      <CapR text="ROUTINE UPLOAD" a={a} />
      <Sub text="12,550 MILES UP" a={at(2, "S2:twelve")} />
      <Nts o={ramp(f, 40, 60)} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 3 · the upload card: one row quietly turns amber
// =====================================================================

const S3: React.FC = () => {
  const f = useCurrentFrame();
  const w = at(3, "S3:wrong");
  return (
    <Navy>
      <UploadCard x={960} y={530} s={0.98 + 0.05 * ramp(f, 0, shotLen(3))} p={ramp(f, 0, 6)} rows={ramp(f, 2, 22)} bad={[4]} badP={ramp(f, w, w + 8)} />
      <DayBar day={0} note="4:30 p.m." />
      <Cap text="THE UPDATE IS WRONG" a={w} />
    </Navy>
  );
};

// =====================================================================
// 4 · nobody knows: the empty control room, all green; beat: the satellite, calmly broadcasting
// =====================================================================

const Sat4: React.FC<{ g: number }> = ({ g }) => {
  const t = g / 30;
  const rot: V3 = [0.2, 0.5 + t * 0.1, 0.1];
  return (
    <SpaceCanvas camera={{ position: [9 - g * 0.012, 3, 15 - g * 0.016], target: [0, -2.2, 0], fov: 38 }} sun={DAY}>
      <Stars />
      <GpsSat rotation={rot} state={0.5 * ramp(g, 6, 38)} t={t} />
      <SignalRings rotation={rot} t={t * 1.3 + 0.4} bad={ramp(g, 4, 36) * 0.7} />
    </SpaceCanvas>
  );
};

const S4: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(4, 0);
  if (f >= b) {
    return (
      <AbsoluteFill>
        <Sat4 g={f - b} />
        <DayBar day={0} note="4:30 p.m." />
        <CapR text="NOT THE SATELLITE" a={2} />
      </AbsoluteFill>
    );
  }
  const z = 1 + 0.035 * ramp(f, 0, b);
  const ops = at(4, "S5");
  return (
    <AbsoluteFill style={{ background: "#0c1224" }}>
      <AbsoluteFill style={{ scale: String(z), transformOrigin: "50% 45%" }}>
        <Console screens={false} frame={f}>
          <T x={1040} y={196} size={30} color={INK}>
            CONSTELLATION STATUS
          </T>
          {Array.from({ length: 30 }, (_, i) => {
            const cx = 590 + (i % 10) * 100;
            const cy = 262 + Math.floor(i / 10) * 78;
            const k = 0.75 + 0.25 * Math.sin(f / 9 + i * 1.7);
            return (
              <g key={i}>
                <rect x={cx - 38} y={cy - 26} width={76} height={52} rx={6} fill="#0d2a1c" stroke={OK} strokeWidth={3} />
                <path d={`M ${cx - 14} ${cy + 1} L ${cx - 3} ${cy + 11} L ${cx + 16} ${cy - 11}`} fill="none" stroke={OK} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" opacity={k} />
              </g>
            );
          })}
          <rect x={800} y={482} width={480} height={62} rx={8} fill="#0d2a1c" stroke={OK} strokeWidth={4} />
          <T x={1040} y={526} size={38} color={OK}>
            UPLOAD COMPLETE
          </T>
          {/* desk screens, all green */}
          {[520, 960, 1400].map((sx, i) => (
            <g key={sx}>
              <rect x={sx - 150} y={610} width={300} height={150} rx={6} fill="#0a1124" stroke="#3d4a6b" strokeWidth={5} />
              <path d={sinePath(sx - 130, sx + 130, 672, 12 + i * 4, f / (5 + i * 2))} stroke={OK} strokeWidth={4} fill="none" opacity={0.85} />
              <rect x={sx - 126} y={712} width={110} height={26} rx={4} fill={OK} opacity={0.85} />
              <rect x={sx + 6} y={712} width={70 + i * 20} height={26} rx={4} fill={OK} opacity={0.4} />
              <rect x={sx - 16} y={760} width={32} height={14} fill="#3d4a6b" />
            </g>
          ))}
        </Console>
      </AbsoluteFill>
      <DayBar day={0} note="4:30 p.m." />
      <Cap text="NOBODY KNOWS" a={4} out={ops - 4} />
      <CapR text="NOT THE OPERATORS" a={ops} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 5 · by tomorrow: every satellite
// =====================================================================

const S5: React.FC = () => {
  const f = useCurrentFrame();
  const t = gt(5, f);
  const a0 = at(5, "S7:same");
  const a1 = at(5, "S7:satellite") + 6;
  const step = (a1 - a0) / (N_SAT - 1);
  const tick = at(5, "S7:tomorrow");
  const state = (i: number) => (i === UP_SAT ? 1 : ramp(f, a0 + SPREAD_RANK[i] * step, a0 + SPREAD_RANK[i] * step + 10));
  const n = Array.from({ length: N_SAT }, (_, i) => state(i)).filter((v) => v > 0.5).length;
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={wideCam(0.22 + f * 0.0016, 98 - f * 0.02)} sun={DAY}>
        <Stars />
        <Earth spin={SPIN} sun={DAY}>
          <Dish scale={1.7} on={1} />
        </Earth>
        <Constellation t={t} state={state} hi={(i) => (i === UP_SAT ? 1 - ramp(f, 20, 60) : 0)} rings={0.4} />
      </SpaceCanvas>
      <DayBar day={f < tick ? 0 : 1} note={f < tick ? "4:30 p.m." : undefined} />
      <CapR text="BY TOMORROW: EVERY GPS SATELLITE" size={36} a={tick} />
      <Sub text={`BAD UPLOAD ON ${n} OF ${N_SAT}`} a={tick + 4} color={WARN} />
      <Nts />
    </AbsoluteFill>
  );
};

// =====================================================================
// 6 · this week hasn't happened; every piece of it has
// =====================================================================

const YEARS6 = ["2014", "2016", "2018", "2019", "2022", "2024"];

const S6: React.FC = () => {
  const f = useCurrentFrame();
  const g = ramp(f, 0, 16);
  const b = beatAt(6, 0);
  const s = lerp(1, 3.3, g);
  const tagW = 206;
  const h1 = ramp(f, 10, 22);
  const h2 = ramp(f, b, b + 10);
  return (
    <Navy>
      <div style={{ position: "absolute", left: lerp(70, 960 - (tagW * 3.3) / 2, g), top: lerp(56, 196, g), scale: String(s), transformOrigin: "0 0", ...mono, fontSize: 26, letterSpacing: 6, color: "#06101f", background: SCN, padding: "4px 16px 3px", whiteSpace: "nowrap", boxShadow: `${3 * g}px ${4 * g}px 0 rgba(0,0,0,0.45)` }}>SCENARIO</div>
      <div style={{ position: "absolute", left: 960, top: 356, translate: `-50% ${(1 - h1) * 18}px`, opacity: h1 * (1 - 0.45 * h2), ...mono, fontSize: 74, letterSpacing: 5, color: "#fff", whiteSpace: "nowrap" }}>THIS WEEK HASN'T HAPPENED</div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 556, display: "flex", justifyContent: "center", gap: 26 }}>
        {YEARS6.map((y, i) => {
          const p = ramp(f, 22 + i * 3, 32 + i * 3);
          const yp = ramp(f, b + 2 + i * 7, b + 8 + i * 7);
          return (
            <div key={y} style={{ display: "flex", opacity: p, translate: `0 ${(1 - p) * 20}px`, scale: String(1 + 0.12 * Math.sin(yp * Math.PI)), boxShadow: "6px 8px 0 rgba(0,0,0,0.45)" }}>
              <div style={{ ...mono, fontSize: 36, letterSpacing: 4, background: colors.ink, color: REAL, padding: "8px 14px", border: `3px solid ${REAL}` }}>REAL</div>
              <div style={{ ...mono, fontSize: 36, letterSpacing: 2, width: 112, textAlign: "center", background: yp > 0.02 ? REAL : "rgba(232,193,90,0.16)", color: colors.ink, padding: "8px 0", border: `3px solid ${REAL}` }}>
                <span style={{ opacity: yp }}>{y}</span>
              </div>
            </div>
          );
        })}
      </div>
      <div style={{ position: "absolute", left: 960, top: 690, translate: `-50% ${(1 - h2) * 18}px`, opacity: h2, ...mono, fontSize: 74, letterSpacing: 5, color: REAL, whiteSpace: "nowrap" }}>EVERY PIECE OF IT HAS</div>
    </Navy>
  );
};

// =====================================================================
// 7 · four real pieces, four small panels
// =====================================================================

const PX = [285, 735, 1185, 1635];
const PY = 480;
const PW = 420;
const PH = 610;

const MiniPanel: React.FC<{ i: number; p: number; active: number; year: string; l1: string; l2: string; children: React.ReactNode }> = ({ i, p, active, year, l1, l2, children }) => (
  <g transform={`translate(${PX[i]} ${PY + (1 - p) * 20}) scale(${1 + 0.025 * active})`}>
    <rect x={-PW / 2} y={-PH / 2} width={PW} height={PH} rx={12} fill="#0f1830" stroke={active > 0.5 ? REAL : INK} strokeWidth={active > 0.5 ? 5 : 3} opacity={0.3 + 0.7 * p} strokeDasharray={p < 0.5 ? "14 12" : undefined} />
    <g opacity={p}>
      <rect x={-190} y={-285} width={104} height={48} fill={colors.ink} stroke={REAL} strokeWidth={3} />
      <rect x={-86} y={-285} width={112} height={48} fill={REAL} stroke={REAL} strokeWidth={3} />
      <T x={-138} y={-251} size={28} color={REAL}>
        REAL
      </T>
      <T x={-30} y={-250} size={30} color={colors.ink}>
        {year}
      </T>
      {children}
      <T x={0} y={232} size={30} color={INK}>
        {l1}
      </T>
      <T x={0} y={272} size={30} color={INK}>
        {l2}
      </T>
    </g>
  </g>
);

const S7: React.FC = () => {
  const f = useCurrentFrame();
  const b = [4, beatAt(7, 0), beatAt(7, 1), beatAt(7, 2)];
  const p = b.map((x) => ramp(f, x, x + 10));
  const act = b.map((x, i) => p[i] * (i < 3 ? 1 - ramp(f, b[i + 1] - 4, b[i + 1] + 6) : 1));
  // panel 1: 15 of 31 turn amber
  const h = at(7, "S10:half");
  const nBad = Math.round(15 * ramp(f, h - 6, h + 44));
  // panel 2: the announced position slides away
  const gh = ramp(f, at(7, "S11:hundred") - 6, at(7, "S11:hundred") + 26);
  // panel 3: A fails, switch to B, B fails the same way
  const eA = ramp(f, at(7, "S12:failed") - 4, at(7, "S12:failed") + 4);
  const sw = ramp(f, at(7, "S12:failed") + 6, at(7, "S12:exactly"));
  const eB = ramp(f, at(7, "S12:exactly") + 2, at(7, "S12:exactly") + 10);
  // panel 4: seven days go quiet
  const q0 = at(7, "S13:full");
  const q1 = at(7, "S13:silence") + 12;
  const quiet = (i: number) => ramp(f, lerp(q0, q1, i / 7), lerp(q0, q1, i / 7) + 8);
  const box = (cx: number, name: string, err: number, on: number) => (
    <g transform={`translate(${cx} -40)`} opacity={0.4 + 0.6 * on}>
      <rect x={-82} y={-110} width={164} height={220} rx={10} fill="#131c36" stroke={err > 0.5 ? WARN : INK} strokeWidth={5} />
      <T x={-44} y={-52} size={54} color={INK}>
        {name}
      </T>
      <circle cx={46} cy={-70} r={12} fill={err > 0.5 ? WARN : OK} />
      <rect x={-62} y={-24} width={124} height={56} rx={6} fill="#060b18" stroke={err > 0.5 ? WARN : OK} strokeWidth={4} />
      <T x={0} y={16} size={32} color={err > 0.5 ? WARN : OK}>
        {err > 0.5 ? "1994" : "2018"}
      </T>
      {err > 0.5 ? (
        <g transform={`translate(0 72) scale(${0.8 + 0.2 * err})`}>
          <path d="M 0 -24 L 26 20 H -26 Z" fill="none" stroke={WARN} strokeWidth={6} strokeLinejoin="round" />
          <path d="M 0 -8 V 6 M 0 13 V 14" stroke={WARN} strokeWidth={6} strokeLinecap="round" />
        </g>
      ) : null}
    </g>
  );
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 62, translate: "-50% 0", ...mono, fontSize: 46, letterSpacing: 5, color: REAL, whiteSpace: "nowrap", opacity: ramp(f, 0, 8) }}>EVERY PIECE OF IT HAS</div>
      <Svg>
        {/* 2016 */}
        <MiniPanel i={0} p={p[0]} active={act[0]} year="2016" l1="HALF THE" l2="CONSTELLATION">
          <circle cx={0} cy={-50} r={46} fill="#2a66b0" stroke={OUT} strokeWidth={4} />
          <path d="M -26 -72 Q -10 -84 6 -74 Q 12 -58 -4 -50 Q -20 -46 -26 -72 Z M 4 -42 Q 20 -46 24 -30 Q 16 -14 6 -20 Z" fill="#4f9a55" />
          <circle cx={0} cy={-50} r={142} fill="none" stroke={INK} strokeWidth={2} opacity={0.3} />
          {Array.from({ length: 31 }, (_, k) => {
            const a = (k / 31) * Math.PI * 2 - Math.PI / 2 + f * 0.0025;
            const bad = k < nBad;
            return <rect key={k} x={Math.cos(a) * 142 - 9} y={-50 + Math.sin(a) * 142 - 9} width={18} height={18} rx={3} fill={bad ? WARN : INK} stroke={OUT} strokeWidth={2} />;
          })}
          <T x={0} y={156} size={32} color={WARN} opacity={ramp(f, h - 6, h + 2)}>
            {nBad} OF 31
          </T>
        </MiniPanel>
        {/* 2014 */}
        <MiniPanel i={1} p={p[1]} active={act[1]} year="2014" l1="OFF BY" l2="100 MILES">
          <path d="M -200 150 Q 0 90 200 150" fill="none" stroke="#2a66b0" strokeWidth={8} opacity={0.8} />
          <path d={`M -98 -100 H ${-98 + 196 * gh}`} stroke={WARN} strokeWidth={5} strokeDasharray="12 10" />
          <g opacity={gh > 0.02 ? 0.75 : 0}>
            <Sat2D x={-98 + 196 * gh} y={-100} s={0.6} state={1} />
          </g>
          <Sat2D x={-98} y={-100 + 4 * Math.sin(f / 16)} s={0.6} />
          <T x={-98} y={52} size={26} color={INK}>
            ACTUAL
          </T>
          <T x={98} y={52} size={26} color={WARN} opacity={ramp(gh, 0.7, 1)}>
            ANNOUNCED
          </T>
          <SigArcs x={-98 + 196 * gh} y={-62} t={f / 30} n={2} reach={50} state={gh > 0.5 ? 1 : 0} p={0.7} spread={0.8} />
        </MiniPanel>
        {/* 2018 */}
        <MiniPanel i={2} p={p[2]} active={act[2]} year="2018" l1="THE BACKUP" l2="FAILED TOO">
          {box(-98, "A", eA, 1)}
          {box(98, "B", eB, sw)}
          <g opacity={sw} stroke={INK} strokeWidth={5} fill="none" strokeLinecap="round" strokeLinejoin="round">
            <path d={`M -98 -164 V -186 H ${-98 + 196 * sw} V -164`} />
            <path d="M 88 -176 L 98 -162 L 108 -176" opacity={ramp(sw, 0.8, 1)} />
          </g>
          <T x={0} y={-198} size={26} color={INK} opacity={ramp(sw, 0.3, 0.7) * 0.9}>
            SWITCH
          </T>
        </MiniPanel>
        {/* 2019 */}
        <MiniPanel i={3} p={p[3]} active={act[3]} year="2019" l1="A WEEK" l2="OF SILENCE">
          <Sat2D x={0} y={-150} s={0.5} state={2 * quiet(0)} flag={0} />
          <SigArcs x={0} y={-116} t={f / 30} n={2} reach={50} p={0.8 * (1 - quiet(0))} spread={0.8} />
          {["M", "T", "W", "T", "F", "S", "S"].map((d, k) => {
            const x = (k - 3) * 54;
            const q = quiet(k);
            return (
              <g key={k}>
                <T x={x} y={-14} size={26} color={INK}>
                  {d}
                </T>
                <rect x={x - 23} y={0} width={46} height={74} rx={5} fill={q > 0.5 ? "#1b2030" : "#0d2a1c"} stroke={q > 0.5 ? OFF : OK} strokeWidth={4} />
                {q > 0.5 ? <path d={`M ${x - 11} 37 H ${x + 11}`} stroke={OFF} strokeWidth={5} strokeLinecap="round" /> : <path d={`M ${x - 12} 40 L ${x - 5} 26 L ${x + 3} 48 L ${x + 12} 34`} stroke={OK} strokeWidth={4} fill="none" strokeLinejoin="round" />}
              </g>
            );
          })}
          <path d={`M -185 130 H ${-185 + 370 * ramp(f, q0, q1 + 10)}`} stroke={OFF} strokeWidth={5} strokeLinecap="round" />
          <circle cx={-185 + 370 * ramp(f, q0, q1 + 10)} cy={130} r={8 + 2 * Math.sin(f / 6)} fill={OFF} />
        </MiniPanel>
      </Svg>
    </Navy>
  );
};

// =====================================================================
// 8 · the pre-mortem form
// =====================================================================

const S8: React.FC = () => {
  const f = useCurrentFrame();
  const cues = [10, at(8, "S14:like"), at(8, "S14:study")];
  const widths = [262, 274, 232];
  const rev = cues.map((c, i) => ramp(f, c, c + 22) * widths[i]);
  const k = f < cues[1] ? 0 : f < cues[2] ? 1 : 2;
  const writing = cues.some((c) => f >= c && f <= c + 24);
  const rows = [467, 546, 625];
  const px = 824 + rev[k];
  const py = rows[k] + 14 + (writing ? 3 * Math.sin(f * 1.9) : 0);
  return (
    <Navy>
      <AbsoluteFill style={{ scale: String(1 + 0.03 * ramp(f, 0, shotLen(8))), transformOrigin: "50% 48%" }}>
        <PostMortem
          title="PRE-MORTEM"
          y={500}
          p={ramp(f, 0, 8)}
          underline={ramp(f, 4, 20)}
          fields={[
            { label: "EVENT", value: "GPS OUTAGE", p: rev[0] / 1168 },
            { label: "CAUSE", value: "BAD UPLOAD", p: rev[1] / 1168 },
            { label: "LENGTH", value: "ONE WEEK", p: rev[2] / 1168 },
          ]}
        />
        <Svg opacity={ramp(f, 8, 14)}>
          <g transform={`translate(${px} ${py}) rotate(32)`} stroke={OUT} strokeWidth={4} strokeLinejoin="round">
            <path d="M 0 0 L 9 -26 H -9 Z" fill="#e8d9b0" />
            <path d="M 0 0 L 3 -9 H -3 Z" fill="#1d3a8a" stroke="none" />
            <rect x={-9} y={-190} width={18} height={164} fill="#1d3a8a" />
            <rect x={-9} y={-206} width={18} height={16} rx={3} fill="#8a919a" />
          </g>
        </Svg>
      </AbsoluteFill>
      <Cap text="A FAILURE WE CAN STUDY FIRST" a={at(8, "S14:failure")} />
    </Navy>
  );
};

// =====================================================================
// 9 · the week strip: a real date on every step
// =====================================================================

const WEEK8 = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN", "MON"];
/** A real year from the chapter of each day (0 the 2016 upload · 1 the 2014 positions · 2, 4, 6, 7 the 2019 outages · 3 2020 · 5 the 2016 re-upload). */
const YEARS9 = ["2016", "2014", "2019", "2020", "2019", "2016", "2019", "2019"];

const S9: React.FC = () => {
  const f = useCurrentFrame();
  const d0 = at(9, "S15:day");
  const d1 = at(9, "S15:put");
  const r0 = at(9, "S15:real") - 2;
  const r1 = shotLen(9) - 30;
  const hop = lerp(0, 7, ramp(f, d0, d1));
  const cx = (i: number) => 960 + (i - 3.5) * 184;
  return (
    <Navy>
      <Svg>
        <WeekStrip y={480} days={WEEK8} p={ramp(f, 2, 12)} />
        {WEEK8.map((_, i) => (
          <T key={i} x={cx(i)} y={606} size={26} color={SCN} opacity={ramp(f, 6 + i * 2, 14 + i * 2) * 0.9}>
            DAY {i}
          </T>
        ))}
        {/* the scenario's marker walks the week */}
        <rect x={cx(hop) - 91} y={480 - 81} width={182} height={162} rx={10} fill="none" stroke={SCN} strokeWidth={7} opacity={ramp(f, d0 - 6, d0) * (1 - ramp(f, r1 + 8, r1 + 20))} />
        {YEARS9.map((y, i) => {
          const c = lerp(r0, r1, i / 7);
          const p = ramp(f, c, c + 8);
          return p < 0.01 ? null : (
            <g key={i} transform={`translate(${cx(i)} ${480 - (1 - p) * 90})`} opacity={p}>
              <rect x={-70} y={-52} width={140} height={104} rx={4} fill={REAL} stroke={OUT} strokeWidth={4} />
              <rect x={-70} y={-52} width={140} height={40} fill={colors.ink} stroke={REAL} strokeWidth={3} />
              <T x={0} y={-22} size={26} color={REAL}>
                REAL
              </T>
              <T x={0} y={36} size={40} color={colors.ink}>
                {y}
              </T>
            </g>
          );
        })}
      </Svg>
      <Cap text="DAY BY DAY · A REAL DATE ON EVERY STEP" a={d0} y={150} />
    </Navy>
  );
};

// =====================================================================
// 10 · not the things you'd guess
// =====================================================================

const QCard: React.FC<{ x: number; y: number; p: number; ph: number; f: number }> = ({ x, y, p, ph, f }) => (
  <g transform={`translate(${x} ${y}) rotate(${2.5 * Math.sin(f / 13 + ph)}) scale(${0.9 + 0.1 * p})`} opacity={p}>
    <rect x={-150} y={-105} width={300} height={210} rx={14} fill="#131c36" stroke={colors.gold} strokeWidth={5} />
    <text x={0} y={52} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={150} fill={colors.gold} transform={`scale(${1 + 0.06 * Math.sin(f / 7 + ph)})`}>
      ?
    </text>
  </g>
);

const S10: React.FC = () => {
  const f = useCurrentFrame();
  const n = at(10, "S17:not");
  const br = at(10, "S17:break");
  const no = ramp(f, n, n + 10);
  const lp = ramp(f, 2, 12);
  const rp = ramp(f, br - 4, br + 6);
  return (
    <Navy>
      <Svg>
        <path d="M 960 230 V 840" stroke={INK} strokeWidth={3} strokeDasharray="10 12" opacity={0.35} />
        <T x={500} y={262} size={44} color={INK} opacity={lp}>
          WHAT YOU'D GUESS
        </T>
        <T x={1420} y={262} size={44} color={colors.gold} opacity={rp}>
          WHAT BREAKS
        </T>
        <g opacity={lp * (1 - 0.6 * no)}>
          <rect x={350} y={320} width={300} height={210} rx={14} fill="#131c36" stroke={INK} strokeWidth={4} />
          <PlantIcon x={500} y={452} s={1.15} frame={f} />
          <rect x={350} y={580} width={300} height={210} rx={14} fill="#131c36" stroke={INK} strokeWidth={4} />
          {/* a ticker board: arrows and bars only */}
          {[0, 1, 2].map((r) => {
            const up = (r + Math.floor(f / 18)) % 2 === 0;
            return (
              <g key={r} transform={`translate(390 ${622 + r * 52})`}>
                <path d={up ? "M 0 22 L 14 0 L 28 22 Z" : "M 0 0 L 14 22 L 28 0 Z"} fill={up ? OK : RED} />
                <rect x={48} y={2} width={90 + ((r * 47) % 60)} height={20} fill={INK} opacity={0.75} />
                <rect x={206} y={2} width={34} height={20} fill={up ? OK : RED} opacity={0.8} />
              </g>
            );
          })}
        </g>
        {/* crossed off */}
        <g stroke={RED} strokeWidth={12} strokeLinecap="round" fill="none">
          <path d="M 380 350 L 620 500" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, n, n + 8)} />
          <path d="M 380 610 L 620 760" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, n + 5, n + 13)} />
        </g>
        <QCard x={1420} y={425} p={ramp(f, br - 4, br + 6)} ph={0} f={f} />
        <QCard x={1420} y={685} p={ramp(f, br + 2, br + 12)} ph={2} f={f} />
      </Svg>
      <Cap text="NOT THE THINGS YOU'D GUESS" a={n} y={80} />
    </Navy>
  );
};

// =====================================================================
// 11 · title card (music only) → 12 · about thirty satellites
// =====================================================================

/** The camera of shots 11 and 12 (g = frames since shot 11 began): one slow drift. */
const titleCam = (g: number): Cam => ({ ...wideCam(-0.3 + g * 0.0017, 106 - g * 0.035, 26, 38) });

/** The title lettering of shot 11 (f = frame in the shot). Also drawn over the 3D picture by the remake (../Remake.tsx). */
export const Shot11Lettering: React.FC<{ f: number }> = ({ f }) => {
  const a = ramp(f, 6, 26);
  const b = ramp(f, 20, 40);
  const out = 1 - ramp(f, shotLen(11) - 12, shotLen(11) - 1);
  return (
    <AbsoluteFill style={{ alignItems: "center", opacity: out }}>
      <div style={{ ...serif, marginTop: 330, fontSize: 106, letterSpacing: lerp(12, 4, a), color: "#fff", opacity: a, whiteSpace: "nowrap", textShadow: "0 6px 0 rgba(0,0,0,0.55), 0 0 40px rgba(0,0,0,0.9)" }}>WHAT IF GPS WENT DOWN</div>
      <div style={{ ...serif, marginTop: 6, fontSize: 106, letterSpacing: lerp(12, 4, b), color: colors.gold, opacity: b, whiteSpace: "nowrap", textShadow: "0 6px 0 rgba(0,0,0,0.55), 0 0 40px rgba(0,0,0,0.9)" }}>FOR A WEEK?</div>
      <div style={{ width: 760 * ramp(f, 34, 60), height: 7, background: colors.redBright, marginTop: 14, borderRadius: 4 }} />
    </AbsoluteFill>
  );
};

const S11: React.FC = () => {
  const f = useCurrentFrame();
  const t = gt(11, f);
  const a = ramp(f, 6, 26);
  const b = ramp(f, 20, 40);
  const out = 1 - ramp(f, shotLen(11) - 12, shotLen(11) - 1);
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={titleCam(f)} sun={DAY}>
        <Stars />
        <Earth spin={SPIN} sun={DAY} />
        <Constellation t={t} rings={0.4} />
      </SpaceCanvas>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 46%, rgba(4,8,20,0.72) 0%, rgba(4,8,20,0.3) 55%, rgba(4,8,20,0) 80%)", opacity: Math.max(a, b) * out }} />
      <Shot11Lettering f={f} />
    </AbsoluteFill>
  );
};

/** The satellite the height line points at in shot 12: the one farthest to the camera's right. */
const HB_SAT = (() => {
  const g = shotLen(11) + 66;
  const cam = titleCam(g);
  let best = 0;
  let bx = -1e9;
  for (let i = 0; i < N_SAT; i++) {
    const [x, y] = project(cam, satPos(i, gt(12, 66)));
    const s = x - Math.abs(y - 480) * 0.8;
    if (s > bx) {
      bx = s;
      best = i;
    }
  }
  return best;
})();

const S12: React.FC = () => {
  const f = useCurrentFrame();
  const t = gt(12, f);
  const cam = titleCam(shotLen(11) + f);
  const th = at(12, "S18:thirty");
  const tw = at(12, "S18:twelve");
  const sp = satPos(HB_SAT, t);
  const k = R / Math.hypot(sp[0], sp[1], sp[2]);
  const A = project(cam, [sp[0] * k, sp[1] * k, sp[2] * k]);
  const B = project(cam, sp);
  const hp = ramp(f, tw - 4, tw + 14);
  const tip: [number, number] = [lerp(A[0], B[0], hp), lerp(A[1], B[1], hp)];
  const sweep = (i: number) => clamp01(1 - Math.abs(f - (th - 4 + i * 1.6)) / 7);
  const n = Math.min(N_SAT, Math.max(0, Math.round((f - th + 4) / 1.6)));
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={cam} sun={DAY}>
        <Stars />
        <Earth spin={SPIN} sun={DAY} />
        <Constellation t={t} rings={0.45} hi={sweep} />
      </SpaceCanvas>
      <Svg>
        <g opacity={hp > 0.01 ? 1 : 0} stroke={colors.gold} strokeWidth={5} strokeLinecap="round" fill="none">
          <path d={`M ${A[0]} ${A[1]} L ${tip[0]} ${tip[1]}`} strokeDasharray="14 10" />
          <circle cx={A[0]} cy={A[1]} r={8} fill={colors.gold} />
          <circle cx={tip[0]} cy={tip[1]} r={26} opacity={hp} />
        </g>
        <g opacity={ramp(f, tw + 6, tw + 16)}>
          <rect x={B[0] - 190} y={B[1] + 44} width={380} height={56} fill="rgba(3,8,20,0.9)" stroke={colors.gold} strokeWidth={3} />
          <T x={B[0]} y={B[1] + 84} size={34} color={colors.gold}>
            12,550 MILES UP
          </T>
        </g>
      </Svg>
      <CapR text="ABOUT 30 SATELLITES" a={th - 4} />
      <Sub text={n < N_SAT ? `COUNT: ${n}` : "SIX RINGS OF FIVE"} a={th} />
      <Nts o={ramp(f, 20, 36)} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 13 · atomic clocks on board
// =====================================================================

const S13: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const c = at(13, "S19:atomic");
  const L = shotLen(13);
  const rot: V3 = [0.16, lerp(0.95, 0.42, ramp(f, 0, L)), 0.06];
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={{ position: [8.5 - f * 0.012, 2.6, 15 - f * 0.022], target: [0, -0.8, 0], fov: 38 }} sun={DAY}>
        <Stars />
        <GpsSat rotation={rot} clock={ramp(f, c - 4, c + 14)} t={t * 2.2} />
        <SignalRings rotation={rot} t={t} o={0.55} />
      </SpaceCanvas>
      <CapR text="ATOMIC CLOCKS ON BOARD" a={c} />
      <Lower text="ONE JOB" a={at(13, "S19:single")} color={colors.gold} y={800} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 14 · "here I am" · "this is the time"
// =====================================================================

const cam14 = (f: number): Cam => ({ position: [19 - f * 0.01, 4, 37 - f * 0.012], target: [6.5, -1.6, 0], fov: 40 });
const SAT14: V3 = [0, 7.4, 0];
const REACH14 = 15;

const S14: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const w1 = at(14, "S20:where");
  const w2 = at(14, "S20:what");
  const tt = t * 0.75 + 0.2;
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={cam14(f)} sun={DAY}>
        <Stars />
        <group position={[0, -20.5, 0]}>
          <Earth spin={SPIN + 0.5 + f * 0.0006} sun={DAY} />
        </group>
        <GpsSat position={SAT14} rotation={[0, 0.5 + t * 0.05, 0]} t={t} />
        <SignalRings position={SAT14} t={tt} n={4} reach={REACH14} />
      </SpaceCanvas>
      {[0, 2].map((k) => {
        const u = (((tt * 0.35 + k / 4) % 1) + 1) % 1;
        const [x, y] = project(cam14(f), [1.2 + u * 3.6, SAT14[1] - 1.9 - u * REACH14, 0]);
        // a chip rides only on rings born after the first cue
        const born = f - (u / 0.35 / 0.75) * 30;
        const o = (born >= w1 - 4 ? 1 : 0) * ramp(u, 0.02, 0.1) * (1 - ramp(u, 0.72, 0.92));
        if (o < 0.01) return null;
        return (
          <div key={k} style={{ position: "absolute", left: x + 26, top: y, translate: "0 -50%", opacity: o, background: "rgba(3,8,20,0.9)", border: `3px solid ${SIG}`, padding: "8px 18px", ...mono, fontSize: 30, letterSpacing: 3, color: INK, whiteSpace: "nowrap", lineHeight: 1.3 }}>
            <div>"HERE I AM"</div>
            <div style={{ opacity: f >= w2 ? 1 : 0.25 }}>"THIS IS THE TIME"</div>
          </div>
        );
      })}
      <CapR
        size={36}
        a={w1}
        text={
          <>
            "HERE I AM" <span style={{ opacity: 0.25 + 0.75 * ramp(f, w2, w2 + 6) }}>· "THIS IS THE TIME"</span>
          </>
        }
      />
      <Sub text="OVER AND OVER" a={at(14, "S21")} color={SIG} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 15, 17 · four satellites, four arrival times, one position
// =====================================================================

const FX = [330, 720, 1200, 1590];
const FY = 240;
const P0: [number, number] = [960, 650];
const PS = 0.55; // phone scale
const TIMES = ["0.067 s", "0.071 s", "0.074 s", "0.069 s"];
const TRAVEL = [26, 36, 44, 31];
const BAD = 3;
/** The dot's slide in shot 17, in phone pixels (into the park, off the street). */
const SLIDE: [number, number] = [-56, 36];

const FixDiagram: React.FC<{
  f: number;
  sats: number; // 0..4 satellites shown
  t0: number | null; // frame the four messages leave (null = already arrived)
  arcs: (k: number) => number; // 0..1 each circle drawn
  fix: number; // 0..1 the dot appears
  nudge?: number; // 0..1 satellite 4's clock is off: its circle grows
  slide?: number; // 0..1 the dot slides off the street
  zoom?: number; // 0..1 zoom on the phone
  hot?: number;
}> = ({ f, sats, t0, arcs, fix, nudge = 0, slide = 0, zoom = 0, hot = 0 }) => {
  const z = lerp(1, 1.9, zoom);
  const cy = lerp(P0[1], 520, zoom);
  const top: [number, number] = [P0[0], P0[1] - 300 * PS - 4];
  return (
    <Svg>
      <g transform={`translate(960 ${cy}) scale(${z}) translate(-960 ${-P0[1]})`}>
        {FX.map((x, k) => {
          const on = clamp01(sats - k);
          const el = t0 === null ? 1 : clamp01((f - t0) / TRAVEL[k]);
          const lit = t0 === null ? 1 : ramp(f, t0 - 4, t0);
          const isBad = k === BAD ? hot : 0;
          const val = t0 === null || el >= 1 ? TIMES[k] : `${(el * Number(TIMES[k].slice(0, 5))).toFixed(3)} s`;
          return (
            <g key={k} opacity={on * (1 - 0.8 * zoom * (k === BAD ? 0 : 1))}>
              <path d={`M ${x} ${FY + 40} L ${top[0]} ${top[1]}`} stroke={isBad > 0.5 ? WARN : SIG} strokeWidth={3} opacity={0.3 * lit} />
              {t0 !== null && el > 0 && el < 1 ? <circle cx={lerp(x, top[0], el)} cy={lerp(FY + 40, top[1], el)} r={11} fill={SIG} /> : null}
              <Sat2D x={x} y={FY} s={0.6} state={isBad} />
              <g opacity={lit}>
                <rect x={x - 96} y={FY + 62} width={192} height={46} rx={6} fill="#05080d" stroke={isBad > 0.5 ? WARN : SIG} strokeWidth={3} />
                <circle cx={x - 72} cy={FY + 85} r={13} fill="none" stroke={INK} strokeWidth={3} />
                <path d={`M ${x - 72} ${FY + 85} L ${x - 72 + 9 * Math.sin(el * 6.28)} ${FY + 85 - 9 * Math.cos(el * 6.28)}`} stroke={INK} strokeWidth={3} strokeLinecap="round" />
                <T x={x + 18} y={FY + 96} size={28} color={isBad > 0.5 ? WARN : INK}>
                  {val}
                </T>
              </g>
            </g>
          );
        })}
        <Phone x={P0[0]} y={P0[1]} s={PS} id="pha" dot={fix > 0.02 ? [SLIDE[0] * slide, SLIDE[1] * slide] : [0, 900]} halo={lerp(130, 34, fix)} />
        {/* the circles: every point at the measured distance from each satellite */}
        {FX.map((x, k) => {
          const p = arcs(k);
          if (p < 0.01) return null;
          const rr = Math.hypot(x - P0[0], FY - P0[1]) + (k === BAD ? 34 * nudge : 0);
          const mid = Math.atan2(P0[1] - FY, P0[0] - x);
          const span = 0.3 + 0.12 * (k === 1 || k === 2 ? 1 : 0);
          const a0 = mid - span * p;
          const a1 = mid + span * p;
          const bad = k === BAD && nudge > 0.02;
          return <path key={k} d={`M ${x + Math.cos(a0) * rr} ${FY + Math.sin(a0) * rr} A ${rr} ${rr} 0 0 1 ${x + Math.cos(a1) * rr} ${FY + Math.sin(a1) * rr}`} fill="none" stroke={bad ? WARN : SIG} strokeWidth={bad ? 5 : 4} opacity={0.9} strokeLinecap="round" />;
        })}
        {/* where the phone really is */}
        {slide > 0.02 ? <circle cx={P0[0]} cy={P0[1]} r={13} fill="none" stroke="#fff" strokeWidth={4} strokeDasharray="6 5" /> : null}
        {slide > 0.3 ? <path d={`M ${P0[0]} ${P0[1]} L ${P0[0] + SLIDE[0] * PS * slide} ${P0[1] + SLIDE[1] * PS * slide}`} stroke={WARN} strokeWidth={3} /> : null}
      </g>
    </Svg>
  );
};

const Cap3: React.FC<{ parts: string[]; on: number[]; a?: number; sep?: string }> = ({ parts, on, a = 4, sep = " · " }) => (
  <Cap
    a={a}
    size={38}
    text={parts.map((s, i) => (
      <span key={i} style={{ opacity: 0.28 + 0.72 * on[i] }}>
        {i ? sep : ""}
        {s}
      </span>
    ))}
  />
);

const S15: React.FC = () => {
  const f = useCurrentFrame();
  const four = at(15, "S22:four");
  const cmp = at(15, "S22:compares");
  const wk = at(15, "S22:works");
  const st = at(15, "S22:standing");
  const fix = ramp(f, st - 6, st + 10);
  return (
    <Navy>
      <FixDiagram f={f} sats={4 * ramp(f, four - 14, four + 8)} t0={cmp} arcs={(k) => ramp(f, wk + k * 5, wk + 16 + k * 5)} fix={fix} />
      <Svg opacity={ramp(f, st + 4, st + 12)}>
        <path d="M 1052 650 H 1100" stroke={INK} strokeWidth={4} />
        <T x={1114} y={661} size={32} anchor="start" color={INK}>
          YOU ARE HERE
        </T>
      </Svg>
      <Cap3 parts={["FOUR SATELLITES", "FOUR ARRIVAL TIMES", "ONE POSITION"]} on={[ramp(f, four - 4, four + 4), ramp(f, cmp, cmp + 8), ramp(f, wk + 10, wk + 18)]} />
    </Navy>
  );
};

const S17: React.FC = () => {
  const f = useCurrentFrame();
  const one = at(17, "S24:one");
  const mil = at(17, "S24:millionth");
  const yo = at(17, "S24:you're");
  const th = at(17, "S24:thousand");
  const nudge = ramp(f, mil - 2, mil + 16);
  const zoom = ramp(f, yo - 22, yo + 4);
  const slide = ramp(f, yo + 4, th + 2);
  // the nudged satellite's tag, tracked through the zoom
  const z = lerp(1, 1.9, zoom);
  const cy = lerp(P0[1], 520, zoom);
  const dotX = 960 + z * SLIDE[0] * PS * slide;
  const dotY = cy + z * SLIDE[1] * PS * slide;
  return (
    <Navy>
      <FixDiagram f={f} sats={4} t0={null} arcs={() => 1} fix={1} nudge={nudge} slide={slide} zoom={zoom} hot={ramp(f, one, one + 6)} />
      <Svg>
        <g opacity={ramp(f, mil, mil + 8) * (1 - ramp(zoom, 0, 0.2))}>
          <rect x={FX[BAD] - 150} y={FY + 124} width={300} height={50} rx={6} fill="#05080d" stroke={WARN} strokeWidth={3} />
          <T x={FX[BAD]} y={FY + 160} size={30} color={WARN}>
            +0.000001 s
          </T>
        </g>
        <g opacity={ramp(f, th - 2, th + 8)}>
          <path d={`M ${dotX - 30} ${dotY + 6} L 700 ${dotY + 60}`} stroke={WARN} strokeWidth={4} />
          <rect x={356} y={dotY + 24} width={344} height={72} fill="rgba(3,8,20,0.92)" stroke={WARN} strokeWidth={4} />
          <T x={528} y={dotY + 76} size={44} color={WARN}>
            1,000 FEET
          </T>
        </g>
        <g opacity={ramp(f, th + 6, th + 16)}>
          <path d="M 1010 520 H 1210" stroke={INK} strokeWidth={4} />
          <T x={1226} y={531} size={32} anchor="start" color={INK}>
            WHERE YOU ARE
          </T>
        </g>
      </Svg>
      <Cap3 parts={["1 MILLIONTH OF A SECOND", "= 1,000 FEET OFF"]} on={[ramp(f, mil, mil + 6), ramp(f, th, th + 6)]} a={one} sep=" " />
    </Navy>
  );
};

// =====================================================================
// 16 · a billionth of a second is about a foot
// =====================================================================

const S16: React.FC = () => {
  const f = useCurrentFrame();
  const a = 8;
  const b = at(16, "S23:billionth");
  const u = ramp(f, a, b, 0, 1, (x) => x);
  const u2 = clamp01((f - b - 12) / Math.max(10, shotLen(16) - b - 16));
  const done = f >= b;
  const x0 = 360;
  const x1 = 1560;
  const px = lerp(x0, x1, done ? u2 : u);
  return (
    <Navy>
      <Svg>
        {/* the ruler */}
        <rect x={x0} y={560} width={x1 - x0} height={110} rx={6} fill="#e3c877" stroke={OUT} strokeWidth={5} />
        {Array.from({ length: 49 }, (_, i) => {
          const x = x0 + i * 25;
          const big = i % 4 === 0;
          return <path key={i} d={`M ${x} 560 v ${big ? 44 : i % 2 === 0 ? 30 : 18}`} stroke={OUT} strokeWidth={big ? 4 : 3} />;
        })}
        {Array.from({ length: 11 }, (_, i) => (
          <T key={i} x={x0 + (i + 1) * 100} y={648} size={30} color={OUT}>
            {i + 1}
          </T>
        ))}
        <g stroke={INK} strokeWidth={4} fill="none" opacity={ramp(f, 2, 10)}>
          <path d={`M ${x0} 700 v 34 M ${x1} 700 v 34 M ${x0} 717 H ${960 - 130} M ${960 + 130} 717 H ${x1}`} />
        </g>
        <T x={960} y={730} size={40} color={done ? colors.gold : INK} opacity={ramp(f, 2, 10)}>
          1 FOOT
        </T>
        {/* the pulse of light */}
        <path d={`M ${Math.max(x0, px - 260)} 500 H ${px}`} stroke="#fff" strokeWidth={10} strokeLinecap="round" opacity={0.35} />
        <path d={`M ${Math.max(x0, px - 90)} 500 H ${px}`} stroke="#fff" strokeWidth={10} strokeLinecap="round" />
        <circle cx={px} cy={500} r={16} fill="#fff" />
        <circle cx={px} cy={500} r={34} fill="#fff" opacity={0.2} />
        <path d={`M ${x0} 470 v 60 M ${x1} 470 v 60`} stroke={INK} strokeWidth={4} strokeDasharray="8 8" opacity={0.6} />
        {/* the stopwatch */}
        <rect x={560} y={250} width={800} height={130} rx={10} fill="#05080d" stroke={done ? colors.gold : SIG} strokeWidth={5} />
        <T x={960} y={340} size={80} color={done ? colors.gold : INK}>
          {done ? "0.000000001 s" : "0.000000000 s"}
        </T>
        <rect x={580} y={392} width={760 * u} height={10} fill={done ? colors.gold : SIG} />
      </Svg>
      <Cap3 parts={["1 BILLIONTH OF A SECOND", "= ABOUT 1 FOOT"]} on={[ramp(f, b, b + 6), ramp(f, b + 4, b + 10)]} a={at(16, "S23:foot")} sep=" " />
    </Navy>
  );
};

// =====================================================================
// 18 · the satellites don't know where they are; beat: they're told
// =====================================================================

const S18: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(18, 0);
  if (f >= b) {
    const g = f - b;
    const t = gt(18, f);
    const sat = satPos(TOLD_SAT, t);
    const cam = upCam(1, t, TOLD_SAT);
    return (
      <AbsoluteFill>
        <SpaceCanvas camera={{ ...cam, position: [cam.position[0] - g * 0.03, cam.position[1], cam.position[2] - g * 0.04] }} sun={DAY}>
          <Stars />
          <Earth spin={SPIN} sun={DAY}>
            <Dish scale={1.7} on={ramp(g, 0, 8)} />
          </Earth>
          <Constellation t={t} rings={0.22} hi={(i) => (i === TOLD_SAT ? ramp(g, 14, 24) : 0)} />
          <Beam from={GROUND} to={sat} p={ramp(g, 3, 20)} t={f / 30} packets={6} />
        </SpaceCanvas>
        <CapR text="THEY'RE TOLD" a={2} />
        <Nts />
      </AbsoluteFill>
    );
  }
  const t = f / 30;
  const kn = at(18, "S26:know");
  const q = ramp(f, kn - 4, kn + 8);
  const rot: V3 = [0.14, 0.2 + f * 0.0045, 0.06];
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={{ position: [9.5, 3.4, 17.5 - f * 0.012], target: [0, 0.9, 0], fov: 38 }} sun={DAY}>
        <Stars />
        <GpsSat rotation={rot} t={t} />
        <SignalRings rotation={rot} t={t} o={0.6} />
      </SpaceCanvas>
      <div style={{ position: "absolute", left: 960, top: 80 + 8 * Math.sin(f / 9), translate: "-50% 0", scale: String(0.6 + 0.4 * q), opacity: q, ...mono, fontSize: 240, lineHeight: 1, color: colors.gold, textShadow: "8px 10px 0 rgba(0,0,0,0.55)" }}>?</div>
      <CapR text="THE PART NOBODY TELLS YOU" size={36} a={at(18, "S25:part")} />
      <Lower text="WHERE AM I?" a={kn + 6} y={800} color={INK} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 19 · track, predict, upload
// =====================================================================

/** The monitor stations drawn on the wall map: Colorado, Hawaii, Cape Canaveral, Ascension, Diego Garcia, Kwajalein. */
const STATIONS: [number, number][] = [
  [-104.5, 38.8],
  [-158, 21.5],
  [-80.6, 28.5],
  [-14.4, -7.9],
  [72.4, -7.3],
  [167.7, 8.7],
];

const S19: React.FC = () => {
  const f = useCurrentFrame();
  const tr = at(19, "S28:tracks");
  const pr = at(19, "S28:predicts");
  const ob = at(19, "S28:orbit");
  const ck = at(19, "S28:clock");
  const se = at(19, "S28:sends");
  const fr = at(19, "S28:fresh");
  const fly = ramp(f, fr - 2, fr + 22);
  const title = (x: number, s: string, c: number) => (
    <T x={x} y={180} size={30} color={f >= c ? colors.gold : INK} opacity={f >= c ? 1 : 0.4}>
      {s}
    </T>
  );
  const op = ramp(f, ob - 4, ob + 20);
  const cp = ramp(f, ck - 4, ck + 16);
  const k = 520 / 1920;
  return (
    <AbsoluteFill style={{ background: "#0c1224" }}>
      <Console frame={f}>
        {title(644, "TRACK", tr)}
        {title(1060, "PREDICT", pr)}
        {title(1380, "UPLOAD", se)}
        {/* predict: the orbit ahead, and the clock's drift ahead */}
        <g opacity={0.35 + 0.65 * ramp(f, pr - 4, pr + 6)}>
          <rect x={930} y={198} width={260} height={292} rx={6} fill="#0a1124" stroke="#3d4a6b" strokeWidth={3} />
          <circle cx={1010} cy={292} r={20} fill="#2a66b0" />
          <path d="M 962 300 A 60 44 -20 0 1 1060 250" fill="none" stroke={INK} strokeWidth={4} />
          <Draw d="M 1060 250 A 60 44 -20 0 1 1066 316" p={op} color={SIG} w={4} dash="9 8" />
          <circle cx={1060} cy={250} r={8} fill={INK} />
          <T x={1124} y={300} size={26} color={INK} anchor="middle" opacity={op}>
            ORBIT
          </T>
          <path d="M 950 352 H 1170" stroke="#3d4a6b" strokeWidth={3} />
          <path d="M 956 462 L 1050 428" fill="none" stroke={INK} strokeWidth={4} />
          <Draw d="M 1050 428 L 1164 387" p={cp} color={SIG} w={4} dash="9 8" />
          <circle cx={1050} cy={428} r={8} fill={INK} />
          <T x={1010} y={392} size={26} color={INK} opacity={cp}>
            CLOCK
          </T>
        </g>
        <rect x={1220} y={198} width={320} height={292} rx={6} fill="#0a1124" stroke="#3d4a6b" strokeWidth={3} strokeDasharray={f < se ? "12 10" : undefined} />
        {/* arrows between the panes */}
        <path d="M 908 344 H 924 M 1196 344 H 1212" stroke={colors.gold} strokeWidth={6} strokeLinecap="round" opacity={ramp(f, pr, pr + 8)} />
      </Console>
      {/* track: the wall map with the monitor stations */}
      <div style={{ position: "absolute", left: 384, top: 198, width: 520, height: 292, overflow: "hidden", outline: "3px solid #3d4a6b" }}>
        <div style={{ position: "relative", width: 1920, height: 1080, transform: `scale(${k})`, transformOrigin: "0 0" }}>
          <GeoMap view={VIEWS.world} night>
            {(v) => (
              <>
                {[0, 1, 2].map((s) => {
                  const lon = ((f * 1.1 + s * 120 + 180) % 360) - 180;
                  const lat = 52 * Math.sin((lon / 180) * Math.PI * 1 + s * 2.1);
                  const [x, y] = proj(v, lon, lat);
                  return (
                    <g key={s}>
                      <rect x={x - 22} y={y - 22} width={44} height={44} fill="#fff" stroke={OUT} strokeWidth={6} />
                      {f >= tr
                        ? STATIONS.map((st, i) => {
                            const [sx, sy] = proj(v, st[0], st[1]);
                            return Math.hypot(sx - x, sy - y) < 520 ? <path key={i} d={`M ${sx} ${sy} L ${x} ${y}`} stroke={SIG} strokeWidth={8} opacity={0.7} strokeDasharray="26 20" strokeDashoffset={-f * 4} /> : null;
                          })
                        : null}
                    </g>
                  );
                })}
                {STATIONS.map((st, i) => {
                  const [x, y] = proj(v, st[0], st[1]);
                  const on = i === 0 ? 1 : ramp(f, tr + i * 3, tr + 6 + i * 3);
                  const u = ((f / 30 + i * 0.3) % 1 + 1) % 1;
                  return (
                    <g key={i} opacity={on}>
                      <circle cx={x} cy={y} r={30 + 60 * u} fill="none" stroke={i === 0 ? colors.gold : SIG} strokeWidth={8} opacity={1 - u} />
                      <circle cx={x} cy={y} r={26} fill={i === 0 ? colors.gold : SIG} stroke={OUT} strokeWidth={8} />
                    </g>
                  );
                })}
              </>
            )}
          </GeoMap>
        </div>
      </div>
      <UploadCard x={lerp(1380, 960, fly)} y={lerp(344, 452, fly)} s={lerp(0.4, 0.92, fly)} p={ramp(f, se - 2, se + 6)} rows={ramp(f, se, fr + 20)} />
      <Cap3 parts={["TRACK", "PREDICT", "UPLOAD"]} on={[ramp(f, tr, tr + 6), ramp(f, pr, pr + 6), ramp(f, se, se + 6)]} a={2} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 20 · once a day, each satellite
// =====================================================================

const S20: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(20);
  const turn = ramp(f, 6, L - 10, 0, 1, (x) => x);
  const cx = 960;
  const cy = 510;
  const r = 250;
  const ang = turn * Math.PI * 2;
  const n = Math.min(30, Math.floor(turn * 30 + 0.001) + (turn > 0 ? 1 : 0));
  return (
    <Navy>
      <Svg>
        <circle cx={cx} cy={cy} r={r} fill="#0f1830" stroke={INK} strokeWidth={6} />
        {Array.from({ length: 24 }, (_, i) => {
          const a = (i / 24) * Math.PI * 2;
          const big = i % 6 === 0;
          return <path key={i} d={`M ${cx + Math.sin(a) * (r - (big ? 34 : 20))} ${cy - Math.cos(a) * (r - (big ? 34 : 20))} L ${cx + Math.sin(a) * (r - 6)} ${cy - Math.cos(a) * (r - 6)}`} stroke={INK} strokeWidth={big ? 6 : 3} />;
        })}
        {[
          ["0", 0, -1],
          ["6", 1, 0],
          ["12", 0, 1],
          ["18", -1, 0],
        ].map(([s, dx, dy]) => (
          <T key={s as string} x={cx + (dx as number) * (r - 66)} y={cy + (dy as number) * (r - 66) + 12} size={34} color={INK} opacity={0.8}>
            {s}
          </T>
        ))}
        {/* one upload per satellite, placed around the day */}
        {Array.from({ length: 30 }, (_, i) => {
          const a = (i / 30) * Math.PI * 2;
          const on = ang >= a - 0.001 && f >= 6 ? 1 : 0;
          const x = cx + Math.sin(a) * (r + 44);
          const y = cy - Math.cos(a) * (r + 44);
          return (
            <g key={i} transform={`translate(${x} ${y}) rotate(${(a * 180) / Math.PI})`} opacity={0.18 + 0.82 * on}>
              <rect x={-9} y={-12} width={18} height={24} rx={3} fill={on ? colors.gold : INK} stroke={OUT} strokeWidth={2} />
              <rect x={-24} y={-5} width={12} height={10} fill={on ? SIG : INK} />
              <rect x={12} y={-5} width={12} height={10} fill={on ? SIG : INK} />
            </g>
          );
        })}
        <path d={`M ${cx} ${cy} L ${cx + Math.sin(ang) * (r - 44)} ${cy - Math.cos(ang) * (r - 44)}`} stroke={colors.gold} strokeWidth={9} strokeLinecap="round" />
        <circle cx={cx} cy={cy} r={14} fill={colors.gold} />
        <T x={1540} y={410} size={34} color={INK}>
          ONE DAY
        </T>
        <rect x={1330} y={450} width={420} height={120} rx={8} fill="#05080d" stroke={colors.gold} strokeWidth={4} />
        <T x={1540} y={500} size={30} color={INK}>
          UPLOADS TODAY
        </T>
        <T x={1540} y={552} size={46} color={colors.gold}>
          {n} OF 30
        </T>
      </Svg>
      <Cap text="ONCE A DAY, EACH SATELLITE" a={4} y={70} />
    </Navy>
  );
};

// =====================================================================
// 21 · thirty satellites reading from a script
// =====================================================================

const S21: React.FC = () => {
  const f = useCurrentFrame();
  const t = gt(21, f);
  const rd = at(21, "S31");
  const sh = ramp(f, rd, rd + 24);
  const wave = (i: number) => (f > rd + 24 ? 0.6 * Math.max(0, Math.sin(f / 9 - i * 0.7)) ** 6 : 0);
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={wideCam(0.1 + f * 0.0014, 90 - f * 0.03, 22)} sun={DAY}>
        <Stars />
        <Earth spin={SPIN} sun={DAY}>
          <Dish scale={1.7} on={sh} />
        </Earth>
        <Constellation t={t} rings={0.4} sheets={sh * 1.6} hi={wave} />
      </SpaceCanvas>
      <CapR text="30 SATELLITES" a={at(21, "S30:thirty")} out={rd - 2} />
      <CapR text="30 SATELLITES READING FROM A SCRIPT" size={36} a={at(21, "S31:reading")} />
      <Nts />
    </AbsoluteFill>
  );
};

// =====================================================================
// 22 · the script is written on the ground
// =====================================================================

const ARC22 = Array.from({ length: 9 }, (_, i) => {
  const u = i / 8;
  return [200 + u * 1520, 300 - 96 * Math.sin(u * Math.PI)] as const;
});
const FEED22: [number, number] = [1169, 564];

const S22: React.FC = () => {
  const f = useCurrentFrame();
  const w = at(22, "S32:written");
  const gy = 800;
  return (
    <Navy>
      <Svg>
        <rect x={0} y={gy} width={1920} height={280} fill="#0b0c18" />
        {ARC22.map(([x, y], i) => {
          const p = ramp(f, 2 + i * 2, 16 + i * 2);
          const sx = x;
          const sy = y + 78;
          const u = (((f / 26 + i * 0.37) % 1) + 1) % 1;
          return (
            <g key={i}>
              {/* the thin line from the sheet down to the dish, and a page going up it */}
              <path d={`M ${sx} ${sy + 24} L ${FEED22[0]} ${FEED22[1]}`} stroke={SIG} strokeWidth={3} opacity={0.55} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
              {p > 0.98 ? <rect x={lerp(FEED22[0], sx, u) - 7} y={lerp(FEED22[1], sy + 24, u) - 9} width={14} height={18} fill="#f4efe2" opacity={0.9 * Math.sin(u * Math.PI)} /> : null}
              <Sat2D x={x} y={y} s={0.4} />
              <g transform={`translate(${sx} ${sy}) rotate(${3 * Math.sin(f / 14 + i)})`}>
                <path d="M 0 -42 V -24" stroke={INK} strokeWidth={3} />
                <rect x={-17} y={-24} width={34} height={46} fill="#f4efe2" stroke={OUT} strokeWidth={3} />
                <path d="M -10 -12 H 10 M -10 -2 H 10 M -10 8 H 4" stroke="#5a4a30" strokeWidth={3} />
              </g>
            </g>
          );
        })}
        <DishSite x={1000} y={gy} s={0.8} lit={0.8 + 0.2 * Math.sin(f / 15)} />
        <circle cx={FEED22[0]} cy={FEED22[1]} r={16 + 5 * Math.sin(f / 5)} fill={SIG} opacity={0.3} />
        <g opacity={ramp(f, w, w + 8)}>
          <path d="M 640 742 H 560 V 700" fill="none" stroke={colors.gold} strokeWidth={4} />
          <rect x={300} y={628} width={380} height={72} fill="rgba(3,8,20,0.92)" stroke={colors.gold} strokeWidth={4} />
          <T x={490} y={676} size={34} color={colors.gold}>
            CONTROL STATION
          </T>
        </g>
      </Svg>
      <Cap text="THE SCRIPT IS WRITTEN ON THE GROUND" a={at(22, "S32:script")} />
    </Navy>
  );
};

// =====================================================================
// 23 · one more thing: the time
// =====================================================================

const BigPin: React.FC<{ x: number; y: number; s: number; p: number; color?: string }> = ({ x, y, s, p, color = RED }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p}>
    <path d="M 0 0 L -52 -112 A 64 64 0 1 1 52 -112 Z" fill={color} stroke={OUT} strokeWidth={6} strokeLinejoin="round" />
    <circle cx={0} cy={-150} r={24} fill="#0f1830" stroke={OUT} strokeWidth={5} />
  </g>
);

const S23: React.FC = () => {
  const f = useCurrentFrame();
  const s34 = at(23, "S34");
  const tm = at(23, "S34:time");
  const ch = at(23, "S34:cheapest");
  const pinIn = ramp(f, 12, 30);
  const sw = ramp(f, tm - 6, tm + 12);
  const grow = ramp(f, tm, ch + 10);
  return (
    <Navy>
      <Svg>
        <SigArcs x={960} y={232} t={f / 30} n={3} reach={150} p={0.8} spread={1.1} />
        <Sat2D x={960} y={190 + 4 * Math.sin(f / 18)} s={0.95} />
        {/* what you expect it to hand you */}
        <BigPin x={960} y={lerp(330, 640, pinIn)} s={lerp(0.3, 1.25, pinIn) * (1 - 0.5 * sw)} p={pinIn * (1 - sw)} />
        {/* what it really hands out */}
        <g opacity={sw}>
          {Array.from({ length: 60 }, (_, i) => {
            const a = (i / 60) * Math.PI * 2;
            const rr = lerp(120, 196, grow) + 26;
            const on = i <= Math.floor((f / 2.5) % 60);
            return <circle key={i} cx={960 + Math.sin(a) * rr} cy={560 - Math.cos(a) * rr} r={i % 5 === 0 ? 5 : 3} fill={on ? colors.gold : INK} opacity={on ? 1 : 0.35} />;
          })}
          <ClockFace x={960} y={560} r={lerp(120, 196, grow)} s={0.6 + 0.4 * sw} t={Math.floor(f / 2.5)} hm={0.12 + f / 2400} />
        </g>
        <g opacity={ramp(f, s34 + 4, s34 + 14) * (1 - ramp(f, ch - 8, ch))}>
          <T x={1340} y={420} size={32} color={SIG} anchor="middle">
            EVERY SATELLITE
          </T>
          <T x={1340} y={464} size={32} color={SIG} anchor="middle">
            CARRIES THE TIME
          </T>
        </g>
      </Svg>
      <CapR
        a={6}
        text={
          <>
            ONE MORE THING<span style={{ opacity: 0.25 + 0.75 * ramp(f, tm, tm + 6) }}>: THE TIME</span>
          </>
        }
      />
      <Lower text="THE WORLD'S CHEAPEST GOOD CLOCK" a={ch} y={812} color={colors.gold} />
    </Navy>
  );
};

// =====================================================================
// 24 · cell towers, power companies, stock exchanges
// =====================================================================

/** A small cabinet with a clock, fed by a GPS puck on its roof. Base at x, y. */
const ClockBox: React.FC<{ x: number; y: number; t: number; on: number }> = ({ x, y, t, on }) => (
  <g>
    <path d={`M ${x} ${y - 116} v -24`} stroke={on > 0.5 ? SIG : OFF} strokeWidth={5} />
    <path d={`M ${x - 20} ${y - 140} h 40 a 20 16 0 0 0 -40 0 Z`} fill={on > 0.5 ? SIG : "#39415a"} stroke={on > 0.5 ? SIG : OFF} strokeWidth={5} strokeLinejoin="round" />
    <rect x={x - 58} y={y - 116} width={116} height={116} rx={8} fill="#18233f" stroke={INK} strokeWidth={5} />
    <ClockFace x={x} y={y - 58} r={40} t={t} />
  </g>
);
const PUCKS: [number, number][] = [
  [475, 613],
  [1105, 592],
  [1680, 592],
];

const S24: React.FC = () => {
  const f = useCurrentFrame();
  const cues = [4, beatAt(24, 0), beatAt(24, 1)];
  const lit = cues.map((c) => ramp(f, c, c + 8));
  const t = f / 2.5;
  const gy = 740;
  const names = ["CELL TOWERS", "POWER COMPANIES", "STOCK EXCHANGES"];
  const xs = [400, 960, 1520];
  return (
    <Navy>
      <Svg>
        <path d={`M 120 ${gy} H 1800`} stroke={INK} strokeWidth={4} opacity={0.5} />
        <SigArcs x={960} y={176} t={f / 30} n={3} reach={110} p={0.8} spread={1.6} />
        <Sat2D x={960} y={140} s={0.7} />
        {PUCKS.map(([x, y], i) => (
          <path key={i} d={`M 960 190 L ${x} ${y - 14}`} stroke={SIG} strokeWidth={4} strokeDasharray="14 12" strokeDashoffset={-f * 2.4} opacity={0.8 * lit[i]} />
        ))}
        <g opacity={0.2 + 0.8 * lit[0]}>
          <CellTower x={360} y={gy} s={0.72} t={t} gps={lit[0]} waves={lit[0] * (0.6 + 0.4 * Math.sin(f / 6))} />
        </g>
        <g opacity={0.2 + 0.8 * lit[1]}>
          <TowerIcon x={822} y={gy} h={250} s={1.25} />
          <path d="M 772 515 Q 860 560 936 590 M 872 515 Q 930 550 962 590" fill="none" stroke={INK} strokeWidth={3} />
          <XfmrIcon x={962} y={gy - 54} s={1.3} />
          <ClockBox x={1105} y={gy} t={t} on={lit[1]} />
        </g>
        <g opacity={0.2 + 0.8 * lit[2]}>
          <rect x={1360} y={450} width={240} height={220} rx={10} fill="#0a1124" stroke={INK} strokeWidth={5} />
          <path d={`M 1480 670 V ${gy} M 1430 ${gy} H 1530`} stroke={INK} strokeWidth={6} />
          {[0, 1, 2, 3].map((r) => {
            const up = (r + Math.floor(f / 14)) % 2 === 0;
            return (
              <g key={r} transform={`translate(1382 ${474 + r * 48})`}>
                <path d={up ? "M 0 22 L 13 0 L 26 22 Z" : "M 0 0 L 13 22 L 26 0 Z"} fill={up ? OK : RED} />
                <rect x={42} y={2} width={70 + ((r * 53) % 50)} height={20} fill={INK} opacity={0.75} />
                <rect x={166} y={2} width={30} height={20} fill={up ? OK : RED} opacity={0.8} />
              </g>
            );
          })}
          <ClockBox x={1680} y={gy} t={t} on={lit[2]} />
        </g>
        {names.map((s, i) => (
          <T key={s} x={xs[i]} y={gy + 70} size={36} color={colors.gold} opacity={lit[i]}>
            {s}
          </T>
        ))}
      </Svg>
    </Navy>
  );
};

// =====================================================================
// 25 · mostly not about the map
// =====================================================================

const S25: React.FC = () => {
  const f = useCurrentFrame();
  const no = at(25, "S38:nothing");
  const g = ramp(f, no - 22, no + 10);
  const r = lerp(120, 236, g);
  const cx = lerp(1240, 960, g);
  const tick = Math.floor(f / 2.5);
  return (
    <Navy>
      <Svg>
        <BigPin x={lerp(680, 250, g)} y={lerp(690, 800, g)} s={lerp(1.9, 0.5, g)} p={1 - 0.45 * g} />
        <T x={lerp(680, 250, g)} y={lerp(770, 846, g)} size={lerp(44, 28, g)} color={INK} opacity={1 - 0.4 * g}>
          THE MAP
        </T>
        {Array.from({ length: 60 }, (_, i) => {
          const a = (i / 60) * Math.PI * 2;
          const on = i <= tick % 60;
          return <circle key={i} cx={cx + Math.sin(a) * (r + 30)} cy={500 - Math.cos(a) * (r + 30)} r={i % 5 === 0 ? 6 : 3.5} fill={on ? colors.gold : INK} opacity={on ? 1 : 0.35} />;
        })}
        <ClockFace x={cx} y={500} r={r} t={tick} hm={0.14 + f / 2400} />
        <T x={cx} y={500 + r + 84} size={lerp(34, 44, g)} color={colors.gold}>
          THE TIME
        </T>
      </Svg>
      <CapR text="MOSTLY NOT ABOUT THE MAP" a={no} />
    </Navy>
  );
};

void fonts;

export const SHOTS_A: Record<number, React.FC> = {
  1: S1,
  2: S2,
  3: S3,
  4: S4,
  5: S5,
  6: S6,
  7: S7,
  8: S8,
  9: S9,
  10: S10,
  11: S11,
  12: S12,
  13: S13,
  14: S14,
  15: S15,
  16: S16,
  17: S17,
  18: S18,
  19: S19,
  20: S20,
  21: S21,
  22: S22,
  23: S23,
  24: S24,
  25: S25,
};
