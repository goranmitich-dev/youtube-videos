import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { rng } from "../../orbit/three/Space";
import { colors, fonts } from "../theme";
import { Beam, COLORADO, Constellation, DAY, Dish, Earth, R, SignalRings, SpaceCanvas, satPos, spinFor, Stars, surface, wideCam } from "../three/Orbit";
import type { V3 } from "../three/Orbit";
import { at, beatAt, ramp, shotLen } from "./common";
import { Binder, Cap, CapR, CheckBox, Console, DayBar, Flow, GeoMap, INK, Lower, mono, Navy, OK, OUT, QDoc, REAL, RealBg, RealFrame, RealTag, Receiver, RED, Sat2D, SCN, SIG, SigArcs, Stamp, Svg, WARN } from "./kit";

/*
 * Part F: shots 132–160. "Days 5 to 7: the fix, and the tail" (132–147), "What a week costs" (148–154; 154 ends in a
 * 2 s music-only hold) and the first fix of "Five fixes" (155–160; ChG continues the THE FIXES card from 161).
 * SCENARIO shots carry the DayBar (day 6, then day 7 from shot 137); REAL shots carry the gold tag. No people,
 * no logos, no program names.
 */

const MONO = "IBM Plex Mono";
const SERIF = "EB Garamond";
const PAPER = colors.parchment;
const DARK = colors.ink;
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const typed = (s: string, p: number) => s.slice(0, Math.round(s.length * clamp01(p)));

const Tx: React.FC<{ x: number; y: number; size?: number; fill?: string; anchor?: "start" | "middle" | "end"; o?: number; ls?: number; font?: string; weight?: number; italic?: boolean; children: React.ReactNode }> = ({ x, y, size = 30, fill = INK, anchor = "start", o = 1, ls = 2, font = MONO, weight = 600, italic, children }) => (
  <text x={x} y={y} fontFamily={font} fontWeight={weight} fontStyle={italic ? "italic" : undefined} fontSize={size} fill={fill} textAnchor={anchor} letterSpacing={ls} opacity={o} style={{ whiteSpace: "pre" }}>
    {children}
  </text>
);

// =====================================================================
// 132, 133 · Sunday: they've found it; the fix is small
// =====================================================================

const LIST_ROWS = ["01", "02", "03", "04", "05", "06", "07"].map((n, i) => ({ sat: `SAT ${n}`, plane: `PLANE ${"AABBCCD"[i]}` }));
const BUG = 2;

/** 132 · the console; a scan bar runs down a table on the wall and stops on one line. */
const Shot132: React.FC = () => {
  const f = useCurrentFrame();
  const found = at(132, "S198:found");
  const pos = lerp(0, 6, ramp(f, 4, 32)) - 4 * ramp(f, 32, found - 4);
  const lock = ramp(f, found - 4, found + 4);
  const z = 1 + 0.05 * ramp(f, 0, shotLen(132));
  return (
    <AbsoluteFill style={{ background: "#0c1224" }}>
      <AbsoluteFill style={{ transform: `translateY(62px) scale(${z})`, transformOrigin: "960px 380px" }}>
        <Console frame={f}>
          <Tx x={420} y={196} size={28} fill={SIG} ls={4}>
            CONSTELLATION TABLE
          </Tx>
          <Tx x={1500} y={196} size={22} fill={INK} anchor="end" o={0.5} ls={3}>
            ILLUSTRATIVE
          </Tx>
          <path d="M 420 214 H 1500" stroke={SIG} strokeWidth={3} opacity={0.7} />
          <rect x={410} y={232 + pos * 44} width={1100} height={40} fill={lock > 0.5 ? WARN : SIG} opacity={lock > 0.5 ? 0.3 + 0.12 * Math.sin(f / 4) : 0.16} />
          {lock > 0.5 ? <rect x={410} y={232 + BUG * 44} width={1100} height={40} fill="none" stroke={WARN} strokeWidth={4} /> : null}
          {LIST_ROWS.map((r, i) => {
            const hot = i === BUG && lock > 0.5;
            return (
              <g key={i} opacity={ramp(f, i * 2 - 14, i * 2 - 6, 0.4, 1)}>
                <Tx x={450} y={262 + i * 44} size={30} fill={hot ? WARN : INK}>
                  {r.sat}
                </Tx>
                <Tx x={800} y={262 + i * 44} size={30} fill={hot ? WARN : INK} o={hot ? 1 : 0.8}>
                  {r.plane}
                </Tx>
                <Tx x={1200} y={262 + i * 44} size={30} fill={hot ? WARN : OK}>
                  IN USE
                </Tx>
              </g>
            );
          })}
        </Console>
      </AbsoluteFill>
      <DayBar day={6} a={4} />
      <CapR text="THEY'VE FOUND IT" a={found - 8} />
    </AbsoluteFill>
  );
};

/** 133 · close on the table: one value changes. */
const Shot133: React.FC = () => {
  const f = useCurrentFrame();
  const small = at(133, "S199:small");
  const del = ramp(f, small - 2, small + 5);
  const typ = ramp(f, small + 6, small + 17);
  const done = ramp(f, small + 18, small + 26);
  const val = typ > 0 ? typed("RETIRED", typ) : "IN USE".slice(0, Math.round(6 * (1 - del)));
  const curX = 1180 + val.length * 33;
  const z = 1 + 0.03 * ramp(f, 0, shotLen(133));
  return (
    <Navy>
      <Svg style={{ transform: `scale(${z})`, transformOrigin: "960px 560px" }}>
        <rect x={150} y={232} width={1620} height={620} rx={14} fill="#060b18" stroke="#3d4a6b" strokeWidth={8} />
        <Tx x={220} y={300} size={36} fill={SIG} ls={5}>
          CONSTELLATION TABLE
        </Tx>
        <Tx x={1700} y={300} size={26} anchor="end" o={0.55} ls={3}>
          ILLUSTRATIVE
        </Tx>
        <path d="M 220 322 H 1700" stroke={SIG} strokeWidth={4} opacity={0.7} />
        <rect x={200} y={500} width={1520} height={76} fill={done > 0.5 ? OK : WARN} opacity={0.22 + 0.06 * Math.sin(f / 5)} />
        <rect x={200} y={500} width={1520} height={76} fill="none" stroke={done > 0.5 ? OK : WARN} strokeWidth={5} />
        {LIST_ROWS.slice(0, 5).map((r, i) => {
          const hot = i === BUG;
          const c = hot ? (done > 0.5 ? OK : WARN) : INK;
          const y = 380 + i * 88;
          return (
            <g key={i} opacity={hot ? 1 : 0.6}>
              <Tx x={260} y={y + 16} size={50} fill={c}>
                {r.sat}
              </Tx>
              <Tx x={700} y={y + 16} size={50} fill={c}>
                {r.plane}
              </Tx>
              <Tx x={1180} y={y + 16} size={50} fill={hot ? c : OK}>
                {hot ? val : "IN USE"}
              </Tx>
            </g>
          );
        })}
        {done < 0.5 ? <rect x={curX + 4} y={510} width={26} height={56} fill={WARN} opacity={0.5 + 0.5 * Math.cos(f / 2.2)} /> : null}
        <path d="M 1610 540 L 1632 562 L 1676 512" fill="none" stroke={OK} strokeWidth={12} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - done} />
        <Tx x={220} y={822} size={30} fill={OK} o={ramp(f, small + 22, small + 30)} ls={4}>
          1 VALUE CHANGED
        </Tx>
      </Svg>
      <DayBar day={6} />
      <CapR text="THE FIX IS SMALL" a={3} />
    </Navy>
  );
};

// =====================================================================
// 134, 136, 137 · the re-upload in orbit; the flags come off
// =====================================================================

const NSAT = 30;
const TRAVEL = 5;
const SPIN_RATE = 0.004;
const A134 = 0.45;
const A136 = A134 + 2.7;
const T136 = 9;
const toward = (a: number): V3 => [Math.sin(a), 0, Math.cos(a)];
/** The kit's daytime sun, turned with the camera (so the side we look at is lit). */
const sunAt = (a: number): V3 => [DAY[0] * Math.cos(a) + DAY[2] * Math.sin(a), DAY[1], -DAY[0] * Math.sin(a) + DAY[2] * Math.cos(a)];
const SUN136 = sunAt(A136);
const spin134 = (f: number) => spinFor(COLORADO[0], toward(A134 - 0.3)) + f * SPIN_RATE;
/** g = frames since shot 136 began (137 continues the same move). */
const spin136 = (g: number) => spinFor(COLORADO[0], toward(A136 - 0.45)) + g * SPIN_RATE;
const unit = (v: V3): V3 => {
  const n = Math.hypot(v[0], v[1], v[2]) || 1;
  return [v[0] / n, v[1] / n, v[2] / n];
};

/** Which satellite each upload goes to: always the one best in view of Colorado at that moment. */
const SCHED = (() => {
  const left = new Set(Array.from({ length: NSAT }, (_, i) => i));
  const shot: number[] = Array(NSAT).fill(136);
  const fire: number[] = Array(NSAT).fill(0);
  const pick = (frames: number[], spinAt: (f: number) => number, tAt: (f: number) => number, n: number) =>
    frames.forEach((fr) => {
      const c = unit(surface(COLORADO, spinAt(fr), R));
      let best = -1;
      let bd = -9;
      left.forEach((i) => {
        const s = unit(satPos(i, tAt(fr)));
        const d = s[0] * c[0] + s[1] * c[1] + s[2] * c[2];
        if (d > bd) {
          bd = d;
          best = i;
        }
      });
      left.delete(best);
      shot[best] = n;
      fire[best] = fr;
    });
  pick(Array.from({ length: 11 }, (_, k) => 3 + k * 5), spin134, (f) => f / 30, 134);
  pick(Array.from({ length: 19 }, (_, k) => 2 + k * 3), spin136, (g) => T136 + g / 30, 136);
  return { shot, fire };
})();

/** The red flag of the kit's small satellite, drawn on its own (so a re-uploaded satellite can be white and still flagged). */
const Flag3: React.FC<{ position: V3; scale: number; k: number }> = ({ position, scale, k }) => {
  const look = useMemo(() => {
    const m = new THREE.Matrix4().lookAt(new THREE.Vector3(...position), new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, 1, 0));
    return new THREE.Euler().setFromRotationMatrix(m);
  }, [position[0], position[1], position[2]]); // eslint-disable-line react-hooks/exhaustive-deps
  if (k < 0.02) return null;
  return (
    <group position={position} rotation={look} scale={scale}>
      <group position={[0, 0.35, 0]} scale={k}>
        <mesh position={[0, 0.55, 0]}>
          <cylinderGeometry args={[0.04, 0.04, 1.1, 6]} />
          <meshBasicMaterial color="#e9f1fb" />
        </mesh>
        <mesh position={[0.36, 0.85, 0]}>
          <boxGeometry args={[0.7, 0.44, 0.05]} />
          <meshBasicMaterial color={colors.flag} />
        </mesh>
      </group>
    </group>
  );
};

const towardEarth = (pos: V3): V3 => {
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, -1, 0), new THREE.Vector3(-pos[0], -pos[1], -pos[2]).normalize());
  const e = new THREE.Euler().setFromQuaternion(q);
  return [e.x, e.y, e.z];
};

const SAT_SIZE = 1.7;

