import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { toScreen } from "../../gimli/three/World";
import { sentenceEndFrame, shotByNumber } from "../data";
import { camAt, Ocean, Platform, SupportShip } from "../three/scenes";
import { colors, fonts } from "../theme";
import { CommentCard, DateType, Inset, PCard, SymptomCard } from "./bits";
import { COMMENT_END_FROM } from "../remind";
import { FAIL_M, MSG_V, MsgScene, SITE, ST_JOHNS } from "./ChA";
import { NtsbCover } from "./ChC";
import { at, beatAt, ramp, shotLen } from "./common";
import { Badge, BoltRing, Box, Bubble, C, Cap, Capsule, depthLineD, dX, dY, FadeIn, GeoMap, GOLD, HullSide, INK, mono, Navy, OK, OUT, PlotFrame, PostMortem, proj, QDoc, RED, Row, Seats, serif, ShipIcon, Stamp, Sticker, Svg, T, TagAt, Titanic, Town, WallSection } from "./kit";
import type { MapView } from "./kit";

/*
 * Chapters 10–13: shots 112–151 ("The last dive", "What the hull showed", "The experimental syndrome",
 * the end cards). Sensitivity: at shot 115 the capsule icon only fades to an outline and the frame holds
 * still; shot 123 shows one map dot, no debris; shot 134 is a line diagram of the wall that stops.
 * Shots 115, 124 and 134 carry no sound effects.
 */

const SRC = "NTSB · MIR-25-36";
const BLUE = "#63c3ff";

/** 112: June 18: a calm gray sea, the ship far off with the platform; the dome bolted at about 8:30. */
const Shot112: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(112);
  const b = beatAt(112, 0);
  const cam = camAt({ position: [-150, 12, 190], target: [25, 8, 0], fov: 30 }, { position: [-140, 12, 190], target: [25, 8, 0], fov: 30 }, L, f);
  return (
    <FadeIn n={14}>
      <Ocean mood="gray" camera={cam} frame={f}>
        <SupportShip frame={f} />
        <Platform position={[-50, 0, 0]} frame={f} amp={0.2} />
      </Ocean>
      <DateType text="JUNE 18, 2023" from={4} />
      <Inset x={1240} y={150} w={560} h={470} p={ramp(f, b, b + 12)} label="FRONT DOME · 18 BOLTS">
        <Navy>
          <Svg>
            <BoltRing x={960} y={520} r={190} filled={() => 1} />
          </Svg>
        </Navy>
      </Inset>
      <TagAt a={b + 4} y={176} text="~8:30 a.m. · DOME BOLTED" size={40} color={INK} />
    </FadeIn>
  );
};

/** A digital clock tag for the last dive. */
const Clock: React.FC<{ text: string; a?: number; red?: boolean }> = ({ text, a = 0, red }) => <TagAt a={a} x={1040} y={170} text={text} size={64} red={red} />;

/** 113: at nine, Titan left the platform and started down. */
const Shot113: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(113, "S143:left");
  const m = interpolate(f, [a, shotLen(113)], [0, 700], C);
  return (
    <Navy>
      <Svg>
        <MsgScene m={Math.max(40, m)} lineP={ramp(f, a + 10, a + 30)} id="m113" />
      </Svg>
      <Clock text="9:00 a.m." a={2} />
      <TagAt a={a} x={1040} y={300} text="DESCENT BEGINS" size={40} color={INK} />
    </Navy>
  );
};

/** 114: 10:47, about 11,000 ft: "dropping two weights". A normal step at that depth. */
const Shot114: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(114, 0);
  const t = at(114, "S144:eleven");
  const d = at(114, "S144:dropping");
  const m = interpolate(f, [0, d], [3050, FAIL_M], C);
  const x = dX(MSG_V, 0.5) + 30;
  const y1 = interpolate(f, [d, d + 60], [dY(MSG_V, m) - 50, dY(MSG_V, 0) + 80], C);
  return (
    <Navy>
      <Svg>
        <MsgScene m={m} id="m114">
          <Bubble x={x} y={y1} text="DROPPING TWO WEIGHTS" p={ramp(f, d, d + 8)} color={GOLD} />
        </MsgScene>
        <g opacity={ramp(f, b, b + 8)}>
          <Row x={1070} y={600} text="A NORMAL STEP AT THAT DEPTH" kind="check" mark={ramp(f, b + 4, b + 14)} size={34} />
        </g>
      </Svg>
      <Clock text="10:47 a.m." a={at(114, "S144:10:47")} />
      <TagAt a={t} x={1040} y={300} text="~11,000 FT" size={40} color={INK} />
      <TagAt a={d} x={1040} y={410} text="“DROPPING TWO WEIGHTS”" size={40} />
    </Navy>
  );
};

/** 115: after that, nothing. The icon fades to an outline; the frame holds still. No sound. */
const Shot115: React.FC = () => {
  const f = useCurrentFrame();
  const x = dX(MSG_V, 0.5) + 30;
  return (
    <Navy>
      <Svg>
        <MsgScene m={FAIL_M} outline={ramp(f, 14, 50)} id="m115">
          <Bubble x={x} y={dY(MSG_V, 0) + 80} text="DROPPING TWO WEIGHTS" color={GOLD} />
        </MsgScene>
      </Svg>
      <Clock text="10:47 a.m." />
      <TagAt a={at(115, "S146:nothing") - 2} x={1040} y={300} text="NO FURTHER MESSAGES" red size={48} />
    </Navy>
  );
};

