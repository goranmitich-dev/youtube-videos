import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Stamp } from "../../aiteam/ui";
import { Scene3D } from "../../gimli/three/World";
import { ParchmentCard, useEnter } from "../../grid/ui";
import { SatIcon } from "../../orbit/icons";
import { Bubble, Caption, Doc, Mark, Navy, NumberBox, Person, PriceTag, RocketGlyph, Term } from "../parts";
import { colors, fonts } from "../theme";
import { Ariane4, Ariane5, blastPuffs, camAt, flight, FlyingA5, Fragments, KourouScene, Puffs, trailPuffs, V3 } from "../three/Kourou";
import { ChapterOpen } from "./kit";
import { at, beatAt, PlaceTag, ramp, shotLen, TopTag, Typewriter } from "./common";

const ON_PAD: V3 = [0, 7.5, 0];

/** Rocket standing on the pad. */
const PadRocket: React.FC<{ four?: boolean }> = ({ four }) => <group position={ON_PAD}>{four ? <Ariane4 /> : <Ariane5 />}</group>;

/** 1: dawn over Kourou; push toward the pad. */
const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(1, 0);
  const cam =
    f < b
      ? camAt({ position: [1700, 300, 1100], target: [200, 0, 0], fov: 40 }, { position: [1500, 260, 980], target: [150, 10, 0], fov: 40 }, b, f)
      : camAt({ position: [520, 120, 420], target: [0, 28, 0], fov: 40 }, { position: [300, 70, 260], target: [0, 30, 0], fov: 40 }, shotLen(1) - b, f - b);
  return (
    <AbsoluteFill style={{ opacity: ramp(f, 0, 20) }}>
      <KourouScene mood="dawn" camera={cam}>
        <PadRocket />
      </KourouScene>
      <div style={{ position: "absolute", top: 80, left: 80, background: "rgba(0,0,0,0.72)", border: "1px solid rgba(255,255,255,0.25)", padding: "10px 22px" }}>
        <Typewriter text="JUNE 4, 1996" from={8} perChar={2} style={{ fontSize: 40, letterSpacing: 4, color: colors.white }} />
      </div>
      {f >= b ? (
        <div style={{ position: "absolute", top: 80, left: 0, width: 1920, whiteSpace: "nowrap" }}>
          <PlaceTag text="KOUROU, FRENCH GUIANA" from={b + 4} />
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/** 2: main engine, boosters, liftoff from a low angle. */
const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  const ign = Math.max(4, at(2, "S3:lights"));
  const lift = at(2, "S3:lifts");
  const t = Math.max(0, (f - lift) / 30);
  const { p } = flight(t);
  const ty = Math.max(30, p[1] + 30);
  const cam = { position: [80, 5, 115] as V3, target: [0, ty, 0] as V3, fov: 44 + Math.min(10, t * 2) };
  const puffs = f >= lift - 6 ? trailPuffs(Math.max(0.01, (f - lift + 6) / 30)) : [];
  return (
    <AbsoluteFill>
      <KourouScene mood="dawn" camera={cam}>
        <FlyingA5 t={t} main={ramp(f, ign, ign + 10)} boosters={ramp(f, lift - 6, lift)} />
        <Puffs puffs={puffs} />
      </KourouScene>
      <TopTag from={10} size={42}>
        ARIANE 5 · FLIGHT 501 · FIRST FLIGHT
      </TopTag>
    </AbsoluteFill>
  );
};

/** 3: wide from the coast: climb, turn sideways, break-up. */
const Shot3: React.FC = () => {
  const f = useCurrentFrame();
  const turn = at(3, "S4:turns");
  const brk = at(3, "S4:breaks");
  const blow = at(3, "S4:blows");
  const tf = 36.7 - (turn - Math.min(f, turn)) / 30 + Math.max(0, f - turn) / 60;
  const { p } = flight(tf);
  const center: V3 = [p[0], p[1] + 30, p[2]];
  const k = Math.max(0, (f - brk) / 30);
  const kb = Math.max(0, (f - blow) / 30);
  const cam = { position: [1700, 40, 1700] as V3, target: [p[0], p[1] * 0.92, 0] as V3, fov: 15, far: 14000 };
  const extra = ramp(f, turn, turn + 18, 0, 1.3);
  return (
    <AbsoluteFill>
      <KourouScene mood="morning" camera={cam} fogRange={[3500, 13000]}>
        {f < blow + 8 ? <FlyingA5 t={tf} extraPitch={extra} main={1 - ramp(f, brk, brk + 10, 0, 0.6)} boosters={1} breakup={ramp(f, brk, blow + 8, 0, 0.8)} /> : null}
        <Puffs puffs={[...trailPuffs(tf), ...(f >= brk ? blastPuffs(center, k * 0.5 + kb, 2.6) : [])]} />
        {f >= blow ? <Fragments center={center} k={kb} scale={1.5} /> : null}
        {f >= blow && kb < 1.2 ? <Puffs puffs={blastPuffs(center, kb * 0.8, 1.2).slice(0, 30)} color={colors.flame} dark="#e0702a" /> : null}
      </KourouScene>
      <div style={{ position: "absolute", top: 80, left: 80 }}>
        <Caption x={170} y={40} from={turn - 4} size={54} color={f >= turn ? colors.alert : colors.white}>
          T+37 S
        </Caption>
      </div>
    </AbsoluteFill>
  );
};

/** 4: nobody hurt; then the cost stack. */
const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(4, 0);
  const move = ramp(f, b - 6, b + 10);
  const pr = useEnter(at(4, "S6:three"));
  const sats = [0, 1, 2, 3].map((i) => ramp(f, b + 10 + i * 6, b + 18 + i * 6));
  return (
    <Navy>
      <div style={{ position: "absolute", left: interpolate(move, [0, 1], [960, 330]), top: interpolate(move, [0, 1], [470, 300]), scale: String(1 - 0.35 * move) }}>
        <Person x={-60} y={90} s={1.1} color="#5a6a88" />
        <Person x={60} y={100} s={1.0} color="#6b5a88" />
        <Mark x={150} y={-90} kind="check" p={ramp(f, 8, 22)} size={150} />
        <Caption x={0} y={200} from={10} size={52} color={colors.ok}>
          NOBODY HURT
        </Caption>
      </div>
      {f >= b - 4 ? (
        <>
          <RocketGlyph kind={5} x={830} y={760} h={480} p={ramp(f, b, b + 10)} />
          {sats.map((p, i) => (
            <div key={i} style={{ position: "absolute", left: 1060 + (i % 2) * 150, top: 300 + Math.floor(i / 2) * 150, opacity: p, scale: String(0.6 + 0.4 * p) }}>
              <SatIcon size={130} accent={colors.gold} />
            </div>
          ))}
          <PriceTag x={1500} y={430} text="~$370 MILLION" p={pr} size={56} />
          <Caption x={1180} y={860} from={b + 20} size={30} color="#cfd6e4">
            ROCKET + 4 SATELLITES · OFTEN-QUOTED ESTIMATE
          </Caption>
        </>
      ) : null}
    </Navy>
  );
};

/** 5: one number box overflowing. */
const Shot5: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.floor(ramp(f, 14, 60, 0, 1) * 9);
  const value = "999999999".slice(0, Math.max(1, n));
  const ov = ramp(f, 40, 60);
  return (
    <Navy>
      <TopTag from={4} size={50}>
        ONE NUMBER THAT DIDN'T FIT
      </TopTag>
      <NumberBox x={860} y={520} w={300} h={170} label="" value={value} overflow={ov} p={ramp(f, 0, 10)} size={80} />
    </Navy>
  );
};

