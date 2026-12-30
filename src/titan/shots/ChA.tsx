import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { toScreen } from "../../gimli/three/World";
import { ParchmentCard } from "../../grid/ui";
import { Hull, Sphere, Sub } from "../three/Sub";
import { camAt, Ocean, orbit, Studio } from "../three/scenes";
import { colors, fonts } from "../theme";
import { at, beatAt, ramp, shotLen } from "./common";
import {
  C,
  Cap,
  Capsule,
  count,
  DepthColumn,
  DMark,
  dX,
  dY,
  FadeIn,
  FULL,
  GOLD,
  Hdr,
  humpD,
  INK,
  Layer,
  mono,
  Navy,
  OK,
  OUT,
  PlotFrame,
  QDoc,
  RED,
  Seats,
  ShipIcon,
  Stamp,
  SubSil,
  Svg,
  T,
  TagAt,
  Titanic,
} from "./kit";
import type { DV } from "./kit";

/*
 * Chapters 1–2: shots 1–21 ("A bang on the way up", the title card, "Two and a half miles of water").
 * Sensitivity: the bang (2) is one plain ring; at shot 7 the capsule icon only fades to an outline and the frame
 * holds still. No impact, no sound.
 */

export const ST_JOHNS: [number, number] = [-52.71, 47.56];
export const SITE: [number, number] = [-49.95, 41.73];
/** The messages' column view (the last dive, chapters D and E). */
export const MSG_V: DV = { ...FULL, x: 520, w: 380 };
export const FAIL_M = 3363;

/** The message scene: the column, the ship on the surface, the capsule icon at depth, a dotted line between them. */
export const MsgScene: React.FC<{ m: number; outline?: number; children?: React.ReactNode; lineP?: number; id?: string }> = ({ m, outline = 0, children, lineP = 1, id = "msg" }) => {
  const x = dX(MSG_V, 0.5);
  return (
    <DepthColumn v={MSG_V} id={id}>
      <line x1={x} x2={x} y1={dY(MSG_V, 0) + 14} y2={dY(MSG_V, m) - 26} stroke={INK} strokeWidth={4} strokeDasharray="4 12" opacity={0.7 * lineP} strokeLinecap="round" />
      <ShipIcon x={x} y={dY(MSG_V, 0) - 10} s={0.9} />
      <Capsule x={x} y={dY(MSG_V, m)} s={1.25} outline={outline} />
      {children}
    </DepthColumn>
  );
};

/** The opening's column view (shots 2, 6 and 7): wide, with room on the right for the words. */
const OPEN_V: DV = { ...FULL, x: 620, w: 760, y0: 150, y1: 900 };
/** The June 2023 track in that column: from the ship to where the hull failed, clear of the wreck. */
const JUNE = { u0: 0.66, u1: 0.88 };

/** 1: the sub seen from below, nose up, climbing toward the light; the Titanic's silhouette sinks away below. */
const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(1);
  const cam = camAt({ position: [6.4, -3.0, 10.6], target: [-1.35, -0.75, 0], fov: 36 }, { position: [6.0, -3.4, 10.2], target: [-1.35, -0.35, 0], fov: 36 }, L, f);
  const down = interpolate(f, [0, L], [-26, 60]);
  return (
    <AbsoluteFill>
      <Ocean mood="under" camera={cam} frame={f}>
        <group rotation={[0, 0.2, 0.3 + 0.012 * Math.sin(f / 34)]}>
          <Sub />
        </group>
      </Ocean>
      {[0, 1, 2, 3, 4].map((i) => (
        <div key={i} style={{ position: "absolute", left: 220 + i * 330 + Math.sin(f / 60 + i) * 14, top: -80, width: 110 + (i % 2) * 60, height: 760, rotate: "16deg", transformOrigin: "50% 0%", background: "linear-gradient(180deg, rgba(200,235,255,0.2) 0%, rgba(200,235,255,0.05) 55%, rgba(200,235,255,0) 100%)", opacity: 0.7 + 0.3 * Math.sin(f / 40 + i * 2) }} />
      ))}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(3,9,20,0) 45%, rgba(3,9,20,0.75) 78%, #030914 100%)" }} />
      <Svg>
        <g transform={`translate(0 ${down})`}>
          <path d="M 0 1010 Q 480 985 960 1004 T 1920 996 L 1920 1140 L 0 1140 Z" fill="#0b1d30" />
          <Titanic x={430} y={1003} w={430} color="#1b3850" />
        </g>
      </Svg>
      <TagAt a={at(1, "S1:July") - 2} text="JULY 2022" />
      <TagAt a={at(1, "S1:way") - 4} text="ON THE WAY UP FROM THE TITANIC" y={176} color={INK} size={40} />
    </AbsoluteFill>
  );
};

