import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Stamp } from "../../aiteam/ui";
import { Scene3D } from "../../gimli/three/World";
import { Caption, Navy, ObcBox, Person, PriceTag, SriBox } from "../parts";
import { colors, fonts } from "../theme";
import { Ariane5, camAt } from "../three/Kourou";
import { ChapterOpen } from "./kit";
import { at, beatAt, ramp, shotLen, TopTag } from "./common";

const OUT = "#0c0f18";

/** Arrow from (x1,y1) to (x2,y2) that draws on with p. */
const Arrow: React.FC<{ x1: number; y1: number; x2: number; y2: number; p: number; color?: string; dash?: boolean }> = ({ x1, y1, x2, y2, p, color = "#cfd6e4", dash }) => {
  const x = x1 + (x2 - x1) * p;
  const y = y1 + (y2 - y1) * p;
  const a = Math.atan2(y2 - y1, x2 - x1);
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, pointerEvents: "none" }}>
      {p > 0 ? (
        <>
          <line x1={x1} y1={y1} x2={x} y2={y} stroke={color} strokeWidth={8} strokeLinecap="round" strokeDasharray={dash ? "18 14" : undefined} />
          {p > 0.9 ? <path d={`M ${x2} ${y2} l ${-30 * Math.cos(a - 0.45)} ${-30 * Math.sin(a - 0.45)} M ${x2} ${y2} l ${-30 * Math.cos(a + 0.45)} ${-30 * Math.sin(a + 0.45)}`} stroke={color} strokeWidth={8} strokeLinecap="round" /> : null}
        </>
      ) : null}
    </svg>
  );
};

/** 20: chapter card. */
const Shot20: React.FC = () => <ChapterOpen title="THE BOX THAT KNOWS" sub="WHERE IT IS" until={9999} />;

/** 21: x-ray into the equipment bay; the SRI glows. */
const Shot21: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [22, 30, 30], target: [0, 32, 0], fov: 40 }, { position: [14, 32, 19], target: [0, 32, 0], fov: 40 }, shotLen(21), f);
  const glow = ramp(f, at(21, "S26:box") - 10, at(21, "S26:box") + 6) * (0.75 + 0.25 * Math.sin(f / 5));
  return (
    <AbsoluteFill>
      <Scene3D studio camera={cam} sky="radial-gradient(ellipse at 50% 40%, #1a2850 0%, #070b18 75%)" fog="#070b18" fogRange={[60, 200]}>
        <Ariane5 bayGlow={glow} />
      </Scene3D>
      <SriBox x={1520} y={560} s={0.9} p={ramp(f, at(21, "S26:inertial") - 8, at(21, "S26:inertial") + 4)} />
      <TopTag from={at(21, "S26:inertial") - 4} size={44}>
        INERTIAL REFERENCE SYSTEM (SRI)
      </TopTag>
    </AbsoluteFill>
  );
};