/** 116: at first the crew assumed a communications problem. That had happened before. */
const Shot116: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(116, 0);
  const a = at(116, "S147:communications");
  const x = dX(MSG_V, 0.5) + 240;
  const y = dY(MSG_V, 0) + 190;
  return (
    <Navy>
      <Svg>
        <MsgScene m={FAIL_M} outline={1} lineP={0.4} id="m116">
          <g opacity={ramp(f, a - 4, a + 6)} fill="none" stroke={GOLD} strokeWidth={6} strokeLinecap="round">
            {[30, 54, 78].map((r) => (
              <path key={r} d={`M ${x + 70 - r * 0.7} ${y - 60 - r * 0.7} A ${r} ${r} 0 0 1 ${x + 70 + r * 0.7} ${y - 60 - r * 0.7}`} strokeDasharray="10 10" />
            ))}
          </g>
          <text x={x + 190} y={y - 80} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={90} fill={GOLD} opacity={ramp(f, a, a + 8)}>
            ?
          </text>
        </MsgScene>
        <g opacity={ramp(f, b, b + 8)}>
          <rect x={1040} y={420} width={760} height={300} rx={10} fill="#0c1020" stroke={INK} strokeWidth={4} />
          <T x={1070} y={470} size={28} anchor="start" color={GOLD}>
            EARLIER DIVES
          </T>
          {[0, 1, 2].map((i) => (
            <g key={i} opacity={ramp(f, b + 4 + i * 5, b + 10 + i * 5)}>
              <T x={1070} y={540 + i * 62} size={30} anchor="start">
                CONTACT LOST… CONTACT BACK
              </T>
            </g>
          ))}
        </g>
      </Svg>
      <TagAt a={4} x={1040} y={150} text="FIRST ASSUMED:" size={36} color={INK} />
      <TagAt a={a} x={1040} y={240} text="A COMMUNICATIONS PROBLEM" size={40} />
      <TagAt a={b} x={1040} y={760} text="IT HAD HAPPENED BEFORE" size={36} color={INK} />
    </Navy>
  );
};

/** 117: the plan: no contact for an hour, come back up. */
const Shot117: React.FC = () => {
  const f = useCurrentFrame();
  const b = at(117, "S149:come");
  return (
    <Navy>
      <Svg>
        <Box x={560} y={500} w={640} h={200} text="NO CONTACT" sub="FOR 60 MINUTES" p={ramp(f, 2, 12)} size={52} />
        <g opacity={ramp(f, b - 6, b + 2)} stroke={GOLD} strokeWidth={10} fill={GOLD} strokeLinecap="round">
          <line x1={910} x2={1040} y1={500} y2={500} />
          <path d="M 1070 500 l -34 -22 l 0 44 Z" />
        </g>
        <Box x={1390} y={500} w={560} h={200} text="COME UP" color={OK} p={ramp(f, b - 2, b + 8)} size={64} />
        <g opacity={ramp(f, b + 2, b + 12)} stroke={OK} strokeWidth={8} fill={OK} strokeLinecap="round">
          <line x1={1390} x2={1390} y1={370} y2={300} />
          <path d="M 1390 270 l -22 34 l 44 0 Z" />
        </g>
      </Svg>
      <Cap a={4} text="THE PLAN: NO CONTACT FOR 1 HOUR → COME UP" size={40} />
    </Navy>
  );
};

/** An analog clock face showing h:m. */
const Face: React.FC<{ x: number; y: number; r?: number; h: number; p?: number }> = ({ x, y, r = 170, h, p = 1 }) => {
  const ma = (h % 1) * 360 - 90;
  const ha = ((h % 12) / 12) * 360 - 90;
  const pt = (a: number, rr: number) => `${x + Math.cos((a * Math.PI) / 180) * rr} ${y + Math.sin((a * Math.PI) / 180) * rr}`;
  return (
    <g opacity={p}>
      <circle cx={x} cy={y} r={r} fill="#0c1020" stroke={INK} strokeWidth={7} />
      {Array.from({ length: 12 }, (_, i) => (
        <path key={i} d={`M ${pt(i * 30, r - 22)} L ${pt(i * 30, r - 6)}`} stroke={INK} strokeWidth={i % 3 ? 4 : 8} />
      ))}
      <path d={`M ${x} ${y} L ${pt(ha, r * 0.52)}`} stroke={INK} strokeWidth={12} strokeLinecap="round" />
      <path d={`M ${x} ${y} L ${pt(ma, r * 0.8)}`} stroke={GOLD} strokeWidth={8} strokeLinecap="round" />
      <circle cx={x} cy={y} r={12} fill={GOLD} />
    </g>
  );
};
const Sea2D: React.FC<{ x: number; w: number; y: number; h?: number }> = ({ x, w, y, h = 200 }) => (
  <g>
    <rect x={x} y={y} width={w} height={h} fill="#12305a" />
    <path d={Array.from({ length: 40 }, (_, i) => `${i ? "L" : "M"} ${x + (w * i) / 39} ${y + (i % 2 ? -4 : 4)}`).join(" ")} fill="none" stroke="#bfe0f2" strokeWidth={5} />
  </g>
);

/** 118: it should have surfaced around three in the afternoon. It didn't. */
const Shot118: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(118, "S150:three");
  const d = at(118, "S151");
  const h = interpolate(f, [4, a + 10], [11.8, 15], C);
  return (
    <Navy>
      <Svg>
        <Face x={420} y={470} h={h} />
        <Sea2D x={760} w={1000} y={560} />
        <ShipIcon x={980} y={550} s={1.6} />
        <g opacity={ramp(f, a, a + 10)}>
          <Capsule x={1440} y={566} s={1.8} outline={1} />
          <T x={1440} y={500} size={28} opacity={0.85}>
            EXPECTED HERE
          </T>
        </g>
      </Svg>
      <Cap a={a - 4} out={d - 2} text="EXPECTED AT THE SURFACE: ~3 p.m." />
      <Cap a={d} text="IT DIDN'T SURFACE" red />
    </Navy>
  );
};

/** 119: the rescue centers were called that evening. */
const Shot119: React.FC = () => {
  const f = useCurrentFrame();
  const phone = (x: number, p: number, label: string) => (
    <g opacity={p}>
      <circle cx={x} cy={470} r={90} fill="#0c1020" stroke={GOLD} strokeWidth={6} />
      <path d={`M ${x - 40} ${470 - 30} q 40 -34 80 0 l -14 18 l -18 -10 q -8 -4 -16 0 l -18 10 Z`} fill={GOLD} />
      <rect x={x - 34} y={470} width={68} height={40} rx={8} fill="none" stroke={GOLD} strokeWidth={6} />
      <T x={x} y={610} size={28}>
        {label}
      </T>
    </g>
  );
  return (
    <Navy>
      <Svg>
        <Face x={420} y={470} h={18 + 55 / 60} />
        {phone(1000, ramp(f, 8, 18), "RESCUE CENTER")}
        {phone(1400, ramp(f, 18, 28), "COAST GUARD")}
      </Svg>
      <Cap a={4} text="6:55 p.m. · RESCUE CENTERS CALLED" />
    </Navy>
  );
};