/** 2: the dive's track, down to the wreck and back up; the capsule climbs; on "bang", one plain ring. Music only. */
const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  const V = OPEN_V;
  const bang = at(2, "S2:bang");
  const q = ramp(f, -10, shotLen(2), 0.25, 1, (t) => 1 - (1 - t) * (1 - t));
  const x0 = dX(V, 0.5), y0 = dY(V, 3840);
  const cx = x0 + (dX(V, 0.84) - x0) * q, cy = y0 + (dY(V, 260) - y0) * q;
  const ring = ramp(f, bang, bang + 8);
  return (
    <Navy>
      <Svg>
        <DepthColumn v={V} id="o2">
          <ShipIcon x={dX(V, 0.08)} y={dY(V, 0) - 8} s={0.8} />
          <path d={`M ${dX(V, 0.08)} ${dY(V, 0)} L ${dX(V, 0.34)} ${y0} L ${x0} ${y0} L ${cx} ${cy}`} fill="none" stroke={GOLD} strokeWidth={6} strokeLinejoin="round" />
          <circle cx={cx} cy={cy} r={70 + 16 * ring} fill="none" stroke={INK} strokeWidth={7} opacity={ring} />
          <Capsule x={cx} y={cy} s={1.5} rot={-62} />
        </DepthColumn>
      </Svg>
      <TagAt a={at(2, "S2:heard") - 2} x={1080} y={300} text="HEARD INSIDE:" size={40} color={INK} />
      <TagAt a={at(2, "S2:loud")} x={1080} y={390} text="A LOUD BANG" red size={72} />
    </Navy>
  );
};

/** 3: the bare pressure hull in the dark studio, turning slowly; the sensor dots light up. */
const Shot3: React.FC = () => {
  const f = useCurrentFrame();
  const s = at(3, "S3:sensors");
  return (
    <FadeIn n={6}>
      <Studio camera={orbit([0.1, 0, 0], 6.6, 2, 1.24, 1.42, shotLen(3), f, 34)}>
        <Hull ringOff={0} domeOff={0} sensors={ramp(f, s - 6, s + 40)} />
      </Studio>
      <Cap a={s - 2} text="SENSORS BUILT TO LISTEN TO THE HULL" />
    </FadeIn>
  );
};

/** The two traces of that dive, strain and sound, drawn up to `u` (0..1 of the time axis); at JUMP they jump together. Shapes only. */
const JUMP = 0.74;
const Readings: React.FC<{ id: string; x: number; y: number; w: number; h: number; u: number; jump: number; ink?: string; red?: string; frames?: boolean }> = ({ id, x, y, w, h, u, jump, ink = INK, red = RED, frames = true }) => {
  const h1 = h * 0.62, y2 = y + h * 0.77, h2 = h * 0.23;
  const j = x + w * JUMP, ux = x + w * u;
  const hump = humpD(x + 20, x + w - 20, y + h1 - 14, h1 * 0.75, 0.36);
  const step = h1 * 0.175;
  const yj = y + h1 * 0.3;
  const marks = Array.from({ length: 13 }, (_, i) => ({ k: [0.12, 0.31, 0.52][i] ?? 0.715 + (i - 3) * 0.006, hh: h2 * (i < 3 ? 0.12 : 0.33 + ((i * 37) % 70) / 150), burst: i >= 3 }));
  return (
    <g>
      <defs>
        <clipPath id={`${id}-l`}>
          <rect x={x} y={y - 20} width={Math.max(0, Math.min(ux, j) - x)} height={h1 + 20} />
        </clipPath>
        <clipPath id={`${id}-r`}>
          <rect x={j} y={y - 40} width={Math.max(0, ux - j)} height={h1 + 40} />
        </clipPath>
      </defs>
      {frames ? (
        <>
          <PlotFrame x={x} y={y} w={w} h={h1} xl="" yl="STRAIN" />
          <PlotFrame x={x} y={y2} w={w} h={h2} xl="TIME" yl="SOUND" />
        </>
      ) : (
        <path d={`M ${x} ${y} L ${x} ${y + h1} L ${x + w} ${y + h1} M ${x} ${y2} L ${x} ${y2 + h2} L ${x + w} ${y2 + h2}`} fill="none" stroke={ink} strokeWidth={4} />
      )}
      <path d={hump} clipPath={`url(#${id}-l)`} fill="none" stroke={ink} strokeWidth={8} />
      {jump > 0 ? <line x1={j} x2={j} y1={yj} y2={yj - step * jump} stroke={red} strokeWidth={9} strokeLinecap="round" /> : null}
      <g clipPath={`url(#${id}-r)`}>
        <path d={hump} transform={`translate(0 ${-step})`} fill="none" stroke={red} strokeWidth={9} />
      </g>
      {marks.map((m, i) => {
        const p = m.burst ? jump : u >= m.k ? 1 : 0;
        return p > 0 ? <line key={i} x1={x + w * m.k} x2={x + w * m.k} y1={y2 + h2 - 6} y2={y2 + h2 - 6 - m.hh * p} stroke={m.burst ? red : ink} strokeWidth={5} /> : null;
      })}
      {jump > 0 ? <line x1={j} x2={j} y1={y} y2={y2 + h2} stroke={red} strokeWidth={3} strokeDasharray="8 10" opacity={0.7 * jump} /> : null}
    </g>
  );
};

