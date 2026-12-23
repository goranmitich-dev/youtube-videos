import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Hull } from "../three/Sub";
import { camAt, Ocean, orbit, ParkingLot, Platform, Studio, SupportShip, TowLine } from "../three/scenes";
import { colors } from "../theme";
import { Big } from "./bits";
import { NtsbCover } from "./ChC";
import { ST_JOHNS, SITE } from "./ChA";
import { at, beatAt, ramp, shotLen } from "./common";
import { C, Cap, Capsule, CheckBox, count, DepthColumn, depthLineD, diveD, DMark, dX, dY, FadeIn, Folder, FULL, GeoMap, GOLD, HitCounter, HullSide, humpD, INK, Meters, Navy, OK, OUT, PlotFrame, proj, QDoc, RED, ShipIcon, Svg, T, TagAt, Ticks, Town, TrafficLight, WallSection } from "./kit";
import type { DV, MapView } from "./kit";

/*
 * Chapters 7–9: shots 79–111 ("A safety system, read the wrong way", "Dive 80: a loud bang", "A winter outside").
 * Plots are shapes only (no values on the axes), after the NTSB's strain-vs-depth figure.
 * The 2021 dome incident (shot 91) is a side diagram with no people. The bang (shot 95) is one plain ring, no sound.
 */

const SRC = "NTSB · MIR-25-36";
const BLUE = "#63c3ff";

/** 79: the hull with its sensors lighting up. */
const Shot79: React.FC = () => {
  const f = useCurrentFrame();
  const cam = orbit([0, 0, 0], 8.8, 2.2, 1.25, 1.4, shotLen(79), f, 34);
  return (
    <FadeIn n={8}>
      <Studio camera={cam}>
        <Hull ringOff={0} domeOff={0} sensors={ramp(f, 8, 50)} />
      </Studio>
      <Cap a={4} text="OCEANGATE DID HAVE A SAFETY SYSTEM" />
    </FadeIn>
  );
};

/** 80: real-time monitoring: 8 acoustic sensors and 16 strain gauges. */
const Shot80: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(80);
  const a = at(80, "S101:eight");
  const b = at(80, "S101:sixteen");
  const cam = orbit([1.4, 0, 0], 9.6, 2.2, 1.4, 1.62, L, f, 34);
  const wave = Array.from({ length: 60 }, (_, i) => {
    const x = 1330 + i * 8;
    const spike = [14, 33, 47].includes((i + Math.floor(f / 2)) % 60) ? 44 : 0;
    return `${i ? "L" : "M"} ${x} ${330 - Math.sin(i * 1.3 + f / 3) * 8 - spike * (i % 2 ? 1 : -1)}`;
  }).join(" ");
  return (
    <AbsoluteFill>
      <Studio camera={cam}>
        <Hull ringOff={0} domeOff={0} sensors={1} />
      </Studio>
      <Svg>
        <g opacity={ramp(f, a, a + 10)}>
          <rect x={1300} y={230} width={540} height={190} rx={10} fill="#0c1020" stroke={GOLD} strokeWidth={4} />
          <circle cx={1330} cy={258} r={10} fill="#ffc94a" />
          <T x={1352} y={268} size={28} anchor="start" color={GOLD}>
            8 ACOUSTIC SENSORS
          </T>
          <path d={wave} fill="none" stroke={GOLD} strokeWidth={4} strokeLinejoin="round" />
          <T x={1570} y={400} size={22} opacity={0.8}>
            LISTENING FOR CRACKING
          </T>
        </g>
        <g opacity={ramp(f, b, b + 10)}>
          <rect x={1300} y={460} width={540} height={190} rx={10} fill="#0c1020" stroke={BLUE} strokeWidth={4} />
          <circle cx={1330} cy={488} r={8} fill={BLUE} />
          <T x={1352} y={498} size={28} anchor="start" color={BLUE}>
            16 STRAIN GAUGES
          </T>
          <rect x={1340} y={540} width={460} height={34} fill="#05080d" stroke={INK} strokeWidth={3} />
          <rect x={1344} y={544} width={452 * (0.45 + 0.25 * Math.sin(f / 40))} height={26} fill={BLUE} />
          <T x={1570} y={626} size={22} opacity={0.8}>
            MEASURING THE SQUEEZE
          </T>
        </g>
      </Svg>
      <Cap a={at(80, "S101:real-time")} text="REAL-TIME MONITORING" />
    </AbsoluteFill>
  );
};

/** 81–82: 30 hits yellow, 50 red, abort; then the counter resets every dive. */
const Counter: React.FC<{ stage: 0 | 1 }> = ({ stage }) => {
  const f = useCurrentFrame();
  const a = stage === 0 ? at(81, "S102:yellow") : 0;
  const b = stage === 0 ? beatAt(81, 0) : 0;
  const red = stage === 0 ? at(81, "S103:red") : 0;
  const z = stage === 1 ? at(82, "S104:zero") : 0;
  const n = stage === 0 ? (f < b ? interpolate(f, [6, a + 4], [0, 34], C) : interpolate(f, [b, red + 6], [34, 53], C)) : f < z ? 53 : 0;
  const state = n >= 50 ? 2 : n >= 30 ? 1 : 0;
  return (
    <Navy>
      <Svg>
        <HitCounter x={760} y={500} n={n} color={state === 2 ? RED : state === 1 ? "#ffb000" : INK} />
        <TrafficLight x={1300} y={500} state={state} />
        {stage === 0 ? (
          <g opacity={ramp(f, red + 6, red + 14)}>
            <rect x={1420} y={330} width={300} height={100} rx={10} fill={colors.redBright} stroke={OUT} strokeWidth={5} />
            <T x={1570} y={398} size={52} color="#fff">
              ABORT
            </T>
          </g>
        ) : (
          <g opacity={ramp(f, z, z + 8)}>
            <T x={760} y={710} size={36} color={GOLD}>
              NEXT DIVE: BACK TO ZERO
            </T>
          </g>
        )}
      </Svg>
      {stage === 0 ? <Cap a={a} out={b - 4} text="30 HITS: YELLOW" color="#ffb000" /> : null}
      {stage === 0 ? <Cap a={red} text="50 HITS: RED · ABORT" red /> : null}
      {stage === 1 ? <Cap a={4} text="COUNTER RESETS EVERY DIVE" /> : null}
    </Navy>
  );
};

