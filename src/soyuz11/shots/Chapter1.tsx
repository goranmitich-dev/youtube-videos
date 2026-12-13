import React from "react";
import { geoMercator, geoPath } from "d3-geo";
import type { FeatureCollection, Geometry } from "geojson";
import { feature } from "topojson-client";
import type { GeometryCollection, Topology } from "topojson-specification";
import world from "world-atlas/countries-50m.json";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { ParchmentCard, useEnter } from "../../grid/ui";
import { Doc } from "../../surfside/shots/cards";
import { camAt, LandedCapsule, OrbitScene, orbit, Parachute, Soyuz, SoyuzFlying, SteppeScene, Figure, Helicopter } from "../three/scenes";
import { colors, fonts } from "../theme";
import { at, beatAt, ramp, shotLen, TopTag, Typewriter } from "./common";
import { CapsuleCut, INK, Navy, OUT, Struck } from "./parts";

/** Date typed top-left, then the place (gold). */
export const PlaceDate: React.FC<{ date: string; place?: string; placeFrom?: number }> = ({ date, place, placeFrom = 30 }) => {
  const p = useEnter(2);
  const q = useEnter(placeFrom);
  return (
    <div style={{ position: "absolute", top: 80, left: 80, opacity: p, background: "rgba(0,0,0,0.72)", border: "1px solid rgba(255,255,255,0.25)", padding: "12px 26px", color: colors.white }}>
      <Typewriter text={date} from={6} perChar={2} style={{ fontSize: 40, letterSpacing: 4 }} />
      {place ? <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 4, opacity: q, marginTop: 4, color: colors.gold }}>{place}</div> : null}
    </div>
  );
};

/** 1: pre-dawn steppe, slow drift; the date types on. */
const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-30, 3.2, 40], target: [0, 4, -60], fov: 42 }, { position: [-24, 3.0, 34], target: [4, 4, -60], fov: 42 }, shotLen(1), f);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ opacity: ramp(f, 0, 18) }}>
        <SteppeScene camera={cam} light={0.7} />
      </AbsoluteFill>
      <PlaceDate date="JUNE 30, 1971" />
    </AbsoluteFill>
  );
};

// ---------- Kazakhstan map ----------

const topo = world as unknown as Topology<{ countries: GeometryCollection<{ name: string }> }>;
const countries = (feature(topo, topo.objects.countries) as FeatureCollection<Geometry, { name: string }>).features;
const KZ = countries.find((c) => c.properties.name === "Kazakhstan")!;
const proj = geoMercator().fitExtent([[360, 250], [1560, 820]], KZ);
const mapPath = geoPath(proj);
const LAND = countries.map((c) => ({ name: c.properties.name, d: mapPath(c) ?? "" })).filter((c) => c.d.length > 0);
/** Landing site: about 90 km southwest of Karazhal (approx. 47.4°N, 70.1°E). */
const SITE = proj([70.1, 47.4]) as [number, number];
const KARAZHAL = proj([70.8, 48.0]) as [number, number];

