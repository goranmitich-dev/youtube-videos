import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { toScreen } from "../../gimli/three/World";
import { ParchmentCard } from "../../grid/ui";
import { Hull, Sphere, Sub } from "../three/Sub";
import { camAt, Ocean, orbit, Studio } from "../three/scenes";
import { colors, fonts } from "../theme";
import { DateType, Inset, PCard } from "./bits";
import { at, beatAt, ramp, shotLen } from "./common";
import {
  Bubble,
  C,
  CalStrip,
  Cap,
  Capsule,
  count,
  DepthColumn,
  DMark,
  dX,
  dY,
  FadeIn,
  FULL,
  GeoMap,
  GOLD,
  Hdr,
  INK,
  Layer,
  Mark,
  mono,
  Navy,
  OK,
  OUT,
  PlotFrame,
  PostMortem,
  proj,
  RED,
  Seats,
  serif,
  ShipIcon,
  Stamp,
  SubSil,
  Svg,
  T,
  TagAt,
  Titanic,
  Town,
} from "./kit";
import type { DV, MapView } from "./kit";

/*
 * Chapters 1–2: shots 1–21 ("A routine message, then silence", the title card, "Two and a half miles of water").
 * Sensitivity: at shot 4 the capsule icon only fades to an outline and the frame holds still. No impact, no sound.
 */

export const ST_JOHNS: [number, number] = [-52.71, 47.56];
export const SITE: [number, number] = [-49.95, 41.73];
/** The messages' column view, shared by shots 3, 4 and 6 (and the last dive). */
export const MSG_V: DV = { ...FULL, x: 520, w: 380 };
export const FAIL_M = 3363;

/** 1: calm North Atlantic at morning, an empty horizon; the date types on; an inset map slides in. */
const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(1);
  const b = beatAt(1, 0);
  const cam = camAt({ position: [0, 7, 120], target: [0, 11, 0], fov: 36 }, { position: [4, 7.4, 112], target: [2, 11, 0], fov: 36 }, L, f);
  const v: MapView = { lon: -51.6, lat: 45.2, scale: 36 };
  const a = proj(v, ...ST_JOHNS);
  const z = proj(v, ...SITE);
  const lp = ramp(f, b + 14, b + 50);
  return (
    <FadeIn n={14}>
      <Ocean mood="morning" camera={cam} frame={f} />
      <DateType text="JUNE 18, 2023" from={6} />
      <TagAt a={b + 4} text="NORTH ATLANTIC" sub="~400 MILES OFF NEWFOUNDLAND" y={176} size={40} color={INK} />
      <Inset x={1200} y={90} w={620} h={400} p={ramp(f, b, b + 14)}>
        <GeoMap view={v} world>
          {() => (
            <>
              <Town v={v} at={ST_JOHNS} text="NEWFOUNDLAND" dx={-250} dy={-34} size={26} />
              <line x1={a[0]} y1={a[1]} x2={a[0] + (z[0] - a[0]) * lp} y2={a[1] + (z[1] - a[1]) * lp} stroke={GOLD} strokeWidth={5} strokeDasharray="12 10" />
              <g transform={`translate(${z[0]} ${z[1]})`} opacity={ramp(f, b + 46, b + 56)} stroke={RED} strokeWidth={9} strokeLinecap="round">
                <line x1={-16} y1={-16} x2={16} y2={16} />
                <line x1={16} y1={-16} x2={-16} y2={16} />
              </g>
            </>
          )}
        </GeoMap>
      </Inset>
    </FadeIn>
  );
};

