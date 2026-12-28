import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { shotByNumber } from "../data";
import { COMMENT_MID_FROM, REMIND_FROM, remindClicks } from "../remind";
import { Constellation, DAY, Earth, GALILEO, GpsSat, SignalRings, SpaceCanvas, spinFor, Stars, wideCam } from "../three/Orbit";
import type { V3 } from "../three/Orbit";
import { colors } from "../theme";
import { at, beatAt, ramp, shotLen } from "./common";
import { C, CapR, ClockFace, CommentCard, Console, DayBar, Draw, ErrorGraph, Flow, GeoMap, INK, LikeSubscribe, Mark, mono, Navy, OFF, OK, OUT, Phone, Pin, proj, Rack, REAL, RealBg, RealFrame, RealTag, Receiver, RED, Sat2D, SCN, SIG, Svg, T, USMap, usXY, WARN, WeekStrip } from "./kit";
import type { MapView } from "./kit";

/*
 * Part C: shots 48–73, "Day 1: GPS is switched off". SCENARIO shots carry the DayBar (day 1); REAL shots (2014 receivers,
 * Galileo November 2018 and July 2019, the 2016 GPS record) carry the gold tag. The backup station running the same
 * software is the scenario's assumption and is labeled so. No people, no logos; real organizations in plain type only.
 * Shot 73 is the 13.2 s music-only hold (like-and-subscribe, then the comment card).
 */