/** 2: inset map of Kazakhstan; pin at the landing site; 04:16 local. */
const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  const pin = useEnter(20);
  const clock = useEnter(44);
  return (
    <Navy>
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: ramp(f, 0, 12) }}>
        {LAND.map((c) => (
          <path key={c.name} d={c.d} fill={c.name === "Kazakhstan" ? "#3c4a3a" : "#1c2638"} stroke={c.name === "Kazakhstan" ? colors.gold : "rgba(233,241,251,0.25)"} strokeWidth={c.name === "Kazakhstan" ? 4 : 1.5} />
        ))}
        <text x={proj([58.5, 49.6])![0]} y={proj([58.5, 49.6])![1]} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={34} fill={INK} opacity={0.55} letterSpacing={8}>
          KAZAKH SSR
        </text>
        <g opacity={pin}>
          <circle cx={KARAZHAL[0]} cy={KARAZHAL[1]} r={7} fill={INK} />
          <text x={KARAZHAL[0] + 16} y={KARAZHAL[1] - 10} fontFamily={fonts.mono} fontWeight={600} fontSize={24} fill={INK} letterSpacing={2}>
            KARAZHAL
          </text>
          <circle cx={SITE[0]} cy={SITE[1]} r={14 + 30 * (1 - pin)} fill="none" stroke={colors.gold} strokeWidth={5} opacity={pin} />
          <circle cx={SITE[0]} cy={SITE[1]} r={9} fill={colors.gold} stroke={OUT} strokeWidth={3} />
        </g>
      </svg>
      <div style={{ position: "absolute", left: SITE[0], top: SITE[1] + 40, translate: "-50% 0", opacity: pin, background: colors.parchment, border: `2px solid ${OUT}`, padding: "6px 16px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 3, color: colors.ink, whiteSpace: "nowrap", boxShadow: "6px 7px 0 rgba(0,0,0,0.4)" }}>
        LANDING SITE
      </div>
      <TopTag from={4}>KAZAKH STEPPE · 04:16 LOCAL</TopTag>
      <div style={{ position: "absolute", right: 140, top: 760, opacity: clock, scale: String(0.9 + 0.1 * clock), background: "rgba(0,0,0,0.75)", border: `2px solid ${colors.gold}`, padding: "10px 28px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 64, color: colors.gold, letterSpacing: 6 }}>
        04:16
      </div>
    </Navy>
  );
};

// ---------- Landing ----------

const dustMat = (o: number) => new THREE.MeshBasicMaterial({ color: "#cdb58c", transparent: true, opacity: o, depthWrite: false });
const Dust: React.FC<{ t: number }> = ({ t }) => {
  if (t <= 0 || t >= 1) return null;
  const mat = dustMat(0.55 * (1 - t));
  return (
    <group>
      {Array.from({ length: 10 }, (_, i) => {
        const a = (i / 10) * Math.PI * 2;
        const r = 1.4 + t * 5;
        return (
          <mesh key={i} position={[Math.cos(a) * r, 0.4 + t * 0.8, Math.sin(a) * r]} scale={0.6 + t * 1.6} material={mat}>
            <sphereGeometry args={[1, 10, 8]} />
          </mesh>
        );
      })}
    </group>
  );
};

/** Landing frame in shot 3 (about where "lands softly" is said). */
const LAND_AT = 128;

/** 3: the descent module swings down under the big parachute and lands; the canopy settles. */
const Shot3: React.FC = () => {
  const f = useCurrentFrame();
  const t = Math.min(1, f / LAND_AT);
  const y = 46 * Math.pow(1 - t, 1.15);
  const swing = Math.sin(f / 22) * 0.06 * (1 - t);
  const collapse = ramp(f, LAND_AT + 4, LAND_AT + 40);
  const camY = 6 + y * 0.55;
  const cam = camAt({ position: [-44, camY + 6, 52], target: [0, y * 0.75 + 4, 0], fov: 40 }, { position: [-40, camY, 46], target: [0, y * 0.75 + 3, 0], fov: 40 }, LAND_AT, f);
  return (
    <SteppeScene camera={cam} light={0.85}>
      <group position={[0, y + 0.25, 0]} rotation={[swing, 0.6, swing * 0.7]}>
        <Soyuz descentOnly char={0.85} />
        <group position={[0, 0, 0]} rotation={[0, 0, 0]}>
          <Parachute open={1} height={9 + 2 * (1 - t)} collapse={collapse} />
        </group>
      </group>
      <Dust t={ramp(f, LAND_AT - 2, LAND_AT + 40, 0, 1, (x) => x)} />
    </SteppeScene>
  );
};

/** 4: far off, the recovery helicopter is down; tiny figures walk toward the capsule. Beat: a low, still look at the hatch side. */
const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(4, 0);
  if (f >= b) {
    const cam = { position: [-9, 1.4, 10] as [number, number, number], target: [0, 1.4, 0] as [number, number, number], fov: 34 };
    return (
      <SteppeScene camera={cam} light={0.95}>
        <LandedCapsule />
      </SteppeScene>
    );
  }
  const walk = f / b;
  const cam = camAt({ position: [70, 7, 60], target: [-20, 2, -10], fov: 38 }, { position: [66, 7, 56], target: [-20, 2, -10], fov: 38 }, b, f);
  const team: [number, number][] = [
    [-34, -38],
    [-36, -35],
    [-31, -41],
    [-38, -40],
    [-33, -33],
  ];
  return (
    <AbsoluteFill>
      <SteppeScene camera={cam} light={0.9}>
        <LandedCapsule />
        <group position={[-62, 0, -70]} rotation={[0, 0.5, 0]}>
          <Helicopter rotor={f * 0.05} />
        </group>
        {team.map(([x, z], i) => (
          <Figure key={i} position={[x + walk * 16 + Math.sin(i) * 0.5, 0, z + walk * 20]} />
        ))}
      </SteppeScene>
      <TopTag from={6}>RECOVERY TEAM</TopTag>
    </AbsoluteFill>
  );
};

/** 5: the descent module in outline, three seats lit gold. No people. */
const Shot5: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <CapsuleCut p={ramp(f, 0, 10)} seatGold={ramp(f, 8, 24)} y={30} />
      <TopTag from={6}>3 COSMONAUTS</TopTag>
    </Navy>
  );
};