/** 4: strain and sound draw in together; on "jumped" the strain steps up and a burst of sound marks appears. */
const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  const j = at(4, "S4:jumped");
  const u = f < j + 5 ? interpolate(f, [2, j], [0.03, JUMP], C) : interpolate(f, [j + 5, shotLen(4) + 6], [JUMP, 0.985], C);
  return (
    <FadeIn n={6}>
      <Navy>
        <Svg>
          <Readings id="r4" x={330} y={200} w={1260} h={640} u={u} jump={ramp(f, j, j + 5)} />
        </Svg>
        <Cap a={j - 2} text="THE READINGS JUMPED" red />
      </Navy>
    </FadeIn>
  );
};

/** 5: the printout of that plot; then the CEO's words, as quoted by the NTSB, slide over it. No name. */
const Shot5: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(5, "S6:let's");
  const over = ramp(f, a - 14, a);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960 - 330 * over, top: 500 - 110 * over, width: 1000, height: 640, translate: "-50% -50%", rotate: `${-2 - 2 * over}deg`, scale: String(0.98 + 0.04 * ramp(f, 0, a) - 0.18 * over), background: "#f4f5f7", border: `3px solid ${OUT}`, boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", opacity: ramp(f, 0, 10), filter: `brightness(${1 - 0.4 * over})` }}>
        <svg width={1000} height={640} style={{ position: "absolute", left: 0, top: 0 }}>
          <text x={60} y={66} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={32} fill="#1a1a1a" letterSpacing={3}>
            STRAIN AND SOUND vs TIME
          </text>
          <Readings id="r5" x={70} y={110} w={860} h={470} u={0.985} jump={1} ink="#1a1a1a" red={colors.redBright} frames={false} />
        </svg>
      </div>
      <QDoc title="After that dive" sub="THE CEO, TO THE DIRECTOR OF ENGINEERING" quote="“Let’s dive again and see what happens.”" source="QUOTED IN NTSB · MIR-25-36" p={over} hi={ramp(f, a, at(5, "S6:happens") + 10)} size={66} x={1060} y={570} w={1240} before={0} after={1} rot={0.8} />
      <Cap a={at(5, "S5:CEO") - 2} out={a - 16} text="THE CEO LOOKED AT THE DATA" />
    </Navy>
  );
};

/** The column in June 2023: the July track faded back, the new one from the ship to the capsule. */
const JuneColumn: React.FC<{ m: number; old: number; outline?: number; id: string }> = ({ m, old, outline = 0, id }) => {
  const V = OPEN_V;
  const u = JUNE.u0 + (JUNE.u1 - JUNE.u0) * (m / FAIL_M);
  const cx = dX(V, u), cy = dY(V, m);
  const x0 = dX(V, JUNE.u0), len = Math.hypot(cx - x0, cy - dY(V, 0)); // the track stops at the capsule's tail
  return (
    <DepthColumn v={V} id={id}>
      <path d={`M ${dX(V, 0.06)} ${dY(V, 0)} L ${dX(V, 0.2)} ${dY(V, 3840)} L ${dX(V, 0.28)} ${dY(V, 3840)} L ${dX(V, 0.42)} ${dY(V, 0)}`} fill="none" stroke={GOLD} strokeWidth={5} opacity={old} strokeLinejoin="round" />
      <ShipIcon x={dX(V, JUNE.u0)} y={dY(V, 0) - 8} s={0.8} />
      {m > 1 ? <line x1={x0} y1={dY(V, 0)} x2={cx - ((cx - x0) / len) * 62} y2={cy - ((cy - dY(V, 0)) / len) * 62} stroke={GOLD} strokeWidth={6} /> : null}
      {m > 1 ? <Capsule x={cx} y={cy} s={1.5} rot={73} outline={outline} /> : null}
    </DepthColumn>
  );
};