const MONO = "IBM Plex Mono";
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
/** Deterministic 0..1 noise from an integer. */
const hash = (n: number) => {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
const backOut = Easing.out(Easing.back(2));

/** A slide switch with a label at each end. `t` 0 = left, 1 = right. Centered on x,y; the track is 200 x 80 at s = 1. */
const Toggle: React.FC<{ x: number; y: number; t: number; left: string; right: string; s?: number; p?: number; lc?: string; rc?: string; size?: number }> = ({ x, y, t, left, right, s = 1, p = 1, lc = OK, rc = OK, size = 32 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={p} fontFamily={MONO} fontWeight={600} letterSpacing={3}>
    <rect x={-100} y={-40} width={200} height={80} rx={40} fill="#0b1226" stroke={INK} strokeWidth={5} />
    <circle cx={lerp(-58, 58, t)} cy={0} r={29} fill={t < 0.5 ? lc : rc} stroke={OUT} strokeWidth={5} />
    <text x={-124} y={size * 0.36} textAnchor="end" fontSize={size} fill={INK} opacity={t < 0.5 ? 1 : 0.5}>
      {left}
    </text>
    <text x={124} y={size * 0.36} textAnchor="start" fontSize={size} fill={INK} opacity={t > 0.5 ? 1 : 0.5}>
      {right}
    </text>
  </g>
);

const RX_TEXT = { ok: "POSITION OK", ignored: "GPS: IGNORED", wrong: "POSITION OK", frozen: "- - - - -", off: "" } as const;
const RX_COL = { ok: OK, ignored: OK, wrong: WARN, frozen: RED, off: OFF } as const;
/** The kit's receiver with its display text sized to fit the display (the kit's own label overflows it). */
const Rx: React.FC<{ x: number; y: number; s: number; mode: keyof typeof RX_TEXT }> = ({ x, y, s, mode }) => (
  <>
    <Receiver x={x} y={y} s={s} mode={mode} label={false} />
    <text x={x} y={y - 5 * s} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={19 * s} fill={RX_COL[mode]} letterSpacing={1 * s}>
      {RX_TEXT[mode]}
    </text>
  </>
);

// =====================================================================
// 48 · Tuesday morning: past what a receiver can hide
// =====================================================================

const Shot48: React.FC = () => {
  const f = useCurrentFrame();
  const big = 1 - ramp(f, 28, 48);
  const past = at(48, "S72:past");
  const p = interpolate(f, [0, past, shotLen(48)], [0.4, 0.535, 0.99], C);
  return (
    <Navy>
      <Svg opacity={0.25 + 0.75 * (1 - big)}>
        <ErrorGraph p={p} xLabel="TUESDAY MORNING" limitLabel="RECEIVER LIMIT" />
      </Svg>
      <CapR a={past} text="PAST WHAT A RECEIVER CAN HIDE" color={WARN} />
      <DayBar day={ramp(f, 8, 20)} a={0} big={big} />
    </Navy>
  );
};

// =====================================================================
// 49 · maps drift
// =====================================================================

const Shot49: React.FC = () => {
  const f = useCurrentFrame();
  const u = ramp(f, 2, shotLen(49) - 3);
  const S = 1.15;
  const [px, py] = [960, 520];
  const start: [number, number] = [0, -60];
  const dot: [number, number] = [lerp(start[0], -80, u) + Math.sin(f * 0.6) * 3 * u, lerp(start[1], 232, u)];
  const lab = ramp(f, 6, 14);
  return (
    <Navy>
      <Svg>
        <Phone x={px} y={py} s={S} dot={dot} halo={34 + 30 * u} id="c49" />
        <g transform={`translate(${px} ${py}) scale(${S})`} fill="none" strokeLinecap="round">
          <path d={`M ${start[0]} ${start[1]} L ${dot[0]} ${dot[1]}`} stroke={RED} strokeWidth={5} strokeDasharray="4 12" />
          <circle cx={start[0]} cy={start[1]} r={22} stroke={OUT} strokeWidth={5} strokeDasharray="10 7" />
        </g>
        <g opacity={lab}>
          <path d={`M 615 ${py + start[1] * S} H ${px - 30}`} stroke={INK} strokeWidth={4} />
          <T x={600} y={py + start[1] * S + 12} size={34} anchor="end">
            YOU ARE HERE
          </T>
          <path d={`M ${px + dot[0] * S + 24} ${py + dot[1] * S} H 1165`} stroke={WARN} strokeWidth={4} />
          <T x={1180} y={py + dot[1] * S + 12} size={34} anchor="start" color={WARN}>
            THE MAP SAYS HERE
          </T>
        </g>
      </Svg>
      <CapR a={2} text="MAPS DRIFT" />
      <DayBar day={1} />
    </Navy>
  );
};

// =====================================================================
// 50 · three receivers: some notice, some don't, some lock up
// =====================================================================

const RX = [420, 960, 1500];
const RX_Y = 560;
const RX_S = 1.8;

const Shot50: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const notice = at(50, "S74:notice");
  const stop = at(50, "S74:stop");
  const b0 = beatAt(50, 0);
  const dont = at(50, "S75:don't");
  const b1 = beatAt(50, 1);
  const lock = at(50, "S76:lock");
  const modes = [f >= stop ? "ignored" : "ok", f >= dont ? "wrong" : "ok", f >= lock ? "frozen" : "ok"] as const;
  const show = [1, 0.4 + 0.6 * ramp(f, b0 - 4, b0 + 6), 0.4 + 0.6 * ramp(f, b1 - 4, b1 + 6)];
  const labels: [string, string, number, string][] = [
    ["SOME NOTICE", "AND STOP LISTENING TO GPS", notice, OK],
    ["SOME DON'T", "WRONG POSITION, NO WARNING", b0 + 2, WARN],
    ["SOME LOCK UP", "FROZEN", b1 + 4, RED],
  ];
  const shake = f >= lock ? Math.sin(f * 2.6) * 7 * (1 - ramp(f, lock, lock + 12)) : 0;
  const sat: [number, number] = [960, 222];
  return (
    <Navy>
      <Svg>
        <Sat2D x={sat[0]} y={sat[1] + Math.sin(t * 1.2) * 4} s={0.85} state={1} />
        <T x={1080} y={sat[1] + 10} size={28} anchor="start" color={WARN}>
          GPS · BAD DATA
        </T>
        {RX.map((x, i) => {
          const ax = x + 60 * RX_S;
          const ay = RX_Y - 108 * RX_S;
          const from: [number, number] = [sat[0] + (i - 1) * 26, sat[1] + 56];
          const cut = i === 0 ? ramp(f, stop, stop + 8) : 0;
          const col = cut > 0.5 ? OFF : WARN;
          return (
            <g key={i} opacity={show[i]}>
              <path d={`M ${from[0]} ${from[1]} L ${ax} ${ay}`} stroke={col} strokeWidth={4} strokeDasharray="6 12" strokeLinecap="round" opacity={0.7} />
              {cut < 0.5
                ? [0, 1, 2].map((k) => {
                    const u = (((t * 0.8 + k / 3 + i * 0.13) % 1) + 1) % 1;
                    return <rect key={k} x={lerp(from[0], ax, u) - 8} y={lerp(from[1], ay, u) - 8} width={16} height={16} fill={WARN} />;
                  })
                : null}
              {cut > 0.02 ? (
                <g transform={`translate(${lerp(from[0], ax, 0.55)} ${lerp(from[1], ay, 0.55)})`} opacity={cut} stroke={RED} strokeWidth={8} strokeLinecap="round">
                  <path d="M -16 -16 L 16 16 M 16 -16 L -16 16" />
                </g>
              ) : null}
              <Rx x={x + (i === 2 ? shake : 0)} y={RX_Y} s={RX_S} mode={modes[i]} />
            </g>
          );
        })}
        {labels.map(([a, b, from, col], i) => {
          const p = ramp(f, from, from + 10);
          return (
            <g key={i} opacity={p} transform={`translate(0 ${(1 - p) * 16})`}>
              <T x={RX[i]} y={770} size={44} color={col}>
                {a}
              </T>
              <T x={RX[i]} y={816} size={26}>
                {b}
              </T>
            </g>
          );
        })}
      </Svg>
      <DayBar day={1} />
    </Navy>
  );
};

// =====================================================================
// 51 · REAL 2014 · about 40% of one network's receivers froze
// =====================================================================

/** The 24 of 60 that freeze, in the order they freeze. */
const FROZEN = Array.from({ length: 60 }, (_, i) => i)
  .sort((a, b) => hash(a + 7) - hash(b + 7))
  .slice(0, 24);

const Shot51: React.FC = () => {
  const f = useCurrentFrame();
  const fz = at(51, "S77:forty");
  const rs = at(51, "S77:reset");
  const S = 0.56;
  return (
    <RealBg>
      <Svg>
        <g transform={`translate(960 540) scale(${1 + 0.025 * ramp(f, 0, shotLen(51), 0, 1, Easing.linear)}) translate(-960 -540)`}>
          {Array.from({ length: 60 }, (_, i) => {
            const col = i % 10;
            const row = Math.floor(i / 10);
            const x = 240 + col * 160;
            const y = 300 + row * 100;
            const pop = ramp(f, 2 + (col + row * 1.6) * 3, 10 + (col + row * 1.6) * 3);
            const k = FROZEN.indexOf(i);
            const frozenAt = k < 0 ? 1e9 : fz + k * 1.4;
            const resetAt = k < 0 ? 1e9 : rs + k * 0.9;
            const back = k >= 0 && k < 9 && f >= resetAt + 18;
            const frozen = f >= frozenAt && !back;
            const arrow = k < 0 || back ? 0 : ramp(f, resetAt, resetAt + 6);
            return (
              <g key={i}>
                <Receiver x={x} y={y} s={S} p={pop} label={false} mode={frozen ? "frozen" : "ok"} />
                {frozen ? <path d={`M ${x - 36} ${y - 6} H ${x + 36}`} stroke={RED} strokeWidth={4} strokeDasharray="7 7" /> : <path d={`M ${x - 36} ${y - 6} h 16 l 8 -8 l 10 14 l 8 -6 h 30`} stroke={OK} strokeWidth={3} fill="none" opacity={pop} />}
                {arrow > 0.02 ? (
                  <g transform={`translate(${x} ${y - 6}) rotate(${(f - resetAt) * 9})`} opacity={arrow} fill="none" stroke={colors.gold} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round">
                    <path d="M 24 0 A 24 24 0 1 1 12 -20.8" />
                    <path d="M 12 -20.8 l -12 -4 m 12 4 l -3 12" />
                  </g>
                ) : null}
              </g>
            );
          })}
        </g>
      </Svg>
      <RealFrame />
      <RealTag year="2014" text="ONE NETWORK · ABOUT 60 RECEIVERS" />
      <CapR a={fz} text="ABOUT 40% FROZE" color={RED} />
      <CapR a={rs} y={146} size={34} text="RESET BY HAND" />
    </RealBg>
  );
};

// =====================================================================
// 52 · the operators know
// =====================================================================

const DeskPhone: React.FC<{ x: number; y: number; on: boolean }> = ({ x, y, on }) => (
  <g transform={`translate(${x} ${y})`} stroke={OUT} strokeWidth={5} strokeLinejoin="round">
    <path d="M -62 30 L -50 -8 H 50 L 62 30 Z" fill="#39435f" />
    <rect x={-70} y={-26} width={140} height={22} rx={11} fill="#1d2333" />
    <circle cx={32} cy={12} r={9} fill={on ? WARN : "#5a4a2a"} />
    {on ? <circle cx={32} cy={12} r={20} fill={WARN} opacity={0.3} stroke="none" /> : null}
    <path d="M -34 8 h 34 M -34 20 h 34" stroke="#8a919a" strokeWidth={4} />
  </g>
);

const Shot52: React.FC = () => {
  const f = useCurrentFrame();
  const tool = at(52, "S79:tool");
  const tp = ramp(f, tool - 4, tool + 8, 0, 1, backOut);
  return (
    <AbsoluteFill>
      <Console frame={f} headset>
        <rect x={340} y={130} width={1240} height={450} rx={10} fill={WARN} opacity={0.07 + 0.03 * Math.sin(f / 7)} />
        <rect x={340} y={130} width={1240} height={450} rx={10} fill="none" stroke={WARN} strokeWidth={6} opacity={0.8} />
        <T x={800} y={236} size={30}>
          CONSTELLATION STATUS
        </T>
        {Array.from({ length: 30 }, (_, i) => {
          const cx = 530 + (i % 10) * 60;
          const cy = 290 + Math.floor(i / 10) * 56;
          const bad = f > 2 + i * 0.7;
          return (
            <g key={i} transform={`translate(${cx} ${cy})`}>
              <rect x={-22} y={-7} width={14} height={14} fill={bad ? "#7a5a1e" : "#234a96"} />
              <rect x={8} y={-7} width={14} height={14} fill={bad ? "#7a5a1e" : "#234a96"} />
              <rect x={-8} y={-12} width={16} height={24} rx={3} fill={bad ? WARN : SIG} />
            </g>
          );
        })}
        <T x={790} y={500} size={38} color={WARN} opacity={0.8 + 0.2 * Math.sin(f / 5)}>
          BAD DATA · ALL SATELLITES
        </T>
        {tp > 0.02 ? (
          <g transform={`translate(1340 360) scale(${0.8 + 0.2 * tp})`} opacity={clamp01(tp)}>
            <rect x={-190} y={-170} width={380} height={340} rx={10} fill="#0b1226" stroke={INK} strokeWidth={5} />
            <T x={0} y={-112} size={34}>
              THE TOOL
            </T>
            <path d="M -50 80 V -60" stroke={INK} strokeWidth={7} strokeLinecap="round" />
            <path d="M -50 -60 H 46 V 0 H -50 Z" fill={RED} stroke={RED} strokeWidth={4} strokeLinejoin="round" />
            <T x={0} y={136} size={30} color={RED}>
              HEALTH FLAG
            </T>
          </g>
        ) : null}
      </Console>
      <Svg>
        <DeskPhone x={640} y={822} on={Math.sin(f * 0.42) > 0} />
        <DeskPhone x={1290} y={822} on={Math.sin(f * 0.42 + 2.2) > 0} />
        <DeskPhone x={1700} y={836} on={Math.sin(f * 0.42 + 4.1) > 0} />
      </Svg>
      <CapR a={at(52, "S78:operators")} text="THE OPERATORS KNOW" />
      <DayBar day={1} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 53 · the flag: UNHEALTHY · receivers ignore it
// =====================================================================

type Cam = { position: V3; target: V3; fov: number };
/** Screen position (video px) of a world point for a camera. */
const toScreen = (cam: Cam, p: V3): [number, number] => {
  const c = new THREE.PerspectiveCamera(cam.fov, 16 / 9, 0.1, 2000);
  c.position.set(...cam.position);
  c.lookAt(...cam.target);
  c.updateMatrixWorld();
  c.updateProjectionMatrix();
  const v = new THREE.Vector3(...p).project(c);
  return [960 + v.x * 960, 540 - v.y * 540];
};

const Shot53: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const fl = at(53, "S80:flagged");
  const un = at(53, "S80:unhealthy");
  const ig = at(53, "S80:ignore");
  const cam: Cam = { position: [9 - f * 0.008, 3.4, 22 - f * 0.006], target: [2.2, -1.2, 0], fov: 38 };
  const satP: V3 = [-2.4, 1.2, 0];
  const rot: V3 = [0.2, 0.5 + t * 0.05, 0.1];
  const flag = ramp(f, fl, fl + 9, 0, 1, backOut);
  const gray = ramp(f, un, un + 22);
  const [sx, sy] = toScreen(cam, [satP[0], satP[1] - 2.4, satP[2]]);
  const away = ramp(f, ig, ig + 16);
  const rx: [number, number] = [1470, 640];
  const dish: [number, number] = [rx[0] - 110, rx[1] - 150];
  const aim = (Math.atan2(sy - dish[1], sx - dish[0]) * 180) / Math.PI + 90;
  const rotD = lerp(aim, 62, away);
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={cam} sun={DAY}>
        <Stars />
        <GpsSat position={satP} rotation={rot} state={1 + gray} flag={flag} t={t} />
        <SignalRings position={satP} rotation={[0.2, 0.5, 0.1]} t={t} bad={1} o={1 - 0.7 * gray} />
      </SpaceCanvas>
      <Svg>
        <path d={`M ${sx} ${sy} L ${dish[0]} ${dish[1]}`} stroke={away > 0.5 ? OFF : WARN} strokeWidth={5} strokeDasharray="8 14" strokeLinecap="round" opacity={0.85 - 0.5 * away} />
        {away < 0.5
          ? [0, 1, 2].map((k) => {
              const u = (((t * 0.7 + k / 3) % 1) + 1) % 1;
              return <rect key={k} x={lerp(sx, dish[0], u) - 9} y={lerp(sy, dish[1], u) - 9} width={18} height={18} fill={WARN} />;
            })
          : null}
        {away > 0.02 ? (
          <g transform={`translate(${lerp(sx, dish[0], 0.62)} ${lerp(sy, dish[1], 0.62)})`} opacity={away} stroke={RED} strokeWidth={9} strokeLinecap="round">
            <path d="M -18 -18 L 18 18 M 18 -18 L -18 18" />
          </g>
        ) : null}
        <path d="M 1180 786 H 1780" stroke={INK} strokeWidth={5} strokeLinecap="round" opacity={0.6} />
        <Rx x={rx[0]} y={rx[1] + 40} s={1.4} mode={f >= ig + 8 ? "ignored" : "wrong"} />
        {/* the receiver's small dish */}
        <path d={`M ${dish[0]} ${dish[1]} V ${rx[1] - 58}`} stroke={INK} strokeWidth={7} strokeLinecap="round" />
        <g transform={`translate(${dish[0]} ${dish[1]}) rotate(${rotD})`} stroke={INK} strokeWidth={6} strokeLinejoin="round" strokeLinecap="round">
          <path d="M -46 0 A 46 34 0 0 0 46 0 Z" fill="#dfe5ee" />
          <path d="M 0 0 V -40" />
          <circle cx={0} cy={-42} r={7} fill={away > 0.5 ? OK : WARN} stroke="none" />
        </g>
        <g opacity={ramp(f, ig, ig + 10)}>
          <T x={rx[0]} y={846} size={38} color={OK}>
            RECEIVERS IGNORE IT
          </T>
        </g>
      </Svg>
      <CapR a={fl} text="FLAG: UNHEALTHY" red />
      <DayBar day={1} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 54, 55 · they flag all of them · not broken: switched off, on purpose
// =====================================================================

/** The wide constellation of shots 54 and 55 (g = frames since shot 54 began). */
const Flagging: React.FC<{ g: number }> = ({ g }) => {
  const t = 20 + g / 30;
  return (
    <SpaceCanvas camera={wideCam(0.3 + g * 0.0012, 106)} sun={DAY}>
      <Stars />
      <Earth spin={spinFor(-100) + g * 0.0004} sun={DAY} />
      <Constellation t={t} state={(i) => (i === 7 ? 2 : 1 + ramp(g, 12 + i * 1.45, 21 + i * 1.45))} />
    </SpaceCanvas>
  );
};

const Shot54: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Flagging g={f} />
      <CapR a={at(54, "S82:All") - 4} text="THEY FLAG ALL OF THEM" red />
      <DayBar day={1} />
    </AbsoluteFill>
  );
};

const Shot55: React.FC = () => {
  const f = useCurrentFrame();
  const l1 = at(55, "S84:isn't");
  const l2 = at(55, "S85:switched");
  const l3 = at(55, "S85:on");
  const p1 = ramp(f, l1, l1 + 9, 0, 1, backOut);
  const p2 = ramp(f, l2, l2 + 9, 0, 1, backOut);
  const p3 = ramp(f, l3, l3 + 9, 0, 1, backOut);
  const line: React.CSSProperties = { ...mono, position: "absolute", left: 0, width: 1920, textAlign: "center", whiteSpace: "nowrap", textShadow: "0 6px 0 rgba(0,0,0,0.55), 0 0 40px rgba(0,0,0,0.8)" };
  return (
    <AbsoluteFill>
      <Flagging g={shotLen(54) + f} />
      <AbsoluteFill style={{ background: "rgb(4,8,20)", opacity: 0.55 * ramp(f, l1 - 26, l1) }} />
      <div style={{ ...line, top: 300, fontSize: 150, letterSpacing: 10, color: "#ffffff", opacity: clamp01(p1), scale: String(0.8 + 0.2 * p1) }}>NOT BROKEN</div>
      <div style={{ ...line, top: 540, fontSize: 96, letterSpacing: 6, color: INK }}>
        <span style={{ opacity: clamp01(p2), display: "inline-block", scale: String(0.85 + 0.15 * p2) }}>SWITCHED OFF,</span> <span style={{ opacity: clamp01(p3), color: colors.gold, display: "inline-block", scale: String(0.85 + 0.15 * p3) }}>ON PURPOSE</span>
      </div>
      <DayBar day={1} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 56 · wrong is worse than nothing
// =====================================================================

const Shot56: React.FC = () => {
  const f = useCurrentFrame();
  const trust = at(56, "S86:can't");
  const worse = at(56, "S86:worse");
  const no = at(56, "S86:no");
  const r1 = ramp(f, 0, 14);
  const r2 = ramp(f, 8, 22);
  const sway = Math.sin(f / 11) * 1.4;
  const pulse = 1 + 0.06 * Math.sin(f / 4);
  return (
    <Navy>
      <Svg>
        <path d="M 160 800 H 1760" stroke={INK} strokeWidth={6} strokeLinecap="round" opacity={0.7} />
        {Array.from({ length: 14 }, (_, i) => (
          <path key={i} d={`M ${210 + i * 112 - ((f * 0.5) % 112)} 826 h 46`} stroke={INK} strokeWidth={5} strokeLinecap="round" opacity={0.25} />
        ))}
        {/* the confident sign */}
        <g transform={`translate(560 ${800 + (1 - r1) * 60})`} opacity={r1} stroke={OUT} strokeWidth={6} strokeLinejoin="round">
          <rect x={-13} y={-420} width={26} height={420} fill="#8a919a" />
          <g transform={`translate(0 -470) rotate(${sway})`}>
            <path d="M -250 0 L -160 -96 H 230 V 96 H -160 Z" fill={WARN} />
            <g transform={`scale(${pulse})`} stroke={OUT} strokeWidth={22} strokeLinecap="round" fill="none">
              <path d="M 150 0 H -130 M -66 -52 L -130 0 L -66 52" />
            </g>
          </g>
        </g>
        {/* the blank sign */}
        <g transform={`translate(1360 ${800 + (1 - r2) * 60})`} opacity={r2} stroke={OUT} strokeWidth={6} strokeLinejoin="round">
          <rect x={-13} y={-420} width={26} height={420} fill="#8a919a" />
          <rect x={-230} y={-566} width={460} height={192} rx={10} fill="#dfe5ee" />
          <rect x={-206} y={-542} width={412} height={144} rx={6} fill="none" stroke="#aeb8c8" strokeWidth={4} />
        </g>
        <g opacity={ramp(f, trust, trust + 10)}>
          <T x={560} y={862} size={32} color={WARN}>
            A SIGNAL YOU CAN'T TRUST
          </T>
        </g>
        <g opacity={ramp(f, no, no + 10)}>
          <T x={1360} y={862} size={32}>
            NO SIGNAL AT ALL
          </T>
        </g>
      </Svg>
      <Mark kind="cross" x={866} y={262} s={1.3} p={ramp(f, worse, worse + 10)} />
      <Mark kind="check" x={1660} y={262} s={1.3} p={ramp(f, no + 8, no + 20)} />
      <CapR a={worse} text="WRONG IS WORSE THAN NOTHING" />
      <DayBar day={1} />
    </Navy>
  );
};

// =====================================================================
// 57 · the backup station · 58 · same software, same mistake (the scenario's assumption)
// =====================================================================

const Shot57: React.FC = () => {
  const f = useCurrentFrame();
  const backup = at(57, "S87:backup");
  const second = at(57, "S88:second");
  const cal = at(57, "S88:California");
  const [cx, cy] = usXY(-104.5, 38.8);
  const [bx, by] = usXY(-120.5, 34.7);
  const arc = `M ${cx} ${cy - 30} Q ${(cx + bx) / 2} ${Math.min(cy, by) - 170} ${bx} ${by - 44}`;
  const flip = ramp(f, backup, backup + 12);
  return (
    <AbsoluteFill>
      <USMap s={1 + 0.03 * ramp(f, 0, shotLen(57), 0, 1, Easing.linear)}>
        <circle cx={cx} cy={cy} r={30 + 10 * Math.sin(f / 6)} fill="none" stroke={WARN} strokeWidth={4} opacity={0.6} />
        <Pin x={cx} y={cy} color={WARN} text="MAIN STATION" sub="COLORADO" p={ramp(f, 2, 12)} size={34} />
        <Draw d={arc} p={ramp(f, backup + 4, second + 6)} color={SCN} w={6} />
        {f > second + 4 ? <circle cx={bx} cy={by} r={30 + 10 * Math.sin(f / 6 + 2)} fill="none" stroke={SCN} strokeWidth={4} opacity={0.6} /> : null}
        <Pin x={bx} y={by} color={SCN} text="BACKUP STATION" sub="CALIFORNIA" p={ramp(f, second, second + 10)} size={34} dx={-10} dy={96} />
        <g opacity={ramp(f, cal, cal + 8)}>
          <circle cx={bx} cy={by - 36} r={54} fill="none" stroke={SCN} strokeWidth={5} strokeDasharray="12 9" />
        </g>
      </USMap>
      <Svg>
        <rect x={1250} y={690} width={560} height={150} rx={12} fill="rgba(3,8,20,0.85)" stroke={INK} strokeWidth={3} opacity={ramp(f, 8, 18)} />
        <Toggle x={1510} y={765} t={flip} left="MAIN" right="BACKUP" p={ramp(f, 8, 18)} lc={WARN} rc={SCN} />
      </Svg>
      <CapR a={backup} text="THE BACKUP STATION" color={SCN} />
      <DayBar day={1} />
    </AbsoluteFill>
  );
};

const Shot58: React.FC = () => {
  const f = useCurrentFrame();
  const same = at(58, "S89:same");
  const makes = at(58, "S90:makes");
  const same2 = at(58, "S90:same");
  const mistake = at(58, "S90:mistake");
  const jolt = ramp(f, makes - 6, same2 + 8, 0, 1, Easing.linear);
  const bad = ramp(f, same2 + 4, same2 + 12);
  const yA = 388;
  const yB = 702;
  return (
    <Navy>
      <Svg>
        <g opacity={0.5}>
          <Flow y={yA} strike={1} jolt={1} bad={1} frame={f} />
        </g>
        <Flow y={yB} b p={ramp(f, 0, 14)} strike={1} jolt={jolt} bad={bad} sent={ramp(f, mistake, shotLen(58) - 2, 0, 1, Easing.linear)} frame={f} />
        <T x={1700} y={yA - 84} size={28} color={WARN}>
          A · MAIN
        </T>
        <g opacity={ramp(f, 4, 14)}>
          <T x={1700} y={yB - 84} size={28} color={SCN}>
            B · BACKUP
          </T>
        </g>
      </Svg>
      <CapR
        a={same - 4}
        size={44}
        text={
          <>
            SAME SOFTWARE{f >= same2 ? <span style={{ opacity: ramp(f, same2, same2 + 8) }}> · SAME MISTAKE</span> : null}
          </>
        }
        sub="OUR STORY'S ASSUMPTION"
        color={SCN}
      />
      <DayBar day={1} />
    </Navy>
  );
};

// =====================================================================
// 59, 66 · REAL · Europe's system (November 2018, July 2019)
// =====================================================================

const EUROPE: MapView = { lon: 12, lat: 51, scale: 25 };

/** The map of Europe with a small three-ring constellation drawn over it. `pins` 0..1 shows the two control centers. */
const Europe: React.FC<{ f: number; zoom?: number; pins?: number; card: string; cardAt: number; year: string; tag: string; cx?: number; cy?: number }> = ({ f, zoom = 0, pins = 0, card, cardAt, year, tag, cx = 960, cy = 770 }) => {
  const view: MapView = { ...EUROPE, scale: EUROPE.scale * (1 + 0.05 * zoom + 0.0004 * f), lat: EUROPE.lat - 1.5 * zoom };
  const cp = ramp(f, cardAt, cardAt + 9, 0, 1, backOut);
  return (
    <AbsoluteFill>
      <GeoMap view={view} land="#3a3524" sea="#1a1710">
        {(v) => {
          const [ox, oy] = proj(v, 12, 53);
          return (
            <>
              {[0, 1, 2].map((k) => (
                <g key={k} transform={`translate(${ox} ${oy}) rotate(${-28 + k * 60})`} opacity={ramp(f, 2 + k * 5, 14 + k * 5)}>
                  <ellipse rx={400} ry={118} fill="none" stroke={REAL} strokeWidth={3} opacity={0.75} />
                  {Array.from({ length: 8 }, (_, i) => {
                    const a = (i / 8) * Math.PI * 2 + f * 0.012 + k * 0.7;
                    return <rect key={i} x={Math.cos(a) * 400 - 9} y={Math.sin(a) * 118 - 9} width={18} height={18} fill="#f4efe2" stroke={OUT} strokeWidth={3} />;
                  })}
                </g>
              ))}
              {pins > 0.02 ? (
                <>
                  <Pin x={proj(v, 11.28, 48.08)[0]} y={proj(v, 11.28, 48.08)[1]} text="CONTROL CENTER" sub="GERMANY" p={pins} size={30} />
                  <Pin x={proj(v, 13.6, 42.0)[0]} y={proj(v, 13.6, 42.0)[1]} text="CONTROL CENTER" sub="ITALY" p={clamp01(pins * 2 - 1)} size={30} />
                </>
              ) : null}
            </>
          );
        }}
      </GeoMap>
      <div style={{ position: "absolute", left: cx, top: cy, translate: "-50% -50%", scale: String(0.7 + 0.3 * cp), opacity: clamp01(cp), ...mono, fontSize: 84, letterSpacing: 8, color: colors.ink, background: REAL, border: `5px solid ${colors.ink}`, outline: `5px solid ${REAL}`, padding: "10px 44px", boxShadow: "12px 14px 0 rgba(0,0,0,0.5)", whiteSpace: "nowrap" }}>{card}</div>
      <RealFrame />
      <RealTag year={year} text={tag} />
    </AbsoluteFill>
  );
};

const Shot59: React.FC = () => {
  const f = useCurrentFrame();
  return <Europe f={f} card="NOVEMBER 2018" cardAt={at(59, "S91:November")} year="2018" tag="EUROPE'S SYSTEM" />;
};

const Shot66: React.FC = () => {
  const f = useCurrentFrame();
  return <Europe f={f} zoom={1} pins={ramp(f, 14, 40)} card="JULY 2019" cx={1440} cy={250} cardAt={at(66, "S102:July")} year="2019" tag="EUROPE'S SYSTEM: GALILEO" />;
};

// =====================================================================
// 60, 61 · REAL 2018 · the clock set to 1994; the spare does the same
// =====================================================================

const spinYear = (g: number) => String(1970 + Math.floor(hash(Math.floor(g / 2)) * 48));

/** Shots 60 and 61 share one picture (g = frames since shot 60 began): main rack, date panel, switch, spare rack. */
const Racks: React.FC<{ g: number }> = ({ g }) => {
  const L = shotLen(60);
  const restart = at(60, "S92:restarted");
  const settle = at(60, "S92:1994") + 12;
  const flip = L + at(61, "S93:switched");
  const settle2 = L + at(61, "S94:Same");
  const S = 1.25;
  const base = 790;
  const xm = 400;
  const xs = 1520;
  // main unit
  const mOff = g >= restart && g < restart + 12;
  const mSpin = g >= restart + 12 && g < settle;
  const mText = g < restart ? "2018" : mOff ? "" : mSpin ? spinYear(g) : "1994";
  const mState = g < restart ? "ok" : g < settle ? "off" : "bad";
  // spare
  const sLive = g >= flip + 8;
  const sSpin = sLive && g < settle2;
  const sText = !sLive ? "" : sSpin ? spinYear(g + 31) : "1994";
  const sState = g >= settle2 ? "bad" : "off";
  const sw = ramp(g, flip, flip + 10);
  const onSpare = sw > 0.5;
  const text = onSpare ? (sText || "----") : mText || "----";
  const state = onSpare ? sState : mState;
  const col = state === "ok" ? OK : state === "bad" ? WARN : INK;
  const note = onSpare ? (sSpin || !sLive ? "RESTARTING" : "SAME MALFUNCTION") : mOff || mSpin ? "RESTARTING" : g >= settle ? "24 YEARS BACK" : "";
  const bump = (a: number) => 1 + 0.12 * (1 - ramp(g, a, a + 10)) * (g >= a ? 1 : 0);
  const dy = base - 296 * S;
  return (
    <Svg>
      <Rack x={xm} y={base} s={S} state={mState} text={mText} label="MAIN" />
      <g opacity={0.55 + 0.45 * ramp(g, flip, flip + 10)}>
        <Rack x={xs} y={base} s={S} state={sState} text={sText} label="SPARE" />
      </g>
      {/* leaders from each unit's date line to the panel */}
      <path d={`M ${xm + 100 * S + 8} ${dy} H 640 L 720 400 H 750`} fill="none" stroke={onSpare ? OFF : col} strokeWidth={5} strokeLinejoin="round" opacity={onSpare ? 0.5 : 1} />
      <path d={`M ${xs - 100 * S - 8} ${dy} H 1280 L 1200 400 H 1170`} fill="none" stroke={onSpare ? col : OFF} strokeWidth={5} strokeLinejoin="round" opacity={onSpare ? 1 : 0.5} />
      {/* the date panel */}
      <T x={960} y={286} size={30}>
        SYSTEM DATE · YEAR
      </T>
      <rect x={750} y={306} width={420} height={190} rx={12} fill="#060b18" stroke={col} strokeWidth={6} />
      <g transform={`translate(960 446) scale(${bump(settle) * bump(settle2)})`}>
        <text x={0} y={0} textAnchor="middle" fontFamily={MONO} fontWeight={600} fontSize={128} fill={col} letterSpacing={8}>
          {text}
        </text>
      </g>
      <T x={960} y={548} size={30} color={col}>
        {note}
      </T>
      <Toggle x={960} y={680} t={sw} left="MAIN" right="SPARE" lc={mState === "ok" ? OK : WARN} rc={sState === "bad" ? WARN : INK} />
    </Svg>
  );
};

const Shot60: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <RealBg>
      <Racks g={f} />
      <RealFrame />
      <RealTag year="2018" text="EUROPE · GROUND EQUIPMENT" />
      <CapR a={at(60, "S92:1994") + 10} text="CLOCK SET TO 1994" color={WARN} />
    </RealBg>
  );
};

const Shot61: React.FC = () => {
  const f = useCurrentFrame();
  const same = at(61, "S94:Same");
  return (
    <RealBg>
      <Racks g={shotLen(60) + f} />
      <RealFrame a={-20} />
      <RealTag year="2018" text="EUROPE · GROUND EQUIPMENT" a={-20} />
      <CapR a={-20} out={same - 8} text="CLOCK SET TO 1994" color={WARN} />
      <CapR a={same} text="THE SPARE: SAME MALFUNCTION" color={WARN} />
    </RealBg>
  );
};

// =====================================================================
// 62 · an exact copy
// =====================================================================

const CRACK = "M 96 -190 L 70 -128 L 118 -84 L 58 -30 L 92 22 L 36 78";
const CrackBox: React.FC<{ x: number; y: number; crack: number; p?: number; ring?: number; f: number }> = ({ x, y, crack, p = 1, ring = 0, f }) => (
  <g transform={`translate(${x} ${y})`} opacity={p}>
    <rect x={-190} y={-190} width={380} height={380} rx={16} fill="#18233f" stroke={INK} strokeWidth={6} />
    {[0, 1, 2].map((i) => (
      <rect key={i} x={-150} y={-140 + i * 46} width={150} height={20} rx={6} fill="#0b1226" stroke={INK} strokeWidth={3} />
    ))}
    <circle cx={-130} cy={130} r={12} fill={OK} />
    <circle cx={-90} cy={130} r={12} fill={OK} opacity={0.5 + 0.5 * Math.sin(f / 5)} />
    <rect x={-10} y={96} width={160} height={60} rx={6} fill="#0b1226" stroke={INK} strokeWidth={3} />
    <Draw d={CRACK} p={crack} color="#05080d" w={13} />
    <Draw d={CRACK} p={crack} color={RED} w={5} />
    {ring > 0.02 ? <circle cx={78} cy={-56} r={150 - 6 * Math.sin(f / 5)} fill="none" stroke={WARN} strokeWidth={6} strokeDasharray="16 12" opacity={ring} /> : null}
  </g>
);

const Shot62: React.FC = () => {
  const f = useCurrentFrame();
  const backup = at(62, "S95:backup");
  const copy = at(62, "S95:copy");
  const again = at(62, "S96:exact");
  const move = ramp(f, backup, backup + 30);
  const ring = ramp(f, again, again + 10);
  const y = 480;
  return (
    <Navy>
      <Svg>
        <CrackBox x={lerp(520, 1400, move)} y={y} crack={1} p={ramp(f, backup, backup + 8) * (move > 0.001 ? 1 : 0)} ring={ring} f={f} />
        <CrackBox x={520} y={y} crack={ramp(f, 8, 26)} p={ramp(f, 0, 10)} ring={ring} f={f} />
        <g opacity={ramp(f, 4, 14)}>
          <T x={520} y={762} size={46}>
            ORIGINAL
          </T>
        </g>
        <g opacity={ramp(f, copy, copy + 10)}>
          <T x={1400} y={762} size={46}>
            COPY
          </T>
        </g>
        <g opacity={ramp(f, backup + 4, backup + 14) * (1 - ramp(f, again - 8, again))}>
          <path d="M 760 480 H 1140 M 1100 450 L 1146 480 L 1100 510" fill="none" stroke={INK} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" strokeDasharray="2 22" />
        </g>
        <g opacity={ring}>
          <T x={960} y={500} size={150}>
            =
          </T>
          <T x={960} y={600} size={34} color={WARN}>
            SAME FLAW
          </T>
          <T x={960} y={646} size={34} color={WARN}>
            SAME PLACE
          </T>
        </g>
      </Svg>
      <CapR a={at(62, "S95:exact")} text="AN EXACT COPY" />
    </Navy>
  );
};

// =====================================================================
// 63 · how long is GPS off?
// =====================================================================

const Shot63: React.FC = () => {
  const f = useCurrentFrame();
  const how = at(63, "S97:how");
  const honest = at(63, "S98:honest");
  const scan = Math.floor(Math.max(0, f - how) / 9) % 7;
  const y = 500;
  return (
    <Navy>
      <Svg>
        {Array.from({ length: 7 }, (_, i) => (
          <g key={i} opacity={ramp(f, 2 + i * 3, 10 + i * 3)}>
            <WeekStrip y={y} days={["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"].map((d, k) => (k === i ? d : ""))} mark="?" p={1} />
          </g>
        ))}
        {f >= how ? <rect x={960 + (scan - 3) * 184 - 91} y={y - 81} width={182} height={162} rx={10} fill="none" stroke={SCN} strokeWidth={6} /> : null}
        <g opacity={ramp(f, how + 20, how + 30)}>
          <path d={`M 316 ${y + 110} v 26 H 1604 v -26`} fill="none" stroke={INK} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" />
          <T x={960} y={y + 190} size={40}>
            GPS OFF FOR ... ?
          </T>
        </g>
        <g opacity={ramp(f, honest - 4, honest + 6)}>
          <T x={960} y={786} size={38} color={colors.gold}>
            THE HONEST ANSWER
          </T>
          <path d={`M 960 ${806 + 4 * Math.sin(f / 4)} v 30 m -16 -16 l 16 18 l 16 -18`} fill="none" stroke={colors.gold} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" />
        </g>
      </Svg>
      <CapR a={how} text="HOW LONG IS GPS OFF?" color={SCN} />
      <DayBar day={1} a={4} />
    </Navy>
  );
};

// =====================================================================
// 64, 65 · the real GPS record: under 14 hours · to get a week, stack the bad luck
// =====================================================================

const BAR = { x0: 400, x1: 1540, y0: 790, day: 72 };

/** Shots 64 and 65 share one chart (g = frames since shot 64 began). */
const Bars: React.FC<{ g: number }> = ({ g }) => {
  const L = shotLen(64);
  const rec = at(64, "S99:record");
  const hours = at(64, "S99:hours");
  const week = L + at(65, "S100:week");
  const drops = [L + at(65, "S100:stack"), L + at(65, "S100:bad"), L + at(65, "S100:luck")];
  const { x0, x1, y0, day } = BAR;
  const grow = ramp(g, rec, hours + 4);
  const h14 = (14 / 24) * day;
  const top = y0 - 7 * day;
  const blockH = (7 * day) / 3;
  return (
    <Svg>
      <g fontFamily={MONO} fontWeight={600} letterSpacing={3}>
        <Draw d={`M ${x0} ${top - 30} V ${y0} H ${x1}`} p={ramp(g, 0, 20)} color={INK} w={5} />
        {Array.from({ length: 7 }, (_, i) => {
          const y = y0 - (i + 1) * day;
          const p = ramp(g, 4 + i * 3, 12 + i * 3);
          return (
            <g key={i} opacity={p}>
              <path d={`M ${x0} ${y} H ${x1}`} stroke={INK} strokeWidth={2} strokeDasharray="4 12" opacity={0.35} />
              <text x={x0 - 18} y={y + 9} textAnchor="end" fontSize={26} fill={INK} opacity={0.85}>
                {i + 1} {i ? "DAYS" : "DAY"}
              </text>
            </g>
          );
        })}
        {/* the real record */}
        <rect x={600} y={y0 - h14 * grow} width={180} height={h14 * grow} fill={REAL} />
        <g opacity={ramp(g, hours - 4, hours + 6)}>
          <text x={690} y={y0 - h14 - 28} textAnchor="middle" fontSize={50} fill={REAL}>
            UNDER 14 HOURS
          </text>
          <path d={`M 690 ${y0 - h14 - 18} v 10`} stroke={REAL} strokeWidth={4} />
        </g>
        <g opacity={ramp(g, rec - 6, rec + 4)}>
          <text x={690} y={y0 + 44} textAnchor="middle" fontSize={28} fill={INK}>
            REAL GPS RECORD · 2016
          </text>
        </g>
        {/* the week the scenario needs */}
        {g >= L ? (
          <>
            <g opacity={ramp(g, week - 6, week + 4)}>
              <rect x={1120} y={top} width={180} height={7 * day} fill="rgba(127,182,255,0.06)" stroke={SCN} strokeWidth={5} strokeDasharray="14 10" />
              <text x={1210} y={top - 22} textAnchor="middle" fontSize={50} fill={SCN}>
                A WEEK
              </text>
              <text x={1210} y={y0 + 44} textAnchor="middle" fontSize={28} fill={INK}>
                OUR SCENARIO
              </text>
            </g>
            {drops.map((d, k) => {
              const u = ramp(g, d - 2, d + 9, 0, 1, Easing.in(Easing.quad));
              if (g < d - 2) return null;
              const yy = lerp(top - 150, y0 - (k + 1) * blockH, u);
              return (
                <g key={k} transform={`translate(1210 ${yy})`} opacity={clamp01((g - d + 2) / 3)}>
                  <rect x={-84} y={5} width={168} height={blockH - 10} rx={6} fill={WARN} stroke={OUT} strokeWidth={5} />
                  <text x={0} y={blockH / 2 - 8} textAnchor="middle" fontSize={26} fill={OUT}>
                    BAD LUCK
                  </text>
                  <text x={0} y={blockH / 2 + 44} textAnchor="middle" fontSize={50} fill={OUT}>
                    {k + 1}
                  </text>
                </g>
              );
            })}
          </>
        ) : null}
      </g>
    </Svg>
  );
};

const Shot64: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Bars g={f} />
      <RealTag year="2016" text="THE REAL GPS RECORD" />
      <CapR a={at(64, "S99:hours")} text="THE RECORD IS HOURS" />
    </Navy>
  );
};