/** 6: a terminal log ending in a red line. */
const Shot6: React.FC = () => {
  const lines = [
    { text: "> flight sequence: running", at: 2 },
    { text: "> attitude ........ OK", at: 12 },
    { text: "> velocity ........ OK", at: 22 },
    { text: "> navigation ...... OK", at: 32 },
    { text: "> convert value ...", at: 44 },
    { text: "!! OPERAND ERROR", at: 58, color: colors.termRed },
  ];
  return (
    <Navy>
      <Term lines={lines} y={470} w={1200} size={50} perChar={0.6} title="inertial reference · log" />
    </Navy>
  );
};

/** 7: the post-mortem form; stamped OPEN. */
const Shot7: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(7, 0);
  return (
    <Navy>
      <Doc
        y={450}
        w={1300}
        p={ramp(f, 0, 14)}
        size={40}
        title="PROJECT POST-MORTEM"
        sub="CASE FILE 501"
        rows={[
          { text: "PROJECT:  ARIANE 5 · FLIGHT 501", at: 10 },
          { text: "DATE:     JUNE 4, 1996 · KOUROU", at: 22 },
          { text: "RESULT:   BROKE UP AT T+37 S", at: 34 },
          { text: "LOSS:     ROCKET + 4 SATELLITES", at: 46 },
          { text: "CAUSE:    ? ________________", mark: "blank", at: 58 },
          { text: "LESSONS:  ? ________________", mark: "blank", at: 66 },
        ]}
      />
      <Stamp text="OPEN" at={b + 4} x={1330} y={600} size={110} rot={-10} color={colors.redBright} />
    </Navy>
  );
};