/** 2: the sub just under the surface, starting down, small in frame. */
const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(2);
  const cam = camAt({ position: [10, 2.5, 19], target: [0, 0.6, 0], fov: 34 }, { position: [12, 1.2, 18], target: [0, -0.6, 0], fov: 34 }, L, f);
  return (
    <FadeIn n={8}>
      <Ocean mood="under" camera={cam} frame={f}>
        <group position={[0, 1.2 - f * 0.012, 0]} rotation={[0, 0.25, -0.07]}>
          <Sub />
        </group>
      </Ocean>
      {[0, 1, 2, 3, 4].map((i) => (
        <div key={i} style={{ position: "absolute", left: 220 + i * 330 + Math.sin(f / 60 + i) * 14, top: -80, width: 110 + (i % 2) * 60, height: 900, rotate: "16deg", transformOrigin: "50% 0%", background: "linear-gradient(180deg, rgba(200,235,255,0.22) 0%, rgba(200,235,255,0.06) 55%, rgba(200,235,255,0) 100%)", opacity: 0.7 + 0.3 * Math.sin(f / 40 + i * 2) }} />
      ))}
      <TagAt a={at(2, "S3:Titan")} text="SUBMERSIBLE TITAN" />
      <TagAt a={at(2, "S3:five")} text="5 ON BOARD" y={176} color={INK} />
    </FadeIn>
  );
};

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

/** 3: 10:47, "dropping two weights" goes up; the ship's reply comes down. */
const Shot3: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(3);
  const b = beatAt(3, 0);
  const m = interpolate(f, [0, L], [3200, FAIL_M], C);
  const x = dX(MSG_V, 0.5) + 30;
  const up = at(3, "S4:dropping");
  const y1 = interpolate(f, [up, up + 50], [dY(MSG_V, m) - 50, dY(MSG_V, 0) + 80], C);
  const y2 = interpolate(f, [b, b + 34], [dY(MSG_V, 0) + 80, dY(MSG_V, m) - 110], C);
  return (
    <Navy>
      <Svg>
        <MsgScene m={m}>
          <Bubble x={x} y={y1} text="DROPPING TWO WEIGHTS" p={ramp(f, up, up + 8)} color={GOLD} />
          <Bubble x={x} y={y2} text="SHIP: RECEIVED" p={ramp(f, b, b + 8)} />
        </MsgScene>
      </Svg>
      <TagAt a={at(3, "S4:10:47")} x={1040} y={180} text="10:47 a.m." />
      <TagAt a={up} x={1040} y={290} text={'"DROPPING TWO WEIGHTS"'} size={40} color={INK} />
      <TagAt a={b} x={1040} y={410} text="10:48 · SHIP: RECEIVED" size={40} color={INK} />
    </Navy>
  );
};

/** 4: no reply. The capsule icon fades to an outline; the frame holds still. */
const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  const x = dX(MSG_V, 0.5) + 30;
  const y = dY(MSG_V, FAIL_M) - 110;
  const blink = Math.floor(f / 14) % 2 === 0;
  return (
    <Navy>
      <Svg>
        <MsgScene m={FAIL_M} outline={ramp(f, 16, 56)}>
          <Bubble x={x} y={dY(MSG_V, 0) + 80} text="SHIP: RECEIVED" />
          <rect x={x} y={y - 27} width={220} height={50} rx={14} fill="#101a33" stroke={INK} strokeWidth={3} strokeDasharray="8 8" opacity={0.8} />
          {blink ? <rect x={x + 20} y={y - 16} width={16} height={28} fill={INK} /> : null}
        </MsgScene>
      </Svg>
      <TagAt a={0} x={1040} y={180} text="10:47 a.m." />
      <TagAt a={6} x={1040} y={290} text="NO REPLY" red size={56} />
    </Navy>
  );
};