const OrbitScene: React.FC<{ sun?: V3; camA: number; spin: number; t: number; f: number; done: (i: number) => number; fireAt: (i: number) => number | null; flag: (i: number) => number; ping?: (i: number) => number }> = ({ sun = DAY, camA, spin, t, f, done, fireAt, flag, ping }) => {
  const from = surface(COLORADO, spin);
  const hi = (i: number) => {
    const fr = fireAt(i);
    return fr === null ? 0 : ramp(f, fr + TRAVEL - 2, fr + TRAVEL) * (1 - ramp(f, fr + TRAVEL, fr + TRAVEL + 12));
  };
  return (
    <SpaceCanvas camera={wideCam(camA, 92, 26)} sun={sun}>
      <Stars />
      <Earth spin={spin} sun={sun}>
        <Dish on={1} scale={2} />
      </Earth>
      <Constellation t={t} state={(i) => (done(i) > 0.5 ? 0 : 2)} hi={hi} size={SAT_SIZE} />
      {Array.from({ length: NSAT }, (_, i) => {
        const pos = satPos(i, t);
        const fr = fireAt(i);
        const pg = ping ? ping(i) : 0;
        return (
          <React.Fragment key={i}>
            {done(i) > 0.5 ? <Flag3 position={pos} scale={SAT_SIZE * (1 + 0.5 * hi(i))} k={flag(i)} /> : null}
            {fr !== null ? <Beam from={from} to={pos} p={ramp(f, fr, fr + TRAVEL)} o={1 - ramp(f, fr + TRAVEL + 2, fr + TRAVEL + 9)} t={f / 9} packets={3} width={2.6} /> : null}
            {pg > 0.01 ? <SignalRings position={pos} rotation={towardEarth(pos)} t={t * 2.2 + i * 0.37} n={2} reach={7} o={pg * 0.7} scale={0.6} /> : null}
          </React.Fragment>
        );
      })}
    </SpaceCanvas>
  );
};

/** 134 · beam after beam from Colorado; satellites turn from gray to white. */
const Shot134: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <OrbitScene camA={A134 + f * 0.0012} spin={spin134(f)} t={f / 30} f={f} done={(i) => (SCHED.shot[i] === 134 && f >= SCHED.fire[i] + TRAVEL ? 1 : 0)} fireAt={(i) => (SCHED.shot[i] === 134 ? SCHED.fire[i] : null)} flag={() => 1} />
      <DayBar day={6} />
      <CapR text="SENDING IT IS FAST" a={at(134, "S201:sending") - 2} />
    </AbsoluteFill>
  );
};

const Orbit136: React.FC<{ g: number }> = ({ g }) => {
  const off = at(137, "S204:flags") + shotLen(136);
  return (
    <OrbitScene
      sun={SUN136}
      camA={A136 + g * 0.0012}
      spin={spin136(g)}
      t={T136 + g / 30}
      f={g}
      done={(i) => (SCHED.shot[i] === 134 || g >= SCHED.fire[i] + TRAVEL ? 1 : 0)}
      fireAt={(i) => (SCHED.shot[i] === 136 ? SCHED.fire[i] : null)}
      flag={(i) => 1 - ramp(g, off - 3 + i * 0.7, off + 5 + i * 0.7)}
      ping={(i) => ramp(g, off + 10 + i * 0.7, off + 26 + i * 0.7)}
    />
  );
};

/** 136 · the last gray satellites turn white. */
const Shot136: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Orbit136 g={f} />
      <DayBar day={6} />
      <CapR text="AN AFTERNOON'S WORK" a={at(136, "S203:afternoon's") - 4} />
    </AbsoluteFill>
  );
};

/** 137 · Monday: the flags drop, the signals resume; beat: the day counter fills the frame, all eight pips lit. */
const Shot137: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(137, 0);
  const big = ramp(f, b, b + 18);
  return (
    <AbsoluteFill>
      <Orbit136 g={shotLen(136) + f} />
      <AbsoluteFill style={{ background: `rgba(4,8,20,${0.62 * big})` }} />
      <DayBar day={6 + ramp(f, 0, 6)} big={big} />
      <CapR text="GPS IS BACK" a={at(137, "S205:GPS") - 2} out={b - 4} color={OK} />
      <Lower text="ONE WEEK, ALMOST TO THE HOUR" a={b + 10} y={726} size={48} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 135 · REAL 2016 · fifteen satellites in an hour and a half
// =====================================================================

const Shot135: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(135, "S202:re-uploaded");
  const b = at(135, "S202:half");
  const good = at(135, "S202:good");
  const run = clamp01((f - a) / (b - a));
  const n = Math.min(15, Math.floor(run * 15 + 0.001) + (f >= a ? 1 : 0));
  const count = f < a ? 0 : Math.min(15, n);
  const min = Math.round(run * 90);
  const ang = run * 270;
  const SX = 400;
  const SY = 500;
  const SR = 190;
  const CX = 1250;
  const CY = 500;
  const RR = 285;
  const rad = (ang * Math.PI) / 180;
  const cardP = ramp(f, 16, 28) * (1 - ramp(f, a - 8, a));
  const cnt = ramp(f, a - 4, a + 6);
  const final = ramp(f, b - 4, b + 6);
  return (
    <RealBg>
      <Svg>
        {/* stopwatch: a two-hour dial */}
        <g transform={`translate(${SX} ${SY})`} opacity={ramp(f, 0, 10)}>
          <rect x={-26} y={-SR - 52} width={52} height={38} rx={6} fill={INK} />
          <circle r={SR} fill="#0c1326" stroke={INK} strokeWidth={10} />
          {ang > 0.5 ? <path d={`M 0 0 L 0 ${-SR + 18} A ${SR - 18} ${SR - 18} 0 ${ang > 180 ? 1 : 0} 1 ${Math.sin(rad) * (SR - 18)} ${-Math.cos(rad) * (SR - 18)} Z`} fill={REAL} opacity={0.4} /> : null}
          {Array.from({ length: 24 }, (_, i) => (
            <line key={i} x1={0} y1={-SR + 12} x2={0} y2={-SR + (i % 6 === 0 ? 40 : 26)} stroke={INK} strokeWidth={i % 6 === 0 ? 7 : 4} transform={`rotate(${i * 15})`} />
          ))}
          <Tx x={0} y={-SR + 78} size={30} anchor="middle">
            0
          </Tx>
          <Tx x={SR - 62} y={11} size={30} anchor="middle">
            30
          </Tx>
          <Tx x={0} y={SR - 56} size={30} anchor="middle">
            60
          </Tx>
          <Tx x={-SR + 62} y={11} size={30} anchor="middle">
            90
          </Tx>
          <line x1={0} y1={0} x2={Math.sin(rad) * (SR - 84)} y2={-Math.cos(rad) * (SR - 84)} stroke={REAL} strokeWidth={10} strokeLinecap="round" />
          <circle r={12} fill={REAL} />
        </g>
        <Tx x={SX} y={SY + SR + 86} size={46} anchor="middle" o={ramp(f, 4, 14) * (1 - final)}>
          {`${min} MIN`}
        </Tx>
        <Tx x={SX} y={SY + SR + 92} size={64} anchor="middle" fill={REAL} o={final}>
          1.5 HOURS
        </Tx>
        {/* the ring of fifteen */}
        <circle cx={CX} cy={CY} r={RR} fill="none" stroke={REAL} strokeWidth={3} opacity={0.35 * ramp(f, 0, 14)} strokeDasharray="6 12" />
        {Array.from({ length: 15 }, (_, i) => {
          const an = (-90 + i * 24) * (Math.PI / 180);
          const fi = a + ((b - a) * i) / 15;
          const up = f >= fi + 4 ? 0 : 1;
          const x = CX + Math.cos(an) * RR;
          const y = CY + Math.sin(an) * RR;
          const beam = ramp(f, fi - 2, fi + 4) * (1 - ramp(f, fi + 4, fi + 12));
          const pop = 1 + 0.25 * ramp(f, fi + 2, fi + 5) * (1 - ramp(f, fi + 5, fi + 14));
          return (
            <g key={i}>
              {beam > 0.01 ? <line x1={CX + Math.cos(an) * 150} y1={CY + Math.sin(an) * 150} x2={CX + Math.cos(an) * (RR - 46)} y2={CY + Math.sin(an) * (RR - 46)} stroke={SIG} strokeWidth={6} strokeDasharray="14 10" strokeDashoffset={-f * 4} opacity={beam} /> : null}
              <Sat2D x={x} y={y + 4} s={0.42 * pop} state={up} p={ramp(f, i * 1.2, 8 + i * 1.2)} />
            </g>
          );
        })}
        {/* the good upload, then the count */}
        <g opacity={cardP} transform={`translate(${CX} ${CY})`}>
          <rect x={-120} y={-92} width={240} height={150} rx={8} fill="#071022" stroke={f >= good ? OK : INK} strokeWidth={5} />
          {[0, 1, 2].map((k) => (
            <rect key={k} x={-92} y={-66 + k * 34} width={(150 - k * 28) * ramp(f, 20 + k * 6, 32 + k * 6)} height={16} fill={f >= good ? OK : INK} opacity={0.85} />
          ))}
          <path d="M 56 -6 L 72 12 L 102 -28" fill="none" stroke={OK} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, good, good + 8)} />
          <Tx x={0} y={102} size={32} anchor="middle" fill={OK} o={ramp(f, good - 2, good + 8)} ls={4}>
            GOOD DATA
          </Tx>
        </g>
        <g opacity={cnt}>
          <Tx x={CX} y={CY + 40} size={170} anchor="middle" font={SERIF} weight={700} fill="#ffffff" ls={0}>
            {count}
          </Tx>
          <Tx x={CX} y={CY + 92} size={30} anchor="middle" ls={4}>
            SATELLITES
          </Tx>
          <Tx x={CX} y={CY + 132} size={30} anchor="middle" ls={4}>
            RE-UPLOADED
          </Tx>
        </g>
      </Svg>
      <RealFrame />
      <RealTag year="2016" text="15 SATELLITES RE-UPLOADED IN 1.5 HOURS" />
    </RealBg>
  );
};

// =====================================================================
// 138, 139 · the receivers that stay frozen
// =====================================================================

const GRID_C = 10;
const GRID_R = 5;
const FROZEN = (() => {
  const r = rng(138);
  const s = new Set<number>();
  while (s.size < 9) s.add(Math.floor(r() * GRID_C * GRID_R));
  return s;
})();

const Shot138: React.FC = () => {
  const f = useCurrentFrame();
  const bec = at(138, "S208:Because");
  const dim = ramp(f, bec, bec + 16);
  return (
    <Navy>
      <Svg>
        {Array.from({ length: GRID_C * GRID_R }, (_, k) => {
          const c = k % GRID_C;
          const r = Math.floor(k / GRID_C);
          const x = 195 + c * 170;
          const y = 296 + r * 104;
          const on = f >= 6 + c * 2.4 + r * 1.6;
          const fz = FROZEN.has(k);
          const mode = fz ? (dim > 0.4 ? "frozen" : "off") : on ? "ok" : "off";
          const s = 0.56 * (fz ? 1 + 0.16 * dim + 0.03 * dim * Math.sin(f / 5 + k) : 1);
          return <Receiver key={k} x={x} y={y} s={s} mode={mode} label={false} p={fz ? 1 : 1 - 0.6 * dim} />;
        })}
      </Svg>
      <DayBar day={7} />
      <CapR text="EXCEPT IT ISN'T OVER" a={2} />
      <Lower text="SOME DIDN'T JUST LOSE THE SIGNAL" a={at(138, "S208:receivers") - 4} y={792} size={42} />
    </Navy>
  );
};

const Shot139: React.FC = () => {
  const f = useCurrentFrame();
  const z = 1 + 0.05 * ramp(f, 0, shotLen(139));
  return (
    <Navy>
      <Svg style={{ transform: `scale(${z})`, transformOrigin: "960px 540px" }}>
        <Receiver x={960} y={560} s={3} mode="frozen" label={false} />
        <Tx x={960} y={566} size={100} anchor="middle" fill={RED} ls={10} o={0.45 + 0.55 * (0.5 + 0.5 * Math.cos(f / 3.2))}>
          ERROR
        </Tx>
      </Svg>
      <DayBar day={7} />
      <CapR text="THEY CHOKED ON IT" a={2} />
    </Navy>
  );
};