/** 8: title over the rocket on the pad at dawn (music only). */
const Shot8: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [240, 40, 300], target: [0, 32, 0], fov: 36 }, { position: [225, 44, 285], target: [0, 34, 0], fov: 36 }, 72, f);
  return (
    <AbsoluteFill>
      <KourouScene mood="sunrise" camera={cam}>
        <PadRocket />
      </KourouScene>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 120 }}>
        <ParchmentCard from={2} style={{ padding: "30px 80px", textAlign: "center" }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 150, color: colors.ink, letterSpacing: 4, lineHeight: 1 }}>37 SECONDS</div>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: "#5a4a30", letterSpacing: 6, marginTop: 14 }}>ARIANE 5 · FLIGHT 501</div>
        </ParchmentCard>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** 9: chapter card. */
const Shot9: React.FC = () => <ChapterOpen title="A BIGGER ROCKET" until={9999} />;

/** 10: Ariane 4 on its pad; half the market. */
const Shot10: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [95, 22, 120], target: [0, 26, 0], fov: 40 }, { position: [80, 26, 105], target: [0, 28, 0], fov: 40 }, shotLen(10), f);
  const p = ramp(f, at(10, "S12:half") - 6, at(10, "S12:half") + 18);
  const R = 120;
  const a = p * Math.PI;
  return (
    <AbsoluteFill>
      <KourouScene mood="morning" camera={cam}>
        <PadRocket four />
      </KourouScene>
      <TopTag from={4} size={46}>
        ARIANE 4
      </TopTag>
      <div style={{ position: "absolute", left: 1330, top: 330, width: 460, padding: "26px 0 20px", background: "rgba(8,12,24,0.82)", border: "1px solid rgba(255,255,255,0.25)", textAlign: "center", opacity: ramp(f, 10, 22) }}>
        <svg width={280} height={280} viewBox="-140 -140 280 280">
          <circle r={R} fill="#2b3550" stroke="#0c0f18" strokeWidth={6} />
          <path d={`M 0 0 L 0 ${-R} A ${R} ${R} 0 0 1 ${Math.sin(a) * R} ${-Math.cos(a) * R} Z`} fill={colors.a4} stroke="#0c0f18" strokeWidth={6} />
        </svg>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: colors.white, letterSpacing: 2, marginTop: 12 }}>~50% OF COMMERCIAL</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: colors.white, letterSpacing: 2 }}>SATELLITE LAUNCHES</div>
      </div>
    </AbsoluteFill>
  );
};