/** 5: four days later; a single dot on the sea floor near the Titanic (no debris drawn). */
const Shot5: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <CalStrip
          x={960}
          y={330}
          days={[18, 19, 20, 21, 22].map((d, i) => ({ top: "JUNE", n: String(d), color: i === 0 ? colors.redBright : i === 4 ? "#a57a1c" : "#5a4a30", p: 1 }))}
          p={ramp(f, 0, 8)}
        />
        <g opacity={ramp(f, 14, 26)}>
          <rect x={360} y={640} width={1200} height={200} fill="#0a1830" />
          <rect x={360} y={770} width={1200} height={70} fill="#2b2a2c" />
          <line x1={360} x2={1560} y1={770} y2={770} stroke="#7b705c" strokeWidth={4} />
          <Titanic x={820} y={770} w={300} />
          <circle cx={1180} cy={762} r={12} fill={GOLD} stroke={OUT} strokeWidth={3} />
          <circle cx={1180} cy={762} r={12 + 22 * ((f % 30) / 30)} fill="none" stroke={GOLD} strokeWidth={3} opacity={1 - (f % 30) / 30} />
          <T x={820} y={690} size={26} color="#8fa0b8">
            TITANIC
          </T>
        </g>
      </Svg>
      <Cap a={2} text="4 DAYS LATER · FOUND ON THE SEA FLOOR" />
    </Navy>
  );
};

/** 6: the hull failed about 11,000 ft down. One marker line. */
const Shot6: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(6, "S8:eleven");
  return (
    <Navy>
      <Svg>
        <DepthColumn v={MSG_V} unit="ft" step={2000} id="s6">
          <Capsule x={dX(MSG_V, 0.5)} y={dY(MSG_V, FAIL_M)} s={1.25} outline={1} />
          <DMark v={MSG_V} m={FAIL_M} label="~11,000 FT DOWN" p={ramp(f, a, a + 10)} color={RED} size={44} />
        </DepthColumn>
      </Svg>
      <TagAt a={4} x={1040} y={180} text="THE HULL FAILED" red size={56} />
    </Navy>
  );
};

/** 7: not a mystery: a post-mortem. */
const Shot7: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(7, "S9:post-mortem");
  const b = at(7, "S9:not");
  return (
    <Navy>
      <PCard x={1300} y={500} w={640} p={ramp(f, a - 6, a + 4)} rot={2}>
        <div style={{ ...serif, fontSize: 84, letterSpacing: 3 }}>POST-MORTEM</div>
      </PCard>
      <Mark kind="check" x={1300} y={690} s={1.5} p={ramp(f, a + 6, a + 18)} />
      <PCard x={620} y={500} w={560} p={ramp(f, b - 6, b + 4)} rot={-3}>
        <div style={{ ...serif, fontSize: 84, letterSpacing: 3, opacity: 0.75 }}>MYSTERY</div>
      </PCard>
      <Mark kind="cross" x={620} y={500} s={3.2} p={ramp(f, b + 8, b + 22)} />
      <Cap a={b + 6} text="NOT A MYSTERY" />
    </Navy>
  );
};