const Shot65: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Bars g={shotLen(64) + f} />
      <RealTag year="2016" text="THE REAL GPS RECORD" a={-20} out={0} />
      <CapR a={-20} out={0} text="THE RECORD IS HOURS" />
      <CapR a={8} size={36} text="TO GET A WEEK: STACK THE BAD LUCK" color={SCN} />
    </Navy>
  );
};

// =====================================================================
// 67 · REAL 2019 · Galileo goes down in the middle of an upgrade
// =====================================================================

const Shot67: React.FC = () => {
  const f = useCurrentFrame();
  const t = 8 + f / 30;
  const went = at(67, "S103:went");
  const down = at(67, "S103:down");
  const bar = interpolate(f, [0, shotLen(67)], [0.28, 0.61], C);
  return (
    <AbsoluteFill>
      <SpaceCanvas camera={wideCam(0.2 + f * 0.0014, 100, 30)} sun={DAY}>
        <Stars />
        <Earth spin={spinFor(10) + f * 0.0004} sun={DAY} />
        <Constellation t={t} layout={GALILEO} ringColor="#e8c15a" rings={0.55} state={(i) => 2 * ramp(f, went + ((i * 7) % 24) * 1.1, went + 12 + ((i * 7) % 24) * 1.1)} />
      </SpaceCanvas>
      <div style={{ position: "absolute", left: 560, top: 742, width: 800, background: "rgba(10,8,4,0.86)", border: `3px solid ${REAL}`, padding: "12px 22px 18px", boxSizing: "border-box", opacity: ramp(f, 2, 12) }}>
        <div style={{ ...mono, fontSize: 30, letterSpacing: 4, color: INK, display: "flex", justifyContent: "space-between" }}>
          <span>SYSTEM UPGRADE</span>
          <span style={{ color: REAL }}>{Math.round(bar * 100)}%</span>
        </div>
        <div style={{ marginTop: 10, height: 30, border: `3px solid ${INK}`, boxSizing: "border-box", position: "relative" }}>
          <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: `${bar * 100}%`, background: REAL }} />
        </div>
      </div>
      <RealFrame />
      <RealTag year="2019" text="GALILEO" />
      <CapR a={down} size={36} text="DOWN IN THE MIDDLE OF AN UPGRADE" color={RED} />
    </AbsoluteFill>
  );
};