/** Small Salyut 1 silhouette (side view, port to the left). */
export const SalyutIcon: React.FC<{ x: number; y: number; s?: number; p?: number; color?: string }> = ({ x, y, s = 1, p = 1, color = INK }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
    <g transform={`translate(${x} ${y}) scale(${s})`} fill="rgba(233,241,251,0.12)" stroke={color} strokeWidth={4} strokeLinejoin="round">
      <path d="M -170 -10 L -150 -22 L -150 22 L -170 10 Z" />
      <rect x={-150} y={-26} width={70} height={52} rx={6} />
      <rect x={-80} y={-36} width={90} height={72} rx={6} />
      <rect x={10} y={-50} width={150} height={100} rx={8} />
      <rect x={160} y={-34} width={40} height={68} rx={6} />
      <rect x={-130} y={-96} width={36} height={70} fill="rgba(69,101,181,0.6)" />
      <rect x={-130} y={26} width={36} height={70} fill="rgba(69,101,181,0.6)" />
      <rect x={150} y={-130} width={40} height={96} fill="rgba(69,101,181,0.6)" />
      <rect x={150} y={34} width={40} height={96} fill="rgba(69,101,181,0.6)" />
    </g>
  </svg>
);

/** 6: days in space count to 23 beside the capsule outline; beat: the three seats dim to gray, one by one. */
const Shot6: React.FC = () => {
  const f = useCurrentFrame();
  const days = Math.round(ramp(f, 14, 90, 0, 23, (x) => 1 - Math.pow(1 - x, 2)));
  const b = beatAt(6, 0);
  const dim: [number, number, number] = [ramp(f, b + 6, b + 24), ramp(f, b + 26, b + 44), ramp(f, b + 46, b + 64)];
  const card = useEnter(4);
  return (
    <Navy>
      <CapsuleCut seatGold={1} seatDim={dim} x={-420} y={40} scale={0.78} />
      <SalyutIcon x={1380} y={360} s={1.1} p={card} />
      <div style={{ position: "absolute", left: 1380, top: 630, translate: "-50% -50%", opacity: card, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, color: INK }}>
        <div style={{ fontSize: 34, letterSpacing: 6, opacity: 0.8 }}>DAYS IN SPACE</div>
        <div style={{ fontSize: 200, lineHeight: 1.05, color: colors.gold }}>{days}</div>
      </div>
      <TopTag from={6} size={44}>
        23 DAYS ON THE FIRST SPACE STATION
      </TopTag>
    </Navy>
  );
};

/** 7: slow orbit around the intact capsule in sunrise light. */
const Shot7: React.FC = () => {
  const f = useCurrentFrame();
  const cam = orbit([0, 1.2, 0], 12, 3.2, 0.9, 1.5, shotLen(7), f, 36);
  return (
    <AbsoluteFill>
      <SteppeScene camera={cam}>
        <LandedCapsule />
      </SteppeScene>
      <TopTag from={8}>NO VISIBLE DAMAGE</TopTag>
    </AbsoluteFill>
  );
};

// ---------- What we're doing ----------

/** 8: Earth from orbit; the camera rises above the limb. */
const Shot8: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [0, -2, 34], target: [0, -6, 0], fov: 50 }, { position: [0, 10, 34], target: [0, -10, 0], fov: 50 }, shotLen(8), f);
  return (
    <AbsoluteFill>
      <OrbitScene camera={cam} spin={0.6 + f * 0.0008} />
      <TopTag from={8}>THE ONLY DEATHS IN SPACE</TopTag>
    </AbsoluteFill>
  );
};