/** 6: eleven months later: the July track fades back; a new one goes down beside it. Music only. */
const Shot6: React.FC = () => {
  const f = useCurrentFrame();
  const m = ramp(f, at(6, "S8:on") - 6, shotLen(6), 420, FAIL_M, (t) => 1 - Math.pow(1 - t, 1.6));
  return (
    <Navy>
      <Svg>
        <JuneColumn id="o6" m={m} old={ramp(f, 0, 22, 1, 0.35)} />
      </Svg>
      <TagAt a={at(6, "S7:eleven")} x={1080} y={200} text="11 MONTHS LATER" size={56} />
      <TagAt a={beatAt(6, 0) - 2} x={1080} y={310} text="JUNE 18, 2023 · SAME WRECK" size={36} color={INK} />
    </Navy>
  );
};

/** 7: the capsule fades to an outline and the frame holds still. No impact, no sound. Then one line of text. */
const Shot7: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(7, "S9:failed");
  return (
    <Navy>
      <Svg>
        <JuneColumn id="o7" m={FAIL_M} old={0.35} outline={ramp(f, a - 4, a + 24)} />
      </Svg>
      <TagAt a={a - 2} x={1080} y={200} text="THE HULL FAILED" red size={56} />
      <TagAt a={beatAt(7, 0)} x={1080} y={330} text="5 PEOPLE ON BOARD" size={44} color={INK} />
    </Navy>
  );
};

/** 8: the sub, whole, hanging still in blue water; a slow push in. */
const Shot8: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [8.2, 1.4, 11.5], target: [0.3, 0.1, 0], fov: 36 }, { position: [7.3, 1.25, 10.3], target: [0.3, 0.1, 0], fov: 36 }, shotLen(8), f);
  return (
    <FadeIn n={8}>
      <Ocean mood="under" camera={cam} frame={f}>
        <group rotation={[0, 0.2, 0]}>
          <Sub />
        </group>
      </Ocean>
      <TagAt a={at(8, "S11:Titan") - 4} text="SUBMERSIBLE TITAN" />
      <TagAt a={at(8, "S12:wasn't") - 2} text="NOT THE FIRST WARNING" y={176} color={INK} />
    </FadeIn>
  );
};

/** 9: documents drop onto a timeline from the newest back to the oldest; then each turns to show its kind. */
const Shot9: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(9, 0);
  const docs = [
    { y: 2022, k: "DATA FILE" },
    { y: 2020, k: "REPORT" },
    { y: 2019, k: "REPORT" },
    { y: 2018, k: "LETTER" },
    { y: 2016, k: "REPORT" },
  ];
  const X = (y: number) => 300 + ((y - 2015.6) / 6.8) * 1360;
  const Y = 690;
  return (
    <Navy>
      <Svg>
        <line x1={250} x2={250 + 1430 * ramp(f, 0, 14)} y1={Y} y2={Y} stroke={INK} strokeWidth={6} strokeLinecap="round" />
        {docs.map((d, i) => {
          const e = ramp(f, 3 + i * 7, 14 + i * 7);
          return (
            <g key={d.y} opacity={e}>
              <line x1={X(d.y)} x2={X(d.y)} y1={Y - 46} y2={Y + 16} stroke={INK} strokeWidth={5} />
              <T x={X(d.y)} y={Y + 64} size={38}>
                {String(d.y)}
              </T>
            </g>
          );
        })}
      </Svg>
      {docs.map((d, i) => {
        const e = ramp(f, 3 + i * 7, 14 + i * 7);
        const turn = ramp(f, b + 6 + i * 8, b + 20 + i * 8); // edge-on at 0.5, where the cover gives way to the page
        const page = turn >= 0.5;
        const sx = Math.max(0.03, Math.abs(Math.cos(Math.PI * turn)));
        return (
          <div key={d.y} style={{ position: "absolute", left: X(d.y), top: 490 - (1 - e) * 420, width: 186, height: 250, translate: "-50% -50%", transform: `scaleX(${sx})`, opacity: Math.min(1, e * 2), background: page ? colors.parchment : "#2b3d5c", border: `3px solid ${page ? "#b8ab84" : OUT}`, boxShadow: "8px 10px 0 rgba(0,0,0,0.45)", boxSizing: "border-box", padding: "20px 16px" }}>
            {page ? (
              <>
                <div style={{ ...mono, fontSize: 24, letterSpacing: 1, color: colors.ink, borderBottom: "3px solid #1a1a1a", paddingBottom: 6, whiteSpace: "nowrap" }}>{d.k}</div>
                {d.k === "DATA FILE" ? (
                  <svg width={150} height={120} style={{ marginTop: 20 }}>
                    <path d="M 4 4 L 4 112 L 146 112" fill="none" stroke="#1a1a1a" strokeWidth={4} />
                    <path d="M 8 104 L 40 76 L 68 82 L 100 40 L 142 18" fill="none" stroke={colors.redBright} strokeWidth={5} />
                  </svg>
                ) : (
                  Array.from({ length: 6 }, (_, k) => <div key={k} style={{ height: 9, margin: "16px 0", background: "rgba(26,26,26,0.24)", width: `${64 + ((k * 37 + i * 11) % 34)}%` }} />)
                )}
              </>
            ) : (
              <div style={{ margin: "26px 8px 0", height: 96, border: "3px solid rgba(233,241,251,0.45)" }} />
            )}
          </div>
        );
      })}
      <Cap a={at(9, "S13:warnings") - 4} out={at(9, "S14:almost") - 10} text="THE WARNINGS WENT BACK YEARS" />
      <Cap a={at(9, "S14:almost") - 2} text="ALMOST EVERY ONE IN WRITING" />
    </Navy>
  );
};