// =====================================================================
// 68 · three separate failures · 69 · the switch to backup didn't work
// =====================================================================

const FAILS: [string, string][] = [
  ["UPGRADE GEAR", "MISHANDLED"],
  ["TIME EQUIPMENT", "ANOMALY"],
  ["UNUSUAL", "CONFIGURATION"],
];

const Shot68: React.FC = () => {
  const f = useCurrentFrame();
  const starts = [at(68, "S104:three"), at(68, "S104:separate"), at(68, "S104:failures")];
  const all = at(68, "S104:all");
  const ap = ramp(f, all, all + 10);
  return (
    <RealBg>
      <Svg>
        {FAILS.map(([a, b], k) => {
          const d = starts[k];
          if (f < d - 2) return null;
          const u = ramp(f, d - 2, d + 9, 0, 1, Easing.in(Easing.quad));
          const land = f >= d + 9 ? Math.sin((f - d - 9) * 0.9) * 8 * (1 - ramp(f, d + 9, d + 19)) : 0;
          const x = 440 + k * 520;
          return (
            <g key={k} transform={`translate(${x} ${lerp(-260, 480, u) - Math.abs(land)})`} fontFamily={MONO} fontWeight={600} letterSpacing={3}>
              <rect x={-210} y={-170} width={420} height={340} rx={14} fill={ap > 0.5 ? "#4a2a1c" : "#2c2617"} stroke={ap > 0.5 ? RED : REAL} strokeWidth={6} />
              <text x={0} y={-10} textAnchor="middle" fontSize={170} fill={REAL}>
                {k + 1}
              </text>
              <text x={0} y={70} textAnchor="middle" fontSize={32} fill={INK}>
                {a}
              </text>
              <text x={0} y={114} textAnchor="middle" fontSize={32} fill={INK}>
                {b}
              </text>
            </g>
          );
        })}
        <g opacity={ap}>
          <path d="M 230 690 v 28 H 1690 v -28" fill="none" stroke={RED} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" />
          <T x={960} y={790} size={52} color={RED}>
            ALL AT ONCE
          </T>
        </g>
      </Svg>
      <RealFrame a={-20} />
      <RealTag year="2019" text="GALILEO" a={-20} />
      <CapR a={starts[0]} text="THREE SEPARATE FAILURES" />
    </RealBg>
  );
};