/** Altitude ladder: ground at the bottom, the atmosphere band, the 100 km line, 168 km at the top. */
const Y_KM = (km: number) => 800 - km * 3.4;
const Shot9: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(9, 0);
  const b2 = beatAt(9, 1);
  const s1 = ramp(f, 10, 24);
  const s2 = ramp(f, b1 + 4, b1 + 18);
  const rise = ramp(f, b2, b2 + 26);
  const mk = Y_KM(rise * 168);
  const tags = [
    { t: "NOT ON THE LAUNCH PAD", on: 0 },
    { t: "NOT IN THE ATMOSPHERE", on: b1 },
    { t: "ABOVE IT · 168 KM", on: b2 },
  ];
  const cur = [...tags].reverse().find((x) => f >= x.on)!;
  return (
    <Navy>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {/* ground */}
        <rect x={0} y={Y_KM(0)} width={1920} height={180} fill="#22384f" />
        {/* atmosphere band (most of the air sits in the lowest ~50 km) */}
        <rect x={0} y={Y_KM(100)} width={1920} height={Y_KM(0) - Y_KM(100)} fill="url(#atm)" />
        <defs>
          <linearGradient id="atm" x1="0" y1="1" x2="0" y2="0">
            <stop offset="0" stopColor={colors.air} stopOpacity={0.45} />
            <stop offset="1" stopColor={colors.air} stopOpacity={0.03} />
          </linearGradient>
        </defs>
        <line x1={0} y1={Y_KM(100)} x2={1920} y2={Y_KM(100)} stroke={colors.air} strokeWidth={4} strokeDasharray="14 12" />
        <text x={1840} y={Y_KM(100) - 16} textAnchor="end" fontFamily={fonts.mono} fontWeight={600} fontSize={28} fill={colors.air} letterSpacing={3}>
          100 KM · EDGE OF SPACE
        </text>
        {/* scale */}
        <line x1={300} y1={Y_KM(0)} x2={300} y2={Y_KM(180)} stroke={INK} strokeWidth={4} opacity={0.6} />
        {[0, 50, 150].map((k) => (
          <g key={k}>
            <line x1={284} y1={Y_KM(k)} x2={316} y2={Y_KM(k)} stroke={INK} strokeWidth={4} opacity={0.6} />
            <text x={270} y={Y_KM(k) + 10} textAnchor="end" fontFamily={fonts.mono} fontWeight={600} fontSize={28} fill={INK} opacity={0.7}>
              {k} KM
            </text>
          </g>
        ))}
        {/* launch pad icon */}
        <g transform={`translate(560 ${Y_KM(0)})`}>
          <path d="M -60 0 L -40 -70 L 40 -70 L 60 0 Z" fill="none" stroke={INK} strokeWidth={5} />
          <line x1={-40} y1={-70} x2={40} y2={0} stroke={INK} strokeWidth={3} opacity={0.6} />
          <line x1={40} y1={-70} x2={-40} y2={0} stroke={INK} strokeWidth={3} opacity={0.6} />
        </g>
        {/* marker */}
        {rise > 0 ? (
          <g transform={`translate(1100 ${mk})`}>
            <circle r={30} fill={colors.gold} opacity={0.3} />
            <circle r={16} fill={colors.gold} stroke={OUT} strokeWidth={4} />
            {rise >= 1 ? (
              <text x={34} y={10} fontFamily={fonts.mono} fontWeight={600} fontSize={36} fill={colors.gold} letterSpacing={3}>
                168 KM
              </text>
            ) : null}
          </g>
        ) : null}
      </svg>
      <Struck text="LAUNCH PAD" strike={s1} x={560} y={Y_KM(0) + 60} size={44} />
      <Struck text="ATMOSPHERE" strike={s2} x={1100} y={Y_KM(30)} size={52} />
      <TopTag from={cur.on + 2} key={cur.t}>
        {cur.t}
      </TopTag>
    </Navy>
  );
};

/** 10: NO EXPLOSION, then NO FIRE (each struck through). */
const Shot10: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(10, 0);
  return (
    <Navy>
      <Struck text="EXPLOSION" strike={ramp(f, 8, 20)} y={420} size={110} p={ramp(f, 0, 6)} />
      <Struck text="FIRE" strike={ramp(f, b + 6, b + 18)} y={620} size={110} p={ramp(f, b - 4, b + 2)} />
    </Navy>
  );
};

/** Ball valve in cross-section (open 0..1 turns the bore). */
export const ValveDrawing: React.FC<{ x: number; y: number; s?: number; open?: number; p?: number; color?: string }> = ({ x, y, s = 1, open = 0, p = 1, color = INK }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
    <g transform={`translate(${x} ${y}) scale(${s})`} fill="none" stroke={color} strokeWidth={6} strokeLinejoin="round">
      {/* pipe */}
      <path d="M -260 -50 L -110 -50 M -260 50 L -110 50 M 110 -50 L 260 -50 M 110 50 L 260 50" />
      <path d="M -260 -70 L -260 70 M 260 -70 L 260 70" strokeWidth={8} />
      {/* body */}
      <rect x={-120} y={-110} width={240} height={220} rx={40} fill="rgba(233,241,251,0.06)" />
      {/* ball with bore */}
      <circle r={80} fill="rgba(233,241,251,0.1)" />
      <g transform={`rotate(${90 - open * 90})`}>
        <rect x={-80} y={-30} width={160} height={60} fill={colors.navy} stroke={color} strokeWidth={5} />
      </g>
      {/* stem and handle */}
      <path d="M -16 -110 L -16 -170 M 16 -110 L 16 -170" />
      <rect x={-110} y={-190} width={220} height={24} rx={8} fill={colors.gold} stroke={OUT} strokeWidth={4} transform={`rotate(${-open * 90} 0 -178)`} />
    </g>
  </svg>
);