/** 11: three ticks; then satellites get heavier. */
const Shot11: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(11, 0);
  const rows: [string, string][] = [
    ["RELIABLE", "S13:reliable"],
    ["PROFITABLE", "S13:money"],
    ["PROVEN", "S13:record"],
  ];
  const out = ramp(f, b - 8, b + 4);
  const heavy = ramp(f, b + 6, b + 50);
  const tip = heavy * 14;
  return (
    <Navy>
      <div style={{ opacity: 1 - out }}>
        <div style={{ position: "absolute", left: 960, top: 470, translate: "-50% -50%", width: 900, background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "40px 60px" }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 56, color: colors.ink, borderBottom: "3px solid #1a1a1a", paddingBottom: 12, marginBottom: 20 }}>ARIANE 4</div>
          {rows.map(([t, cue]) => {
            const a = at(11, cue);
            return (
              <div key={t} style={{ position: "relative", fontFamily: fonts.mono, fontWeight: 600, fontSize: 60, color: colors.ink, height: 100, display: "flex", alignItems: "center", paddingLeft: 120, opacity: ramp(f, a - 6, a + 2, 0.25, 1) }}>
                <Mark x={50} y={50} kind="check" p={ramp(f, a, a + 10)} size={90} />
                {t}
              </div>
            );
          })}
        </div>
      </div>
      {f >= b - 8 ? (
        <div style={{ opacity: out }}>
          <TopTag from={b} size={48}>
            SATELLITES GET HEAVIER
          </TopTag>
          <svg width={1000} height={560} viewBox="0 0 1000 560" style={{ position: "absolute", left: 460, top: 260 }}>
            <polygon points="500,520 450,560 550,560" fill="#cfd6e4" />
            <line x1={500} y1={250} x2={500} y2={520} stroke="#cfd6e4" strokeWidth={12} />
            <g transform={`rotate(${tip} 500 250)`}>
              <line x1={160} y1={250} x2={840} y2={250} stroke="#cfd6e4" strokeWidth={12} strokeLinecap="round" />
              <line x1={200} y1={250} x2={200} y2={330} stroke="#cfd6e4" strokeWidth={5} />
              <line x1={800} y1={250} x2={800} y2={330} stroke="#cfd6e4" strokeWidth={5} />
              <rect x={130} y={330} width={140} height={14} fill="#cfd6e4" />
              <rect x={730} y={330} width={140} height={14} fill="#cfd6e4" />
              <rect x={150} y={270} width={100} height={60} fill="#5a6a88" stroke="#0c0f18" strokeWidth={5} />
              <text x={200} y={310} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={26} fill="#fff" textAnchor="middle">
                LIFT
              </text>
            </g>
          </svg>
          <div style={{ position: "absolute", left: 1260 + Math.sin((tip * Math.PI) / 180) * 0, top: 400 + tip * 6, translate: "-50% -50%", scale: String(0.8 + heavy * 0.9) }}>
            <SatIcon size={150} accent={colors.gold} />
          </div>
        </div>
      ) : null}
    </Navy>
  );
};

/** 12: Ariane 4 and 5 side by side; tilt up the new rocket. */
const Shot12: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-6, 14, 105], target: [0, 18, 0], fov: 40 }, { position: [4, 20, 95], target: [10, 40, 0], fov: 40 }, shotLen(12), f);
  return (
    <AbsoluteFill>
      <KourouScene mood="morning" pad={false} camera={cam}>
        <group position={[-16, 2.5, 0]}>
          <Ariane4 />
        </group>
        <group position={[14, 3.5, 0]}>
          <Ariane5 />
        </group>
      </KourouScene>
      <TopTag from={at(12, "S15:approved") - 4} size={46}>
        ARIANE 5 · APPROVED 1987
      </TopTag>
      <Caption x={560} y={760} from={8} size={34} bg>
        ARIANE 4
      </Caption>
    </AbsoluteFill>
  );
};