/** 22: what's inside: gyros + accelerometers + computer → position, speed, attitude. */
const Shot22: React.FC = () => {
  const f = useCurrentFrame();
  const g = at(22, "S27:gyroscopes");
  const ac = at(22, "S27:accelerometers");
  const cp = at(22, "S27:computer");
  const outs: [string, string][] = [
    ["POSITION", "S27:position"],
    ["SPEED", "S27:speed"],
    ["ATTITUDE", "S27:attitude"],
  ];
  const spin = f / 4;
  return (
    <Navy>
      <TopTag from={4} size={42}>
        GYROS + ACCELEROMETERS + COMPUTER
      </TopTag>
      <div style={{ position: "absolute", left: 330, top: 380, translate: "-50% -50%", opacity: ramp(f, g - 6, g + 4) }}>
        <svg width={200} height={200} viewBox="-100 -100 200 200">
          <circle r={80} fill="none" stroke="#cfd6e4" strokeWidth={8} />
          <ellipse rx={80} ry={24} fill="none" stroke={colors.gold} strokeWidth={7} transform={`rotate(${spin * 20})`} />
          <ellipse rx={24} ry={80} fill="none" stroke={colors.a4} strokeWidth={7} transform={`rotate(${spin * 12})`} />
          <circle r={14} fill="#cfd6e4" />
        </svg>
        <Caption x={100} y={250} from={g} size={30}>
          GYROS
        </Caption>
      </div>
      <div style={{ position: "absolute", left: 330, top: 720, translate: "-50% -50%", opacity: ramp(f, ac - 6, ac + 4) }}>
        <svg width={220} height={160} viewBox="0 0 220 160">
          <rect x={10} y={20} width={200} height={120} fill="#2b3344" stroke={OUT} strokeWidth={6} />
          <line x1={30} y1={80} x2={190} y2={80} stroke="#5d646e" strokeWidth={6} />
          <rect x={70 + Math.sin(f / 6) * 40} y={55} width={60} height={50} fill={colors.gold} stroke={OUT} strokeWidth={5} />
        </svg>
        <Caption x={110} y={200} from={ac} size={30}>
          ACCELEROMETERS
        </Caption>
      </div>
      <Arrow x1={470} y1={400} x2={760} y2={520} p={ramp(f, cp - 6, cp + 8)} />
      <Arrow x1={490} y1={700} x2={760} y2={580} p={ramp(f, cp - 6, cp + 8)} />
      <SriBox x={960} y={550} label="CPU" p={ramp(f, cp - 6, cp + 4)} />
      {outs.map(([t, cue], i) => {
        const a = at(22, cue);
        return (
          <React.Fragment key={t}>
            <Arrow x1={1170} y1={550} x2={1400} y2={380 + i * 170} p={ramp(f, a - 8, a + 2)} color={colors.gold} />
            <Caption x={1600} y={380 + i * 170} from={a - 2} size={40} color={colors.gold}>
              {t}
            </Caption>
          </React.Fragment>
        );
      })}
    </Navy>
  );
};

/** Simple side-view rocket with a swiveling nozzle, flying along a dotted course line. */
const SteerRocket: React.FC<{ f: number; p: number }> = ({ f, p }) => {
  const sw = Math.sin(f / 9) * 14 * p;
  const drift = Math.sin(f / 9 - 0.9) * 12 * p;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
      <line x1={960} y1={1000} x2={960} y2={60} stroke="rgba(255,255,255,0.45)" strokeWidth={5} strokeDasharray="14 14" />
      <g transform={`translate(${960 + drift} 560) rotate(${-sw * 0.25})`}>
        <g transform={`rotate(${sw} 0 150)`}>
          <path d="M -18 150 L -26 190 L 26 190 L 18 150 Z" fill={colors.nozzle} stroke={OUT} strokeWidth={5} />
          <path d="M -20 192 L 0 300 L 20 192 Z" fill={colors.flame} />
        </g>
        <rect x={-34} y={-150} width={68} height={300} fill={colors.rocket} stroke={OUT} strokeWidth={6} />
        <path d="M -34 -150 Q 0 -240 34 -150 Z" fill={colors.rocket} stroke={OUT} strokeWidth={6} />
        <rect x={-34} y={20} width={68} height={12} fill={colors.esaBlue} />
      </g>
    </svg>
  );
};

/** 23: SRI → flight computer; then the nozzles swivel to stay on course. */
const Shot23: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(23, 0);
  const out = ramp(f, b - 8, b + 4);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: 1 - out }}>
        <SriBox x={520} y={520} p={ramp(f, 0, 10)} />
        <Arrow x1={720} y1={520} x2={1200} y2={520} p={ramp(f, 10, 30)} color={colors.gold} />
        {[0, 1, 2].map((i) => {
          const t = ((f * 0.025 + i / 3) % 1) * ramp(f, 30, 34);
          return <div key={i} style={{ position: "absolute", left: 740 + 440 * t, top: 490, width: 70, height: 36, background: colors.gold, border: `4px solid ${OUT}`, fontFamily: fonts.mono, fontSize: 20, textAlign: "center", opacity: t > 0 ? 1 : 0 }}>0110</div>;
        })}
        <ObcBox x={1400} y={520} p={ramp(f, 8, 18)} />
        <TopTag from={4} size={44}>
          SRI → FLIGHT COMPUTER
        </TopTag>
      </AbsoluteFill>
      {f >= b - 8 ? (
        <AbsoluteFill style={{ opacity: out }}>
          <SteerRocket f={f} p={ramp(f, b, b + 20)} />
          <TopTag from={b} size={44}>
            FLIGHT COMPUTER → NOZZLES
          </TopTag>
        </AbsoluteFill>
      ) : null}
    </Navy>
  );
};