/** 8: almost every warning was written down: documents with date tabs, fanned out, then lined up on a timeline before 2023. */
const Shot8: React.FC = () => {
  const f = useCurrentFrame();
  const b0 = beatAt(8, 0);
  const b1 = beatAt(8, 1);
  const docs = [
    { y: "2016", k: "REPORT" },
    { y: "2018", k: "LETTER" },
    { y: "2019", k: "REPORT" },
    { y: "2020", k: "REPORT" },
    { y: "2022", k: "DATA FILE" },
  ];
  const fan = ramp(f, b0, b0 + 16);
  const line = ramp(f, b1, b1 + 20);
  const hi = (k: string) => {
    const w = k === "REPORT" ? at(8, "S11:reports") : k === "LETTER" ? at(8, "S11:letters") : at(8, "S11:data");
    return interpolate(f, [w, w + 5, w + 22], [0, 1, 0.35], C);
  };
  const X0 = 300;
  const X1 = 1620;
  const yearX = (y: number) => X0 + ((y - 2015.5) / 8) * (X1 - X0);
  return (
    <Navy>
      {docs.map((d, i) => {
        const e = ramp(f, 2 + i * 7, 14 + i * 7);
        const sx = 960 + (i - 2) * 16;
        const fx = 330 + i * 315;
        const tx = yearX(Number(d.y));
        const x = sx + (fx - sx) * fan + (tx - fx) * line;
        const y = 500 + (1 - e) * 500 - 130 * line;
        const s = 1 - 0.5 * line;
        const h = fan > 0.5 ? hi(d.k) : 0;
        return (
          <div key={i} style={{ position: "absolute", left: x, top: y, width: 280, height: 360, translate: "-50% -50%", rotate: `${(i - 2) * 4 * (1 - fan)}deg`, scale: String(s), background: colors.parchment, border: `3px solid ${h > 0.3 ? colors.gold : "#b8ab84"}`, boxShadow: `10px 12px 0 rgba(0,0,0,0.45)${h > 0.3 ? ", 0 0 0 8px rgba(242,194,48,0.55)" : ""}`, boxSizing: "border-box", padding: "58px 26px 0" }}>
            <div style={{ position: "absolute", left: 20, top: -30, background: colors.redBright, color: "#fff", ...mono, fontSize: 34, padding: "4px 18px", border: `3px solid ${OUT}`, letterSpacing: 2 }}>{d.y}</div>
            <div style={{ ...mono, fontSize: 28, letterSpacing: 3, color: colors.ink, opacity: fan, borderBottom: "3px solid #1a1a1a", paddingBottom: 6 }}>{d.k}</div>
            {d.k === "DATA FILE" ? (
              <svg width={228} height={150} style={{ marginTop: 20 }}>
                <path d="M 6 6 L 6 140 L 222 140" fill="none" stroke="#1a1a1a" strokeWidth={4} />
                <path d="M 10 130 L 60 96 L 100 104 L 150 50 L 216 22" fill="none" stroke={colors.redBright} strokeWidth={5} />
              </svg>
            ) : (
              Array.from({ length: 7 }, (_, k) => <div key={k} style={{ height: 11, margin: "18px 0", background: "rgba(26,26,26,0.22)", width: `${64 + ((k * 37 + i * 11) % 34)}%` }} />)
            )}
          </div>
        );
      })}
      <Svg opacity={line}>
        <line x1={X0 - 60} x2={X1 + 120} y1={640} y2={640} stroke={INK} strokeWidth={6} strokeLinecap="round" />
        {[2016, 2018, 2019, 2020, 2022].map((y) => (
          <line key={y} x1={yearX(y)} x2={yearX(y)} y1={590} y2={654} stroke={INK} strokeWidth={5} />
        ))}
        <g opacity={ramp(f, b1 + 14, b1 + 26)}>
          <line x1={yearX(2023.45)} x2={yearX(2023.45)} y1={560} y2={700} stroke={RED} strokeWidth={8} />
          <T x={yearX(2023.45)} y={746} size={34} color={RED}>
            JUNE 2023
          </T>
        </g>
      </Svg>
      <Cap a={4} out={b0 - 4} text="ALMOST EVERY WARNING WAS WRITTEN DOWN" />
      <Cap a={b0 + 2} out={b1 - 4} text="REPORTS · LETTERS · DATA FILES" />
      <Cap a={b1 + 2} text="YEARS BEFORE THAT DIVE" />
    </Navy>
  );
};

/** 9: the post-mortem form; PROJECT: Titan writes in. */
const Shot9: React.FC = () => {
  const f = useCurrentFrame();
  const w = at(9, "S13:post-mortem");
  return (
    <Navy>
      <PostMortem
        p={ramp(f, 0, 12)}
        underline={ramp(f, w, w + 16)}
        y={500}
        fields={[
          { label: "PROJECT", value: "Titan submersible", p: ramp(f, 14, 44) },
          { label: "BUILT BY", value: "OceanGate", p: ramp(f, 40, 62) },
          { label: "OUTCOME", value: "" },
          { label: "ROOT CAUSE", value: "" },
        ]}
      />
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