const Shot69: React.FC = () => {
  const f = useCurrentFrame();
  const didnt = at(69, "S105:didn't");
  const go = ramp(f, 2, 14);
  const back = ramp(f, didnt, didnt + 7, 0, 1, backOut);
  const t = clamp01(go - back) + (f > 14 && f < didnt ? Math.sin(f * 1.9) * 0.03 : 0);
  const trying = f > 12 && f < didnt;
  const failed = ramp(f, didnt, didnt + 8);
  return (
    <RealBg>
      <Svg>
        <Rack x={380} y={770} s={1.2} state="bad" text="FAULT" label="MAIN" />
        <g opacity={trying ? 0.75 + 0.25 * Math.sin(f * 1.3) : 0.6}>
          <Rack x={1540} y={770} s={1.2} state="off" text={trying ? "- - -" : ""} label="BACKUP" />
        </g>
        <path d="M 510 520 H 700" stroke={t < 0.5 ? WARN : OFF} strokeWidth={6} strokeLinecap="round" />
        <path d="M 1220 520 H 1410" stroke={trying ? INK : OFF} strokeWidth={6} strokeLinecap="round" strokeDasharray={trying ? "14 12" : undefined} strokeDashoffset={-f * 3} />
        <rect x={700} y={420} width={520} height={200} rx={16} fill="#17130b" stroke={REAL} strokeWidth={5} />
        <Toggle x={960} y={520} s={1.7} t={clamp01(t)} left="" right="" lc={WARN} rc={INK} />
        <T x={960} y={672} size={32}>
          SWITCH TO BACKUP EQUIPMENT
        </T>
        <g transform="translate(1540 500)" opacity={failed} stroke={RED} strokeWidth={22} strokeLinecap="round">
          <path d="M -70 -70 L 70 70 M 70 -70 L -70 70" />
        </g>
      </Svg>
      <RealFrame a={-20} />
      <RealTag year="2019" text="GALILEO" a={-20} />
      <CapR a={didnt} size={36} text="THE SWITCH TO BACKUP DIDN'T WORK" color={RED} />
    </RealBg>
  );
};