/** 13: the new main engine; then the two boosters light in turn. */
const Shot13: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(13, 0);
  const b1 = at(13, "S17:solid");
  const b2 = at(13, "S17:boosters");
  const cam = camAt({ position: [30, 0, 46], target: [0, -5, 0], fov: 46 }, { position: [34, 2, 50], target: [0, -5, 0], fov: 46 }, shotLen(13), f);
  return (
    <AbsoluteFill>
      <Scene3D studio camera={cam} sky="radial-gradient(ellipse at 50% 40%, #1a2850 0%, #070b18 75%)" fog="#070b18" fogRange={[80, 220]}>
        <Ariane5 main={ramp(f, 4, 14)} boosters={ramp(f, b1 - 2, b1 + 6)} boosters2={ramp(f, b2 - 2, b2 + 6)} />
      </Scene3D>
      <Caption x={960} y={150} from={6} size={42}>
        NEW MAIN ENGINE (VULCAIN)
      </Caption>
      {f >= b - 2 ? (
        <Caption x={960} y={240} from={b} size={42} color={colors.flame}>
          2 SOLID BOOSTERS
        </Caption>
      ) : null}
    </AbsoluteFill>
  );
};

/** 14: years tick by; money counter runs into billions. */
const Shot14: React.FC = () => {
  const f = useCurrentFrame();
  const yp = ramp(f, 4, 70);
  const year = Math.round(1987 + yp * 9);
  const bars = ramp(f, at(14, "S18:billions") - 24, at(14, "S18:billions") + 12) * 8;
  return (
    <Navy>
      <TopTag from={4} size={48}>
        ~A DECADE · BILLIONS
      </TopTag>
      <div style={{ position: "absolute", left: 200, top: 430, width: 1520, height: 8, background: "#3b4660" }} />
      <div style={{ position: "absolute", left: 200, top: 430, width: 1520 * yp, height: 8, background: colors.gold }} />
      {Array.from({ length: 10 }, (_, i) => (
        <div key={i} style={{ position: "absolute", left: 200 + (1520 * i) / 9, top: 460, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: i / 9 <= yp + 0.001 ? colors.white : "#56607a" }}>
          {1987 + i}
        </div>
      ))}
      <div style={{ position: "absolute", left: 200 + 1520 * yp, top: 434, translate: "-50% -100%", fontFamily: fonts.mono, fontWeight: 600, fontSize: 70, color: colors.gold, paddingBottom: 18 }}>{year}</div>
      {Array.from({ length: 8 }, (_, i) => (
        <div key={i} style={{ position: "absolute", left: 640 + (i % 4) * 160 + (i >= 4 ? 80 : 0), top: i >= 4 ? 640 : 710, width: 140, height: 62, background: colors.gold, border: "5px solid #0c0f18", opacity: Math.min(1, Math.max(0, bars - i)), translate: `0 ${(1 - Math.min(1, Math.max(0, bars - i))) * -40}px` }} />
      ))}
      <Caption x={960} y={840} from={at(14, "S18:billions") - 4} size={46} color={colors.gold}>
        BILLIONS OF DOLLARS
      </Caption>
    </Navy>
  );
};

/** 15: camera climbs to the fairing. */
const Shot15: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [70, 14, 85], target: [0, 20, 0], fov: 40 }, { position: [46, 54, 56], target: [0, 47, 0], fov: 38 }, shotLen(15), f);
  return (
    <KourouScene mood="morning" camera={cam}>
      <PadRocket />
    </KourouScene>
  );
};