/** Plain flight suit on a hanger. */
export const SuitOnHanger: React.FC<{ x: number; y: number; s?: number; p?: number }> = ({ x, y, s = 1, p = 1 }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
    <g transform={`translate(${x} ${y}) scale(${s})`} strokeLinejoin="round" strokeLinecap="round">
      <path d="M 0 -250 q 0 -26 18 -26 q 18 0 18 18" fill="none" stroke={INK} strokeWidth={6} />
      <path d="M -150 -170 L 0 -240 L 150 -170" fill="none" stroke={INK} strokeWidth={8} />
      <path
        d="M -120 -180 L -40 -205 Q 0 -185 40 -205 L 120 -180 L 190 40 L 140 56 L 92 -70 L 96 90 L 110 320 L 30 320 L 0 120 L -30 320 L -110 320 L -96 90 L -92 -70 L -140 56 L -190 40 Z"
        fill="#7d8a6c"
        stroke={OUT}
        strokeWidth={6}
      />
      <path d="M 0 -190 L 0 100" stroke={OUT} strokeWidth={4} />
      <rect x={-80} y={-130} width={50} height={36} fill="none" stroke={OUT} strokeWidth={4} />
      <path d="M -96 90 L 96 90" stroke={OUT} strokeWidth={5} />
    </g>
  </svg>
);

/** 11: one small valve in cross-section; then a plain flight suit on a hanger. */
const Shot11: React.FC = () => {
  const d = at(11, "S16:decision");
  const v = useEnter(4);
  const s = useEnter(d - 4);
  return (
    <Navy>
      <ValveDrawing x={620} y={520} s={1.05} p={v} />
      <div style={{ position: "absolute", left: 620, top: 720, translate: "-50% 0", opacity: v, fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, letterSpacing: 5, color: colors.gold }}>ONE VALVE</div>
      <SuitOnHanger x={1340} y={470} s={0.78} p={s} />
      <div style={{ position: "absolute", left: 1340, top: 720, translate: "-50% 0", opacity: s, fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, letterSpacing: 5, color: colors.gold }}>ONE DECISION</div>
    </Navy>
  );
};

/** 12: the post-mortem form; a pen fills in the project. */
const Shot12: React.FC = () => {
  const f = useCurrentFrame();
  const w = ramp(f, 40, 76);
  return (
    <Navy>
      <Doc
        title="PROJECT POST-MORTEM"
        sub="ENGINEERING REVIEW"
        p={ramp(f, 0, 14)}
        w={1250}
        y={480}
        size={44}
        rows={[
          { text: "PROJECT:", at: 10 },
          { text: "CAUSE:    ________________", at: 20, mark: "blank" },
          { text: "LESSONS:  ________________", at: 28, mark: "blank" },
        ]}
      />
      <div style={{ position: "absolute", left: 820, top: 410, fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 600, fontSize: 64, color: "#1c3d8a", clipPath: `inset(0 ${(1 - w) * 100}% 0 0)`, rotate: "-1deg" }}>Soyuz 11, 1971</div>
    </Navy>
  );
};

/** 13: title card over the Soyuz in orbit (music only). */
const Shot13: React.FC = () => {
  const f = useCurrentFrame();
  const cam = orbit([0, 0.8, 0], 17, 2.5, 0.5, 0.75, shotLen(13), f, 40);
  return (
    <AbsoluteFill>
      <OrbitScene camera={cam}>
        <SoyuzFlying position={[1, -1.2, 0]} yaw={0.4} />
      </OrbitScene>
      <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 110 }}>
        <ParchmentCard from={2} style={{ padding: "30px 70px", textAlign: "center" }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 110, color: colors.ink, letterSpacing: 6, lineHeight: 1.02 }}>SOYUZ 11</div>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, color: "#5a4a30", letterSpacing: 6, marginTop: 14 }}>THE THREE WHO DIED IN SPACE</div>
        </ParchmentCard>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const CH1: Record<number, React.FC> = { 1: Shot1, 2: Shot2, 3: Shot3, 4: Shot4, 5: Shot5, 6: Shot6, 7: Shot7, 8: Shot8, 9: Shot9, 10: Shot10, 11: Shot11, 12: Shot12, 13: Shot13 };