/** 24–26: two identical boxes, active and hot backup, same hardware, same software. */
const TwoBoxes: React.FC<{ second: number; tags?: number; leds?: boolean; same?: [number, number]; sw?: number }> = ({ second, tags = 0, leds = false, same, sw = 0 }) => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <SriBox x={interpolate(second, [0, 1], [960, 620])} y={540} led={leds ? "green" : "green"} tag={tags > 0.5 ? "ACTIVE" : undefined} label="SRI 2" />
      {second > 0 ? <SriBox x={interpolate(second, [0, 1], [1700, 1300])} y={540} p={second} led={leds ? "amber" : "green"} tag={tags > 0.5 ? "HOT BACKUP" : undefined} label="SRI 1" /> : null}
      {sw > 0 ? (
        <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
          <path d={`M 800 380 Q 960 ${280 - 30 * Math.sin(f / 8)} 1120 380`} fill="none" stroke={colors.amber} strokeWidth={8} strokeDasharray="16 12" opacity={sw} />
          <path d="M 1120 380 l -30 -4 l 14 -26 Z" fill={colors.amber} opacity={sw} />
        </svg>
      ) : null}
      {same ? (
        <>
          <Caption x={960} y={830} from={same[0]} size={46} color={colors.gold}>
            SAME HARDWARE
          </Caption>
          {f >= same[1] - 4 ? (
            <Caption x={960} y={920} from={same[1]} size={46} color={colors.gold}>
              SAME SOFTWARE
            </Caption>
          ) : null}
        </>
      ) : null}
    </Navy>
  );
};

const Shot24: React.FC = () => {
  const f = useCurrentFrame();
  const two = at(24, "S30:two");
  return (
    <>
      <TwoBoxes second={ramp(f, two - 8, two + 8)} />
      <div style={{ position: "absolute", left: 960, top: 160, translate: "-50% -50%", fontFamily: fonts.mono, fontWeight: 600, fontSize: 110, color: colors.gold, opacity: ramp(f, two, two + 8) }}>×2</div>
    </>
  );
};
const Shot25: React.FC = () => {
  const f = useCurrentFrame();
  return <TwoBoxes second={1} tags={ramp(f, 4, 6)} leds sw={ramp(f, at(25, "S31:ready") - 6, at(25, "S31:ready") + 6)} />;
};
const Shot26: React.FC = () => <TwoBoxes second={1} leds same={[2, beatAt(26, 0)]} />;

/** A 3.5-inch disk card. */
const Disk: React.FC<{ x: number; y: number; p: number; label: string; s?: number }> = ({ x, y, p, label, s = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p, scale: String(s * (0.85 + 0.15 * p)), rotate: "-4deg" }}>
    <svg width={420} height={440} viewBox="0 0 420 440">
      <path d="M 20 20 L 360 20 L 400 60 L 400 420 L 20 420 Z" fill="#2c3240" stroke={OUT} strokeWidth={8} strokeLinejoin="round" />
      <rect x={110} y={20} width={200} height={110} fill="#b9bfc8" stroke={OUT} strokeWidth={6} />
      <rect x={240} y={36} width={46} height={80} fill="#2c3240" />
      <rect x={60} y={200} width={300} height={200} fill="#f3eedf" stroke={OUT} strokeWidth={6} />
    </svg>
    <div style={{ position: "absolute", left: 60, top: 220, width: 300, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: colors.ink, lineHeight: 1.3, whiteSpace: "pre-line" }}>{label}</div>
  </div>
);

/** 27: the software came from Ariane 4, with a stack of flight stickers. */
const Shot27: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(27, 0);
  const n = Math.floor(ramp(f, b + 6, b + 90, 0, 1) * 24);
  return (
    <Navy>
      <Disk x={620} y={500} p={ramp(f, 0, 12)} label={"SRI\nSOFTWARE\nARIANE 4"} />
      <TopTag from={4} size={44}>
        SOFTWARE: FROM ARIANE 4
      </TopTag>
      {Array.from({ length: n }, (_, i) => (
        <div key={i} style={{ position: "absolute", left: 1060 + (i % 6) * 120, top: 300 + Math.floor(i / 6) * 120, width: 96, height: 96, borderRadius: 48, background: colors.ok, border: `5px solid ${OUT}`, display: "flex", alignItems: "center", justifyContent: "center", rotate: `${(i * 37) % 30 - 15}deg` }}>
          <svg width={54} height={54} viewBox="0 0 100 100">
            <path d="M18 54 L40 76 L84 24" fill="none" stroke="#fff" strokeWidth={16} strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </div>
      ))}
      {f >= b ? (
        <Caption x={1360} y={850} from={b + 4} size={40} color={colors.ok}>
          FLOWN FOR YEARS · NO PROBLEMS
        </Caption>
      ) : null}
    </Navy>
  );
};