/** Earth with dipole field lines, the solar wind and the four Cluster satellites in formation. */
export const ClusterField: React.FC<{ f: number; p: number }> = ({ f, p }) => {
  const ex = 620;
  const ey = 560;
  const loops = [90, 150, 220, 300];
  const spin = f / 50;
  const pts = [
    [0, -1, 0],
    [0.94, 0.33, 0],
    [-0.47, 0.33, 0.82],
    [-0.47, 0.33, -0.82],
  ].map(([x, y, z]) => {
    const xr = x * Math.cos(spin) - z * Math.sin(spin);
    const zr = x * Math.sin(spin) + z * Math.cos(spin);
    return { x: 1460 + xr * 120, y: 430 + y * 120 + zr * 25 };
  });
  return (
    <AbsoluteFill style={{ opacity: p }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {loops.map((r, i) => (
          <g key={i} fill="none" stroke="rgba(120,190,255,0.55)" strokeWidth={4}>
            <ellipse cx={ex + r} cy={ey} rx={r} ry={r * 0.78} />
            <ellipse cx={ex - r} cy={ey} rx={r} ry={r * 0.78} />
          </g>
        ))}
        {[0, 1, 2, 3, 4].map((i) => {
          const y = 640 + i * 70;
          const x0 = 1920 - ((f * 6 + i * 90) % 520);
          return <path key={i} d={`M ${x0} ${y} q -40 -20 -80 0 t -80 0 t -80 0`} fill="none" stroke={colors.amber} strokeWidth={5} strokeLinecap="round" opacity={0.85} />;
        })}
        <circle cx={ex} cy={ey} r={80} fill="#2f6fb0" stroke="#0c0f18" strokeWidth={6} />
        <path d={`M ${ex - 50} ${ey - 30} q 30 -30 60 -10 q 10 30 -20 40 q -30 10 -40 -30 Z`} fill={colors.jungleLight} />
        {pts.map((a, i) =>
          pts.slice(i + 1).map((b, j) => <line key={`${i}${j}`} x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke="rgba(255,255,255,0.5)" strokeWidth={3} strokeDasharray="10 8" />),
        )}
      </svg>
      {pts.map((a, i) => (
        <div key={i} style={{ position: "absolute", left: a.x, top: a.y, translate: "-50% -50%" }}>
          <SatIcon size={80} accent={colors.gold} />
        </div>
      ))}
      <Caption x={1640} y={960} from={0} size={30} color={colors.amber} bg={false}>
        SOLAR WIND →
      </Caption>
    </AbsoluteFill>
  );
};

/** 16: the four Cluster satellites in the fairing, then flying in formation. */
const Shot16: React.FC = () => {
  const f = useCurrentFrame();
  const sw = at(16, "S20:built") - 4;
  const p = ramp(f, sw, sw + 14);
  const cam = camAt({ position: [12, 40, 24], target: [0, 42, 0], fov: 40 }, { position: [18, 44, 16], target: [0, 43, 0], fov: 40 }, sw + 14, f);
  return (
    <AbsoluteFill>
      {p < 1 ? (
        <Scene3D studio camera={cam} sky="radial-gradient(ellipse at 50% 40%, #1a2850 0%, #070b18 75%)" fog="#070b18" fogRange={[60, 200]}>
          <Ariane5 cutaway />
        </Scene3D>
      ) : null}
      {f >= sw ? (
        <AbsoluteFill style={{ opacity: p }}>
          <Navy>
            <ClusterField f={f} p={1} />
          </Navy>
        </AbsoluteFill>
      ) : null}
      <TopTag from={6} size={44}>
        CLUSTER · 4 SATELLITES
      </TopTag>
      {f >= sw ? (
        <TopTag from={at(16, "S20:solar") - 4} size={36} top={190} color={colors.amber}>
          SOLAR WIND × MAGNETIC FIELD
        </TopTag>
      ) : null}
    </AbsoluteFill>
  );
};

/** 17: years of science on a rocket with zero flights. */
const Shot17: React.FC = () => {
  const f = useCurrentFrame();
  const zero = at(17, "S21:never");
  return (
    <Navy>
      {[0, 1, 2, 3].map((i) => (
        <div key={i} style={{ position: "absolute", left: 420 + i * 170, top: 330, translate: "-50% -50%", opacity: ramp(f, 2 + i * 4, 10 + i * 4) }}>
          <SatIcon size={140} accent={colors.gold} />
        </div>
      ))}
      <Caption x={675} y={500} from={10} size={38}>
        YEARS OF SCIENTIFIC WORK
      </Caption>
      <RocketGlyph kind={5} x={1340} y={830} h={520} p={ramp(f, 6, 16)} />
      <div style={{ position: "absolute", left: 1340, top: 230, translate: "-50% 0", background: "rgba(0,0,0,0.75)", border: `3px solid ${f >= zero ? colors.alert : "rgba(255,255,255,0.3)"}`, padding: "10px 26px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: colors.white, letterSpacing: 3, opacity: ramp(f, zero - 14, zero - 4) }}>
        FLIGHTS SO FAR: <span style={{ color: f >= zero ? colors.alert : colors.white }}>0</span>
      </div>
      <svg width={300} height={100} style={{ position: "absolute", left: 870, top: 560, opacity: ramp(f, 18, 26) }}>
        <path d="M 10 20 Q 150 0 280 70" fill="none" stroke="#cfd6e4" strokeWidth={6} strokeDasharray="14 10" />
        <path d="M 280 70 l -26 -2 l 14 -20 Z" fill="#cfd6e4" />
      </svg>
    </Navy>
  );
};

/** 18: test flight + real cargo checklist. */
const Shot18: React.FC = () => {
  const f = useCurrentFrame();
  const rows = ["TEST FLIGHT", "REAL CARGO"];
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 470, translate: "-50% -50%", width: 820, background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "40px 60px" }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 52, color: colors.ink, borderBottom: "3px solid #1a1a1a", paddingBottom: 12, marginBottom: 20 }}>FLIGHT 501</div>
        {rows.map((t, i) => (
          <div key={t} style={{ position: "relative", fontFamily: fonts.mono, fontWeight: 600, fontSize: 60, color: colors.ink, height: 110, display: "flex", alignItems: "center", paddingLeft: 140 }}>
            <div style={{ position: "absolute", left: 10, top: 18, width: 74, height: 74, border: "6px solid #1a1a1a" }} />
            <Mark x={50} y={52} kind="check" p={ramp(f, 6 + i * 18, 16 + i * 18)} size={100} />
            {t}
          </div>
        ))}
      </div>
    </Navy>
  );
};