// =====================================================================
// 140–145 · REAL April 2019 · the week counter rolls over
// =====================================================================

const Shot140: React.FC = () => {
  const f = useCurrentFrame();
  const roll = at(140, "S211:rolled");
  const inside = at(140, "S211:inside");
  const old = ["1", "0", "2", "3"];
  const sec = 42 + Math.floor((f - roll) / 30);
  const z = 1 + 0.04 * ramp(f, 0, shotLen(140));
  return (
    <RealBg>
      <Svg style={{ transform: `scale(${z})`, transformOrigin: "960px 520px" }}>
        <defs>
          <linearGradient id="f140drum" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#000" stopOpacity="0.75" />
            <stop offset="0.28" stopColor="#000" stopOpacity="0" />
            <stop offset="0.72" stopColor="#000" stopOpacity="0" />
            <stop offset="1" stopColor="#000" stopOpacity="0.75" />
          </linearGradient>
          <clipPath id="f140clip">
            <rect x={540} y={372} width={840} height={260} />
          </clipPath>
        </defs>
        <Tx x={960} y={318} size={56} anchor="middle" fill={REAL} ls={10} o={ramp(f, 4, 14)}>
          GPS WEEK
        </Tx>
        <g opacity={ramp(f, 0, 10)}>
          <rect x={516} y={348} width={888} height={308} rx={18} fill="#2a2418" stroke={REAL} strokeWidth={6} />
          <g clipPath="url(#f140clip)">
            {old.map((d, i) => {
              const x = 960 + (i - 1.5) * 208;
              const p = ramp(f, roll + (3 - i) * 4, roll + (3 - i) * 4 + 16);
              return (
                <g key={i}>
                  <rect x={x - 94} y={372} width={188} height={260} fill="#f1ead6" />
                  <Tx x={x} y={576 - p * 260} size={220} anchor="middle" fill={DARK} ls={0}>
                    {d}
                  </Tx>
                  <Tx x={x} y={576 + 260 - p * 260} size={220} anchor="middle" fill={DARK} ls={0}>
                    0
                  </Tx>
                  <rect x={x - 94} y={372} width={188} height={260} fill="url(#f140drum)" />
                  <rect x={x - 94} y={372} width={188} height={260} fill="none" stroke={OUT} strokeWidth={5} />
                </g>
              );
            })}
          </g>
        </g>
        <Tx x={960} y={726} size={32} anchor="middle" o={0.9 * ramp(f, inside - 4, inside + 8)} ls={4}>
          A 10-BIT COUNTER: 0 TO 1023
        </Tx>
        <Tx x={960} y={802} size={42} anchor="middle" fill={REAL} o={ramp(f, 14, 26)} ls={4}>
          {`APRIL 6, 2019 · 23:59:${sec} UTC`}
        </Tx>
      </Svg>
      <RealFrame />
      <RealTag year="APRIL 2019" a={2} />
      <CapR text="THE WEEK COUNTER ROLLED OVER" a={roll - 4} />
    </RealBg>
  );
};

/** A page of April 2019 (the 1st was a Monday). 560 x 440 at s = 1, centered on x,y. `cell(d)` draws under the date d. */
const calXY = (d: number): [number, number] => [-280 + (d % 7) * 80 + 40, -220 + 124 + Math.floor(d / 7) * 64 + 32];
const AprCal: React.FC<{ x: number; y: number; s?: number; p?: number; cell?: (d: number) => React.ReactNode; over?: React.ReactNode }> = ({ x, y, s = 1, p = 1, cell, over }) => (
  <g transform={`translate(${x} ${y + (1 - p) * 20}) scale(${s})`} opacity={p}>
    <rect x={-268} y={-206} width={560} height={444} fill="rgba(0,0,0,0.45)" />
    <rect x={-280} y={-220} width={560} height={444} fill={PAPER} stroke={OUT} strokeWidth={4} />
    <rect x={-280} y={-220} width={560} height={78} fill="#7a2a22" stroke={OUT} strokeWidth={4} />
    <Tx x={0} y={-166} size={42} anchor="middle" fill="#f4efe2" ls={6}>
      APRIL 2019
    </Tx>
    {["S", "M", "T", "W", "T", "F", "S"].map((w, i) => (
      <Tx key={i} x={-240 + i * 80} y={-108} size={26} anchor="middle" fill="#5a4a30">
        {w}
      </Tx>
    ))}
    {Array.from({ length: 30 }, (_, k) => {
      const d = k + 1;
      const [cx, cy] = calXY(d);
      return (
        <g key={d}>
          {cell ? <g transform={`translate(${cx} ${cy})`}>{cell(d)}</g> : null}
          <Tx x={cx} y={cy + 12} size={34} anchor="middle" fill={DARK} ls={0}>
            {d}
          </Tx>
        </g>
      );
    })}
    {over}
  </g>
);

const Shot141: React.FC = () => {
  const f = useCurrentFrame();
  const ann = at(141, "S213:Announced");
  const yrs = at(141, "S213:years");
  const [cx, cy] = calXY(6);
  const circ = ramp(f, 3, 16);
  const np = ramp(f, ann - 4, ann + 8);
  const CX = 1340;
  const CY = 530;
  const S = 1.15;
  const tx = CX + cx * S;
  const ty = CY + cy * S;
  return (
    <RealBg>
      <Svg>
        <AprCal x={CX} y={CY} s={S} p={ramp(f, -6, 4)} over={<ellipse cx={cx} cy={cy} rx={36} ry={30} fill="none" stroke="#c0392b" strokeWidth={7} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - circ} transform={`rotate(-12 ${cx} ${cy})`} />} />
        {/* the notice, years before */}
        <g opacity={np} transform={`translate(${470 - (1 - np) * 40} 520) rotate(-2)`}>
          <rect x={-288} y={-148} width={600} height={320} fill="rgba(0,0,0,0.45)" />
          <rect x={-300} y={-160} width={600} height={320} fill={PAPER} stroke={OUT} strokeWidth={4} />
          <Tx x={-262} y={-104} size={28} fill="#5a4a30" ls={4}>
            NOTICE TO GPS USERS
          </Tx>
          <path d="M -262 -84 H 262" stroke={DARK} strokeWidth={3} />
          <Tx x={-262} y={-18} size={58} fill={DARK} font={SERIF} weight={700} ls={1}>
            Week number
          </Tx>
          <Tx x={-262} y={44} size={58} fill={DARK} font={SERIF} weight={700} ls={1}>
            rollover
          </Tx>
          <Tx x={-262} y={116} size={36} fill="#7a2a22" ls={3}>
            APRIL 6, 2019
          </Tx>
        </g>
        <path d={`M 600 352 C 760 236 1540 212 1652 300 L ${tx + 12} ${ty - 44}`} fill="none" stroke={REAL} strokeWidth={6} strokeDasharray="18 12" strokeLinecap="round" opacity={ramp(f, yrs - 4, yrs + 8)} />
        <path d={`M ${tx - 10} ${ty - 70} L ${tx + 12} ${ty - 42} L ${tx + 36} ${ty - 66}`} fill="none" stroke={REAL} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" opacity={ramp(f, yrs + 2, yrs + 10)} />
      </Svg>
      <RealFrame />
      <RealTag year="APRIL 2019" a={-20} />
      <CapR text="ON SCHEDULE" a={1} />
      <CapR text="ANNOUNCED YEARS AHEAD" a={ann - 2} y={150} />
    </RealBg>
  );
};

// ---- 142 · the skyline ----
const SKY = (() => {
  const r = rng(142);
  const b: { x: number; w: number; h: number; k: number }[] = [];
  let x = -60;
  while (x < 2200) {
    const w = 100 + r() * 110;
    const h = 200 + r() * 330;
    b.push({ x, w, h, k: Math.floor(r() * 1000) });
    x += w + 8 + r() * 16;
  }
  return b;
})();
const SKY_NODES = (() => {
  const out: { x: number; y: number }[] = [];
  SKY.forEach((b) => {
    const cx = b.x + b.w / 2;
    if (b.h > 300 && (out.length === 0 || cx - out[out.length - 1].x > 170)) out.push({ x: cx, y: 900 - b.h - 56 });
  });
  return out;
})();
const SKY_LINKS = (() => {
  const l: [number, number][] = [];
  for (let i = 0; i < SKY_NODES.length - 1; i++) l.push([i, i + 1]);
  for (let i = 0; i < SKY_NODES.length - 2; i += 2) l.push([i, i + 2]);
  return l;
})();
const SKY_STARS = (() => {
  const r = rng(1420);
  return Array.from({ length: 70 }, () => [r() * 1920, 150 + r() * 380, 0.8 + r() * 1.5] as const);
})();

const Shot142: React.FC = () => {
  const f = useCurrentFrame();
  const down = at(142, "S214:went");
  const pan = -30 - f * 0.5;
  const offAt = (k: number) => down + ((k * 7) % SKY_LINKS.length) * 0.9;
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #070b1a 0%, #142046 62%, #2a2f55 100%)" }}>
      <Svg>
        {SKY_STARS.map(([x, y, r], i) => (
          <circle key={i} cx={x} cy={y} r={r} fill="#fff" opacity={0.35 + 0.3 * Math.sin(f / 11 + i)} />
        ))}
        <g transform={`translate(${pan} 0)`}>
          {SKY.map((b, i) => {
            const cols = Math.floor((b.w - 24) / 26);
            const rows = Math.floor((b.h - 30) / 34);
            const top = 900 - b.h;
            return (
              <g key={i}>
                <rect x={b.x} y={top} width={b.w} height={b.h + 200} fill={i % 2 ? "#0c1226" : "#10182f"} stroke="#050810" strokeWidth={4} />
                {Array.from({ length: cols * rows }, (_, q) => {
                  const c = q % cols;
                  const r = Math.floor(q / cols);
                  if ((b.k + c * 17 + r * 31 + c * r * 7) % 10 > 3) return null;
                  return <rect key={q} x={b.x + 14 + c * 26} y={top + 20 + r * 34} width={14} height={18} fill="#ffd98a" opacity={0.75} />;
                })}
              </g>
            );
          })}
          {SKY_LINKS.map(([a, b], k) => {
            const A = SKY_NODES[a];
            const B = SKY_NODES[b];
            const off = ramp(f, offAt(k), offAt(k) + 8);
            const mid = (A.y + B.y) / 2 - (b - a > 1 ? 90 : 30);
            const d = `M ${A.x} ${A.y} Q ${(A.x + B.x) / 2} ${mid} ${B.x} ${B.y}`;
            return (
              <g key={k}>
                <path d={d} fill="none" stroke="#56607a" strokeWidth={4} strokeDasharray="6 12" opacity={0.7 * off} />
                <path d={d} fill="none" stroke={SIG} strokeWidth={5} strokeDasharray="22 12" strokeDashoffset={-f * 3} opacity={(1 - off) * ramp(f, k * 1.5 - 8, k * 1.5 + 4)} />
              </g>
            );
          })}
          {SKY_NODES.map((n, i) => {
            const off = ramp(f, down + i * 1.4, down + 10 + i * 1.4);
            return (
              <g key={i}>
                <path d={`M ${n.x} ${n.y + 56} V ${n.y}`} stroke="#9fb0c8" strokeWidth={6} />
                <circle cx={n.x} cy={n.y} r={22 + 3 * Math.sin(f / 6 + i)} fill={SIG} opacity={0.25 * (1 - off)} />
                <circle cx={n.x} cy={n.y} r={11} fill={off > 0.5 ? "#56607a" : SIG} stroke="#050810" strokeWidth={3} />
              </g>
            );
          })}
        </g>
      </Svg>
      <RealFrame />
      <RealTag year="APRIL 2019" text="NEW YORK CITY" a={-20} />
      <CapR text="THE WIRELESS NETWORK WENT DOWN" a={at(142, "S214:wireless") - 2} />
    </AbsoluteFill>
  );
};