/** 10: title card (music only). */
const Shot10: React.FC = () => (
  <Navy>
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 60 }}>
      <ParchmentCard from={2} style={{ padding: "34px 80px", textAlign: "center" }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 92, color: colors.ink, letterSpacing: 3, lineHeight: 1.05 }}>EVERY WARNING WAS IN WRITING</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: "#5a4a30", letterSpacing: 6, marginTop: 10 }}>THE TITAN SUBMERSIBLE</div>
      </ParchmentCard>
    </AbsoluteFill>
  </Navy>
);

// =====================================================================
// Two and a half miles of water
// =====================================================================

/** 11: the full column down to the Titanic; then ten skyscrapers stacked beside it, to scale. */
const Shot11: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(11, 0);
  const a = at(11, "S16:twelve");
  const v: DV = { ...FULL, x: 500, w: 360 };
  const tH = 381; // one 1,250 ft tower, in meters
  return (
    <Navy>
      <Svg>
        <DepthColumn v={v} id="s11" scale={ramp(f, 26, 60)} titanic={ramp(f, 40, 60)}>
          <DMark v={v} m={3840} label="TITANIC · ~12,500 FT" sub="3,840 m" p={ramp(f, a, a + 10)} dy={-44} />
        </DepthColumn>
        {Array.from({ length: 10 }, (_, i) => {
          const p = ramp(f, b + i * 3, b + 8 + i * 3);
          const yb = dY(v, 3840 - i * tH);
          const h = dY(v, tH) - dY(v, 0);
          return (
            <g key={i} opacity={p} transform={`translate(1560 ${yb})`}>
              <path d={`M -22 0 L -22 ${-h * 0.72} L -12 ${-h * 0.72} L -12 ${-h * 0.88} L -3 ${-h * 0.88} L 0 ${-h} L 3 ${-h * 0.88} L 12 ${-h * 0.88} L 12 ${-h * 0.72} L 22 ${-h * 0.72} L 22 0 Z`} fill="#22335c" stroke={INK} strokeWidth={2.5} strokeLinejoin="round" />
            </g>
          );
        })}
        <g opacity={ramp(f, b + 20, b + 32)}>
          <T x={1610} y={430} size={30} anchor="start">
            10 SKYSCRAPERS
          </T>
          <T x={1610} y={472} size={26} anchor="start" opacity={0.8}>
            OF 1,250 FT
          </T>
        </g>
      </Svg>
      <TagAt a={b} x={1040} y={170} text="NEARLY 2½ MILES" size={56} />
      <Hdr text="THE PHYSICS" until={30} />
    </Navy>
  );
};