/** 19: engineers vs. insurers. */
const Shot19: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(19, 0);
  return (
    <Navy>
      <Person x={560} y={840} s={2} color="#3f6aa8" />
      <Caption x={560} y={900} from={4} size={36}>
        ENGINEERS
      </Caption>
      <Bubble x={700} y={400} p={ramp(f, at(19, "S23:confidence") - 4, at(19, "S23:confidence") + 6)} size={60} tail="left">
        CONFIDENCE!
      </Bubble>
      {f >= b - 4 ? (
        <>
          <Person x={1360} y={840} s={2} color="#6b6f78" flip opacity={ramp(f, b - 4, b + 6)} />
          <Caption x={1360} y={900} from={b} size={36}>
            INSURERS
          </Caption>
          <Bubble x={1240} y={400} p={ramp(f, at(19, "S24:something") - 4, at(19, "S24:something") + 6)} size={80} tail="right">
            …
          </Bubble>
        </>
      ) : null}
    </Navy>
  );
};

export const CH1: Record<number, React.FC> = {
  1: Shot1,
  2: Shot2,
  3: Shot3,
  4: Shot4,
  5: Shot5,
  6: Shot6,
  7: Shot7,
  8: Shot8,
  9: Shot9,
  10: Shot10,
  11: Shot11,
  12: Shot12,
  13: Shot13,
  14: Shot14,
  15: Shot15,
  16: Shot16,
  17: Shot17,
  18: Shot18,
  19: Shot19,
};