// =====================================================================
// 70 · brought back up from scratch
// =====================================================================

const Shot70: React.FC = () => {
  const f = useCurrentFrame();
  const cause = at(70, "S106:cause");
  const sys = at(70, "S106:system");
  const brought = at(70, "S106:brought");
  const from = at(70, "S106:from");
  const drain = ramp(f, sys, brought);
  const fresh = ramp(f, brought - 4, brought + 6);
  const fill = f < from ? 0.61 * (1 - drain) : interpolate(f, [from, shotLen(70)], [0, 0.13], C);
  const running = f >= from;
  const secs = running ? (f - from) * 0.45 : lerp(23 + Math.sin(f * 1.3) * 0.8, 0, drain);
  const hm = running ? 0 : lerp(0.37, 0, drain);
  const col = running ? OK : REAL;
  const x0 = 380;
  const w = 1160;
  return (
    <RealBg>
      <Svg>
        <g transform="translate(0 56)">
        <ClockFace x={960} y={360} r={150} t={secs} hm={hm} color={running ? INK : OFF} hot={running ? 0 : 1} />
        <g opacity={ramp(f, cause, cause + 8) * (1 - fresh)}>
          <T x={1160} y={320} size={30} anchor="start" color={WARN}>
            CAUSE UNDERSTOOD
          </T>
        </g>
        <g opacity={fresh}>
          <T x={1160} y={320} size={30} anchor="start" color={OK}>
            STARTING FROM ZERO
          </T>
        </g>
        <g opacity={1 - fresh}>
          <T x={x0} y={610} size={34} anchor="start" color={OFF}>
            SYSTEM UPGRADE
          </T>
        </g>
        <g opacity={fresh}>
          <T x={x0} y={610} size={34} anchor="start">
            REBUILDING THE SYSTEM'S TIME
          </T>
        </g>
        <rect x={x0} y={634} width={w} height={70} rx={8} fill="#0b0904" stroke={INK} strokeWidth={5} />
        <rect x={x0 + 8} y={642} width={Math.max(0, (w - 16) * fill)} height={54} rx={4} fill={running ? OK : OFF} />
        <T x={x0 + w} y={610} size={34} anchor="end" color={col}>
          {Math.round(fill * 100)}%
        </T>
        {running ? <rect x={x0 + 8 + (w - 16) * fill - 6} y={642} width={6} height={54} fill="#ffffff" opacity={0.5 + 0.5 * Math.sin(f / 3)} /> : null}
      </g>
      </Svg>
      <RealFrame a={-20} />
      <RealTag year="2019" text="GALILEO" a={-20} />
      <CapR a={brought} size={38} text="BROUGHT BACK UP FROM SCRATCH" />
    </RealBg>
  );
};