/** 83: sounds at the surface weren't counted at all. */
const Shot83: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <rect x={160} y={470} width={760} height={330} fill="#12305a" />
        <path d={Array.from({ length: 40 }, (_, i) => `${i ? "L" : "M"} ${160 + i * 19.5} ${470 + (i % 2 ? -4 : 4)}`).join(" ")} fill="none" stroke="#bfe0f2" strokeWidth={5} />
        <Capsule x={540} y={476} s={3} />
        {[0, 1, 2].map((i) => (
          <Ticks key={i} x={420 + i * 120} y={380 - (i % 2) * 30} p={interpolate(f, [10 + i * 12, 36 + i * 12], [0, 1], C)} s={1.4} />
        ))}
        <T x={540} y={860} size={30} opacity={0.85}>
          AT THE SURFACE
        </T>
        <HitCounter x={1390} y={520} n={0} />
      </Svg>
      <Cap a={4} text="AT THE SURFACE: NOT COUNTED" />
    </Navy>
  );
};

/** 84: in 2022, three of the eight recorded nothing on any dive. */
const Shot84: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(84, "S106:three");
  return (
    <Navy>
      <Svg>
        <Meters x={960} y={680} frame={f} dead={[1, 3, 5]} deadP={ramp(f, a, a + 14)} />
        <T x={960} y={790} size={30} opacity={0.85}>
          ACOUSTIC SENSOR CHANNELS
        </T>
      </Svg>
      <Cap a={4} text="2022 · 3 OF 8 SENSORS RECORDED NOTHING" />
    </Navy>
  );
};

const PX = 520;
const PY = 250;
const PW = 880;
const PH = 460;
/** Several dives as humps of different lengths on a strain-vs-time plot. */
const TimeHumps: React.FC<{ x?: number; y?: number; w?: number; h?: number; p: number; color?: string; seed?: number; n?: number }> = ({ x = PX, y = PY, w = PW, h = PH, p, color = BLUE, seed = 0, n = 4 }) => {
  const widths = [0.16, 0.26, 0.2, 0.3, 0.22].map((q, i) => q * (1 + 0.3 * Math.sin(seed * 3 + i * 2)));
  const tot = widths.slice(0, n).reduce((s, q) => s + q + 0.03, 0);
  let cx = x + 10;
  return (
    <g>
      {widths.slice(0, n).map((q, i) => {
        const xa = cx;
        const xb = cx + (q / tot) * (w - 20);
        cx = xb + (0.03 / tot) * (w - 20);
        return <path key={i} d={humpD(xa, xb, y + h - 8, h * (0.62 + 0.1 * Math.sin(i * 2 + seed)), 0.2 + 0.15 * ((i + seed) % 3))} fill="none" stroke={color} strokeWidth={6} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(p, i / n, (i + 1) / n)} />;
      })}
    </g>
  );
};

/** 86–87: the company plotted strain against time; the standard way is against depth. */
const Axes: React.FC<{ stage: 0 | 1 }> = ({ stage }) => {
  const f = useCurrentFrame();
  const a = stage === 1 ? at(87, "S109:depth") : 9999;
  const flip = ramp(f, a - 4, a + 12);
  const sq = stage === 1 ? at(87, "S109:squeezing") : 9999;
  return (
    <Navy>
      <Svg>
        <PlotFrame x={PX} y={PY} w={PW} h={PH} xl={flip > 0.5 ? "DEPTH →" : "TIME →"} xlColor={flip > 0.5 ? GOLD : INK}>
          <g opacity={1 - flip}>
            <TimeHumps p={stage === 0 ? ramp(f, 6, 60) : 1} />
          </g>
          <g opacity={flip}>
            {[0, 1, 2, 3].map((i) => (
              <path key={i} d={depthLineD(PX, PY, PW, PH, 0.78, 0, i * 5 - 8)} fill="none" stroke={BLUE} strokeWidth={5} opacity={0.9} />
            ))}
          </g>
          <g opacity={ramp(f, sq - 6, sq + 6)}>
            {[0, 1, 2, 3, 4].map((i) => {
              const x = PX + 120 + i * 160;
              const len = 30 + i * 16;
              return (
                <g key={i}>
                  <line x1={x} x2={x} y1={PY + PH + 76} y2={PY + PH + 76 + len} stroke={BLUE} strokeWidth={7} strokeLinecap="round" />
                  <path d={`M ${x - 12} ${PY + PH + 76 + len - 4} L ${x} ${PY + PH + 92 + len} L ${x + 12} ${PY + PH + 76 + len - 4} Z`} fill={BLUE} />
                </g>
              );
            })}
          </g>
        </PlotFrame>
      </Svg>
      {stage === 0 ? <Cap a={4} text="STRAIN vs TIME" /> : <Cap a={4} text={flip > 0.5 ? "THE STANDARD WAY: STRAIN vs DEPTH" : "THE STANDARD WAY…"} />}
    </Navy>
  );
};

/** Dives on a strain-vs-depth plot: the early ones on one straight line; `bent` 0..1 draws later ones bowed near the surface. */
const DepthLines: React.FC<{ x: number; y: number; w: number; h: number; p?: number; bent?: number; n?: number }> = ({ x, y, w, h, p = 1, bent = 0, n = 5 }) => (
  <g>
    {Array.from({ length: n }, (_, i) => (
      <path key={i} d={depthLineD(x, y, w, h, 0.78, 0, (i - n / 2) * 3)} fill="none" stroke={BLUE} strokeWidth={5} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(p, i / (n + 2), (i + 3) / (n + 2))} />
    ))}
    {bent > 0.001
      ? [0, 1, 2].map((i) => <path key={i} d={depthLineD(x, y, w, h, 0.78, (h / 460) * (20 + i * 5), 0)} fill="none" stroke={GOLD} strokeWidth={6} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(bent, i / 5, (i + 3) / 5)} />)
      : null}
  </g>
);