/** A needle gauge reading psi. */
const PsiGauge: React.FC<{ x: number; y: number; v: number; p?: number }> = ({ x, y, v, p = 1 }) => {
  const ang = -200 + 220 * v;
  const r = 230;
  const pt = (a: number, rr: number) => `${x + Math.cos((a * Math.PI) / 180) * rr} ${y + Math.sin((a * Math.PI) / 180) * rr}`;
  return (
    <g opacity={p}>
      <circle cx={x} cy={y} r={r + 26} fill="#0c1020" stroke={INK} strokeWidth={6} />
      {Array.from({ length: 12 }, (_, i) => {
        const a = -200 + (220 * i) / 11;
        return <path key={i} d={`M ${pt(a, r - 26)} L ${pt(a, r)}`} stroke={i > 8 ? RED : INK} strokeWidth={6} strokeLinecap="round" />;
      })}
      <path d={`M ${x} ${y} L ${pt(ang, r - 40)}`} stroke={GOLD} strokeWidth={12} strokeLinecap="round" />
      <circle cx={x} cy={y} r={20} fill={GOLD} stroke={OUT} strokeWidth={4} />
      <text x={x} y={y + 120} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={64} fill={INK}>
        {Math.round(5500 * v).toLocaleString("en-US")}
      </text>
      <text x={x} y={y + 166} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={INK} opacity={0.8} letterSpacing={4}>
        PSI
      </text>
    </g>
  );
};

/** Arrows pressing in on a box from all sides. */
const Press: React.FC<{ x: number; y: number; w: number; h: number; n?: number; frame: number; p?: number; len?: number; color?: string; round?: boolean }> = ({ x, y, w, h, n = 12, frame, p = 1, len = 90, color = "#63c3ff", round }) => (
  <g opacity={p}>
    {Array.from({ length: n }, (_, i) => {
      const a = (i / n) * Math.PI * 2 + 0.26;
      const rx = round ? w / 2 : (w / 2) * Math.min(1, 1 / Math.abs(Math.cos(a)) / (1 / Math.abs(Math.cos(a)) < (h / w) / Math.abs(Math.sin(a)) ? 1 : 1));
      const t = round ? 1 : Math.min(w / 2 / Math.abs(Math.cos(a)), h / 2 / Math.abs(Math.sin(a)));
      const d0 = (round ? rx : t) + 16 + 8 * Math.sin(frame / 8 + i);
      const x1 = x + Math.cos(a) * (d0 + len);
      const y1 = y + Math.sin(a) * (d0 + len);
      const x2 = x + Math.cos(a) * d0;
      const y2 = y + Math.sin(a) * d0;
      return (
        <g key={i}>
          <line x1={x1} y1={y1} x2={x2 + Math.cos(a) * 14} y2={y2 + Math.sin(a) * 14} stroke={color} strokeWidth={8} strokeLinecap="round" />
          <path d={`M ${x2} ${y2} L ${x2 + Math.cos(a - 0.5) * 26} ${y2 + Math.sin(a - 0.5) * 26} L ${x2 + Math.cos(a + 0.5) * 26} ${y2 + Math.sin(a + 0.5) * 26} Z`} fill={color} />
        </g>
      );
    })}
  </g>
);

/** 12: the water presses on everything: about 5,500 psi. */
const Shot12: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(12, "S18:fifty-five");
  return (
    <Navy>
      <Svg>
        <rect x={500} y={400} width={200} height={200} fill="#22335c" stroke={INK} strokeWidth={6} />
        <Press x={600} y={500} w={200} h={200} frame={f} p={ramp(f, 6, 22)} len={70 + 50 * ramp(f, 10, a + 20)} />
        <PsiGauge x={1320} y={480} v={ramp(f, 20, a + 22)} p={ramp(f, 4, 14)} />
      </Svg>
      <Cap a={a} text="≈ 5,500 PSI" size={52} />
    </Navy>
  );
};

/** 13: almost three tons on one square inch. */
const Shot13: React.FC = () => {
  const f = useCurrentFrame();
  const drop = ramp(f, 4, 20);
  return (
    <Navy>
      <Svg>
        <rect x={860} y={640} width={200} height={200} fill="#22335c" stroke={INK} strokeWidth={6} />
        <T x={960} y={756} size={44}>
          1 in²
        </T>
        <line x1={600} x2={1320} y1={840} y2={840} stroke={INK} strokeWidth={5} opacity={0.5} />
        <g transform={`translate(960 ${640 - (1 - drop) * 300})`} opacity={Math.min(1, drop * 2)}>
          <path d="M -210 0 L -150 -300 L 150 -300 L 210 0 Z" fill="#3a4152" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          <path d="M -50 -300 A 50 50 0 0 1 50 -300" fill="none" stroke={INK} strokeWidth={14} />
          <text x={0} y={-120} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={100} fill={GOLD}>
            ≈ 3 TONS
          </text>
        </g>
      </Svg>
      <Cap a={6} text="ALMOST 3 TONS ON EVERY SQUARE INCH" />
    </Navy>
  );
};