/** 28: a happy project manager beside a Gantt chart. */
const Shot28: React.FC = () => {
  const f = useCurrentFrame();
  const bars: [number, number][] = [
    [0, 0.3],
    [0.2, 0.55],
    [0.45, 0.75],
    [0.7, 1],
  ];
  return (
    <Navy>
      <Person x={480} y={820} s={2.2} color="#3f8a6a" />
      <svg width={180} height={80} style={{ position: "absolute", left: 390, top: 520 }}>
        <path d="M 40 20 Q 90 70 140 20" fill="none" stroke={OUT} strokeWidth={8} strokeLinecap="round" />
      </svg>
      <div style={{ position: "absolute", left: 820, top: 300, width: 900, height: 460, background: "rgba(8,12,24,0.85)", border: "2px solid rgba(255,255,255,0.25)" }}>
        {bars.map(([a, b], i) => (
          <div key={i} style={{ position: "absolute", left: 40 + a * 820, top: 50 + i * 100, height: 60, width: (b - a) * 820 * ramp(f, 4 + i * 6, 18 + i * 6), background: colors.ok, border: `4px solid ${OUT}` }} />
        ))}
        <div style={{ position: "absolute", left: 40 + ramp(f, 10, 70) * 820, top: 20, width: 4, height: 420, background: colors.gold }} />
      </div>
    </Navy>
  );
};

/** 29: IT WORKS. IT'S PROVEN. DON'T TOUCH IT. */
const Stamps: React.FC<{ a: number; b: number; c: number; fade?: number }> = ({ a, b, c, fade = 0 }) => (
  <AbsoluteFill style={{ opacity: 1 - fade }}>
    <Stamp text="IT WORKS." at={a} x={700} y={300} size={110} rot={-6} color={colors.ok} />
    <Stamp text="IT'S PROVEN." at={b} x={1200} y={500} size={110} rot={4} color={colors.ok} />
    <Stamp text="DON'T TOUCH IT." at={c} x={900} y={720} size={110} rot={-3} color={colors.gold} />
  </AbsoluteFill>
);
const Shot29: React.FC = () => (
  <Navy>
    <Stamps a={2} b={beatAt(29, 0)} c={beatAt(29, 1)} />
  </Navy>
);

/** 30: keep that thought; a price tag starts ticking up. */
const Shot30: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(30, 0);
  const len = shotLen(29);
  const n = Math.min(6, 1 + Math.floor(Math.max(0, f - b) / 10));
  return (
    <Navy>
      <Stamps a={-len} b={-len} c={-len} fade={ramp(f, 0, 14)} />
      <div style={{ position: "absolute", left: 760, top: 470, translate: "-50% -50%", rotate: "-3deg", width: 520, height: 420, background: "#f6d84a", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", display: "flex", alignItems: "center", justifyContent: "center", opacity: ramp(f, 6, 16), scale: String(0.9 + 0.1 * ramp(f, 6, 16)) }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 76, color: colors.ink, textAlign: "center", lineHeight: 1.1 }}>
          KEEP THAT
          <br />
          THOUGHT
        </div>
      </div>
      {f >= b ? <PriceTag x={1380} y={560} text={"$".repeat(n)} p={ramp(f, b, b + 8)} size={60} color={colors.alert} /> : null}
    </Navy>
  );
};

export const CH2: Record<number, React.FC> = {
  20: Shot20,
  21: Shot21,
  22: Shot22,
  23: Shot23,
  24: Shot24,
  25: Shot25,
  26: Shot26,
  27: Shot27,
  28: Shot28,
  29: Shot29,
  30: Shot30,
};