const Shot143: React.FC = () => {
  const f = useCurrentFrame();
  const dep = at(143, "S215:depended");
  const HX = 960;
  const HY = 300;
  return (
    <RealBg>
      <Svg>
        {/* the network's hub */}
        <g opacity={ramp(f, -4, 6)}>
          <path d={`M ${HX} ${HY + 70} V ${HY - 30} M ${HX - 34} ${HY + 70} H ${HX + 34}`} stroke={INK} strokeWidth={8} strokeLinecap="round" />
          <circle cx={HX} cy={HY - 30} r={16} fill={f > dep + 8 ? "#56607a" : SIG} stroke={OUT} strokeWidth={4} />
          {[1, 2].map((k) => (
            <path key={k} d={`M ${HX - 22 * k - 14} ${HY - 30 - 22 * k} A ${30 * k + 6} ${30 * k + 6} 0 0 1 ${HX + 22 * k + 14} ${HY - 30 - 22 * k}`} fill="none" stroke={SIG} strokeWidth={5} opacity={(1 - ramp(f, dep + 4, dep + 12)) * (0.5 + 0.4 * Math.sin(f / 4 - k))} />
          ))}
          <Tx x={HX + 60} y={HY - 20} size={30} ls={3}>
            THE CITY'S WIRELESS NETWORK
          </Tx>
        </g>
        {Array.from({ length: 10 }, (_, i) => {
          const x = 195 + i * 170;
          const h = 170 + ((i * 53) % 70);
          const top = 800 - h;
          const p = ramp(f, 1 + i * 2, 9 + i * 2);
          const off = ramp(f, dep + 6 + i * 1.8, dep + 13 + i * 1.8);
          return (
            <g key={i} opacity={p}>
              <path d={`M ${HX} ${HY + 74} L ${x} ${top - 16}`} stroke="#56607a" strokeWidth={4} strokeDasharray="6 12" opacity={0.7 * off} />
              <path d={`M ${HX} ${HY + 74} L ${x} ${top - 16}`} stroke={SIG} strokeWidth={5} strokeDasharray="20 12" strokeDashoffset={-f * 3} opacity={1 - off} />
              <rect x={x - 56} y={top} width={112} height={h} fill="#16223f" stroke={INK} strokeWidth={5} />
              {Array.from({ length: Math.floor((h - 30) / 40) * 3 }, (_, q) => (
                <rect key={q} x={x - 40 + (q % 3) * 30} y={top + 18 + Math.floor(q / 3) * 40} width={18} height={22} fill="#ffd98a" opacity={0.75} />
              ))}
              <rect x={x - 16} y={770} width={32} height={30} fill="#0b1226" stroke={INK} strokeWidth={4} />
              <circle cx={x} cy={top - 16} r={11} fill={off > 0.5 ? "#56607a" : OK} stroke={OUT} strokeWidth={3} />
              <Tx x={x} y={846} size={30} anchor="middle" fill={REAL}>
                {i + 1}
              </Tx>
            </g>
          );
        })}
        <path d="M 100 800 H 1820" stroke={INK} strokeWidth={5} strokeLinecap="round" opacity={0.8} />
      </Svg>
      <RealFrame />
      <RealTag year="APRIL 2019" text="NEW YORK CITY" a={-20} />
      <CapR text="ABOUT 10 CITY AGENCIES" a={2} />
    </RealBg>
  );
};

const Shot144: React.FC = () => {
  const f = useCurrentFrame();
  const fillAt = (d: number) => 8 + (d - 7) * 2.7;
  const n = Math.max(0, Math.min(11, Math.floor((f - 8) / 2.7) + 1));
  const [cx, cy] = calXY(6);
  const end = fillAt(17) + 4;
  return (
    <RealBg>
      <Svg>
        <AprCal
          x={960}
          y={540}
          s={1.32}
          p={ramp(f, -6, 4)}
          cell={(d) => (d >= 7 && d <= 17 ? <rect x={-36} y={-28} width={72} height={56} fill={REAL} opacity={0.95 * ramp(f, fillAt(d), fillAt(d) + 4)} /> : null)}
          over={<ellipse cx={cx} cy={cy} rx={36} ry={30} fill="none" stroke="#c0392b" strokeWidth={7} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, 0, 8)} />}
        />
        <g opacity={ramp(f, 2, 10)}>
          <Tx x={300} y={420} size={44} anchor="middle">
            APRIL 6
          </Tx>
          <Tx x={300} y={476} size={44} anchor="middle" fill={RED}>
            DOWN
          </Tx>
        </g>
        <g opacity={ramp(f, end, end + 8)}>
          <Tx x={300} y={620} size={44} anchor="middle">
            APRIL 17
          </Tx>
          <Tx x={300} y={676} size={44} anchor="middle" fill={OK}>
            RESTORED
          </Tx>
        </g>
        <Tx x={1620} y={590} size={240} anchor="middle" font={SERIF} weight={700} fill="#ffffff" ls={0}>
          {n}
        </Tx>
        <Tx x={1620} y={670} size={54} anchor="middle" fill={REAL} ls={8}>
          DAYS
        </Tx>
      </Svg>
      <RealFrame />
      <RealTag year="APRIL 2019" text="NEW YORK CITY" a={-20} />
      <CapR text="OUT FOR 11 DAYS" a={at(144, "S216:out") - 4} />
    </RealBg>
  );
};

const Shot145: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(145, "S217:firmware");
  return (
    <RealBg>
      <QDoc
        title="Incident assessment"
        sub="CITY OF NEW YORK · APRIL 30, 2019"
        quote="“…could have been prevented by the timely update of the GPS component firmware”"
        source="THE CITY'S OWN REVIEW OF THE WIRELESS NETWORK OUTAGE, 2019"
        p={ramp(f, -4, 8)}
        hi={ramp(f, a - 8, at(145, "S217:it") + 2)}
        y={505 - 8 * ramp(f, 0, shotLen(145))}
        w={1280}
        size={58}
        rot={-0.8 + 0.3 * ramp(f, 0, shotLen(145))}
      />
      <RealFrame />
      <RealTag year="2019" text="THE CITY'S OWN REVIEW" />
    </RealBg>
  );
};

// =====================================================================
// 146, 147 · the signal is back; the last cabinet waits for a van and a laptop
// =====================================================================

const CAB = { x: 620, w: 220, top: 440, ground: 800 };
const VAN_STOP = 930;

const Roadside: React.FC<{ g: number; van?: number; laptop?: number; cable?: number; load?: number; green?: number; wheel?: number }> = ({ g, van, laptop = 0, cable = 0, load = 0, green = 0, wheel = 0 }) => {
  const c = green > 0.5 ? OK : RED;
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #0b1330 0%, #1b2a55 60%, #3a3a5e 74%, #141c30 74.2%, #0f1526 100%)" }}>
      <Svg>
        {/* the sky inset: the constellation, all white */}
        <g transform="translate(1570 316)">
          <rect x={-250} y={-150} width={500} height={296} rx={10} fill="#060b18" stroke={SIG} strokeWidth={5} />
          <circle r={56} fill="#1f4f9a" stroke={INK} strokeWidth={4} />
          <path d="M -30 -30 q 18 -14 34 0 q 10 18 -8 30 q -20 6 -26 -30 Z M 8 14 q 16 -4 20 12 q -8 16 -20 -12 Z" fill="#3f9a4a" />
          {[-34, 0, 34].map((rot, k) => (
            <g key={k} transform={`rotate(${rot})`}>
              <ellipse rx={140} ry={56} fill="none" stroke={SIG} strokeWidth={3} opacity={0.5} />
              {[0, 1, 2, 3].map((q) => {
                const a = g * 0.014 + (q / 4) * Math.PI * 2 + k * 0.7;
                const back = Math.sin(a) < 0 && Math.abs(Math.cos(a)) * 140 < 54;
                return back ? null : <rect key={q} x={Math.cos(a) * 140 - 8} y={Math.sin(a) * 56 - 8} width={16} height={16} fill="#f2f5fa" stroke={SIG} strokeWidth={3} />;
              })}
            </g>
          ))}
          <Tx x={0} y={128} size={30} anchor="middle" fill={OK} ls={4}>
            GPS: BACK
          </Tx>
        </g>
        <SigArcs x={CAB.x + CAB.w / 2 + 40} y={190} t={g / 30} reach={210} n={3} p={0.8} />
        {/* road */}
        <path d="M 0 800 H 1920" stroke={OUT} strokeWidth={6} />
        {Array.from({ length: 12 }, (_, i) => (
          <rect key={i} x={i * 170 + 20} y={884} width={90} height={10} fill="#e9f1fb" opacity={0.35} />
        ))}
        {/* the van (no one visible: dark glass) */}
        {van !== undefined ? (
          <g transform={`translate(${van} ${CAB.ground})`} stroke={OUT} strokeWidth={6} strokeLinejoin="round">
            <path d="M 0 -60 L 0 -150 L 70 -160 L 130 -262 H 560 V -60 Z" fill="#e9eef5" />
            <path d="M 84 -166 L 132 -246 H 232 V -166 Z" fill="#1d2333" />
            <path d="M 250 -246 V -60 M 400 -246 V -60" strokeWidth={4} opacity={0.5} />
            <rect x={0} y={-88} width={560} height={28} fill="#8a919a" />
            <rect x={-8} y={-100} width={26} height={22} rx={5} fill="#ffe9a8" />
            <path d="M 170 -262 V -284 H 520 V -262 M 170 -284 H 520 M 230 -284 V -262 M 300 -284 V -262 M 370 -284 V -262 M 440 -284 V -262" fill="none" strokeWidth={6} stroke="#9fb0c8" />
            {[110, 440].map((wx) => (
              <g key={wx} transform={`translate(${wx} -46)`}>
                <circle r={46} fill="#14161c" />
                <circle r={20} fill="#8a919a" strokeWidth={4} />
                <path d={`M ${Math.cos(wheel) * 18} ${Math.sin(wheel) * 18} L ${-Math.cos(wheel) * 18} ${-Math.sin(wheel) * 18} M ${-Math.sin(wheel) * 18} ${Math.cos(wheel) * 18} L ${Math.sin(wheel) * 18} ${-Math.cos(wheel) * 18}`} strokeWidth={4} />
              </g>
            ))}
          </g>
        ) : null}
        {/* the cabinet */}
        <g stroke={OUT} strokeWidth={6} strokeLinejoin="round">
          <rect x={CAB.x - 20} y={CAB.ground - 16} width={CAB.w + 40} height={16} fill="#6b7280" />
          <rect x={CAB.x} y={CAB.top} width={CAB.w} height={CAB.ground - CAB.top - 16} rx={8} fill="#55607a" />
          <path d={`M ${CAB.x + CAB.w / 2} ${CAB.top + 150} V ${CAB.ground - 30}`} strokeWidth={4} opacity={0.6} />
          <rect x={CAB.x + 24} y={CAB.top + 30} width={CAB.w - 48} height={84} rx={6} fill="#060b18" stroke={c} strokeWidth={5} />
          {[0, 1, 2, 3].map((k) => (
            <path key={k} d={`M ${CAB.x + 30} ${CAB.top + 190 + k * 22} H ${CAB.x + 92} M ${CAB.x + 128} ${CAB.top + 190 + k * 22} H ${CAB.x + 190}`} strokeWidth={5} opacity={0.5} />
          ))}
          {/* the antenna puck */}
          <path d={`M ${CAB.x + 160} ${CAB.top} V ${CAB.top - 26}`} stroke={INK} strokeWidth={5} />
          <path d={`M ${CAB.x + 136} ${CAB.top - 26} H ${CAB.x + 184} A 24 18 0 0 0 ${CAB.x + 136} ${CAB.top - 26} Z`} fill="#c9cfd8" />
          <circle cx={CAB.x + CAB.w / 2} cy={CAB.top + 148} r={10} fill={c} stroke="none" opacity={green > 0.5 ? 1 : 0.55 + 0.35 * Math.sin(g / 5)} />
        </g>
        <Tx x={CAB.x + CAB.w / 2} y={CAB.top + 84} size={32} anchor="middle" fill={c} ls={3}>
          {green > 0.5 ? "OK" : "- - - -"}
        </Tx>
        {green > 0.02 ? <circle cx={CAB.x + CAB.w / 2} cy={CAB.top + 72} r={60 + 160 * green} fill="none" stroke={OK} strokeWidth={6} opacity={(1 - green) * 0.9} /> : null}
        {/* the laptop on the cabinet, and its cable */}
        {laptop > 0.02 ? (
          <g transform={`translate(${CAB.x + 66} ${CAB.top})`} opacity={Math.min(1, laptop * 3)} stroke={OUT} strokeWidth={5} strokeLinejoin="round">
            <rect x={-62} y={-12} width={124} height={12} rx={3} fill="#9fb0c8" />
            <g transform={`translate(0 -12) scale(1 ${0.08 + 0.92 * laptop}) translate(0 12)`}>
              <rect x={-62} y={-98} width={124} height={86} rx={5} fill="#1d2333" />
              <rect x={-52} y={-88} width={104} height={66} fill="#0a1124" stroke="none" />
              <rect x={-44} y={-62} width={88 * load} height={14} fill={load > 0.99 ? OK : SIG} stroke="none" />
              <rect x={-44} y={-62} width={88} height={14} fill="none" stroke={INK} strokeWidth={3} />
            </g>
            <path d={`M -62 -6 Q -104 -6 -100 60 Q -96 150 -66 150`} fill="none" stroke="#f2c230" strokeWidth={6} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - cable} />
          </g>
        ) : null}
      </Svg>
    </AbsoluteFill>
  );
};