/** 120: no rescue vehicle was standing by. */
const Shot120: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <Sea2D x={160} w={1600} y={560} />
        <ShipIcon x={560} y={550} s={2.2} />
        <rect x={1000} y={380} width={520} height={170} rx={10} fill="none" stroke={RED} strokeWidth={6} strokeDasharray="16 12" opacity={ramp(f, 4, 14)} />
        <T x={1260} y={450} size={30} color={RED} opacity={ramp(f, 4, 14)}>
          RESCUE VEHICLE
        </T>
        <T x={1260} y={510} size={44} color={RED} opacity={ramp(f, 12, 22)}>
          NONE
        </T>
      </Svg>
      <Cap a={4} text="RESCUE VEHICLE STANDING BY: NONE" red />
    </Navy>
  );
};

/** 121: the Coast Guard's own guidance (paraphrased, and marked so). */
const Shot121: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(121, "S154:operators");
  return (
    <Navy>
      <QDoc title="Coast Guard guidance for passenger submersibles" sub="NVIC 05-93 · 1993" quote="Operators must have rescue resources ready." source={`PARAPHRASED · PER ${SRC}`} p={ramp(f, 0, 10)} hi={ramp(f, a, a + 50)} size={64} y={470} w={1280}>
        <div style={{ ...mono, fontSize: 24, letterSpacing: 4, color: colors.redBright, marginTop: 6 }}>(PARAPHRASED, NOT A QUOTE)</div>
      </QDoc>
    </Navy>
  );
};

/** A small aircraft icon (top view), nose toward +x. */
const PlaneIcon: React.FC<{ x: number; y: number; rot: number; s?: number }> = ({ x, y, rot, s = 1 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} fill={INK} stroke={OUT} strokeWidth={2}>
    <path d="M 34 0 L 16 -6 L 2 -6 L -10 -34 L -18 -34 L -12 -6 L -28 -6 L -34 -16 L -40 -16 L -36 0 L -40 16 L -34 16 L -28 6 L -12 6 L -18 34 L -10 34 L 2 6 L 16 6 Z" />
  </g>
);

/** 122: ships, planes and deep-sea robots from several countries had to be found and moved in. */
const Shot122: React.FC = () => {
  const f = useCurrentFrame();
  const v: MapView = { lon: -53, lat: 44, scale: 30 };
  const z = proj(v, ...SITE);
  const from: { lon: number; lat: number; plane?: boolean; d: number }[] = [
    { lon: -52.7, lat: 47.5, d: 0 },
    { lon: -63.5, lat: 44.6, d: 10 },
    { lon: -71, lat: 42.3, plane: true, d: 16 },
    { lon: -70, lat: 41.5, d: 24 },
    { lon: -36, lat: 50, d: 34 },
    { lon: -60, lat: 46.2, plane: true, d: 42 },
    { lon: -40, lat: 37, d: 50 },
  ];
  return (
    <Navy>
      <GeoMap view={v} world>
        {() => (
          <>
            <Town v={v} at={ST_JOHNS} text="NEWFOUNDLAND" dx={-250} dy={-34} size={26} />
            <circle cx={z[0]} cy={z[1]} r={14} fill={RED} stroke={OUT} strokeWidth={3} />
            <circle cx={z[0]} cy={z[1]} r={14 + 30 * ((f % 40) / 40)} fill="none" stroke={RED} strokeWidth={3} opacity={1 - (f % 40) / 40} />
            {from.map((s, i) => {
              const a = proj(v, s.lon, s.lat);
              const k = ramp(f, 6 + s.d, 80 + s.d) * (s.plane ? 0.93 : 0.86);
              const x = a[0] + (z[0] - a[0]) * k;
              const y = a[1] + (z[1] - a[1]) * k;
              const p = ramp(f, 4 + s.d, 12 + s.d);
              const ang = (Math.atan2(z[1] - a[1], z[0] - a[0]) * 180) / Math.PI;
              return (
                <g key={i} opacity={p}>
                  <line x1={a[0]} y1={a[1]} x2={x} y2={y} stroke={s.plane ? BLUE : GOLD} strokeWidth={4} strokeDasharray="10 9" opacity={0.8} />
                  {s.plane ? <PlaneIcon x={x} y={y} rot={ang} s={0.8} /> : <ShipIcon x={x} y={y} s={0.42} />}
                </g>
              );
            })}
          </>
        )}
      </GeoMap>
      <Cap a={4} text="SHIPS · PLANES · DEEP-SEA ROBOTS, FROM SEVERAL COUNTRIES" size={36} />
    </Navy>
  );
};

/** 123: June 22: found a few hundred meters from the Titanic's bow. One map dot; no debris drawn. */
const Shot123: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(123, "S156:found");
  const bw = at(123, "S156:few");
  return (
    <Navy>
      <Svg>
        <rect x={200} y={300} width={1520} height={520} fill="#0a1830" />
        <rect x={200} y={640} width={1520} height={180} fill="#2b2a2c" />
        <line x1={200} x2={1720} y1={640} y2={640} stroke="#7b705c" strokeWidth={5} />
        <Titanic x={700} y={640} w={620} />
        <T x={700} y={470} size={30} color="#8fa0b8">
          TITANIC
        </T>
        <g opacity={ramp(f, a, a + 8)}>
          <circle cx={1430} cy={628} r={15} fill={GOLD} stroke={OUT} strokeWidth={3} />
          <circle cx={1430} cy={628} r={15 + 26 * ((f % 30) / 30)} fill="none" stroke={GOLD} strokeWidth={3} opacity={1 - (f % 30) / 30} />
        </g>
        <g opacity={ramp(f, bw - 2, bw + 8)} stroke={INK} strokeWidth={4} fill="none">
          <path d="M 1012 700 L 1012 730 L 1430 730 L 1430 700" />
        </g>
        <T x={1221} y={780} size={30} opacity={ramp(f, bw, bw + 8)}>
          A FEW HUNDRED METERS
        </T>
        <T x={960} y={870} size={22} opacity={0.7}>
          SEA FLOOR · DIAGRAM, NOT TO SCALE
        </T>
      </Svg>
      <Cap a={4} text="JUNE 22 · FOUND NEAR THE TITANIC'S BOW" />
    </Navy>
  );
};