/** 88: against time, two dives are hard to compare; against depth, a change jumps out. */
const Shot88: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(88, 0);
  const sw = ramp(f, b - 6, b + 6);
  const j = at(88, "S111:jumps");
  return (
    <Navy>
      <Svg opacity={1 - sw}>
        <PlotFrame x={200} y={300} w={660} h={380} xl="TIME →" title="DIVE A">
          <TimeHumps x={200} y={300} w={660} h={380} p={ramp(f, 4, 30)} n={1} seed={1} />
        </PlotFrame>
        <PlotFrame x={1060} y={300} w={660} h={380} xl="TIME →" title="DIVE B">
          <path d={humpD(1070, 1500, 672, 250, 0.55)} fill="none" stroke={GOLD} strokeWidth={6} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, 14, 40)} />
        </PlotFrame>
        <text x={960} y={520} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={110} fill={RED} opacity={ramp(f, 40, 50)}>
          ≠
        </text>
      </Svg>
      <Svg opacity={sw}>
        <PlotFrame x={PX} y={PY} w={PW} h={PH} xl="DEPTH →" xlColor={GOLD}>
          <DepthLines x={PX} y={PY} w={PW} h={PH} p={ramp(f, b, b + 30)} bent={ramp(f, b + 20, b + 44)} />
          <circle cx={PX + 150} cy={PY + PH - 120} r={84} fill="none" stroke={RED} strokeWidth={7} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, j, j + 14)} />
        </PlotFrame>
      </Svg>
      <Cap a={4} out={b - 6} text="vs TIME: HARD TO COMPARE" />
      <Cap a={b + 2} text="vs DEPTH: A CHANGE JUMPS OUT" />
    </Navy>
  );
};

/** 89: the support ship on a gray sea with the launch platform at its stern. */
const Shot89: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-120, 16, 110], target: [-18, 5, 0], fov: 32 }, { position: [-108, 15, 112], target: [-18, 5, 0], fov: 32 }, shotLen(89), f);
  return (
    <FadeIn n={8}>
      <Ocean mood="gray" camera={cam} frame={f}>
        <SupportShip frame={f} />
        <Platform position={[-44, 0, 0]} frame={f} amp={0.3} />
      </Ocean>
      <Cap a={4} text="MEANWHILE, THE OPERATION WAS ROUGH" />
    </FadeIn>
  );
};

/** 90 and 92: the front dome's bolts: 4 of 18 in 2021; all 18 afterwards. */
const Bolts: React.FC<{ stage: 0 | 1 }> = ({ stage }) => {
  const f = useCurrentFrame();
  const n = stage === 0 ? 90 : 92;
  const a = stage === 0 ? at(90, "S113:four") : at(92, "S116:eighteen");
  const cam = orbit([1.3, 0, 0], 5.6, 0.5, 0.42, 0.24, shotLen(n), f, 34);
  return (
    <FadeIn n={8}>
      <Studio camera={cam}>
        <Hull ringOff={0} domeOff={0} bolts={stage === 0 ? 4 : f < a ? 4 : 4 + count(f, a, a + 16, 14)} ghosts boltGlow={stage === 0 ? 0.5 + 0.5 * Math.sin(f / 6) : ramp(f, a, a + 16)} />
      </Studio>
      {stage === 0 ? <Cap a={at(90, "S113:2021")} text={f < a ? "2021 · TO SAVE TIME" : "2021 · 4 OF 18 BOLTS, TO SAVE TIME"} /> : <Cap a={4} text="AFTER THAT: ALL 18" />}
    </FadeIn>
  );
};

/** 91: the platform hit the deck, the bolts sheared, and the dome slid down the ramp. Nobody was hurt. No people drawn. */
const Shot91: React.FC = () => {
  const f = useCurrentFrame();
  const hit = at(91, "S114:hit");
  const sh = at(91, "S114:sheared");
  const sl = at(91, "S114:slid");
  const b = beatAt(91, 0);
  const bump = interpolate(f, [hit - 10, hit, hit + 8], [0, 1, 0.6], C);
  const slide = ramp(f, sl, sl + 40);
  const ang = 14;
  return (
    <Navy>
      <Svg>
        {/* water */}
        <rect x={0} y={760} width={1920} height={320} fill="#12305a" />
        <path d={Array.from({ length: 60 }, (_, i) => `${i ? "L" : "M"} ${i * 33} ${760 + (i % 2 ? -4 : 4)}`).join(" ")} fill="none" stroke="#bfe0f2" strokeWidth={5} />
        {/* ship stern: deck and ramp */}
        <path d="M 0 480 L 520 480 L 1120 630 L 1160 800 L 0 800 Z" fill="#23405f" stroke={OUT} strokeWidth={6} strokeLinejoin="round" />
        <line x1={0} x2={520} y1={480} y2={480} stroke="#6c7480" strokeWidth={12} />
        <line x1={520} x2={1120} y1={480} y2={630} stroke="#6c7480" strokeWidth={12} />
        <T x={250} y={450} size={28} opacity={0.85}>
          SHIP&apos;S DECK
        </T>
        <T x={820} y={700} size={28} opacity={0.85}>
          STERN RAMP
        </T>
        {/* the platform with the sub, bumping the deck edge */}
        <g transform={`translate(${-16 * bump} ${-10 * bump}) rotate(${ang} 520 480)`}>
          <rect x={560} y={440} width={520} height={26} fill="#59616c" stroke={OUT} strokeWidth={5} />
          <rect x={540} y={466} width={560} height={30} rx={15} fill="#b9c0c6" stroke={OUT} strokeWidth={5} />
          <HullSide x={800} y={372} s={0.74} domes={false} />
          <path d="M 694 313 A 59 59 0 0 0 694 431 Z" fill={colors.titanium} stroke={INK} strokeWidth={5} />
          {/* front dome: an outline that slides off down the ramp */}
          <g transform={`translate(${slide * 110} 0)`}>
            <path d="M 906 313 A 59 59 0 0 1 906 431 Z" fill="none" stroke={f > sh ? RED : INK} strokeWidth={6} strokeDasharray="10 7" />
          </g>
          {[0, 1, 2, 3].map((i) => {
            const br = ramp(f, sh + i * 3, sh + 6 + i * 3);
            return (
              <g key={i} transform={`translate(${906 + br * (10 + i * 6)} ${322 + i * 33 + br * 26}) rotate(${br * 70})`}>
                <rect x={-12} y={-5} width={24} height={10} fill={br > 0.5 ? RED : "#f2c230"} stroke={OUT} strokeWidth={2.5} />
              </g>
            );
          })}
        </g>
        <g opacity={interpolate(f, [hit - 2, hit + 3, hit + 20], [0, 1, 0], C)} stroke={GOLD} strokeWidth={6} strokeLinecap="round">
          {[-50, -20, 10].map((k) => (
            <line key={k} x1={520} y1={470} x2={520 + k * 0.8} y2={400 + Math.abs(k) * 0.4} />
          ))}
        </g>
      </Svg>
      <Cap a={hit} out={b - 3} text={f < sh ? "THE PLATFORM HIT THE DECK" : "THE BOLTS SHEARED · THE DOME SLID DOWN THE RAMP"} size={40} />
      <Cap a={b} text="NOBODY WAS HURT" color={OK} />
      <TagAt a={4} x={80} y={170} text="JUNE 2021 · DIAGRAM" size={30} color={INK} />
    </Navy>
  );
};