const Shot146: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Roadside g={f} />
      <DayBar day={7} a={4} />
      <CapR text="THE SIGNAL IS BACK" a={at(146, "S218:signal") - 6} color={OK} />
      <Lower text="THIS ONE IS STILL FROZEN" a={at(146, "S218:back")} y={812} size={34} />
    </AbsoluteFill>
  );
};

const Shot147: React.FC = () => {
  const f = useCurrentFrame();
  const g = shotLen(146) + f;
  const drive = ramp(f, 4, at(147, "S219:out") + 2);
  const x = lerp(2000, VAN_STOP, 1 - (1 - drive) ** 2);
  const lap = at(147, "S219:with");
  return (
    <AbsoluteFill>
      <Roadside g={g} van={x} wheel={-(x - VAN_STOP) / 46} laptop={ramp(f, lap - 2, lap + 9)} cable={ramp(f, lap + 8, lap + 15)} load={ramp(f, lap + 14, lap + 25)} green={ramp(f, lap + 25, lap + 34)} />
      <DayBar day={7} />
      <CapR text="THE LAST RECEIVER: WHEN SOMEONE DRIVES OUT" a={at(147, "S219:receiver") - 4} size={36} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 148–153 · the bill
// =====================================================================

/** The invoice's layout (video px). The paper runs off the bottom of the frame. */
const INV = { x0: 480, x1: 1720, top: 196, rows: [360, 490, 620], rowH: 130, foot: 776, L: 524, Rt: 1676 };
const FOOT = ["* ASSUMED EVERY SATELLITE SYSTEM FAILED, NOT JUST GPS", "* AN AVERAGE OVER 30 DAYS", "* “A ROUGH ORDER OF MAGNITUDE”"];

const Arcs5: React.FC<{ x: number; y: number; lit: (i: number) => number; s?: number; dark?: boolean }> = ({ x, y, lit, s = 1, dark }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {[0, 1, 2, 3, 4].map((i) => {
      const on = lit(i);
      const c = on > 0.5 ? (i === 0 ? "#1f6fd0" : dark ? "#a8771a" : REAL) : "#7d8594";
      return (
        <g key={i} transform={`translate(${i * 58} 0)`} opacity={on > 0.5 ? 1 : 0.75}>
          <path d="M -22 14 A 24 24 0 0 1 22 14" fill="none" stroke={c} strokeWidth={5} strokeLinecap="round" />
          <rect x={-6} y={-18} width={12} height={12} fill={c} />
        </g>
      );
    })}
  </g>
);

type InvP = { p?: number; l1?: number; a1?: number; s1?: number; fp?: number; l2?: number; a2?: number; l3?: number; arcs?: (i: number) => number; a3?: number; guess?: number; focus?: number; f?: number };
const Invoice: React.FC<InvP> = ({ p = 1, l1 = 0, a1 = 0, s1 = 0, fp = 0, l2 = 0, a2 = 0, l3 = 0, arcs = () => 0, a3 = 0, guess = 0, focus = -1, f = 0 }) => {
  const [r1, r2, r3] = INV.rows;
  const tag = (ry: number, text: string, bg: string, o: number) => (
    <g opacity={o}>
      <rect x={INV.L} y={ry + 16} width={text.length * 19.6 + 28} height={40} fill={bg} stroke={OUT} strokeWidth={3} />
      <Tx x={INV.L + 14} y={ry + 46} size={28} fill={DARK} ls={3}>
        {text}
      </Tx>
    </g>
  );
  const A3 = "Billions";
  return (
    <Svg style={{ transform: `translateY(${(1 - p) * 700}px)` }}>
      <rect x={INV.x0 + 14} y={INV.top + 16} width={INV.x1 - INV.x0} height={1000} fill="rgba(0,0,0,0.45)" />
      <rect x={INV.x0} y={INV.top} width={INV.x1 - INV.x0} height={1000} fill={PAPER} stroke="#b8ab84" strokeWidth={3} />
      <Tx x={INV.L} y={INV.top + 44} size={26} fill="#5a4a30" ls={8}>
        INVOICE
      </Tx>
      <Tx x={INV.L} y={INV.top + 108} size={64} fill={DARK} font={SERIF} weight={700} ls={1}>
        One week without GPS
      </Tx>
      <path d={`M ${INV.L} ${INV.top + 126} H ${INV.Rt}`} stroke={DARK} strokeWidth={4} />
      <Tx x={INV.Rt} y={INV.top + 154} size={26} fill="#5a4a30" anchor="end" ls={4}>
        AMOUNT
      </Tx>
      <Tx x={INV.L} y={INV.top + 154} size={26} fill="#5a4a30" ls={4}>
        ESTIMATE
      </Tx>
      {INV.rows.map((ry, i) => (
        <g key={i}>
          <path d={`M ${INV.L} ${ry} H ${INV.Rt}`} stroke={DARK} strokeWidth={2} opacity={0.35} />
          {focus === i ? <rect x={INV.L - 16} y={ry + 6} width={INV.Rt - INV.L + 32} height={INV.rowH - 12} fill="rgba(242,194,48,0.16)" stroke={i === 2 ? "#1f6fd0" : "#a8771a"} strokeWidth={4} /> : null}
        </g>
      ))}
      <path d={`M ${INV.L} ${r3 + INV.rowH} H ${INV.Rt}`} stroke={DARK} strokeWidth={4} />
      {/* row 1 */}
      {tag(r1, "REAL · 2019", REAL, ramp(l1, 0, 0.3))}
      <Tx x={INV.L} y={r1 + 100} size={32} fill={DARK}>
        {typed("U.S. ESTIMATE", (l1 - 0.3) / 0.7)}
      </Tx>
      <Tx x={INV.Rt} y={r1 + 66} size={58} fill={DARK} font={SERIF} weight={700} anchor="end" ls={1}>
        {typed("About $1 billion a day", a1)}
      </Tx>
      {fp > 0.02 ? (
        <Tx x={INV.Rt + 6} y={r1 + 50} size={40} fill="#c0392b" o={fp}>
          *
        </Tx>
      ) : null}
      <g opacity={s1}>
        <g transform={`translate(${INV.Rt - 624} ${r1 + 108})`} stroke="#2e7d3a" strokeWidth={5} fill="none" strokeLinecap="round">
          <path d="M 0 8 V -14 M 0 -6 Q -16 -8 -16 -24 Q 0 -22 0 -6 M 0 -12 Q 14 -14 16 -28 Q 2 -28 0 -12" fill="#58b368" />
          <path d="M -16 10 H 16" stroke="#5a4a30" />
        </g>
        <Tx x={INV.Rt} y={r1 + 114} size={27} fill="#2e5d34" anchor="end">
          UP TO 50% MORE IN PLANTING SEASON
        </Tx>
      </g>
      {/* row 2 */}
      {tag(r2, "REAL · 2023", REAL, ramp(l2, 0, 0.3))}
      <Tx x={INV.L} y={r2 + 100} size={32} fill={DARK}>
        {typed("U.K. ESTIMATE · SEVEN DAYS", (l2 - 0.3) / 0.7)}
      </Tx>
      <Tx x={INV.Rt} y={r2 + 78} size={64} fill={DARK} font={SERIF} weight={700} anchor="end" ls={1}>
        {typed("£7.6 billion", a2)}
      </Tx>
      {/* row 3 */}
      {tag(r3, "SCENARIO", SCN, ramp(l3, 0, 0.3))}
      <Tx x={INV.L} y={r3 + 100} size={32} fill={DARK}>
        {typed("OURS: MILDER", (l3 - 0.3) / 0.7)}
      </Tx>
      {l3 > 0.6 ? (
        <g opacity={ramp(l3, 0.6, 1)}>
          <Arcs5 x={INV.L + 330} y={r3 + 64} lit={arcs} dark />
          <Tx x={INV.L + 302} y={r3 + 112} size={26} fill="#5a4a30" ls={1}>
            GPS
          </Tx>
          <Tx x={INV.L + 372} y={r3 + 112} size={26} fill="#5a4a30" ls={1} o={arcs(4)}>
            + 4 STILL UP
          </Tx>
        </g>
      ) : null}
      {a3 > 0.01 ? (
        <>
          <defs>
            <clipPath id="f-inv-pencil">
              <rect x={INV.Rt - 300} y={r3} width={306 * a3} height={INV.rowH} />
            </clipPath>
          </defs>
          <g clipPath="url(#f-inv-pencil)">
            <Tx x={INV.Rt} y={r3 + 74} size={72} fill="#5d5d63" font={SERIF} weight={500} italic anchor="end" ls={2}>
              {A3}
            </Tx>
          </g>
          {a3 < 0.995 ? (
            <g transform={`translate(${INV.Rt - 300 + 306 * a3} ${r3 + 70 + 10 * Math.sin(f * 1.7)}) rotate(28)`} stroke={OUT} strokeWidth={4} strokeLinejoin="round">
              <path d="M 0 0 L 10 -26 H -10 Z" fill="#e8c9a0" />
              <path d="M 0 0 L 4 -10 H -4 Z" fill="#3a3a3a" stroke="none" />
              <rect x={-10} y={-150} width={20} height={124} fill="#f2c230" />
              <rect x={-10} y={-170} width={20} height={20} fill="#d88a8a" />
            </g>
          ) : null}
        </>
      ) : null}
      <Tx x={INV.Rt} y={r3 + 114} size={28} fill="#5d5d63" anchor="end" o={guess}>
        (A GUESS)
      </Tx>
      {/* the small print */}
      {FOOT.map((t, i) => (
        <Tx key={i} x={INV.L} y={INV.foot + i * 22} size={13} fill="#5a4a30" o={fp * 0.9} ls={1}>
          {t}
        </Tx>
      ))}
    </Svg>
  );
};

const ROW1_DONE: InvP = { l1: 1, a1: 1, s1: 1, fp: 1 };
const ROW2_DONE: InvP = { ...ROW1_DONE, l2: 1, a2: 1 };

const Shot148: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Invoice p={ramp(f, 0, 16)} />
      <Cap text="THE BILL" a={at(148, "S220:cost") - 12} />
    </Navy>
  );
};