/** 124: one line fades up and holds (quiet: music only, 2 s after the last word). */
const Shot124: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(124, "S157:rescue");
  return (
    <Navy>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 120 }}>
        <div style={{ ...serif, fontSize: 104, letterSpacing: 4, color: colors.white, opacity: ramp(f, a - 4, a + 24), textAlign: "center" }}>A RESCUE WAS NEVER POSSIBLE</div>
        <div style={{ ...mono, fontSize: 28, letterSpacing: 4, color: "#9fb0c8", marginTop: 30, opacity: ramp(f, a + 30, a + 50) }}>THE INVESTIGATORS&apos; FINDING · {SRC}</div>
      </AbsoluteFill>
    </Navy>
  );
};

// =====================================================================
// What the hull showed
// =====================================================================

/** 125: the investigation: pieces of the hull, and offcuts from when the cylinder was made. */
const Shot125: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(125, "S159:pieces");
  const b = at(125, "S159:offcuts");
  const open = ramp(f, a - 24, a - 6);
  return (
    <Navy>
      <div style={{ opacity: 1 - open }}>
        <NtsbCover x={960} y={560} s={1.1} p={ramp(f, 0, 10)} />
      </div>
      <Svg opacity={open}>
        <g opacity={ramp(f, a - 6, a + 6)}>
          <rect x={220} y={330} width={680} height={420} rx={12} fill="#1a2238" stroke={INK} strokeWidth={5} />
          <WallSection x={560} y={420} w={480} lh={36} labels={0} />
          <T x={560} y={720} size={32} color={GOLD}>
            HULL PIECES
          </T>
        </g>
        <g opacity={ramp(f, b - 6, b + 6)}>
          <rect x={1020} y={330} width={680} height={420} rx={12} fill="#1a2238" stroke={INK} strokeWidth={5} />
          {[0, 1].map((i) => (
            <g key={i} transform={`translate(${1220 + i * 280} 520)`}>
              <ellipse rx={110} ry={110} fill="#262a32" stroke={INK} strokeWidth={5} />
              {[100, 90, 80].map((r) => (
                <ellipse key={r} rx={r} ry={r} fill="none" stroke="#8a7440" strokeWidth={2} />
              ))}
              <ellipse rx={70} ry={70} fill="#1a2238" stroke={INK} strokeWidth={5} />
            </g>
          ))}
          <T x={1360} y={720} size={32} color={GOLD}>
            MANUFACTURING OFFCUTS
          </T>
        </g>
      </Svg>
      <Cap a={4} text={f < a - 10 ? "THE INVESTIGATION" : "HULL PIECES · MANUFACTURING OFFCUTS"} y={40} />
    </Navy>
  );
};

/** 126: voids in the glue between the layers. */
const Shot126: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <WallSection y={300} voids={ramp(f, 6, 40)} glueHi={0.5 * ramp(f, 4, 16)} />
      </Svg>
      <Cap a={4} text="VOIDS IN THE GLUE" />
    </Navy>
  );
};

/** 127: porosity, which made each layer thicker than designed. */
const Shot127: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(127, "S161:thicker");
  const y3 = 300 + 2 * 90;
  return (
    <Navy>
      <Svg>
        <WallSection y={300} x={860} pores={ramp(f, 4, 30)} labels={0} />
        <g opacity={ramp(f, a - 4, a + 8)}>
          <line x1={310} x2={1410} y1={y3 + 6} y2={y3 + 6} stroke={OK} strokeWidth={3} strokeDasharray="12 8" />
          <line x1={310} x2={1410} y1={y3 + 74} y2={y3 + 74} stroke={OK} strokeWidth={3} strokeDasharray="12 8" />
          <g stroke={GOLD} strokeWidth={6} fill="none">
            <path d={`M 1430 ${y3} L 1470 ${y3} M 1450 ${y3} L 1450 ${y3 + 80} M 1430 ${y3 + 80} L 1470 ${y3 + 80}`} />
          </g>
          <T x={1490} y={y3 + 30} size={28} anchor="start" color={GOLD}>
            MEASURED
          </T>
          <T x={1490} y={y3 + 68} size={28} anchor="start" color={GOLD}>
            1.019–1.033 in
          </T>
          <T x={1490} y={y3 + 130} size={28} anchor="start" color={OK}>
            DESIGNED
          </T>
          <T x={1490} y={y3 + 168} size={28} anchor="start" color={OK}>
            0.9975 in
          </T>
        </g>
      </Svg>
      <Cap a={4} text={f < a ? "POROSITY" : "POROSITY · LAYERS THICKER THAN DESIGNED"} />
    </Navy>
  );
};

/** 128: too thick for its titanium rings; the outside was trimmed to fit. */
const Shot128: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(128, "S162:fit");
  const t = at(128, "S162:trimmed");
  const bump = interpolate(f, [a - 16, a, a + 10], [0, 1, 0.8], C);
  const trim = ramp(f, t - 6, t + 14);
  const inn = ramp(f, t + 16, t + 40);
  const wx = 300 + 250 * bump * (1 - inn) + inn * 430;
  const th = 215 - 15 * trim; // wall thickness (px): 5.17 in → 5 in
  return (
    <Navy>
      <Svg>
        {/* titanium ring with its channel */}
        <path d="M 1150 330 L 1560 330 L 1560 730 L 1150 730 L 1150 630 L 1380 630 L 1380 430 L 1150 430 Z" fill={colors.titanium} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
        <T x={1470} y={540} size={30} color={OUT}>
          RING
        </T>
        <g stroke={OK} strokeWidth={5} fill="none">
          <path d="M 1110 430 L 1130 430 M 1120 430 L 1120 630 M 1110 630 L 1130 630" />
        </g>
        <T x={1100} y={390} size={30} color={OK} anchor="end">
          CHANNEL: 5 in
        </T>
        {/* the wall end */}
        <g transform={`translate(${wx} 0)`}>
          <rect x={0} y={630 - th} width={640} height={th} fill="#262a32" stroke={INK} strokeWidth={5} />
          {[1, 2, 3, 4].map((i) => (
            <line key={i} x1={0} x2={640} y1={630 - (th * i) / 5 + (i > 0 ? 0 : 0)} y2={630 - (th * i) / 5} stroke="#8a7440" strokeWidth={4} />
          ))}
          <rect x={0} y={630 - 215} width={640} height={15} fill={RED} opacity={(1 - trim) * ramp(f, a, a + 8)} />
          <T x={320} y={630 - th / 2 + 12} size={34} color={trim > 0.9 ? OK : GOLD}>
            {trim > 0.9 ? "TRIMMED TO 5 in" : "WALL END: 5.17 in"}
          </T>
        </g>
      </Svg>
      <Cap a={4} out={t - 8} text="TOO THICK FOR ITS RINGS" />
      <Cap a={t - 4} text="TOO THICK FOR ITS RINGS · TRIMMED TO FIT" />
    </Navy>
  );
};