// =====================================================================
// 71 · REAL 2019 · six days · 72 · SCENARIO · call it a week · 73 · the hold
// =====================================================================

const NUMS = ["1", "2", "3", "4", "5", "6", "7"];
const STRIP_Y = 480;

const Shot71: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.min(6, Math.max(1, Math.floor((f - 1) / 4) + 1));
  return (
    <RealBg>
      <Svg>
        <T x={960} y={330} size={34} opacity={0.85}>
          DAYS WITHOUT SERVICE
        </T>
        <WeekStrip y={STRIP_Y} days={NUMS} fill={(i) => (i < 6 ? ramp(f, 1 + i * 4, 6 + i * 4) : 0)} />
        <T x={960} y={740} size={120} color={REAL}>
          {n === 6 ? "SIX DAYS" : `${n}`}
        </T>
      </Svg>
      <RealFrame a={-20} />
      <RealTag year="2019" text="GALILEO" a={-20} />
    </RealBg>
  );
};

/** Where the DayBar's pips sit (video px). */
const PIP = { x: 95, y: 166, w: 36, h: 12, gap: 8 };

/** Shot 72's picture at frame g (shot 73 fades out of it): the gold strip shrinks into the day counter's pips. */
const Week72: React.FC<{ g: number; shift?: number }> = ({ g, shift = 0 }) => {
  const k = ramp(g, 10, 38);
  const call = at(72, "S109:Call");
  const cp = ramp(g, call, call + 9, 0, 1, backOut);
  const real = 1 - ramp(g, 0, 10);
  const bar = 18;
  return (
    <Navy>
      {real > 0.002 ? (
        <AbsoluteFill style={{ opacity: real }}>
          <RealBg />
          <RealFrame p={1} />
        </AbsoluteFill>
      ) : null}
      <Svg>
        <g opacity={real}>
          <T x={960} y={330} size={34} opacity={0.85}>
            DAYS WITHOUT SERVICE
          </T>
          <T x={960} y={740} size={120} color={REAL}>
            SIX DAYS
          </T>
          <g fontFamily={MONO} fontWeight={600} letterSpacing={3}>
            {NUMS.map((d, i) => (
              <text key={i} x={960 + (i - 3) * 184} y={STRIP_Y - 89} textAnchor="middle" fontSize={26} fill={INK}>
                {d}
              </text>
            ))}
          </g>
        </g>
        <g opacity={1 - ramp(g, 38, 44)}>
          {Array.from({ length: 8 }, (_, i) => {
            const bx = 960 + (i - 3) * 184 - 85;
            const x = lerp(bx, PIP.x + i * (PIP.w + PIP.gap), k);
            const y = lerp(STRIP_Y - 75, PIP.y, k);
            const w = lerp(170, PIP.w, k);
            const h = lerp(150, PIP.h, k);
            const o = i === 7 ? ramp(g, 18, 32) : 1;
            return (
              <g key={i} opacity={o}>
                <rect x={x} y={y} width={w} height={h} rx={lerp(8, 0, k)} fill="#0f1830" stroke={k > 0.5 ? SCN : INK} strokeWidth={lerp(4, 2, k)} />
                {i < 6 ? <rect x={x + lerp(4, 0, k)} y={y + lerp(4, 0, k)} width={w - lerp(8, 0, k)} height={h - lerp(8, 0, k)} rx={lerp(5, 0, k)} fill={k > 0.6 ? SCN : REAL} opacity={0.92} /> : null}
              </g>
            );
          })}
        </g>
      </Svg>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 380, textAlign: "center", ...mono, fontSize: 150, letterSpacing: 10, color: "#ffffff", opacity: clamp01(cp), scale: String(0.8 + 0.2 * cp + 0.02 * ramp(g, call, call + 200, 0, 1, Easing.linear)), textShadow: "0 6px 0 rgba(0,0,0,0.55)", whiteSpace: "nowrap" }}>CALL IT A WEEK</div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 590, textAlign: "center", ...mono, fontSize: 40, letterSpacing: 5, color: SCN, opacity: ramp(g, call + 6, call + 16), whiteSpace: "nowrap" }}>GPS OFF: DAY 1 TO DAY 7</div>
      <DayBar day={1} a={bar - shift} />
    </Navy>
  );
};