const Shot149: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(149, 0);
  return (
    <RealBg>
      <Invoice l1={ramp(f, 4, at(149, "S221:estimate") + 8)} a1={ramp(f, at(149, "S221:about") - 2, at(149, "S221:day") + 6)} s1={ramp(f, b, b + 12)} fp={ramp(f, b + 44, b + 58)} focus={0} />
      <RealFrame />
      <RealTag year="2019" text="U.S. ESTIMATE" />
    </RealBg>
  );
};

const DAY_BARS = (() => {
  const r = rng(150);
  return Array.from({ length: 30 }, (_, i) => 60 + 130 * (i / 29) ** 0.6 + r() * 70);
})();

/** The magnifying glass (ring + handle), centered on the lens. */
const Glass: React.FC<{ x: number; y: number; r: number; o?: number; handle?: number }> = ({ x, y, r, o = 1, handle = 1 }) => (
  <g transform={`translate(${x} ${y})`} opacity={o}>
    <path d={`M ${r * 0.72} ${r * 0.72} L ${r * 0.72 + 110} ${r * 0.72 + 110}`} stroke="#3a2a1c" strokeWidth={30} strokeLinecap="round" opacity={handle} />
    <circle r={r} fill="rgba(160,205,255,0.14)" stroke="#20242e" strokeWidth={16} />
    <circle r={r - 11} fill="none" stroke="#9fb0c8" strokeWidth={4} />
  </g>
);

const Shot150: React.FC = () => {
  const f = useCurrentFrame();
  const b = [beatAt(150, 0), beatAt(150, 1), beatAt(150, 2)];
  const FX = 760;
  const FY = INV.foot + 16;
  const gx = lerp(lerp(2100, 1500, ramp(f, 0, 12)), FX, ramp(f, 14, 34));
  const gy = lerp(INV.rows[0] + 50, FY, ramp(f, 14, 34));
  const open = ramp(f, 34, 52);
  const Rl = lerp(96, 2300, open * open);
  const act = f >= b[2] ? 2 : f >= b[1] ? 1 : f >= b[0] - 6 ? 0 : -1;
  const LY = [610, 700, 790];
  const TXT = ["ASSUMED EVERY SATELLITE SYSTEM FAILED", "AN AVERAGE OVER 30 DAYS", "“A ROUGH ORDER OF MAGNITUDE”"];
  const starts = [at(150, "S223:assumed"), at(150, "S224:average"), at(150, "S225:rough")];
  const ends = [at(150, "S223:failed") + 12, at(150, "S224:month") + 8, at(150, "S225:magnitude") + 12];
  const ill = (i: number) => ramp(f, i === 0 ? 40 : b[i] - 2, i === 0 ? 54 : b[i] + 10) * (i < 2 ? 1 - ramp(f, b[i + 1] - 10, b[i + 1] - 2) : 1);
  const fail = at(150, "S223:every");
  const notJust = at(150, "S223:not");
  const py = act < 0 ? LY[0] : lerp(lerp(LY[0], LY[1], ramp(f, b[1] - 8, b[1] + 6)), LY[2], ramp(f, b[2] - 8, b[2] + 6));
  const z3 = 1 + 0.04 * ramp(f, b[2], shotLen(150));
  return (
    <RealBg>
      <Invoice {...ROW1_DONE} focus={0} />
      {/* through the glass: the small print, readable */}
      <AbsoluteFill style={{ clipPath: `circle(${Rl}px at ${FX}px ${FY}px)`, background: PAPER, opacity: open > 0 ? 1 : 0 }}>
        <AbsoluteFill style={{ backgroundImage: "repeating-linear-gradient(0deg, rgba(90,74,48,0.06) 0 2px, transparent 2px 9px)" }} />
        {TXT.map((t, i) => {
          const on = act >= i ? 1 : 0;
          const hi = ramp(f, starts[i], ends[i]);
          return (
            <div key={i} style={{ position: "absolute", left: 250, top: LY[i] - 34, ...mono, fontSize: 48, letterSpacing: 3, color: DARK, whiteSpace: "nowrap", opacity: on ? 1 : 0.3, filter: on ? undefined : "blur(3px)" }}>
              <span style={{ color: "#c0392b", marginRight: 22 }}>*</span>
              <span style={{ backgroundImage: "linear-gradient(rgba(242,194,48,0.8), rgba(242,194,48,0.8))", backgroundRepeat: "no-repeat", backgroundSize: `${hi * 100}% 100%`, padding: "2px 8px" }}>{t}</span>
            </div>
          );
        })}
        <Svg>
          {/* 1: five systems, all failed */}
          <g opacity={ill(0)}>
            {[0, 1, 2, 3, 4].map((i) => {
              const x = 400 + i * 280;
              const off = ramp(f, fail + i * 7, fail + 8 + i * 7);
              const c = off > 0.5 ? "#8a8f9a" : i === 0 ? "#1f6fd0" : "#a8771a";
              const pulse = i === 0 ? ramp(f, notJust + 8, notJust + 16) : 0;
              return (
                <g key={i} transform={`translate(${x} 400)`}>
                  <path d="M -100 40 A 108 108 0 0 1 100 40" fill="none" stroke={c} strokeWidth={8} strokeLinecap="round" />
                  {[-0.75, 0, 0.75].map((a, q) => (
                    <rect key={q} x={Math.sin(a + (off > 0.5 ? 0 : 0.1 * Math.sin(f / 14 + i))) * 108 - 13} y={80 - Math.cos(a) * 108 - 13} width={26} height={26} fill={c} stroke={DARK} strokeWidth={3} />
                  ))}
                  <path d="M -26 0 L 26 52 M 26 0 L -26 52" stroke="#c0392b" strokeWidth={10} strokeLinecap="round" opacity={off} />
                  {i === 0 ? (
                    <>
                      <rect x={-64} y={76} width={128} height={50} fill="none" stroke="#1f6fd0" strokeWidth={5} opacity={pulse} />
                      <Tx x={0} y={114} size={36} anchor="middle" fill={DARK}>
                        GPS
                      </Tx>
                    </>
                  ) : null}
                </g>
              );
            })}
            <path d="M 600 492 V 506 H 1600 V 492" fill="none" stroke={DARK} strokeWidth={4} />
            <Tx x={1100} y={546} size={32} anchor="middle" fill={DARK} ls={3}>
              AND EVERY OTHER SYSTEM
            </Tx>
          </g>
          {/* 2: thirty days and their average */}
          <g opacity={ill(1)}>
            {DAY_BARS.map((h, i) => {
              const g = ramp(f, b[1] + i * 0.8, b[1] + 8 + i * 0.8);
              return <rect key={i} x={330 + i * 42} y={490 - h * g} width={30} height={h * g} fill="#a8771a" stroke={DARK} strokeWidth={3} />;
            })}
            <path d="M 310 490 H 1610" stroke={DARK} strokeWidth={5} />
            <path d={`M 310 330 H ${310 + 1300 * ramp(f, b[1] + 14, b[1] + 34)}`} stroke="#c0392b" strokeWidth={6} strokeDasharray="20 12" />
            <Tx x={1630} y={340} size={30} fill="#c0392b" o={ramp(f, b[1] + 30, b[1] + 38)}>
              AVERAGE
            </Tx>
            <Tx x={330} y={534} size={30} fill={DARK}>
              DAY 1
            </Tx>
            <Tx x={1590} y={534} size={30} fill={DARK} anchor="end">
              DAY 30
            </Tx>
            <Tx x={960} y={240} size={28} anchor="middle" fill="#5a4a30" ls={3}>
              LOSS PER DAY (SHAPE ILLUSTRATIVE)
            </Tx>
          </g>
          {/* 3: the authors' own words */}
          <g opacity={ill(2)} transform={`translate(960 380) scale(${z3}) translate(-960 -380)`}>
            <Tx x={960} y={390} size={112} anchor="middle" fill={DARK} font={SERIF} weight={700} italic ls={1}>
              {typed("“a rough order of magnitude”", ramp(f, starts[2] - 12, ends[2] - 14))}
            </Tx>
            <Tx x={960} y={476} size={30} anchor="middle" fill="#5a4a30" ls={4} o={ramp(f, b[2] + 4, b[2] + 14)}>
              THE STUDY'S OWN AUTHORS, 2019
            </Tx>
          </g>
          <Glass x={150} y={py - 8} r={48} o={ramp(f, 50, 60)} />
        </Svg>
      </AbsoluteFill>
      <Svg>
        <Glass x={gx} y={gy} r={Rl} handle={1 - ramp(f, 34, 40)} o={Rl > 1500 ? 0 : 1} />
      </Svg>
      <RealFrame />
      <RealTag year="2019" text="U.S. ESTIMATE" a={-20} />
      <CapR text="THE FINE PRINT" a={at(150, "S222:fine") - 4} />
    </RealBg>
  );
};

const Shot151: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(151, 0);
  const mp = ramp(f, 4, 16);
  return (
    <RealBg>
      <Invoice {...ROW1_DONE} l2={ramp(f, 4, at(151, "S226:days") + 6)} a2={ramp(f, b, at(151, "S227:pounds") + 8)} focus={1} />
      {/* a map of Britain, clipped to the page's margin */}
      <div style={{ position: "absolute", left: 262, top: 590 + (1 - mp) * 30, translate: "-50% -50%", rotate: "-3deg", opacity: mp, background: PAPER, padding: "14px 14px 10px", border: `3px solid ${OUT}`, boxShadow: "12px 14px 0 rgba(0,0,0,0.45)" }}>
        <div style={{ position: "relative", width: 300, height: 350, overflow: "hidden", border: `3px solid ${OUT}` }}>
          <div style={{ position: "absolute", left: 150 - 960, top: 175 - 540, width: 1920, height: 1080 }}>
            <GeoMap view={{ lon: -3.4, lat: 54.9, scale: 35 }} fills={{ "United Kingdom": REAL }} sea="#14233f" land="#2a3a5e" />
          </div>
        </div>
        <div style={{ ...mono, fontSize: 28, letterSpacing: 3, color: DARK, textAlign: "center", marginTop: 8 }}>UNITED KINGDOM</div>
      </div>
      <RealFrame />
      <RealTag year="2023" text="U.K. ESTIMATE · SEVEN DAYS" />
    </RealBg>
  );
};