/** 129: wrinkles in the fibers; some ground flat with a grinder. */
const Shot129: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(129, 0);
  const g = at(129, "S164:ground");
  const cut = ramp(f, g, g + 40);
  const X0 = 360;
  const W = 1200;
  const YT = 360;
  const H = 300;
  const wr = (u: number, k: number) => 60 * Math.exp(-(((u - 0.5) / 0.09) ** 2)) * (0.35 + 0.65 * k);
  const gx = X0 + W * (0.3 + 0.4 * cut);
  return (
    <Navy>
      <Svg>
        <defs>
          <clipPath id="s129c">
            <rect x={X0} y={YT} width={W} height={H} />
          </clipPath>
        </defs>
        <rect x={X0} y={YT} width={W} height={H} fill="#262a32" stroke={INK} strokeWidth={5} />
        <g clipPath={cut > 0.02 ? "url(#s129c)" : undefined}>
          {Array.from({ length: 9 }, (_, i) => {
            const k = 1 - i / 9;
            const d = Array.from({ length: 81 }, (_, q) => {
              const u = q / 80;
              return `${q ? "L" : "M"} ${X0 + W * u} ${YT + 20 + i * 32 - wr(u, k)}`;
            }).join(" ");
            return <path key={i} d={d} fill="none" stroke={i < 3 ? GOLD : "#7d8798"} strokeWidth={5} opacity={ramp(f, 2 + i, 12 + i)} />;
          })}
        </g>
        {/* the part of the wrinkle above the surface, until it is ground away */}
        {cut < 0.98 ? (
          <g opacity={ramp(f, 6, 16)}>
            <path d={Array.from({ length: 41 }, (_, q) => `${q ? "L" : "M"} ${X0 + W * (0.36 + 0.28 * (q / 40))} ${YT - Math.max(0, wr(0.36 + 0.28 * (q / 40), 1) - 20)}`).join(" ")} fill="#262a32" stroke={INK} strokeWidth={5} opacity={X0 + W * 0.64 > gx ? 1 - cut : 0} />
          </g>
        ) : null}
        <T x={960} y={YT + H + 50} size={28} opacity={0.85}>
          ONE LAYER, CLOSE UP (DIAGRAM)
        </T>
        <g opacity={ramp(f, b, b + 8) * (1 - ramp(f, g + 46, g + 56))}>
          <circle cx={gx} cy={YT - 74} r={72} fill="#3a4050" stroke={INK} strokeWidth={6} />
          <circle cx={gx} cy={YT - 74} r={18} fill="#9aa3ad" stroke={OUT} strokeWidth={4} />
          {[0, 1, 2, 3].map((i) => (
            <line key={i} x1={gx + Math.cos(f / 2 + i * 1.57) * 24} y1={YT - 74 + Math.sin(f / 2 + i * 1.57) * 24} x2={gx + Math.cos(f / 2 + i * 1.57) * 64} y2={YT - 74 + Math.sin(f / 2 + i * 1.57) * 64} stroke="#6a7590" strokeWidth={5} />
          ))}
          <rect x={gx + 40} y={YT - 190} width={170} height={50} rx={10} fill="#59616c" stroke={INK} strokeWidth={5} transform={`rotate(-24 ${gx} ${YT - 74})`} />
        </g>
        <g opacity={ramp(f, g + 30, g + 44)}>
          {Array.from({ length: 7 }, (_, i) => (
            <circle key={i} cx={X0 + W * (0.41 + i * 0.03)} cy={YT + 3} r={7} fill={RED} stroke={OUT} strokeWidth={2} />
          ))}
          <T x={960} y={YT - 30} size={30} color={RED}>
            CUT FIBER ENDS
          </T>
        </g>
      </Svg>
      <Cap a={4} out={b - 4} text="WRINKLES IN THE FIBERS" />
      <Cap a={b} text="SOME GROUND FLAT WITH A GRINDER" />
    </Navy>
  );
};

/** 130–131: two of the glue joints had come apart (1–2 and 3–4); one showed rubbing and wear. */
const Joints: React.FC<{ stage: 0 | 1 }> = ({ stage }) => {
  const f = useCurrentFrame();
  const a = stage === 0 ? at(130, "S165:two") : 0;
  const o = stage === 0 ? ramp(f, a, a + 26) : 1;
  const b = stage === 1 ? beatAt(131, 0) : 9999;
  const r = stage === 1 ? ramp(f, at(131, "S166:rubbing") - 4, at(131, "S166:rubbing") + 20) : 0;
  return (
    <Navy>
      <Svg>
        <WallSection y={300} nums={1} gaps={[
          { joint: 1, open: 0.7 * o, at: 0.42, sd: 0.2 },
          { joint: 3, open: 0.55 * o, at: 0.6, sd: 0.18 },
        ]} rub={r} />
        <g opacity={o}>
          <T x={250} y={300 + 4 * 90 + 10} size={28} color={GOLD} anchor="end">
            1–2
          </T>
          <T x={250} y={300 + 2 * 90 + 10} size={28} color={GOLD} anchor="end">
            3–4
          </T>
        </g>
        {stage === 1 ? (
          <g opacity={r}>
            <path d="M 700 846 L 780 690" stroke="#ff9d6b" strokeWidth={5} fill="none" />
            <T x={700} y={884} size={32} color="#ff9d6b">
              RUB MARKS IN JOINT 1–2
            </T>
          </g>
        ) : null}
      </Svg>
      {stage === 0 ? <Cap a={a} text="2 GLUE JOINTS HAD COME APART" /> : null}
      {stage === 1 ? <Cap a={4} out={b - 4} text="RUBBING AND WEAR" /> : null}
      {stage === 1 ? <Cap a={b} text="THERE FOR A WHILE" red /> : null}
      <TagAt a={0} x={80} y={150} text="LAYERS NUMBERED FROM THE INSIDE" size={24} color={INK} />
    </Navy>
  );
};