/** 14: your thumbnail would be holding up a pickup truck. */
const Shot14: React.FC = () => {
  const f = useCurrentFrame();
  const drop = ramp(f, 6, 24);
  return (
    <Navy>
      <Svg>
        {/* thumb, seen nail-up */}
        <path d="M 800 900 L 800 720 Q 800 640 880 630 L 1040 630 Q 1120 640 1120 720 L 1120 900" fill="#22335c" stroke={INK} strokeWidth={7} strokeLinejoin="round" />
        <path d="M 850 760 L 850 716 Q 850 668 900 664 L 1020 664 Q 1070 668 1070 716 L 1070 760 Z" fill="#31457a" stroke={GOLD} strokeWidth={6} strokeLinejoin="round" />
        <T x={960} y={726} size={30} color={GOLD}>
          THUMBNAIL
        </T>
        {/* pickup truck */}
        <g transform={`translate(960 ${622 - (1 - drop) * 260})`} opacity={Math.min(1, drop * 2)} stroke={OUT} strokeWidth={5} strokeLinejoin="round">
          <path d="M -300 -60 L -300 -150 L -60 -150 L -60 -230 L 90 -230 L 150 -150 L 290 -140 L 300 -60 Z" fill="#cfd5dc" />
          <path d="M -40 -150 L -40 -212 L 80 -212 L 124 -150 Z" fill="#27323f" />
          <line x1={-60} x2={-60} y1={-150} y2={-60} />
          <circle cx={-190} cy={-50} r={50} fill="#1c1f24" />
          <circle cx={190} cy={-50} r={50} fill="#1c1f24" />
          <circle cx={-190} cy={-50} r={20} fill="#9aa3ad" />
          <circle cx={190} cy={-50} r={20} fill="#9aa3ad" />
        </g>
      </Svg>
      <Cap a={8} text="ONE THUMBNAIL = ONE PICKUP TRUCK" />
    </Navy>
  );
};

/** 15: the pressure hull alone, turning slowly. */
const Shot15: React.FC = () => {
  const f = useCurrentFrame();
  const cam = orbit([0, 0, 0], 8.6, 1.7, 0.95, 1.4, shotLen(15), f, 34);
  return (
    <FadeIn n={8}>
      <Studio camera={cam}>
        <Hull ringOff={0} domeOff={0} />
      </Studio>
      <Cap a={at(15, "S21:pressure")} text="A DEEP SUBMERSIBLE = A PRESSURE VESSEL" />
    </FadeIn>
  );
};

/** 16: a shell: normal air inside (five empty seats), the ocean outside. */
const Shot16: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(16, "S22:normal");
  const b = at(16, "S22:ocean");
  return (
    <Navy>
      <Svg>
        <rect x={0} y={0} width={1920} height={1080} fill="#1d4f80" opacity={0.35 * ramp(f, b - 10, b + 10)} />
        <rect x={560} y={320} width={800} height={380} rx={190} fill="#262a32" stroke={INK} strokeWidth={6} />
        <rect x={594} y={354} width={732} height={312} rx={156} fill="#0c1530" stroke={INK} strokeWidth={4} />
        <Seats x={960} y={560} s={0.72} gap={150} p={ramp(f, 8, 20)} />
        <g opacity={ramp(f, a, a + 10)}>
          <T x={960} y={420} size={36} color={OK}>
            1 ATMOSPHERE
          </T>
        </g>
        <Press x={960} y={510} w={800} h={380} round={false} n={14} frame={f} p={ramp(f, b - 6, b + 8)} len={80} />
      </Svg>
      <TagAt a={a} x={80} y={70} text="NORMAL AIR INSIDE" color={INK} />
      <TagAt a={b} x={1840} y={70} anchor="right" text="THE OCEAN OUTSIDE" color="#8fd3ff" />
    </Navy>
  );
};

/** 17: the usual answer: a metal sphere. */
const Shot17: React.FC = () => {
  const f = useCurrentFrame();
  const cam = orbit([0, -0.1, 0], 6.4, 1.2, 0.5, 1.0, shotLen(17), f, 34);
  return (
    <FadeIn n={8}>
      <Studio camera={cam}>
        <Sphere />
      </Studio>
      <Cap a={at(17, "S23:sphere")} text="THE USUAL ANSWER: A SPHERE" sub={f > at(17, "S23:titanium") ? "TITANIUM OR STEEL" : undefined} />
    </FadeIn>
  );
};