const Shot152: React.FC = () => {
  const f = useCurrentFrame();
  const cues = [at(152, "S228:roads"), at(152, "S228:ports"), at(152, "S228:emergency")];
  const fill = ramp(f, cues[2] + 14, cues[2] + 34);
  const X = [440, 960, 1480];
  const pop = (i: number) => ramp(f, cues[i] - 4, cues[i] + 6);
  const names = ["ROADS", "PORTS", "EMERGENCY SERVICES"];
  return (
    <RealBg>
      <Svg>
        {X.map((x, i) => (
          <g key={i} opacity={pop(i)} transform={`translate(${x} ${390 + (1 - pop(i)) * 20})`}>
            <rect x={-190} y={-150} width={380} height={270} rx={12} fill="#0f1830" stroke={REAL} strokeWidth={5} />
            <Tx x={0} y={186} size={i === 2 ? 34 : 40} anchor="middle" ls={4}>
              {names[i]}
            </Tx>
          </g>
        ))}
        {/* road */}
        <g opacity={pop(0)} transform={`translate(${X[0]} 390)`}>
          <clipPath id="f152a">
            <rect x={-186} y={-146} width={372} height={262} rx={10} />
          </clipPath>
          <g clipPath="url(#f152a)">
            <rect x={-190} y={-150} width={380} height={110} fill="#16284e" />
            <path d="M -40 -40 L 40 -40 L 170 120 L -170 120 Z" fill="#3a4258" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
            {[0, 1, 2, 3].map((k) => {
              const u = (((f / 26 + k / 4) % 1) + 1) % 1;
              const y = -40 + 160 * u * u;
              const w = 4 + 14 * u;
              return <rect key={k} x={-w / 2} y={y} width={w} height={10 + 34 * u} fill="#f2c230" />;
            })}
            <path d="M -190 -40 H 190" stroke={INK} strokeWidth={4} />
          </g>
        </g>
        {/* container crane */}
        <g opacity={pop(1)} transform={`translate(${X[1]} 390)`} stroke={INK} strokeWidth={6} strokeLinejoin="round" strokeLinecap="round" fill="none">
          <path d="M -110 100 V -70 M -30 100 V -70 M -110 -20 L -30 -70 M -110 -70 H -30 M -150 -70 H 150 M -70 -70 V -120 L 150 -70 M -70 -120 L -150 -70" />
          <path d={`M ${50 + 40 * Math.sin(f / 22)} -70 V ${-20 + 10 * Math.sin(f / 15)}`} strokeWidth={4} />
          <rect x={50 + 40 * Math.sin(f / 22) - 42} y={-20 + 10 * Math.sin(f / 15)} width={84} height={34} fill="#c0392b" />
          <rect x={10} y={66} width={84} height={34} fill="#1f6fd0" />
          <rect x={100} y={66} width={70} height={34} fill="#3f9a4a" />
          <path d="M -170 100 H 170" />
        </g>
        {/* a light bar on a vehicle roof */}
        <g opacity={pop(2)} transform={`translate(${X[2]} 390)`} stroke={OUT} strokeWidth={6} strokeLinejoin="round">
          <path d="M -170 116 V 40 Q -150 -10 -90 -14 H 90 Q 150 -10 170 40 V 116 Z" fill="#e9eef5" />
          <path d="M -120 36 Q -108 4 -70 2 H 70 Q 108 4 120 36 Z" fill="#1d2333" />
          <rect x={-96} y={-52} width={192} height={38} rx={8} fill="#39415a" />
          <rect x={-88} y={-46} width={82} height={26} rx={5} fill="#e2483b" opacity={0.55 + 0.45 * Math.sin(f / 5)} />
          <rect x={6} y={-46} width={82} height={26} rx={5} fill="#3f8cff" opacity={0.55 - 0.45 * Math.sin(f / 5)} />
        </g>
        {/* the share */}
        <g opacity={ramp(f, 4, 14)}>
          <Tx x={360} y={664} size={34} ls={3}>
            £7.6 BILLION
          </Tx>
          <rect x={360} y={684} width={1200} height={74} fill="#0f1830" stroke={INK} strokeWidth={4} />
          <rect x={364} y={688} width={(1192 * 0.876) * fill} height={66} fill={REAL} />
          <Tx x={1560} y={664} size={46} anchor="end" fill={REAL} o={ramp(f, cues[2] + 18, cues[2] + 28)} ls={3}>
            {`${Math.round(88 * fill)}% OF IT`}
          </Tx>
          <Tx x={380} y={734} size={30} fill={DARK} o={fill > 0.6 ? 1 : 0}>
            ROADS · PORTS · EMERGENCY SERVICES
          </Tx>
        </g>
      </Svg>
      <RealFrame />
      <RealTag year="2023" text="U.K. ESTIMATE · SEVEN DAYS" a={-20} />
    </RealBg>
  );
};

const Shot153: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(153, 0);
  const sys = at(153, "S229:other");
  const wr = at(153, "S230:billions");
  return (
    <Navy>
      <Invoice {...ROW2_DONE} l3={ramp(f, 4, at(153, "S229:milder") + 12)} arcs={(i) => (i === 0 ? 0 : ramp(f, sys + (i - 1) * 7, sys + 6 + (i - 1) * 7))} a3={ramp(f, Math.max(b, wr - 4), wr + 22)} guess={ramp(f, at(153, "S230:guessing") - 4, at(153, "S230:guessing") + 8)} focus={2} f={f} />
      <DayBar day={7} a={4} />
      <CapR text="OURS: MILDER" a={at(153, "S229:milder") - 4} />
    </Navy>
  );
};

// =====================================================================
// 154 · not a catastrophe; a very expensive week (ends in a 2 s music-only hold)
// =====================================================================

const WRONG = ["26 559 710.4", "0.012 204 9", "55.073 81", "-2.184e-05", "+1.1e-12"];

const Shot154: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(154);
  const w1 = [at(154, "S231:Not"), at(154, "S231:a"), at(154, "S231:catastrophe")];
  const w2 = [at(154, "S232:A"), at(154, "S232:very"), at(154, "S232:expensive"), at(154, "S232:week")];
  const caused = at(154, "S232:caused");
  const wrong = at(154, "S232:wrong");
  const z = 1 + 0.05 * ramp(f, 0, L, 0, 1, (t) => t);
  const word = (t: string, a: number, key: number) => {
    const p = ramp(f, a - 2, a + 6);
    return (
      <span key={key} style={{ display: "inline-block", opacity: p, translate: `0 ${(1 - p) * 26}px`, marginRight: "0.28em" }}>
        {t}
      </span>
    );
  };
  return (
    <Navy>
      <AbsoluteFill style={{ transform: `scale(${z})`, transformOrigin: "960px 480px" }}>
        <div style={{ position: "absolute", left: 0, right: 0, top: 248, textAlign: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 112, letterSpacing: 4, color: "#f4efe2", whiteSpace: "nowrap", opacity: 1 - 0.35 * ramp(f, w2[1], w2[3]) }}>
          {["NOT", "A", "CATASTROPHE"].map((t, i) => word(t, w1[i], i))}
        </div>
        <div style={{ position: "absolute", left: 0, right: 0, top: 420, textAlign: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 124, letterSpacing: 3, color: colors.gold, whiteSpace: "nowrap" }}>
          {["A", "VERY", "EXPENSIVE", "WEEK"].map((t, i) => word(t, w2[i], i))}
        </div>
        <div style={{ position: "absolute", left: 960 - 760, top: 604, height: 8, width: 1520 * ramp(f, w2[3] + 4, w2[3] + 30), background: colors.gold, opacity: 0.9 }} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 650, textAlign: "center", ...mono, fontSize: 40, letterSpacing: 5, color: INK, opacity: ramp(f, caused - 2, caused + 10) }}>CAUSED BY A HANDFUL OF WRONG NUMBERS</div>
        {WRONG.map((t, i) => {
          const p = ramp(f, wrong - 6 + i * 4, wrong + 4 + i * 4);
          return (
            <div key={i} style={{ position: "absolute", left: 300 + i * 330, top: 762 + 7 * Math.sin(f / 17 + i * 1.3), translate: "-50% 0", opacity: p, ...mono, fontSize: 30, letterSpacing: 2, color: WARN, border: `3px solid ${WARN}`, background: "rgba(242,165,49,0.12)", padding: "6px 14px", whiteSpace: "nowrap", rotate: `${Math.sin(f / 23 + i) * 1.6}deg` }}>
              {t}
            </div>
          );
        })}
      </AbsoluteFill>
      <AbsoluteFill style={{ background: `linear-gradient(100deg, transparent ${-30 + ((f * 0.55) % 160)}%, rgba(255,240,200,0.05) ${-22 + ((f * 0.55) % 160)}%, transparent ${-14 + ((f * 0.55) % 160)}%)` }} />
    </Navy>
  );
};

// =====================================================================
// 155–160 · five fixes: the card, and fix 1
// =====================================================================

/*
 * THE FIXES card. Same card as ChG's FixCard (shots 161–174): 860 x 580, navy with a gold border, heading at y+68,
 * rule at y+94, five rows at y + 152 + i*92 (checkbox at x+66, number at x+114, text at x+156, 32 px).
 * Its resting place is FIX_CARD_X/Y (top-left corner 70,190), where ChG's shot 161 shows it.
 */
const FIX_ROWS = ["CHECK THE UPLOAD", "DON'T TRUST ONE VOICE", "BUY THE CLOCK", "A BACKUP THAT ISN'T A SATELLITE", "KEEP THE OLD STUFF"];
const FIX_CARD_W = 860;
const FIX_CARD_H = 580;
const FIX_CARD_X = 70;
const FIX_CARD_Y = 190;
const FIX_ROW_Y0 = 152;
const FIX_ROW_DY = 92;