/** 132–133: the probable cause; strength and durability never established. */
const Cause: React.FC<{ stage: 0 | 1 }> = ({ stage }) => {
  const f = useCurrentFrame();
  const a = stage === 0 ? at(132, "S168:oceangate's") : -99;
  const s1 = stage === 1 ? at(133, "S168:strong") : 9999;
  const s2 = stage === 1 ? at(133, "S168:long") : 9999;
  return (
    <Navy>
      <QDoc title="Probable cause" sub={SRC} quote="“OceanGate’s inadequate engineering process”" p={stage === 0 ? ramp(f, 0, 10) : 1} hi={ramp(f, a, a + 50)} size={62} y={stage === 0 ? 470 : 470 - 150 * ramp(f, 0, 14)} before={1} after={0} w={1280} rot={-0.5}>
        {stage === 1 ? (
          <div style={{ marginTop: 18, opacity: ramp(f, 4, 14) }}>
            {[
              ["ACTUAL STRENGTH", s1],
              ["DURABILITY", s2],
            ].map(([l, c]) => (
              <div key={l as string} style={{ display: "flex", alignItems: "baseline", gap: 24, borderBottom: "2px solid rgba(26,26,26,0.35)", padding: "12px 0" }}>
                <div style={{ ...mono, fontSize: 30, letterSpacing: 3, color: "#5a4a30", width: 420 }}>{l}</div>
                <div style={{ ...mono, fontSize: 40, letterSpacing: 3, color: colors.redBright, opacity: ramp(f, (c as number) - 2, (c as number) + 8) }}>NOT ESTABLISHED</div>
              </div>
            ))}
          </div>
        ) : null}
      </QDoc>
    </Navy>
  );
};

/** 134: the damaged layers buckled: a slow line diagram of the wall that stops. No sound. */
const Shot134: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <WallSection
          y={300}
          squeeze={1}
          frame={0}
          gaps={[
            { joint: 1, open: 0.7, at: 0.42, sd: 0.2 },
            { joint: 3, open: 0.55, at: 0.6, sd: 0.18 },
          ]}
          bow={0.55 * ramp(f, 6, 60)}
        />
      </Svg>
      <Cap a={4} text="THE DAMAGED LAYERS BUCKLED" />
      <TagAt a={0} x={80} y={150} text="DIAGRAM OF THE WALL" size={24} color={INK} />
    </Navy>
  );
};

// =====================================================================
// The experimental syndrome
// =====================================================================

/** 135: the diagnosis. */
const Shot135: React.FC = () => {
  const f = useCurrentFrame();
  const b0 = beatAt(135, 0);
  const b1 = beatAt(135, 1);
  const e = at(135, "S171:experimental");
  return (
    <Navy>
      <PostMortem
        p={ramp(f, 0, 12)}
        underline={1}
        y={500}
        fields={[
          { label: "PROJECT", value: "Titan submersible", p: 1 },
          { label: "DIAGNOSIS", value: "The experimental syndrome", p: ramp(f, Math.min(b0, e) , e + 30), color: colors.redBright },
          { label: "SYMPTOMS", value: "1 ____   2 ____   3 ____   4 ____", p: ramp(f, b1 - 2, b1 + 20) },
        ]}
      />
    </Navy>
  );
};

/** A symptom card shot: the number on its word, the text on the sentence after it. */
const Symptom: React.FC<{ shot: number; n: number; text: string; cue: string }> = ({ shot, n, text, cue }) => {
  const f = useCurrentFrame();
  const a = at(shot, cue);
  return (
    <Navy>
      <SymptomCard n={n} text={text} p={ramp(f, 0, 8)} textP={ramp(f, a - 2, a + 10)} />
    </Navy>
  );
};

/** 137: two labels. */
const Shot137: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(137, "S175");
  const b = at(137, "S176");
  return (
    <Navy>
      <Sticker x={720} y={400} text="EXPERIMENTAL" p={ramp(f, a, a + 6)} size={84} />
      <Sticker x={1160} y={620} text="MISSION SPECIALIST" p={ramp(f, b, b + 6)} rot={4} size={84} color="#f4efe2" />
    </Navy>
  );
};

/** 138: the water doesn't read labels. */
const Shot138: React.FC = () => {
  const f = useCurrentFrame();
  const arrows = Array.from({ length: 14 }, (_, i) => {
    const a = (i / 14) * Math.PI * 2 + 0.2;
    const rx = 560 + 10 * Math.sin(f / 8 + i);
    const ry = 300 + 10 * Math.sin(f / 8 + i);
    const x2 = 960 + Math.cos(a) * rx;
    const y2 = 520 + Math.sin(a) * ry;
    const x1 = 960 + Math.cos(a) * (rx + 110);
    const y1 = 520 + Math.sin(a) * (ry + 110);
    return (
      <g key={i}>
        <line x1={x1} y1={y1} x2={x2} y2={y2} stroke={BLUE} strokeWidth={9} strokeLinecap="round" />
        <path d={`M ${x2 - Math.cos(a) * 16} ${y2 - Math.sin(a) * 16} L ${x2 + Math.cos(a - 0.5) * 26} ${y2 + Math.sin(a - 0.5) * 26} L ${x2 + Math.cos(a + 0.5) * 26} ${y2 + Math.sin(a + 0.5) * 26} Z`} fill={BLUE} />
      </g>
    );
  });
  return (
    <Navy>
      <AbsoluteFill style={{ background: "rgba(29,79,128,0.35)" }} />
      <Svg>
        <HullSide x={960} y={520} s={2.1} />
        <g opacity={ramp(f, 4, 16)}>{arrows}</g>
      </Svg>
      <Sticker x={860} y={470} text="EXPERIMENTAL" p={1} size={34} />
      <Sticker x={1060} y={580} text="MISSION SPECIALIST" p={1} rot={4} size={34} color="#f4efe2" />
      <Cap a={4} text="THE WATER DOESN'T READ LABELS" />
    </Navy>
  );
};