// =====================================================================
// Dive 80
// =====================================================================

const WIDE: DV = { ...FULL, x: 980, w: 1340, y0: 190, y1: 900 };
/** 93: thirteen dives to the Titanic in 2021 and 2022. */
const Shot93: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(93, "S117:thirteen");
  return (
    <Navy>
      <Svg>
        <DepthColumn v={WIDE} id="s93" titanicW={320}>
          {Array.from({ length: 13 }, (_, i) => (
            <path key={i} d={diveD(WIDE, 0.03 + i * 0.073, 0.03 + i * 0.073 + 0.064, 3840)} fill="none" stroke={i < 6 ? BLUE : GOLD} strokeWidth={4} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, 6 + i * 5, 26 + i * 5)} />
          ))}
        </DepthColumn>
        <T x={dX(WIDE, 0.25)} y={172} size={30} color={BLUE} opacity={ramp(f, a, a + 10)}>
          2021
        </T>
        <T x={dX(WIDE, 0.72)} y={172} size={30} color={GOLD} opacity={ramp(f, a, a + 10)}>
          2022
        </T>
      </Svg>
      <Cap a={4} text="13 DIVES TO THE TITANIC · 2021–2022" y={40} />
    </Navy>
  );
};

const D80: DV = { ...FULL, x: 620, w: 760, y0: 150, y1: 900 };
/** The track of dive 80 as points: down to the wreck, along, and back up. */
const d80pt = (t: number): [number, number] => {
  const seg: [number, number, number][] = [
    [0, 0.08, 0],
    [0.36, 0.34, 3840],
    [0.46, 0.5, 3840],
    [1, 0.84, 260],
  ];
  for (let i = 1; i < seg.length; i++) {
    if (t <= seg[i][0]) {
      const k = (t - seg[i - 1][0]) / (seg[i][0] - seg[i - 1][0]);
      return [dX(D80, seg[i - 1][1] + (seg[i][1] - seg[i - 1][1]) * k), dY(D80, seg[i - 1][2] + (seg[i][2] - seg[i - 1][2]) * k)];
    }
  }
  return [dX(D80, 0.84), dY(D80, 260)];
};
/** 94–95: July 15, 2022, dive 80: on the way back up, a loud bang. One plain ring; no sound effect. */
const Dive80: React.FC<{ stage: 0 | 1 }> = ({ stage }) => {
  const f = useCurrentFrame();
  const heard = stage === 1 ? at(95, "S118:heard") : 9999;
  const t = stage === 0 ? interpolate(f, [4, shotLen(94)], [0, 0.52], C) : interpolate(f, [0, heard], [0.52, 1], C);
  const pts = Array.from({ length: 80 }, (_, i) => d80pt((t * i) / 79));
  const [cx, cy] = d80pt(t);
  const ring = stage === 1 ? interpolate(f, [heard, heard + 30], [0, 1], C) : 0;
  return (
    <Navy>
      <Svg>
        <DepthColumn v={D80} id="d80">
          <ShipIcon x={dX(D80, 0.08)} y={dY(D80, 0) - 8} s={0.8} />
          <g transform={`translate(${dX(D80, 0.93)} ${dY(D80, 0) - 6})`} fill={INK} stroke={OUT} strokeWidth={2}>
            <path d="M -30 -8 L -24 6 L 24 6 L 34 -8 Z" />
          </g>
          <path d={pts.map((p, i) => `${i ? "L" : "M"} ${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(" ")} fill="none" stroke={GOLD} strokeWidth={5} strokeLinejoin="round" />
          <Capsule x={cx} y={cy} s={1.1} rot={t < 0.36 ? 55 : t < 0.46 ? 0 : -62} />
          {ring > 0 ? <circle cx={cx} cy={cy} r={30 + ring * 90} fill="none" stroke={INK} strokeWidth={6} opacity={stage === 1 && f > heard + 30 ? 0.6 : 1} /> : null}
        </DepthColumn>
        <g opacity={ramp(f, 6, 16) * (stage === 1 ? 1 : 0)}>
          <T x={dX(D80, 0.9)} y={dY(D80, 0) + 40} size={22} opacity={0.85}>
            SMALL BOAT
          </T>
        </g>
      </Svg>
      <TagAt a={stage === 0 ? 4 : 0} x={1080} y={150} text="JULY 15, 2022" />
      <TagAt a={stage === 0 ? at(94, "S118:eighty") : 0} x={1080} y={260} text="DIVE 80" color={INK} />
      {stage === 1 ? <TagAt a={heard} x={1080} y={400} text="ON THE WAY UP:" size={40} color={INK} /> : null}
      {stage === 1 ? <TagAt a={at(95, "S118:loud")} x={1080} y={490} text="A LOUD BANG" red size={60} /> : null}
      {stage === 1 ? <TagAt a={at(95, "S118:inside") - 4} x={1080} y={640} text="HEARD INSIDE, AND FROM A BOAT ON THE SURFACE" size={23} color={INK} /> : null}
    </Navy>
  );
};

/** 96: staff and guests were told the hull had shifted in its cradle. */
const Shot96: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(96, "S119:shifted");
  const sh = Math.sin(Math.max(0, f - a) / 5) * 8 * ramp(f, a, a + 10);
  return (
    <Navy>
      <Svg>
        <g transform={`translate(${sh} 0)`}>
          <HullSide x={960} y={470} s={2.0} />
        </g>
        {[-190, 190].map((k) => (
          <path key={k} d={`M ${960 + k - 90} 730 L ${960 + k - 70} 620 Q ${960 + k} 660 ${960 + k + 70} 620 L ${960 + k + 90} 730 Z`} fill="#59616c" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
        ))}
        <rect x={620} y={730} width={680} height={24} fill="#3a4050" stroke={INK} strokeWidth={5} />
        <g opacity={ramp(f, a, a + 8)} stroke={GOLD} strokeWidth={8} fill={GOLD} strokeLinecap="round">
          <line x1={880} x2={1040} y1={800} y2={800} />
          <path d="M 880 800 l 22 -14 l 0 28 Z M 1040 800 l -22 -14 l 0 28 Z" />
        </g>
        <T x={960} y={850} size={28} opacity={0.85 * ramp(f, a, a + 8)}>
          THE CRADLE
        </T>
      </Svg>
      <Cap a={4} text="THE EXPLANATION GIVEN: THE HULL SHIFTED IN ITS CRADLE" size={38} />
    </Navy>
  );
};

/** 97: the CEO looked at the data: "Let's dive again and see what happens." */
const Shot97: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(97, "S120:let's");
  return (
    <Navy>
      <div style={{ position: "absolute", left: 420, top: 330, width: 620, height: 400, translate: "-50% -50%", rotate: "-5deg", background: "#f4f5f7", border: `3px solid ${OUT}`, boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", opacity: ramp(f, 2, 12) * (1 - 0.45 * ramp(f, a - 14, a)) }}>
        <svg width={620} height={400}>
          <text x={30} y={46} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={24} fill="#1a1a1a" letterSpacing={3}>
            DIVE 80 · STRAIN vs TIME
          </text>
          <path d="M 40 70 L 40 360 L 590 360" fill="none" stroke="#1a1a1a" strokeWidth={4} />
          <path d={humpD(50, 580, 352, 230, 0.36)} fill="none" stroke="#1d3a8a" strokeWidth={5} />
          <path d="M 452 210 l 0 -40 l 8 0 l 0 46" fill="none" stroke={colors.redBright} strokeWidth={5} />
        </svg>
      </div>
      <QDoc title="After dive 80" sub="THE CEO, TO THE DIRECTOR OF ENGINEERING" quote="“Let’s dive again and see what happens.”" source={`QUOTED IN ${SRC}`} p={ramp(f, a - 14, a - 2)} hi={ramp(f, a, at(97, "S120:happens") + 10)} size={66} x={1060} y={560} w={1240} before={0} after={1} rot={0.8} />
      <Cap a={4} out={a - 16} text="THE CEO LOOKED AT THE DATA" />
    </Navy>
  );
};

/** 98: three more dives that summer; nothing alarmed. */
const Shot98: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(98, 0);
  return (
    <Navy>
      <Svg>
        <line x1={200} x2={1180} y1={420} y2={420} stroke="#bfe0f2" strokeWidth={5} />
        {[81, 82, 83].map((n, i) => {
          const x = 260 + i * 310;
          return (
            <g key={n}>
              <path d={`M ${x} 420 L ${x + 80} 700 L ${x + 170} 700 L ${x + 250} 420`} fill="none" stroke={GOLD} strokeWidth={6} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, 8 + i * 14, 30 + i * 14)} />
              <T x={x + 125} y={380} size={40} opacity={ramp(f, 8 + i * 14, 18 + i * 14)}>
                DIVE {n}
              </T>
            </g>
          );
        })}
        <TrafficLight x={1500} y={520} state={0} p={ramp(f, b - 10, b)} />
      </Svg>
      <Cap a={4} out={b - 4} text="3 MORE DIVES THAT SUMMER" />
      <Cap a={b} text="NO ALARM" color={OK} />
    </Navy>
  );
};

const RX = 900;
const RY = 260;
const RW = 800;
const RH = 460;
/** 99–101: years later, the investigators plotted the same data against depth. */
const Replot: React.FC<{ stage: 0 | 1 | 2 }> = ({ stage }) => {
  const f = useCurrentFrame();
  const a = stage === 0 ? at(99, "S123:depth") : 0;
  const lines = stage === 0 ? 0 : stage === 1 ? ramp(f, 4, 50) : 1;
  const bent = stage === 2 ? ramp(f, at(101, "S125:bent") - 8, at(101, "S125:bent") + 26) : 0;
  const circ = stage === 2 ? at(101, "S125:surface") : 9999;
  return (
    <Navy>
      <NtsbCover x={400} y={560} s={0.86} p={stage === 0 ? ramp(f, 2, 12) : 1} />
      <Svg>
        <PlotFrame x={RX} y={RY} w={RW} h={RH} xl={stage === 0 && f < a ? "" : "DEPTH →"} xlColor={GOLD} p={stage === 0 ? ramp(f, 12, 24) : 1} title="THE SAME STRAIN DATA">
          <DepthLines x={RX} y={RY} w={RW} h={RH} p={lines} bent={bent} />
          <circle cx={RX + 130} cy={RY + RH - 110} r={80} fill="none" stroke={RED} strokeWidth={7} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, circ, circ + 14)} />
          {stage >= 1 ? (
            <g opacity={ramp(f, 10, 20)}>
              <line x1={RX + 480} x2={RX + 540} y1={RY + 330} y2={RY + 330} stroke={BLUE} strokeWidth={6} />
              <T x={RX + 556} y={RY + 340} size={26} anchor="start">
                BEFORE DIVE 80
              </T>
            </g>
          ) : null}
          {stage === 2 ? (
            <g opacity={bent}>
              <line x1={RX + 480} x2={RX + 540} y1={RY + 380} y2={RY + 380} stroke={GOLD} strokeWidth={6} />
              <T x={RX + 556} y={RY + 390} size={26} anchor="start" color={GOLD}>
                DIVES 81–83
              </T>
            </g>
          ) : null}
        </PlotFrame>
        <T x={RX + RW / 2} y={RY + RH + 100} size={22} opacity={0.7}>
          SHAPES ONLY · AFTER THE NTSB&apos;S STRAIN-vs-DEPTH FIGURE
        </T>
      </Svg>
      {stage === 0 ? <Cap a={4} text="YEARS LATER: THE SAME DATA, vs DEPTH" y={40} /> : null}
      {stage === 1 ? <Cap a={4} text="DIVES BEFORE 80: A STRAIGHT LINE" y={40} /> : null}
      {stage === 2 ? <Cap a={4} text="DIVES AFTER 80: BENT" y={40} /> : null}
    </Navy>
  );
};

/** 102: the signature of layers starting to come apart. */
const Shot102: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(102, "S126:layers");
  return (
    <Navy>
      <Svg>
        <WallSection y={300} gaps={[{ joint: 1, open: 0.55 * ramp(f, a, a + 40), at: 0.24, sd: 0.13 }]} nums={1} />
      </Svg>
      <Cap a={4} text="THE SIGNATURE OF LAYERS COMING APART" />
    </Navy>
  );
};

/** 103: it was in the files the whole time, on the wrong graph. */
const Shot103: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(103, 0);
  const sw = ramp(f, b - 6, b + 6);
  const w = at(103, "S128:wrong");
  return (
    <Navy>
      <Svg opacity={1 - sw}>
        <g transform={`translate(0 ${-150 * ramp(f, 8, 26)})`}>
          <rect x={720} y={420} width={480} height={330} fill="#f4f5f7" stroke={OUT} strokeWidth={4} />
          <path d="M 760 450 L 760 710 L 1160 710" fill="none" stroke="#1a1a1a" strokeWidth={4} />
          <path d={humpD(770, 1150, 702, 190, 0.3)} fill="none" stroke="#1d3a8a" strokeWidth={5} />
        </g>
        <Folder x={960} y={640} label="2022" w={680} h={380} />
      </Svg>
      <Svg opacity={sw}>
        <PlotFrame x={180} y={300} w={680} h={380} xl="TIME →" title="OCEANGATE'S PLOT">
          <TimeHumps x={180} y={300} w={680} h={380} p={1} n={3} />
        </PlotFrame>
        <PlotFrame x={1080} y={300} w={680} h={380} xl="DEPTH →" xlColor={GOLD} title="THE NTSB'S PLOT">
          <DepthLines x={1080} y={300} w={680} h={380} bent={1} />
        </PlotFrame>
        <g opacity={ramp(f, w - 2, w + 6)}>
          <rect x={300} y={440} width={440} height={84} fill={colors.redBright} stroke={OUT} strokeWidth={5} transform="rotate(-6 520 482)" />
          <text x={520} y={500} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={46} fill="#fff" letterSpacing={3} transform="rotate(-6 520 482)">
            THE WRONG GRAPH
          </text>
        </g>
      </Svg>
      <Cap a={4} text="IN THE FILES THE WHOLE TIME" />
    </Navy>
  );
};

// =====================================================================
// A winter outside
// =====================================================================

/** 104: left outside, uncovered, in a parking lot in St. John's, for a Newfoundland winter. */
const Shot104: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(104);
  const b = beatAt(104, 0);
  const snow = ramp(f, b - 30, L - 4);
  const cam = camAt({ position: [-17, 5.5, 24], target: [1, 1.6, -2], fov: 34 }, { position: [-13, 4.8, 21], target: [1, 1.6, -2], fov: 34 }, L, f);
  return (
    <FadeIn n={10}>
      <ParkingLot camera={cam} snow={snow} />
      <AbsoluteFill style={{ opacity: ramp(f, b - 30, b - 6) }}>
        {Array.from({ length: 90 }, (_, i) => {
          const x = ((i * 211) % 1920) + Math.sin(f / 30 + i) * 20;
          const y = (((i * 137) % 1080) + f * (3.2 + (i % 5) * 0.7)) % 1080;
          return <div key={i} style={{ position: "absolute", left: x, top: y, width: 5 + (i % 3) * 2, height: 5 + (i % 3) * 2, borderRadius: 6, background: "#fff", opacity: 0.85 }} />;
        })}
      </AbsoluteFill>
      <Cap a={at(104, "S129:parking")} out={b - 4} text="AFTER 2022 · A PARKING LOT IN ST. JOHN'S" size={40} />
      <Cap a={b} text="A NEWFOUNDLAND WINTER" />
    </FadeIn>
  );
};

/** 105: if water gets into a layered wall and freezes, it expands. Nobody checked. */
const Shot105: React.FC = () => {
  const f = useCurrentFrame();
  const w = at(105, "S132:water");
  const fr = at(105, "S132:freezes");
  const ex = at(105, "S132:expands");
  const b = beatAt(105, 0);
  const ice = ramp(f, fr, fr + 16);
  const open = 0.35 + 0.5 * ramp(f, ex - 4, ex + 20);
  const gx = 960;
  const gy = 300 + 2 * 90 - 5 + open * 44 * 0.5;
  return (
    <Navy>
      <Svg>
        <WallSection y={300} gaps={[{ joint: 3, open, at: 0.5, sd: 0.14 }]} />
        <g opacity={ramp(f, w - 4, w + 8)}>
          <ellipse cx={gx} cy={gy} rx={120} ry={Math.max(6, open * 20)} fill={ice > 0.5 ? "#e6f6ff" : "#3aa0e0"} stroke={ice > 0.5 ? "#9ad4f5" : "#bfe0f2"} strokeWidth={3} />
          {ice > 0.5 ? <path d={`M ${gx - 80} ${gy} l 30 -6 l 24 8 l 36 -8 l 30 6 l 30 -5`} fill="none" stroke="#9ad4f5" strokeWidth={3} /> : null}
          <T x={gx} y={860} size={32} color={ice > 0.5 ? "#e6f6ff" : "#8fd3ff"}>
            {ice > 0.5 ? "ICE: TAKES MORE ROOM" : "WATER IN A GAP"}
          </T>
          <path d={`M ${gx} 826 L ${gx} ${gy + 30}`} stroke={INK} strokeWidth={4} opacity={0.7} />
        </g>
        <g opacity={ramp(f, b - 2, b + 6)}>
          <rect x={1390} y={770} width={420} height={110} rx={10} fill="#0c1020" stroke={INK} strokeWidth={4} />
          <CheckBox x={1450} y={825} />
          <T x={1500} y={840} size={38} anchor="start">
            CHECKED?
          </T>
        </g>
      </Svg>
      <Cap a={4} out={b - 4} text="IF WATER FREEZES IN A LAYERED WALL, IT EXPANDS" size={40} />
      <Cap a={b} text="NOBODY CHECKED" red />
      <TagAt a={4} x={80} y={160} text="“IF”: A PHYSICS DIAGRAM, NOT A FINDING" size={26} color={INK} />
    </Navy>
  );
};

/** 106: 2023: a new way to get to the dive site. */
const Shot106: React.FC = () => {
  const f = useCurrentFrame();
  const sea = (x: number, w: number) => <path d={Array.from({ length: 24 }, (_, i) => `${i ? "L" : "M"} ${x + (w * i) / 23} ${600 + (i % 2 ? -4 : 4)}`).join(" ")} fill="none" stroke="#bfe0f2" strokeWidth={5} />;
  return (
    <Navy>
      <Svg>
        <g opacity={ramp(f, 2, 12)}>
          {sea(140, 720)}
          <ShipIcon x={500} y={590} s={3} />
          <Capsule x={360} y={520} s={1.3} />
          <T x={500} y={700} size={36} color={BLUE}>
            2021–22 · ON THE SHIP&apos;S DECK
          </T>
        </g>
        <g opacity={ramp(f, 30, 42)}>
          {sea(1020, 780)}
          <ShipIcon x={1560} y={590} s={2.4} />
          <rect x={1080} y={584} width={160} height={14} fill="#b9c0c6" stroke={OUT} strokeWidth={3} />
          <Capsule x={1160} y={566} s={1.3} />
          <path d="M 1240 590 Q 1320 610 1392 580" fill="none" stroke={INK} strokeWidth={4} />
          <T x={1410} y={700} size={36} color={GOLD}>
            2023 · TOWED BEHIND
          </T>
        </g>
      </Svg>
      <Cap a={4} text="2023 · A NEW WAY TO GET THERE" />
    </Navy>
  );
};

/** 107: towed behind the ship on its launch platform, through a choppy sea. */
const Shot107: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-60, 14, 150], target: [-30, 4, 0], fov: 30 }, { position: [-72, 13, 140], target: [-34, 4, 0], fov: 30 }, shotLen(107), f);
  return (
    <FadeIn n={8}>
      <Ocean mood="chop" camera={cam} frame={f}>
        <SupportShip frame={f} />
        <Platform position={[-78, 0, 0]} frame={f} amp={0.55} />
        <TowLine a={[-30, 3.2, 0]} b={[-73, 1.2, 0]} />
      </Ocean>
      <Cap a={at(107, "S135:towed")} text="TOWED BEHIND THE SHIP" />
    </FadeIn>
  );
};

/** 108: about 2,900 miles of open ocean. Vibration, waves, impacts. */
const Shot108: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(108, 0);
  const v: MapView = { lon: -50.6, lat: 44.6, scale: 60 };
  const a = proj(v, ...ST_JOHNS);
  const z = proj(v, ...SITE);
  const trips = interpolate(f, [8, b - 6], [0, 4], C);
  const leg = trips % 1;
  const fwd = Math.floor(trips) % 2 === 0;
  const k = trips >= 4 ? 0 : fwd ? leg : 1 - leg;
  const px = a[0] + (z[0] - a[0]) * k;
  const py = a[1] + (z[1] - a[1]) * k;
  const icons = [
    ["VIBRATION", "S137:vibration"],
    ["WAVES", "S137:waves"],
    ["IMPACTS", "S137:impacts"],
  ];
  return (
    <Navy>
      <GeoMap view={v} world>
        {() => (
          <>
            <Town v={v} at={ST_JOHNS} text="ST. JOHN'S" dx={-200} dy={-24} size={28} />
            <line x1={a[0]} y1={a[1]} x2={z[0]} y2={z[1]} stroke={GOLD} strokeWidth={5} strokeDasharray="12 10" />
            <circle cx={z[0]} cy={z[1]} r={12} fill={RED} stroke={OUT} strokeWidth={3} />
            <text x={z[0] + 22} y={z[1] + 10} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={26} fill={INK} letterSpacing={2}>
              DIVE SITE
            </text>
            <ShipIcon x={px} y={py} s={0.5} />
          </>
        )}
      </GeoMap>
      <Svg>
        <rect x={1240} y={220} width={560} height={150} rx={10} fill="#05080d" stroke={INK} strokeWidth={5} />
        <text x={1520} y={326} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={96} fill={GOLD} letterSpacing={4}>
          {(Math.round((2900 * Math.min(1, trips / 4)) / 10) * 10).toLocaleString("en-US")} mi
        </text>
        <T x={1520} y={410} size={24} opacity={0.8}>
          TOWED, IN ALL (ABOUT)
        </T>
        {icons.map(([t, cue], i) => {
          const c = at(108, cue);
          const p = ramp(f, c - 2, c + 6);
          const x = 1330 + i * 190;
          return (
            <g key={t} opacity={p}>
              <circle cx={x} cy={560} r={70} fill="#0c1020" stroke={GOLD} strokeWidth={5} />
              {i === 0 ? <path d={`M ${x - 40} 560 l 12 -22 l 12 44 l 12 -44 l 12 44 l 12 -44 l 12 22`} fill="none" stroke={GOLD} strokeWidth={6} strokeLinejoin="round" /> : null}
              {i === 1 ? <path d={`M ${x - 44} 570 q 14 -34 30 0 t 30 0 t 30 0`} fill="none" stroke={GOLD} strokeWidth={7} strokeLinecap="round" /> : null}
              {i === 2 ? <path d={`M ${x} 524 L ${x + 10} 548 L ${x + 36} 544 L ${x + 18} 562 L ${x + 30} 590 L ${x} 574 L ${x - 30} 590 L ${x - 18} 562 L ${x - 36} 544 L ${x - 10} 548 Z`} fill="none" stroke={GOLD} strokeWidth={6} strokeLinejoin="round" /> : null}
              <T x={x} y={670} size={24} color={GOLD}>
                {t}
              </T>
            </g>
          );
        })}
      </Svg>
      <Cap a={4} out={b - 4} text="≈ 2,900 MILES OF OPEN OCEAN" />
      <Cap a={b} text="VIBRATION · WAVES · IMPACTS" />
    </Navy>
  );
};

/** 109: nobody had studied what that does to a carbon fiber hull. */
const Shot109: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(109, "S138:studied");
  return (
    <Navy>
      <Svg>
        <Folder x={960} y={520} label="STUDY" w={760} h={440} p={ramp(f, 2, 12)}>
          <text x={380} y={210} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34} fill="#3a2f18" letterSpacing={3}>
            TOWING LOADS ON A
          </text>
          <text x={380} y={258} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34} fill="#3a2f18" letterSpacing={3}>
            CARBON FIBER HULL
          </text>
          <text x={380} y={356} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={64} fill={colors.redBright} letterSpacing={6} opacity={ramp(f, a, a + 8)}>
            (EMPTY)
          </text>
        </Folder>
      </Svg>
      <Cap a={4} text="EFFECT ON A CARBON FIBER HULL: NOT STUDIED" size={40} />
    </Navy>
  );
};

const SH: DV = { m0: -4, m1: 16, x: 760, w: 1100, y0: 200, y1: 880 };
/** 110: by June, four dives in 2023, none deeper than about 30 ft. */
const Shot110: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(110, "S139:four");
  const d = at(110, "S139:thirty");
  return (
    <Navy>
      <Svg>
        <DepthColumn v={SH} id="s110" unit="ft" step={10}>
          {[7.5, 9, 6, 8.5].map((m, i) => (
            <g key={i}>
              <path d={diveD(SH, 0.08 + i * 0.22, 0.08 + i * 0.22 + 0.18, m, 0.4)} fill="none" stroke={GOLD} strokeWidth={6} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, a + i * 6, a + 14 + i * 6)} />
              <T x={dX(SH, 0.17 + i * 0.22)} y={dY(SH, 0) - 30} size={30} opacity={ramp(f, a + i * 6, a + 8 + i * 6)}>
                {84 + i}
              </T>
            </g>
          ))}
          <DMark v={SH} m={9.144} label="~30 FT" color={RED} p={ramp(f, d - 4, d + 6)} size={44} />
        </DepthColumn>
      </Svg>
      <Cap a={4} text="2023 · 4 DIVES · NONE DEEPER THAN ~30 FT" y={40} />
    </Navy>
  );
};

const MONTHS = ["JUL", "AUG", "SEP", "OCT", "NOV", "DEC", "JAN", "FEB", "MAR", "APR", "MAY", "JUN"];
const PV: DV = { ...FULL, x: 1560, w: 300, y0: 330, y1: 880 };
/** 111: the fifth would be the first deep dive in eleven months. */
const Shot111: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(111, "S140:eleven");
  return (
    <Navy>
      <Svg>
        {MONTHS.map((m, i) => {
          const x = 130 + i * 98;
          const p = ramp(f, 4 + i * 3, 10 + i * 3);
          const end = i === 0 || i === 11;
          return (
            <g key={i} opacity={p}>
              <rect x={x - 43} y={470} width={86} height={110} rx={6} fill={end ? colors.parchment : "#1a2648"} stroke={end ? GOLD : INK} strokeWidth={4} />
              <text x={x} y={520} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={26} fill={end ? colors.ink : INK}>
                {m}
              </text>
              <text x={x} y={560} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={20} fill={end ? "#5a4a30" : "#8a94ab"}>
                {i < 6 ? "2022" : "2023"}
              </text>
            </g>
          );
        })}
        <g opacity={ramp(f, a - 4, a + 6)} stroke={RED} strokeWidth={6} fill="none">
          <path d="M 130 620 L 130 650 L 1208 650 L 1208 620" />
        </g>
        <T x={669} y={710} size={44} color={RED} opacity={ramp(f, a, a + 8)}>
          11 MONTHS
        </T>
        <T x={88} y={440} size={24} opacity={0.85} anchor="start">
          LAST DEEP DIVE
        </T>
        <DepthColumn v={PV} id="s111" scale={0}>
          <path d={`M ${dX(PV, 0.3)} ${dY(PV, 0)} L ${dX(PV, 0.6)} ${dY(PV, 3840)}`} fill="none" stroke={GOLD} strokeWidth={6} strokeDasharray="14 10" opacity={ramp(f, at(111, "S140:fifth"), at(111, "S140:fifth") + 12)} />
        </DepthColumn>
        <T x={1560} y={300} size={28} color={GOLD}>
          DIVE 88 · THE PLAN
        </T>
      </Svg>
      <Cap a={4} text="THE FIRST DEEP DIVE IN 11 MONTHS" />
    </Navy>
  );
};

export const CHD: Record<number, React.FC> = {
  79: Shot79,
  80: Shot80,
  81: () => <Counter stage={0} />,
  82: () => <Counter stage={1} />,
  83: Shot83,
  84: Shot84,
  85: () => (
    <Navy>
      <Big text="A SUBTLER PROBLEM" sub="THE STRAIN GAUGES" />
    </Navy>
  ),
  86: () => <Axes stage={0} />,
  87: () => <Axes stage={1} />,
  88: Shot88,
  89: Shot89,
  90: () => <Bolts stage={0} />,
  91: Shot91,
  92: () => <Bolts stage={1} />,
  93: Shot93,
  94: () => <Dive80 stage={0} />,
  95: () => <Dive80 stage={1} />,
  96: Shot96,
  97: Shot97,
  98: Shot98,
  99: () => <Replot stage={0} />,
  100: () => <Replot stage={1} />,
  101: () => <Replot stage={2} />,
  102: Shot102,
  103: Shot103,
  104: Shot104,
  105: Shot105,
  106: Shot106,
  107: Shot107,
  108: Shot108,
  109: Shot109,
  110: Shot110,
  111: Shot111,
};