const FixCard: React.FC<{ x?: number; y?: number; p?: number; rows?: (i: number) => number; on?: number; tick?: number; hi?: number; glow?: (i: number) => number }> = ({ x = FIX_CARD_X, y = FIX_CARD_Y, p = 1, rows = () => 1, on = 0, tick = 0, hi = 0, glow = () => 0 }) => (
  <g opacity={p} transform={`translate(${x} ${y + (1 - p) * 20})`} fontFamily={MONO} fontWeight={600}>
    <rect x={12} y={14} width={FIX_CARD_W} height={FIX_CARD_H} fill="rgba(0,0,0,0.45)" />
    <rect width={FIX_CARD_W} height={FIX_CARD_H} fill="#0b1329" stroke={colors.gold} strokeWidth={4} />
    <text x={40} y={68} fontSize={44} letterSpacing={8} fill={colors.gold}>
      THE FIXES
    </text>
    <line x1={40} x2={FIX_CARD_W - 40} y1={94} y2={94} stroke={colors.gold} strokeWidth={3} />
    {FIX_ROWS.map((t, i) => {
      const ry = FIX_ROW_Y0 + i * FIX_ROW_DY;
      const cur = Math.max(i === 0 ? hi : 0, glow(i));
      return (
        <g key={i} opacity={rows(i) * (i === 0 ? lerp(0.45, 1, on) : 0.45)}>
          {cur > 0.01 ? <rect x={20} y={ry - 40} width={FIX_CARD_W - 40} height={80} fill={colors.gold} fillOpacity={0.2 * cur} stroke={colors.gold} strokeOpacity={cur} strokeWidth={3} /> : null}
          <CheckBox x={66} y={ry} kind="check" mark={i === 0 ? tick : 0} s={0.9} />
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

const bump = (f: number, c: number, w: number) => clamp01(1 - Math.abs(f - c) / w);

/** 155 · the card with five empty boxes; it ends at its resting place on the left. */
const Shot155: React.FC = () => {
  const f = useCurrentFrame();
  const none = at(155, "S234:none");
  const q = ramp(f, 100, 124);
  const x = lerp(530, FIX_CARD_X, q);
  const y = lerp(232, FIX_CARD_Y, q) + 4 * Math.sin(f / 16) * (1 - q);
  return (
    <Navy>
      <Svg>
        <FixCard x={x} y={y} p={ramp(f, -8, 4)} rows={(i) => ramp(f, i * 5 - 2, 8 + i * 5)} glow={(i) => 0.7 * bump(f, none + 6 + i * 6, 7)} />
      </Svg>
      <Cap text="NONE OF THIS NEEDS NEW SCIENCE" a={none - 6} y={70} out={98} />
    </Navy>
  );
};

const FLOW_Y = 560;

/** 156 · row 1 ticks; the card leaves and the flow diagram returns with a CHECK box before UPLOAD. */
const Shot156: React.FC = () => {
  const f = useCurrentFrame();
  const chk = at(156, "S236:Check");
  const out = ramp(f, chk - 6, chk + 8);
  const goes = at(156, "S236:goes");
  return (
    <Navy>
      <Svg>
        <Flow p={out} y={FLOW_Y} frame={f} check={ramp(f, chk + 6, chk + 18, 0.03, 1)} sent={ramp(f, goes - 6, goes + 16)} />
        <rect x={1150 - 138} y={FLOW_Y - 150} width={276} height={268} rx={18} fill="none" stroke={OK} strokeWidth={6} opacity={bump(f, chk + 22, 12)} />
        <Tx x={1150} y={FLOW_Y + 168} size={34} anchor="middle" fill={OK} o={ramp(f, chk + 16, chk + 26)} ls={4}>
          NEW
        </Tx>
        <FixCard on={ramp(f, 0, 6)} tick={ramp(f, 1, 12)} hi={ramp(f, 0, 8)} x={FIX_CARD_X - out * 1000} p={1 - 0.6 * out} />
      </Svg>
      <CapR text="1 · CHECK THE UPLOAD BEFORE IT GOES" a={chk - 2} />
    </Navy>
  );
};

/** 157 · REAL 2016 review: the recommendation. */
const Shot157: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(157, "S237:recommendation");
  return (
    <RealBg>
      <QDoc
        title="Technical review"
        sub="KOVACH ET AL., 2016"
        quote="“…data checks that can be performed in the control segment after an upload is prepared and prior to the moment the data are uploaded”"
        source="THE REVIEW'S RECOMMENDATION"
        p={ramp(f, -4, 8)}
        hi={ramp(f, a - 4, a + 40)}
        y={510 - 6 * ramp(f, 0, shotLen(157))}
        w={1340}
        size={50}
        before={1}
        after={1}
        rot={-0.6}
      />
      <RealFrame />
      <RealTag year="2016" text="THE REVIEW'S RECOMMENDATION" />
    </RealBg>
  );
};

/** 158 · the check holds a bad upload and passes a good one. */
const Shot158: React.FC = () => {
  const f = useCurrentFrame();
  const sw = at(158, "S238:before");
  const bad = f < sw ? 1 : 0;
  const held = f >= 16 && f < sw ? 1 : 0;
  const bx = lerp(944, 1016, ramp(f, 2, 16));
  const drop = ramp(f, sw - 8, sw);
  const g0 = sw + 4;
  const seg = (a: number, b: number) => ramp(f, g0 + a, g0 + b, 0, 1, (t) => t);
  const gx = 944 + 76 * seg(0, 7) + 260 * seg(7, 17) + 100 * seg(17, 24) + 250 * seg(24, 34) + 70 * seg(34, 40);
  const up = seg(40, 52);
  return (
    <Navy>
      <Svg>
        <Flow y={FLOW_Y} frame={f} check={1} bad={bad} held={held} />
        <rect x={bx - 15} y={FLOW_Y - 15 + drop * 120} width={30} height={30} fill={WARN} stroke={OUT} strokeWidth={3} opacity={(1 - drop) * ramp(f, 0, 4)} />
        {f >= g0 ? <rect x={gx - 15 + up * 30} y={FLOW_Y - 15 - up * 150} width={30} height={30} fill={SIG} stroke={OUT} strokeWidth={3} opacity={1 - ramp(f, g0 + 46, g0 + 52)} /> : null}
        <Tx x={1150} y={FLOW_Y + 172} size={40} anchor="middle" fill={RED} o={ramp(f, 16, 24) * (1 - ramp(f, sw - 6, sw))} ls={5}>
          HELD
        </Tx>
        <Tx x={1150} y={FLOW_Y + 172} size={40} anchor="middle" fill={OK} o={ramp(f, g0 + 14, g0 + 22)} ls={5}>
          PASSED
        </Tx>
      </Svg>
      <CapR text="TEST ON THE GROUND FIRST" a={at(158, "S238:ground") - 14} />
    </Navy>
  );
};

/** 159 · the console with old equipment: beige cabinets, tape reels, tube monitors. */
const Shot159: React.FC = () => {
  const f = useCurrentFrame();
  const z = 1 + 0.04 * ramp(f, 0, shotLen(159));
  const cab = (x: number, k: number) => (
    <g key={x} stroke={OUT} strokeWidth={5} strokeLinejoin="round">
      <rect x={x} y={232} width={150} height={530} fill="#cdbf9c" />
      <rect x={x + 12} y={248} width={126} height={210} fill="#b5a680" />
      {[0, 1].map((q) => (
        <g key={q} transform={`translate(${x + 75} ${304 + q * 98}) rotate(${(f * (q ? -5 : 4) + k * 40) % 360})`}>
          <circle r={40} fill="#3a2f22" />
          <circle r={14} fill="#cdbf9c" />
          <path d="M 0 -36 V -16 M 31 18 L 14 8 M -31 18 L -14 8" stroke="#cdbf9c" strokeWidth={6} />
        </g>
      ))}
      {Array.from({ length: 12 }, (_, q) => (
        <rect key={q} x={x + 18 + (q % 4) * 30} y={480 + Math.floor(q / 4) * 30} width={18} height={18} stroke="none" fill={Math.sin(f / 5 + q * 1.9 + k) > 0.2 ? "#f2a531" : "#6b5a3a"} />
      ))}
      {[0, 1, 2, 3, 4].map((q) => (
        <path key={q} d={`M ${x + 20} ${604 + q * 26} H ${x + 130}`} strokeWidth={5} opacity={0.45} />
      ))}
    </g>
  );
  return (
    <AbsoluteFill style={{ background: "#0c1224" }}>
      <AbsoluteFill style={{ transform: `translateY(48px) scale(${z})`, transformOrigin: "960px 560px" }}>
        <Console frame={f} screens={false}>
          <g fill="none" stroke="#58d68d" strokeWidth={4}>
            <rect x={380} y={170} width={1160} height={370} opacity={0.5} />
            {[0, 1, 2].map((k) => (
              <path key={k} d={Array.from({ length: 59 }, (_, i) => `${i ? "L" : "M"} ${390 + i * 20} ${(355 + 110 * Math.sin(i / 6 + k * 2.1 + f / 40)).toFixed(1)}`).join(" ")} opacity={0.75} />
            ))}
          </g>
          <Tx x={404} y={212} size={28} fill="#58d68d" ls={4}>
            GROUND TRACKS
          </Tx>
          <rect x={652} y={188} width={18} height={28} fill="#58d68d" opacity={0.5 + 0.5 * Math.cos(f / 3)} />
          {[30, 190].map((x, k) => cab(x, k))}
          {[1580, 1740].map((x, k) => cab(x, k + 2))}
          {[520, 960, 1400].map((sx, i) => (
            <g key={sx} stroke={OUT} strokeWidth={5} strokeLinejoin="round">
              <rect x={sx - 130} y={596} width={260} height={166} rx={16} fill="#cdbf9c" />
              <rect x={sx - 108} y={612} width={180} height={128} rx={26} fill="#0c1a12" />
              {[0, 1, 2, 3].map((q) => (
                <rect key={q} x={sx - 90} y={632 + q * 24} width={Math.min(150, ((f * 5 + i * 60 + q * 50) % 190))} height={10} fill="#58d68d" stroke="none" opacity={0.85} />
              ))}
              <circle cx={sx + 100} cy={640} r={10} fill="#8a7a55" />
              <circle cx={sx + 100} cy={676} r={10} fill="#8a7a55" />
              <rect x={sx + 88} y={706} width={24} height={12} fill="#f2a531" stroke="none" />
            </g>
          ))}
        </Console>
      </AbsoluteFill>
      <CapR text="THE GROUND SYSTEM IS OLD" a={at(159, "S239:ground") - 4} />
    </AbsoluteFill>
  );
};

/** 160 · REAL April 2026: the replacement's binder gets its CANCELED mark; the cost counter stops. */
const Shot160: React.FC = () => {
  const f = useCurrentFrame();
  const stamp = at(160, "S240:2026") + 20;
  const delays = at(160, "S240:years");
  const six = at(160, "S240:six");
  const v = 6.27 * ramp(f, 6, stamp, 0, 1, (t) => 1 - (1 - t) ** 1.6);
  const stopped = f >= stamp;
  const emph = ramp(f, six - 4, six + 8);
  return (
    <RealBg>
      <AbsoluteFill style={{ transform: `rotate(-2deg) translateY(${-6 * ramp(f, 0, shotLen(160))}px)`, transformOrigin: "620px 540px" }}>
        <Binder x={620} y={540} label={"REPLACEMENT\nGROUND SYSTEM"} p={ramp(f, -4, 8)} s={1.08} />
      </AbsoluteFill>
      <Stamp text="CANCELED" at={stamp} x={620} y={560} size={92} rot={-11} color="#e2483b" />
      <Svg>
        <g opacity={ramp(f, 2, 12)}>
          <Tx x={1380} y={330} size={34} anchor="middle" fill={REAL} o={ramp(f, stamp + 2, stamp + 10)} ls={6}>
            ABOUT
          </Tx>
          <rect x={1040} y={352} width={680} height={150} rx={10} fill="#0c1326" stroke={stopped ? "#e2483b" : REAL} strokeWidth={5 + 3 * emph} />
          <Tx x={1380} y={458} size={96} anchor="middle" font={SERIF} weight={700} fill={stopped ? "#ffffff" : REAL} ls={1}>
            {`$${v.toFixed(2)} billion`}
          </Tx>
          <Tx x={1380} y={556} size={40} anchor="middle" ls={8}>
            SPENT
          </Tx>
        </g>
        <g opacity={ramp(f, delays - 6, delays + 6)}>
          {[0, 1, 2, 3, 4, 5].map((i) => {
            const p = ramp(f, delays - 4 + i * 4, delays + 4 + i * 4);
            const x = 1120 + i * 104;
            return (
              <g key={i} opacity={p} transform={`translate(${x} ${664 + (1 - p) * 14})`}>
                <rect x={-40} y={-44} width={80} height={90} fill={PAPER} stroke={OUT} strokeWidth={4} />
                <rect x={-40} y={-44} width={80} height={24} fill="#7a2a22" stroke={OUT} strokeWidth={4} />
                {[0, 1, 2].map((q) => (
                  <path key={q} d={`M -26 ${-4 + q * 16} H 26`} stroke="#5a4a30" strokeWidth={4} opacity={0.5} />
                ))}
                <path d="M -30 36 L 30 -12" stroke="#c0392b" strokeWidth={7} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, delays + 6 + i * 4, delays + 12 + i * 4)} />
              </g>
            );
          })}
          <Tx x={1380} y={770} size={38} anchor="middle" ls={6}>
            YEARS OF DELAYS
          </Tx>
        </g>
      </Svg>
      <RealFrame />
      <RealTag year="APRIL 2026" />
      <CapR text="REPLACEMENT CANCELED" a={stamp + 2} red />
    </RealBg>
  );
};

export const SHOTS_F: Record<number, React.FC> = {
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
  146: Shot146,
  147: Shot147,
  148: Shot148,
  149: Shot149,
  150: Shot150,
  151: Shot151,
  152: Shot152,
  153: Shot153,
  154: Shot154,
  155: Shot155,
  156: Shot156,
  157: Shot157,
  158: Shot158,
  159: Shot159,
  160: Shot160,
};