/** 140: failed models → new method → straight to full size (the test box is skipped). */
const Shot140: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(140, "S180:failed");
  const b = at(140, "S180:method");
  const c = at(140, "S180:straight");
  const skip = ramp(f, c, c + 20);
  return (
    <Navy>
      <Svg>
        <Box x={300} y={560} w={380} h={150} text="MODELS" sub="FAILED" color={RED} p={ramp(f, a - 8, a + 2)} size={44} />
        <Box x={780} y={560} w={380} h={150} text="NEW" sub="METHOD" p={ramp(f, b - 4, b + 6)} size={44} />
        <g opacity={ramp(f, b + 4, b + 14)}>
          <rect x={1070} y={485} width={300} height={150} rx={12} fill="none" stroke="#7d8aa5" strokeWidth={5} strokeDasharray="14 10" />
          <T x={1220} y={552} size={36} color="#7d8aa5">
            TEST A
          </T>
          <T x={1220} y={598} size={36} color="#7d8aa5">
            MODEL
          </T>
        </g>
        <Box x={1640} y={560} w={380} h={150} text="FULL SIZE" color={GOLD} p={ramp(f, c + 10, c + 20)} size={44} />
        <g opacity={ramp(f, b - 6, b)} stroke={INK} strokeWidth={8} fill={INK}>
          <line x1={500} x2={560} y1={560} y2={560} />
          <path d="M 586 560 l -28 -18 l 0 36 Z" />
        </g>
        <path d="M 800 470 Q 1220 220 1620 470" fill="none" stroke={GOLD} strokeWidth={10} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - skip} />
        <path d="M 1640 484 l -40 -8 l 22 -30 Z" fill={GOLD} opacity={ramp(f, c + 16, c + 22)} />
        <T x={1220} y={300} size={36} color={GOLD} opacity={ramp(f, c + 6, c + 16)}>
          STRAIGHT TO FULL SIZE
        </T>
      </Svg>
      <Cap a={4} text="FAILED MODELS → NEW METHOD → FULL SIZE" />
    </Navy>
  );
};

/** 142: never seen it fail = can't recognize failing. */
const Shot142: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(142, "S183:failing");
  return (
    <Navy>
      <Svg>
        <PlotFrame x={220} y={300} w={640} h={380} xl="DEPTH →" title="LIVE DATA">
          {[0, 1, 2].map((i) => (
            <path key={i} d={depthLineD(220, 300, 640, 380, 0.78, i === 2 ? 14 : 0, i * 4)} fill="none" stroke={i === 2 ? GOLD : BLUE} strokeWidth={5} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, 4 + i * 10, 34 + i * 10)} />
          ))}
        </PlotFrame>
        <g opacity={ramp(f, a - 10, a)}>
          <rect x={1060} y={300} width={640} height={380} fill="none" stroke={RED} strokeWidth={6} strokeDasharray="16 12" />
          <T x={1380} y={270} size={30} color={RED}>
            WHAT FAILING LOOKS LIKE
          </T>
          <text x={1380} y={540} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={150} fill={RED}>
            ?
          </text>
          <T x={1380} y={640} size={24} color={RED}>
            NEVER TESTED TO FAILURE
          </T>
        </g>
      </Svg>
      <Cap a={4} text="NEVER SEEN IT FAIL = CAN'T RECOGNIZE FAILING" size={40} />
    </Navy>
  );
};

/** 144: the inspector, the engineer, the letter-signers. */
const Shot144: React.FC = () => {
  const f = useCurrentFrame();
  const cues = [at(144, "S186"), at(144, "S187"), at(144, "S188")];
  const L = shotLen(144);
  const names = ["THE INSPECTOR", "THE ENGINEER", "THE LETTER-SIGNERS"];
  const titles = ["DIRECTOR OF\nMARINE OPERATIONS", "DIRECTOR OF\nENGINEERING", "DOZENS FROM\nTHE INDUSTRY"];
  const cur = cues.filter((c) => f >= c).length - 1;
  return (
    <Navy>
      {titles.map((t, i) => {
        const end = i < 2 ? cues[i + 1] : L + 30;
        const inn = ramp(f, cues[i], cues[i] + 6);
        const out = ramp(f, end - 8, end + 4);
        return inn > 0.001 && out < 0.999 ? <Badge key={i} x={960 + out * 1500} y={520} s={1.25} title={t} org={i === 2 ? "SUBMERSIBLE INDUSTRY · 2018 LETTER" : undefined} p={inn} rot={-3 + out * 12} dim={out} /> : null;
      })}
      {cur >= 0 ? <Cap a={cues[cur]} text={names[cur]} size={52} /> : null}
    </Navy>
  );
};

const SYMPTOMS = ["Rename the risk instead of reducing it", "Test the idea, not the thing you built", "Sensors with no baseline", "The people who said stop are the ones who left"];
/** 145: underneath all four, one sentence. */
const Shot145: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(145, "S189:one");
  return (
    <Navy>
      {SYMPTOMS.map((t, i) => (
        <SymptomCard key={i} n={i + 1} text={t} s={0.46} y={200 + i * 132 + (1 - ramp(f, i * 4, 10 + i * 4)) * 60} p={ramp(f, i * 4, 10 + i * 4)} />
      ))}
      <Svg>
        <line x1={380} x2={380 + 1160 * ramp(f, a - 10, a + 10)} y1={760} y2={760} stroke={colors.redBright} strokeWidth={10} strokeLinecap="round" />
        <T x={960} y={830} size={40} opacity={ramp(f, a, a + 10)}>
          UNDERNEATH ALL FOUR: ONE SENTENCE
        </T>
      </Svg>
    </Navy>
  );
};

/** The sentence, large. `stamp` = frame the NOT A TEST PLAN stamp lands (undefined: none). */
const Sentence: React.FC<{ stamp?: number; p?: number }> = ({ stamp, p = 1 }) => (
  <>
    <PCard x={960} y={470} w={1500} p={p} rot={-1} pad="50px 60px 40px">
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontStyle: "italic", fontSize: 104, lineHeight: 1.1 }}>“Let’s dive again and see what happens.”</div>
      <div style={{ ...mono, fontSize: 24, letterSpacing: 3, color: "#5a4a30", marginTop: 24 }}>THE CEO, AFTER DIVE 80 · QUOTED IN {SRC}</div>
    </PCard>
    {stamp !== undefined ? <Stamp text="NOT A TEST PLAN" at={stamp} x={1250} y={650} size={84} rot={-6} color={colors.redBright} /> : null}
  </>
);