const Shot72: React.FC = () => {
  const f = useCurrentFrame();
  return <Week72 g={f} />;
};

/** 73: the music-only hold: like and subscribe, then the comment card (remind.mp3 and comment.mp3 are placed by GpsDownVideo). */
const Shot73: React.FC = () => {
  const f = useCurrentFrame();
  const from = shotByNumber(73).from;
  const g = f + from - REMIND_FROM;
  const d = shotLen(73);
  const hold = 8;
  const cm = COMMENT_MID_FROM - from;
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: 1 - ramp(f, hold - 6, hold) }}>
        <Week72 g={f + shotLen(72)} shift={shotLen(72)} />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: ramp(f, hold - 2, hold + 6) * (1 - ramp(f, cm - 12, cm - 4)) }}>
        <LikeSubscribe g={g} clicks={remindClicks()} />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: ramp(f, cm - 6, cm) * interpolate(f, [d - 10, d], [1, 0], C) }}>
        <CommentCard g={f - cm} />
      </AbsoluteFill>
    </Navy>
  );
};

export const SHOTS_C: Record<number, React.FC> = {
  48: Shot48,
  49: Shot49,
  50: Shot50,
  51: Shot51,
  52: Shot52,
  53: Shot53,
  54: Shot54,
  55: Shot55,
  56: Shot56,
  57: Shot57,
  58: Shot58,
  59: Shot59,
  60: Shot60,
  61: Shot61,
  62: Shot62,
  63: Shot63,
  64: Shot64,
  65: Shot65,
  66: Shot66,
  67: Shot67,
  68: Shot68,
  69: Shot69,
  70: Shot70,
  71: Shot71,
  72: Shot72,
  73: Shot73,
};