/** 18: a sphere spreads the load; metal bends first (a stress–strain sketch). */
const Shot18: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(18, 0);
  const cam = orbit([1.9, -0.1, 0], 7.2, 1.0, 1.0, 1.25, shotLen(18), f, 34);
  const [sx, sy] = toScreen(cam, [0, 0, 0]);
  const pp = ramp(f, b - 26, b - 12);
  const curve = "M 1200 700 L 1380 440 Q 1440 356 1560 344 L 1700 338";
  return (
    <AbsoluteFill>
      <Studio camera={cam}>
        <Sphere />
      </Studio>
      <Svg>
        <Press x={sx} y={sy - 6} w={480} h={480} round n={14} frame={f} p={ramp(f, 4, 20)} len={80} />
        <PlotFrame x={1200} y={280} w={520} h={420} xl="STRETCH" yl="LOAD" p={pp} title="METAL">
          <path d={curve} fill="none" stroke={GOLD} strokeWidth={8} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, b - 14, b + 14)} />
          <circle cx={1440} cy={372} r={54} fill="none" stroke={RED} strokeWidth={7} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, b + 4, b + 18)} />
        </PlotFrame>
      </Svg>
      <Cap a={at(18, "S24:spreads")} out={b - 6} text="A SPHERE SPREADS THE LOAD" />
      <Cap a={b} text="METAL BENDS FIRST: A WARNING" />
    </AbsoluteFill>
  );
};

/** 19–21: nine other crewed subs that could dive that deep; all built to a rule book; none with paying passengers. */
const Nine: React.FC<{ stage: 0 | 1 | 2 }> = ({ stage }) => {
  const f = useCurrentFrame();
  const n = 19 + stage;
  const stampAt = stage === 1 ? at(20, "S27:military") + 22 : 0;
  return (
    <Navy>
      <Svg>
        {Array.from({ length: 9 }, (_, i) => {
          const x = 180 + i * 195;
          const p = stage === 0 ? ramp(f, 4 + i * 5, 14 + i * 5) : 1;
          return (
            <g key={i}>
              <SubSil x={x} y={400} s={0.82} p={p} variant={i} />
              <g opacity={p}>
                <T x={x} y={506} size={24} color={GOLD}>
                  4,000 m +
                </T>
              </g>
              {stage >= 1 ? (
                <g transform={`translate(${x + 52} ${330})`} fill="none" strokeLinecap="round" strokeLinejoin="round">
                  <circle r={24} fill="#0c1530" stroke={OK} strokeWidth={4} opacity={stage === 1 ? ramp(f, 16 + i * 6, 22 + i * 6) : 1} />
                  <path d="M -12 0 L -3 9 L 13 -9" stroke={OK} strokeWidth={7} pathLength={1} strokeDasharray={1} strokeDashoffset={stage === 1 ? 1 - ramp(f, 18 + i * 6, 28 + i * 6) : 0} />
                </g>
              ) : null}
              {stage === 2 ? (
                <g opacity={ramp(f, 4 + i * 3, 12 + i * 3)}>
                  <g transform={`translate(${x - 26} 640) scale(0.42)`} fill="#1a2648" stroke={INK} strokeWidth={8} strokeLinejoin="round">
                    <rect x={-46} y={-110} width={92} height={110} rx={22} />
                    <rect x={-58} y={-6} width={116} height={34} rx={12} />
                  </g>
                  <T x={x + 34} y={646} size={56} color={RED}>
                    0
                  </T>
                </g>
              ) : null}
            </g>
          );
        })}
      </Svg>
      {stage === 0 ? <Cap a={at(19, "S26:nine")} text="9 OTHER CREWED SUBS COULD DIVE THAT DEEP" /> : null}
      {stage === 1 ? (
        <>
          <Cap a={4} text="CLASSIFICATION RULES OR A MILITARY STANDARD" size={38} />
          <Stamp text="ALL BUILT TO A RULE BOOK" at={stampAt} x={960} y={690} size={64} rot={-4} color={colors.redBright} />
        </>
      ) : null}
      {stage === 2 ? <Cap a={4} text="PAYING PASSENGERS: NONE" /> : null}
      {n < 0 ? <Layer o={0}>{count(f, 0, 1, 1)}</Layer> : null}
    </Navy>
  );
};

export const CHA: Record<number, React.FC> = {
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
  19: () => <Nine stage={0} />,
  20: () => <Nine stage={1} />,
  21: () => <Nine stage={2} />,
};