/** 148: a test plan is how you find out before people are on board. */
const Shot148: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(148, "S192:before");
  const steps = ["MODEL", "TEST TO FAILURE", "KNOW THE LIMITS"];
  return (
    <Navy>
      <Svg>
        {steps.map((t, i) => (
          <g key={t}>
            <Box x={220 + i * 370} y={480} w={330} h={130} text={t} size={26} p={ramp(f, 2 + i * 8, 10 + i * 8)} color={OK} />
            <g opacity={ramp(f, 8 + i * 8, 14 + i * 8)} stroke={INK} strokeWidth={7} fill={INK}>
              <line x1={392 + i * 370} x2={412 + i * 370} y1={480} y2={480} />
              <path d={`M ${432 + i * 370} 480 l -22 -15 l 0 30 Z`} />
            </g>
          </g>
        ))}
        <g opacity={ramp(f, a - 4, a + 8)}>
          <rect x={1340} y={390} width={500} height={200} rx={12} fill="#121a33" stroke={GOLD} strokeWidth={5} />
          <Seats x={1590} y={510} s={0.55} gap={150} />
          <T x={1590} y={640} size={30} color={GOLD}>
            PEOPLE: LAST
          </T>
        </g>
      </Svg>
      <Cap a={4} text="A TEST PLAN: FIND OUT BEFORE PEOPLE ARE ON BOARD" size={38} />
    </Navy>
  );
};

// =====================================================================
// End cards
// =====================================================================

/** The calm sea at dusk, an empty horizon. g = frames since shot 149 began. */
const DuskSea: React.FC<{ g: number; children?: React.ReactNode }> = ({ g, children }) => {
  const cam = camAt({ position: [0, 7, 120], target: [0, 12, 0], fov: 36 }, { position: [0, 7, 104], target: [0, 12, 0], fov: 36 }, 900, g);
  const horizon = toScreen(cam, [0, 0, -8000])[1];
  return (
    <AbsoluteFill>
      <Ocean mood="dusk" camera={cam} frame={g} />
      <div style={{ position: "absolute", left: 660, width: 600, top: horizon, height: 420, background: "radial-gradient(ellipse 50% 100% at 50% 0%, rgba(255,200,140,0.35) 0%, rgba(255,190,130,0.1) 45%, rgba(255,190,130,0) 100%)" }} />
      {children}
    </AbsoluteFill>
  );
};
const shadow = "0 4px 18px rgba(0,0,0,0.6)";

/** 149: Titan. June 18, 2023. In memory of the five people on board. */
const Shot149: React.FC = () => {
  const f = useCurrentFrame();
  const d = at(149, "S194");
  const m = at(149, "S195");
  return (
    <AbsoluteFill style={{ opacity: ramp(f, 0, 16) }}>
      <DuskSea g={f}>
        <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 150 }}>
          <div style={{ background: colors.parchment, padding: "22px 80px", boxShadow: "14px 16px 0 rgba(0,0,0,0.35)", opacity: ramp(f, at(149, "S193") - 4, at(149, "S193") + 10) }}>
            <div style={{ ...serif, fontSize: 84, color: colors.ink, letterSpacing: 10 }}>TITAN</div>
          </div>
          <div style={{ ...mono, fontSize: 44, color: colors.white, letterSpacing: 6, marginTop: 44, textShadow: shadow, opacity: ramp(f, d - 2, d + 12) }}>JUNE 18, 2023</div>
          <div style={{ ...serif, fontSize: 54, color: colors.white, letterSpacing: 3, marginTop: 44, textShadow: shadow, opacity: ramp(f, m - 2, m + 14), whiteSpace: "nowrap" }}>IN MEMORY OF THE FIVE PEOPLE ON BOARD</div>
        </AbsoluteFill>
      </DuskSea>
    </AbsoluteFill>
  );
};

/** 150: like and subscribe, with clicks on the narration's words. */
const Shot150: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(150);
  const sub = at(150, "S197:subscribe");
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: interpolate(f, [0, 6, d - 8, d], [0, 1, 1, 0], C) }}>
        <LikeSubscribe g={f + 14} clicks={[at(150, "S197:like") + 14, sub + 14, sub + 30]} title="WORTH YOUR TIME?" />
      </AbsoluteFill>
    </Navy>
  );
};

/** 151: the comment card, in its own hold after "please like and subscribe" (comment.mp3 is placed by TitanVideo). */
const Shot151: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(151);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: interpolate(f, [0, 6, d - 10, d], [0, 1, 1, 0], C) }}>
        <CommentCard g={f - (COMMENT_END_FROM - shotByNumber(151).from)} />
      </AbsoluteFill>
    </Navy>
  );
};

/** 152: thanks for watching; then quiet end-screen space while the music fades. */
const Shot152: React.FC = () => {
  const f = useCurrentFrame();
  const end = shotLen(152);
  const g = f + shotByNumber(152).from - shotByNumber(149).from;
  const thanks = at(152, "S198");
  const out = ramp(f, thanks + 80, thanks + 120);
  return (
    <AbsoluteFill style={{ opacity: interpolate(f, [0, 12, end - 70, end - 10], [0, 1, 1, 0], C) }}>
      <DuskSea g={g}>
        <AbsoluteFill style={{ background: "rgba(5,8,20,0.25)", opacity: out }} />
        <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 220, opacity: 1 - out }}>
          <div style={{ ...serif, fontSize: 64, color: colors.white, letterSpacing: 4, textShadow: shadow, opacity: ramp(f, thanks, thanks + 12) }}>THANKS FOR WATCHING</div>
        </AbsoluteFill>
      </DuskSea>
    </AbsoluteFill>
  );
};

const stampAt = () => sentenceEndFrame(191) - shotByNumber(147).from + 2;

export const CHE: Record<number, React.FC> = {
  112: Shot112,
  113: Shot113,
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
  130: () => <Joints stage={0} />,
  131: () => <Joints stage={1} />,
  132: () => <Cause stage={0} />,
  133: () => <Cause stage={1} />,
  134: Shot134,
  135: Shot135,
  136: () => <Symptom shot={136} n={1} text={SYMPTOMS[0]} cue="S174" />,
  137: Shot137,
  138: Shot138,
  139: () => <Symptom shot={139} n={2} text={SYMPTOMS[1]} cue="S179" />,
  140: Shot140,
  141: () => <Symptom shot={141} n={3} text={SYMPTOMS[2]} cue="S182" />,
  142: Shot142,
  143: () => <Symptom shot={143} n={4} text={SYMPTOMS[3]} cue="S185" />,
  144: Shot144,
  145: Shot145,
  146: () => {
    const f = useCurrentFrame();
    return (
      <Navy>
        <Sentence p={ramp(f, 0, 8)} />
      </Navy>
    );
  },
  147: () => (
    <Navy>
      <Sentence stamp={stampAt()} />
    </Navy>
  ),
  148: Shot148,
  149: Shot149,
  150: Shot150,
  151: Shot151,
  152: Shot152,
};
